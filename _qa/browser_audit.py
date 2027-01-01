"""Optional browser QA. Requires Playwright; axe-core path is passed explicitly."""
import argparse,functools,http.server,json,shutil,threading,os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ap=argparse.ArgumentParser();ap.add_argument('--root',default=str(Path(__file__).resolve().parents[1]));ap.add_argument('--out',required=True);ap.add_argument('--axe');args=ap.parse_args()
out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
 def translate_path(self,path):return super().translate_path(path.removeprefix('/-'))
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=args.root))
threading.Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}/-/'
results=[]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ.get('CHROME_PATH'),args=['--no-sandbox'])
 for name in ['index.html','contact.html','trend.html']:
  for width in [320,375,390,428,768,820,900,1024,1440,1920]:
   page=browser.new_page(viewport={'width':width,'height':(1024 if width==768 else 768 if width==1024 else 844)});errors=[]
   page.on('pageerror',lambda e:errors.append(str(e)))
   # Offline external resources: audit local assets only; report remote images separately.
   page.route('https://**/*',lambda r:r.abort());page.goto(base+name+'?view='+('mobile' if name.startswith('mobile') else 'desktop'))
   for img in page.locator('img').all():
    # Scroll stable parent figure or visible image; avoid hidden failed elements
    target = img.locator('xpath=ancestor::figure[1]')
    if target.count():
     if target.is_visible(): target.scroll_into_view_if_needed()
    elif img.is_visible():
     img.scroll_into_view_if_needed()
    page.wait_for_timeout(100)
   page.wait_for_timeout(200);page.evaluate("scrollTo({top:0,behavior:'instant'})")
   page.wait_for_function("scrollY===0")
   page.mouse.move(1,1)
   page.wait_for_timeout(150)
   row=page.evaluate('''()=>({overflow:document.documentElement.scrollWidth>innerWidth,externalImagesNotChecked:[...document.images].filter(i=>new URL(i.src).origin!==location.origin).map(i=>i.src),brokenImages:[...document.images].filter(i=>new URL(i.src).origin===location.origin&&(!i.complete||!i.naturalWidth)).map(i=>i.currentSrc)})''')
   row.update(file=name,width=width,errors=errors)
   if name in ('index.html','trend.html','mobile.html','mobile-trend.html') and width in (390,1440):
    nav=page.locator("nav.lp-nav")
    expect(nav.locator("a")).to_have_count(6)
    expect(nav.locator('a[aria-current="page"]')).to_have_count(1)
    assert nav.locator("a").all_text_contents()==["首頁","市場研究","損益試算","財務分析","策略提案","關於我"]
    expect(page.locator("[data-keycap-marquee]")).to_have_count(0)
    if name=="trend.html":
     sections=["background","market","products","consumer","competition","international","conclusion","sources"]
     expect(page.locator("nav.lp-index a")).to_have_count(len(sections))
     assert page.locator("nav.lp-index a").evaluate_all("(list)=>list.map(x=>x.hash.slice(1))")==sections
     assert page.locator("main > section").evaluate_all("(list)=>list.map(x=>x.id)")==sections
    row["shared_navigation"]="passed"
    assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+1'),name

   if width in (390,1440):
    # Audit fully revealed content, not transient opacity during entrance effects.
    page.emulate_media(reduced_motion='reduce')
    page.wait_for_timeout(800)
    page.screenshot(path=str(out/f'{name}-{width}.png'),full_page=True)
    if args.axe:
     page.add_script_tag(path=args.axe)
     row['axe']=page.evaluate('''async()=>{const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']}});return {violations:r.violations,incomplete:r.incomplete}}''')
   results.append(row);page.close()
 # Contact details must be visually exclusive to personal/contact pages.
 # Use the approved page as the source rather than duplicating any personal
 # number or address inside the test.
 contact_source=browser.new_page(viewport={'width':1440,'height':844})
 contact_source.goto(base+'contact.html?view=desktop')
 approved=[contact_source.locator('#'+identity).inner_text().strip()
           for identity in ('phoneText','emailText','lineIdText')]
 assert all(approved), "source contact page has missing detail"
 contact_source.close()
 for name in ('index.html','trend.html','contact.html'):
  for width in (390,1440):
   page=browser.new_page(viewport={'width':width,'height':844})
   page.goto(base+name)
   visible_text=page.evaluate('() => document.body.innerText')
   for value in approved:
    assert (value in visible_text)==(name=='contact.html'), ("contact scope",name,width)
   page.close()
 # Explicit tablet and navigation acceptance checks on all six versions.
 for name in ['index.html','contact.html','trend.html']:
  is_mobile=name.startswith('mobile')
  page=browser.new_page(viewport={'width':820 if not is_mobile else 390,'height':1100})
  page.goto(base+name+'?view='+('mobile' if is_mobile else 'desktop'))
  expect(page.locator('nav.view-mode-switch, nav.mobile-bottom-bar')).to_have_count(0)
  destination='contact.html'
  for link in page.locator('a[href="'+destination+'"]').all():
   assert link.text_content().strip()=='關於我',(name,link.text_content())
  if name in ('index.html','mobile.html'):
   assert page.locator('#education').count()==0,name
   assert page.locator('#career .career-photo img').count()==0,name
   # User-approved removal of redundant cover introduction on both editions.
   assert page.locator('.mobile-profile-intro, .hero-professional-intro, .cover-introduction').count()==0,name
   assert page.locator('h1').count()==1,name
   assert page.locator('.lp-project').count()==4,name
   assert page.locator('#career').count()==1,name
  if name in ('contact.html','mobile-contact.html'):
   education=page.locator('#education')
   expect(education).to_have_count(1)
   assert '萬能科技大學' in education.text_content()
   assert '2026 年入學' in education.text_content() and '預計 2030 年畢業' in education.text_content() and '持續累積管理知識' not in education.text_content()
  if name=='contact.html':
   columns=page.locator('.contact-dossier-grid.interview-spread').evaluate(
    '(e)=>getComputedStyle(e).gridTemplateColumns.trim().split(/\s+/).length')
   assert columns==2,('approved compact tablet profile columns',columns)
   profile=page.locator('.contact-dossier-grid.interview-spread')
   geometry=profile.evaluate("""e=>{const r=e.getBoundingClientRect(), photo=e.querySelector('.candidate-portrait-col').getBoundingClientRect(),name=e.querySelector('.candidate-details-col').getBoundingClientRect();return {within:photo.left>=r.left-1 && name.right<=r.right+1, sideBySide:photo.right<=name.left && Math.abs(photo.y+photo.height/2-name.y-name.height/2)<=2, width:r.width, photo:photo.width, name:name.width}}""")
   assert geometry['within'] and geometry['sideBySide'] and geometry['photo']<=190 and geometry['name']>=120,('compact tablet profile geometry',geometry)
   expect(page.locator('.candidate-specs-box,.candidate-intro-lead')).to_have_count(0)
  page.close()
 # Scope: retired résumé actions no longer precede the three contact methods.
 for width in (390, 820, 1440):
  page = browser.new_page(viewport={'width': width, 'height': 844}, reduced_motion='reduce')
  page.goto(base + 'contact.html', wait_until='domcontentloaded')
  methods = page.locator('.contact-methods-stack > .method-card')
  expect(methods).to_have_count(3)
  for index, contact_id in enumerate(('phoneText', 'emailText', 'lineIdText')):
   expect(methods.nth(index).locator(f'#{contact_id}')).to_be_visible()
  expect(page.locator('.method-card--print, a[href="resume.html"], a[href="resume.pdf"]')).to_have_count(0)
  page.close()

 # Three work-history photos now accompany, but do not replace, the portrait.
 for name in ('contact.html',):
  page=browser.new_page(viewport={'width':390 if name.startswith('mobile') else 1440,'height':844})
  page.goto(base+name+'?view='+('mobile' if name.startswith('mobile') else 'desktop'))
  expect(page.locator('.career-photo img')).to_have_count(3)
  assert page.locator('img').count()==4,name
  # Verify the approved 0.8s one-time left entrance and accessibility fallback.
  page.emulate_media(reduced_motion='no-preference')
  states=page.locator('.career-photo').evaluate_all(
   '(es)=>es.map(e=>{const s=getComputedStyle(e);const m=new DOMMatrix(s.transform);return {p:s.transitionProperty,d:s.transitionDuration,x:m.m41,y:m.m42}})')
  assert all(v['p']=='opacity, transform' and all(abs(float(d.strip().rstrip('s')) - .8) < .02 for d in v['d'].split(',')) and -16.1 <= v['x'] <= 0.1 and abs(v['y']) < 0.1 for v in states),(name,states)
  page.emulate_media(reduced_motion='reduce')
  assert all(x=='0s' for x in page.locator('.career-photo').evaluate_all(
   '(es)=>es.map(e=>getComputedStyle(e).transitionDuration)')),name
  page.close()
 for name in ('contact.html',):
  # Short viewport keeps the photo below the fold: must stay transparent
  # until visible, then take 0.8s to fade in once without position changes.
  page=browser.new_page(viewport={'width':390 if name.startswith('mobile') else 1440,'height':240})
  page.goto(base+name+'?view='+('mobile' if name.startswith('mobile') else 'desktop'))
  photo=page.locator('img[src="assets/portrait-contact-20261204.webp"]')
  expect(photo).to_have_count(1)
  photo.evaluate('(e)=>e.decode()')
  # Approved 2026-12-04 close-crop WebP: 676 x 846; its exact SHA-256 is pinned in check.py.
  intrinsic=photo.evaluate('(e)=>({complete:e.complete,width:e.naturalWidth,height:e.naturalHeight})')
  assert intrinsic=={'complete':True,'width':676,'height':846},(name,'approved portrait intrinsic dimensions',intrinsic)
  assert photo.evaluate('(e)=>getComputedStyle(e.closest(".photo-frame")).borderRadius==="15px"')
  assert photo.evaluate('(e)=>getComputedStyle(e).objectPosition==="50% 0%"'),(name,'portrait crop must preserve full hairline')
  assert photo.evaluate('(e)=>{const r=e.getBoundingClientRect();return Math.abs(r.width/r.height-.8)<.02}'),(name,'portrait crop must remain 4:5')
  assert photo.evaluate('(e)=>{const b=e.closest(".photo-frame").getBoundingClientRect();return b.width/b.height>=.70 && b.width/b.height<=.85}'),(name,'editorial portrait frame proportions')
  if name.startswith('mobile'):
   assert photo.evaluate('(e)=>getComputedStyle(e.closest(".photo-frame")).maxHeight==="none"')
  expect(page.locator('html.portrait-reveal-js')).to_have_count(1)
  assert photo.evaluate('(e)=>getComputedStyle(e).opacity')=='0',(name,'photo not pending before first viewport entry')
  # Direct scrolling avoids Playwright waiting for a parent reveal to settle.
  photo.evaluate('(e)=>scrollTo({top:scrollY+e.getBoundingClientRect().top-80,behavior:"instant"})')
  page.wait_for_function('() => !!document.querySelector(".contact-portrait-photo.portrait-in-view")')
  appearance=photo.evaluate("""e=>{const s=getComputedStyle(e);return {
   name:s.animationName,duration:s.animationDuration,iterations:s.animationIterationCount,
   fit:s.objectFit,filter:s.filter,transform:s.transform}}""")
  assert appearance=={'name':'contact-portrait-soft-fade','duration':'0.8s','iterations':'1',
                      'fit':'cover','filter':'none','transform':'none'},(name,appearance)
  # Sample the native CSS Animation at its actual midpoint (0.4 s of 0.8 s).
  # This checks a rendered intermediate opacity without timing flakiness.
  midway=photo.evaluate("""e=>{
    const a=e.getAnimations().find(a=>a.animationName==='contact-portrait-soft-fade');
    if(!a)return -1;
    a.pause();
    a.currentTime=400;
    return parseFloat(getComputedStyle(e).opacity);
  }""")
  assert .03 < midway < .97,(name,'opacity must interpolate between transparent and opaque',midway)
  finished=photo.evaluate("""e=>{
    const a=e.getAnimations().find(a=>a.animationName==='contact-portrait-soft-fade');
    a.finish();
    return parseFloat(getComputedStyle(e).opacity);
  }""")
  assert finished>.99,(name,'photo must end fully opaque',finished)
  page.evaluate('scrollTo(0,0)')
  photo.evaluate('(e)=>scrollTo({top:scrollY+e.getBoundingClientRect().top-80,behavior:"instant"})')
  assert photo.evaluate('(e)=>getComputedStyle(e).animationIterationCount')=='1'
  page.emulate_media(reduced_motion='reduce')
  assert photo.evaluate('(e)=>getComputedStyle(e).animationName')=='none'
  assert photo.evaluate('(e)=>getComputedStyle(e).opacity')=='1'
  page.close()
 # Check the legacy route on narrow and desktop layouts, with and without JS.
 for width in (320, 390, 530, 768, 1024, 1440):
  for javascript in (True, False):
   page = browser.new_page(viewport={'width': width, 'height': 900},
                           java_script_enabled=javascript, reduced_motion='reduce')
   page.goto(base+'resume.html', wait_until='commit')
   expect(page).to_have_url(base+'contact.html')
   expect(page.locator('a[href="resume.html"], a[href="resume.pdf"]')).to_have_count(0)
   assert page.request.get(base+'resume.pdf').status == 404, ('retired PDF is reachable', width)
   if javascript:
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), ('legacy résumé redirect overflow', width)
   page.close()
 print('Retired résumé: contact redirect, without JavaScript fallback, and missing PDF verified.')
 browser.close()
server.shutdown();(out/'browser.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
failed=[r for r in results if r['overflow'] or r['brokenImages'] or r['errors'] or r.get('axe',{}).get('violations')]
print(json.dumps([{'file':r['file'],'width':r['width'],'overflow':r['overflow'],'brokenImages':r['brokenImages'],'errors':r['errors'],'externalImagesNotChecked':r.get('externalImagesNotChecked',[]),'violations':[{'id':v['id'],'nodes':[n['target'] for n in v['nodes']]} for v in r.get('axe',{}).get('violations',[])]} for r in failed], ensure_ascii=False))
pending=[{'file':r['file'],'width':r['width'],'rules':[{'id':v['id'],'targets':[n['target'] for n in v['nodes']]} for v in r.get('axe',{}).get('incomplete',[])]} for r in results if r.get('axe',{}).get('incomplete')]
print('AXE_MANUAL_REVIEW='+json.dumps(pending,ensure_ascii=False),flush=True)
print(f'{len(results)} viewport cases; {len(failed)} failed. Review axe incomplete items manually.')
raise SystemExit(bool(failed))
