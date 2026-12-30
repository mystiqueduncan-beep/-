import functools,http.server,threading,os,re
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(ROOT)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{srv.server_port}/"
PAGES=("index.html","trend.html","dashboard.html","pitch.html","contact.html","calculator.html","data-visualization.html")
try:
 with sync_playwright() as p:
  for engine in (getattr(p,name) for name in os.environ.get("SITE_CONTROL_BROWSERS","chromium,webkit").split(",")):
   browser=engine.launch(**({"executable_path":os.environ["CHROME_PATH"]} if engine.name=="chromium" and os.environ.get("CHROME_PATH") else {}))
   for w,h in ((1440,900),(390,844),(320,650),(844,390)):
    context=browser.new_context(viewport={"width":w,"height":h},has_touch=w<900,reduced_motion="reduce")
    page=context.new_page(); page.route("https://**/*",lambda r:r.abort())
    errs=[]; page.on("pageerror",lambda e:errs.append(str(e)))
    styles=None; brand_styles=None
    for name in PAGES:
     page.goto(base+name)
     brand=page.locator("#top a.lp-mark")
     expect(brand).to_have_text("HUANG BO-SHIH / PORTFOLIO")
     expect(brand.locator("span")).to_be_visible()
     assert brand.get_attribute("href")=="index.html"
     brand_style=brand.evaluate("(e)=>[e,e.querySelector('span')].map(n=>{const s=getComputedStyle(n);return [s.fontFamily,s.fontSize,s.fontWeight,s.color,s.letterSpacing]})")
     if brand_styles is None:brand_styles=brand_style
     assert brand_style==brand_styles,(name,w,brand_style,brand_styles)
     assert brand.evaluate("(e)=>{const r=e.getBoundingClientRect();return r.left>=0 && r.right<=innerWidth+1}"),(name,w)
     expect(page.locator("nav.lp-nav a")).to_have_text(["首頁","市場研究","損益試算","財務分析","策略提案","關於我"])
     expect(page.locator("nav.lp-nav a[href='pitch.html']")).to_have_count(1)
     # Existing trilingual headings are audited across each page's actual entry point.
     if name=="contact.html":
      expect(page.locator(".candidate-furigana")).to_have_text("HUANG BO-SHIH")
      expect(page.locator("#education .education-profile__meta")).to_contain_text("2026 年入學 ｜ 預計 2030 年畢業")
      expect(page.locator("#education")).not_to_contain_text("持續累積管理知識")
      expect(page.locator("#competencies .lp-meta [lang=ja]")).to_have_text("マネジメントの中核スキル")
      expect(page.locator(".final-contact .lp-meta [lang=ja]")).to_have_text("連絡先")
     if name=="trend.html":
      expect(page.locator(".hero [lang=ja]")).to_contain_text("台湾のドラッグストア・美容消費市場調査")
     if name=="dashboard.html":
      expect(page.locator(".subtitle [lang=ja]")).to_have_text(["財務分析","四半期業績概要","四半期財務比較"])
     if name=="pitch.html":
      expect(page.locator("#slide-2 .eyebrow")).to_have_text("EXECUTIVE SUMMARY ／ エグゼクティブサマリー")
      expect(page.locator("#slide-4 .eyebrow")).to_have_text("SWOT ANALYSIS ／ SWOT分析")
     if name=="data-visualization.html":
      expect(page.locator(".eyebrow [lang=ja]")).to_have_text("市場データ索引")
     if name=="index.html":
      cards=page.locator("#research .portfolio-covers .lp-project")
      expect(cards).to_have_count(4)
      assert cards.evaluate_all("""els=>els.every(e=>{const p=getComputedStyle(e,'::before'),c=getComputedStyle(e);return p.content==='none' && p.display==='none' && c.borderTopWidth==='1px' && c.borderTopColor===c.borderLeftColor})"""),(engine.name,w,"no colored card top edges")
      cover=page.locator(".home-cover.clean-logo-cover")
      expect(cover.locator("h1 .logo-cover-title")).to_have_text("黃博詩")
      expect(page.locator("#research .lp-section-head h2")).to_have_text("作品集")
      expect(page.locator("#research .lp-section-head [lang=en]")).to_have_text("PORTFOLIO")
      expect(page.locator("#research .lp-section-head [lang=ja]")).to_have_text("ポートフォリオ")
      expect(cover.locator(".lp-meta, .cover-sub, p")).to_have_count(0)
      canvas=cover.locator(".pearl-canvas")
      expect(canvas).to_be_visible()
      assert canvas.evaluate("""e=>{const c=e.getContext('2d'),r=e.getBoundingClientRect();const a=c.getImageData(0,0,1,1).data[3];return a===0 && r.width>0 && r.left>=0 && r.right<=innerWidth+1 && c.getImageData(0,0,e.width,e.height).data.some((v,i)=>i%4===3&&v>0)}"""),(engine.name,w,"transparent, static reduced-motion signature")
      assert cards.locator(".lp-work-link").evaluate_all("els=>els.map(e=>e.getAttribute('href'))")==["trend.html#top","calculator.html","dashboard.html","pitch.html"]
      assert cards.locator(".lp-work-link").all_inner_texts()==["閱讀研究","開始試算","查看財報","進入全螢幕簡報"]
      expect(cards.locator(".lp-work-arrow,.lp-work-link h3,.lp-work-link .lp-work-description")).to_have_count(0)
      assert cards.evaluate_all("""els=>els.every(e=>{const link=e.querySelector('.work-entry-button'), label=e.querySelector('h3'), r=link.getBoundingClientRect(), card=e.getBoundingClientRect();return !label.closest('a') && e.querySelectorAll('a').length===1 && r.width<card.width && r.height<card.height && getComputedStyle(link,'::after').display==='none' && getComputedStyle(e,'::before').animationName==='none'})""")
     calculator=page.locator(".bs-ai-calculator")
     assistant=page.locator(".bs-ai-launcher")
     expect(assistant).to_be_visible()
     expect(calculator).to_have_count(0)
     navcalc=page.locator('nav.lp-nav a[href="calculator.html"]')
     expect(navcalc).to_have_text("損益試算")
     expect(navcalc).to_be_visible()
     assert navcalc.get_attribute("aria-current")==("page" if name=="calculator.html" else None)
     assert navcalc.evaluate("e=>{const r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth+1&&r.height>=28}"),(engine.name,name,w)
     # The assistant alone remains right/bottom anchored through scrolling.
     def dock_rects():
      return page.evaluate("""()=>[...document.querySelectorAll('.bs-ai-dock > .bs-ai-launcher')].map(e=>{const r=e.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height,right:innerWidth-r.right,bottom:innerHeight-r.bottom}})""")
     initial=dock_rects()
     assert len(initial)==1,(engine.name,name,w,initial)
     assert 8<=initial[-1]['right']<=24 and 12<=initial[-1]['bottom']<=32,(engine.name,name,w,initial)
     assert all(r['x']>=0 and r['y']>=0 and r['w']<240 and r['h']>=44 for r in initial),(engine.name,name,w,initial)
     for position in (0.33,0.66,1,0):
      page.evaluate("fraction=>window.scrollTo({top:(document.documentElement.scrollHeight-innerHeight)*fraction,behavior:'instant'})",position)
      page.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
      after=dock_rects()
      assert all(abs(before[k]-now[k])<=1 for before,now in zip(initial,after) for k in ('x','y','w','h')),(engine.name,name,w,position,initial,after)
     assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(name,w)
     top=page.locator("a.portfolio-back-to-top__link")
     expect(top).to_have_count(1)
     assert top.get_attribute("href")=="#top"
     computed=top.evaluate("(e)=>{const s=getComputedStyle(e);return [s.backgroundColor,s.borderTopColor,s.borderTopLeftRadius,s.minHeight,s.fontWeight]}")
     if styles is None: styles=computed
     assert computed==styles,(name,w,computed,styles)
     top.scroll_into_view_if_needed();top.click();expect(page).to_have_url(base+name+"#top")
     expect(page.locator(".bs-ai-launcher")).to_be_visible()
     page.locator(".bs-ai-launcher").click()
     expect(page.locator(".bs-ai-kicker")).to_have_text("AI PORTFOLIO GUIDE ／ 作品集導覽")
     expect(page.get_by_role("log",name="作品集導覽對話紀錄")).to_contain_text("我是這個作品集的 AI 小助手")
     expect(page.get_by_role("group",name="快速提問").get_by_role("button")).to_have_count(5)
     # Every current page shows the five approved semantic SVG line icons.
     quick=page.get_by_role("group",name="快速提問")
     assert quick.get_by_role("button").all_text_contents()==["請自我介紹","介紹市場研究","你的企管核心專長","如何聯絡你","介紹商務策略提案"]
     icons=quick.locator(".bs-ai-chip-icon svg")
     expect(icons).to_have_count(5)
     assert icons.evaluate_all("""els=>new Set(els.map(e=>e.querySelector('path').getAttribute('d'))).size===5 && els.every(e=>{const s=getComputedStyle(e),r=e.getBoundingClientRect();return e.getAttribute('aria-hidden')==='true' && e.getAttribute('focusable')==='false' && e.getAttribute('fill')==='none' && e.getAttribute('stroke')==='currentColor' && s.stroke!=='none' && r.width>0 && r.height>0})"""),(engine.name,name,w,"quick question SVGs")
     expect(page.get_by_role("button",name="介紹商務策略提案")).to_be_visible()
     if name=="index.html":
      prompt=page.get_by_role("textbox",name="輸入作品集相關問題")
      prompt.fill("損益試算");prompt.press("Enter")
      link=page.get_by_role("link",name="開啟線上損益試算")
      expect(link).to_have_attribute("href","calculator.html")
      link.click();expect(page).to_have_url(base+"calculator.html")
      expect(page.locator("input[type=range]")).to_have_count(4)
      page.goto(base+name)
     else:
      page.get_by_role("button",name="關閉AI小助手").click()
     if name!="calculator.html":
      navcalc.click()
      expect(page).to_have_url(base+"calculator.html")
      expect(page.locator('nav.lp-nav a[aria-current="page"]')).to_have_text("損益試算")
      expect(page.locator("input[type=range]")).to_have_count(4)
     assert not errs,(name,w,errs)
    context.close()
   # Force a current, known reminder via ordinary session-local reminder state.
   # The widget uses its real scheduling and UI, never a fake DOM or simulated answer.
   for w,h in ((1440,900),(390,844)):
    context=browser.new_context(viewport={"width":w,"height":h},has_touch=w<900,reduced_motion="reduce")
    page=context.new_page();page.route("https://**/*",lambda r:r.abort())
    page.add_init_script("""(()=>{try{sessionStorage.setItem('bs-ai-guide-timing-v1',JSON.stringify({seen:true,nextAt:Date.now()+1500,last:'',lastTarget:'',used:[],usedTargets:['introduction','motivation','skills','experience','research','industryBackground','market','competition','consumerDecisions','conclusion','sources','calculator','dashboard','pitch','education','contact']}))}catch(e){}})()""")
    page.goto(base+"calculator.html")
    hint=page.locator(".bs-ai-guide-hint")
    expect(hint).to_have_class("bs-ai-guide-hint is-visible",timeout=15000)
    expect(hint).to_have_attribute("data-target","productMix")
    expect(hint.locator(".bs-ai-guide-hint-text")).to_have_text("想看看商品銷售結構嗎？")
    assert hint.evaluate("""e=>{const r=e.getBoundingClientRect(),a=document.querySelector('.bs-ai-launcher').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth+1&&r.bottom<=a.top+2&&r.top>=0}"""),(engine.name,w,"reminder geometry")
    hint.click();expect(page.locator(".bs-ai-panel")).to_be_visible()
    prompt=page.get_by_role("textbox",name="輸入作品集相關問題")
    prompt.fill("2025 年商品銷售結構");prompt.press("Enter")
    expect(page.get_by_role("log")).to_contain_text("48.2%")
    link=page.get_by_role("link",name="查看商品結構圖")
    expect(link).to_have_attribute("href","trend.html#product-mix-chart")
    link.click();expect(page).to_have_url(base+"trend.html#product-mix-chart")
    context.close()
   # Reduced motion above checks the static, transparent signature. The approved
   # live motion has moved from the cards to the logo; verify stationary cards,
   # one-time writing, transparent canvas and continuous dock-synchronized pearl.
   context=browser.new_context(viewport={"width":1440,"height":900},reduced_motion="no-preference")
   page=context.new_page();page.route("https://**/*",lambda r:r.abort());page.goto(base+"index.html")
   cards=page.locator("#research .portfolio-covers .lp-project")
   assert cards.evaluate_all("""els=>els.every(e=>{const a=getComputedStyle(e,'::before'),c=getComputedStyle(e);return a.animationName==='none' && c.transform==='none' && a.pointerEvents==='none' && a.content==='none' && a.display==='none' && c.borderTopWidth==='1px' && c.borderTopColor===c.borderLeftColor})""")
   expect(page.locator(".pearl-canvas-logo")).to_have_attribute("data-canvas-ready","true")
   # Verify the drawn alpha mask stays identical after handwriting completes,
   # while the pearl color changes. Sampled alpha hashes guard against replay.
   expect(page.locator('.pearl-canvas-logo')).to_have_attribute('data-writing-complete','true',timeout=7000)
   sample="""()=>{const e=document.querySelector('.pearl-canvas'),d=e.getContext('2d').getImageData(0,0,e.width,e.height).data;let count=0,hash=2166136261,colors=2166136261;for(let i=0;i<d.length;i+=4){const a=d[i+3];if(a>0){count++;hash=Math.imul(hash^a,16777619);colors=Math.imul(colors^d[i],16777619);colors=Math.imul(colors^d[i+1],16777619);colors=Math.imul(colors^d[i+2],16777619)}}return {count,hash,colors,corner:d[3],dock:document.querySelector('.bs-ai-dock')?.style.getPropertyValue('--bs-reading-offset')}}"""
   first=page.evaluate(sample)
   assert first['count']>2000 and first['corner']==0 and first['dock'],first
   changed=False
   for _ in range(5):
    page.wait_for_timeout(550)
    now=page.evaluate(sample)
    assert now['count']==first['count'] and now['hash']==first['hash'] and now['corner']==0,(first,now)
    changed=changed or now['colors']!=first['colors']
   assert changed,"Pearl color must change across a full 2.7s cycle"
   context.close()
   # High-resolution logo: actual image pixels and device-density-aware canvas,
   # not a CSS enlarged bitmap. Resizing must keep the signature complete.
   for w,h,dpr in ((1440,900,2),(1440,900,3),(390,844,3)):
    context=browser.new_context(viewport={"width":w,"height":h},device_scale_factor=dpr,reduced_motion="reduce")
    page=context.new_page();page.route("https://**/*",lambda r:r.abort());page.goto(base+"index.html")
    poster=page.locator(".pearl-canvas-poster")
    expect(page.locator(".pearl-canvas-logo")).to_have_attribute("data-writing-complete","true",timeout=7000)
    assert poster.evaluate("(e)=>e.naturalWidth===2802 && e.naturalHeight===1324"),(engine.name,w,dpr,"high-resolution poster")
    canvas=page.locator(".pearl-canvas")
    def quality():
     return canvas.evaluate("""e=>{const r=e.getBoundingClientRect(), c=e.getContext('2d'), d=c.getImageData(0,0,e.width,e.height).data;
        return {width:e.width,height:e.height,required:Math.min(2802,Math.ceil(r.width*devicePixelRatio*2)),
         opaque:d.some((v,i)=>i%4===3&&v===255),corner:d[3],rect:r.toJSON()}}""")
    q=quality()
    assert q["width"]>=q["required"] and q["width"]<=2802 and q["corner"]==0 and q["opaque"],(engine.name,w,dpr,q)
    assert q["rect"]["left"]>=0 and q["rect"]["right"]<=w+1,(engine.name,w,dpr,q)
    if w==1440:
     page.set_viewport_size({"width":800,"height":700})
     expect(page.locator(".pearl-canvas-logo")).to_have_attribute("data-writing-complete","true")
     page.wait_for_function("Math.abs(document.querySelector('.pearl-canvas').width - 1401*Math.min(2,Math.max(1,Math.ceil(document.querySelector('.pearl-canvas-logo').getBoundingClientRect().width*devicePixelRatio*2/1401*4)/4)))<1")
     q=quality()
     assert q["width"]>=q["required"] and q["corner"]==0 and q["opaque"],(engine.name,w,dpr,q)
    context.close()
   # Short landscape view: the actual screenshot-like size and smaller
   # visible height both preserve the complete text input, footer, and chat.
   for w,h in ((844,390),(768,306),(640,360),(568,280)):
    context=browser.new_context(viewport={"width":w,"height":h},has_touch=True,reduced_motion="reduce")
    page=context.new_page();page.route("https://**/*",lambda r:r.abort())
    page.goto(base+"trend.html")
    page.locator(".bs-ai-launcher").click()
    panel=page.locator(".bs-ai-panel")
    expect(panel).to_be_visible()
    expect(page.locator(".bs-ai-root")).to_have_class(re.compile("bs-ai-compact-panel"))
    # Detect actual visible, unobscured hit areas, not only CSS visibility.
    for selector in (".bs-ai-close",".bs-ai-input",".bs-ai-send",".bs-ai-disclaimer"):
     el=page.locator(selector)
     geometry=el.evaluate("""e=>{const r=e.getBoundingClientRect(), p=e.closest('.bs-ai-panel').getBoundingClientRect();
      const hit=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);
      return {ok:r.top>=p.top-1 && r.bottom<=p.bottom+1 && r.bottom<=innerHeight+1 && (e===hit||e.contains(hit)), rect:r.toJSON(),panel:p.toJSON(),hit:hit?.outerHTML.slice(0,160),height:innerHeight,visualHeight:visualViewport?.height};}""")
     assert geometry["ok"],(engine.name,w,h,selector,geometry)
    chat=page.get_by_role("log")
    assert chat.evaluate("e=>e.clientHeight>=32"),(engine.name,w,h,"conversation height")
    chips=page.get_by_role("group",name="快速提問")
    expect(chips.get_by_role("button")).to_have_count(5)
    last=chips.get_by_role("button",name="介紹商務策略提案")
    last.scroll_into_view_if_needed()
    last.click()
    expect(chat.get_by_role("link",name="開啟互動式商務策略提案")).to_be_visible()
    prompt=page.get_by_role("textbox",name="輸入作品集相關問題")
    prompt.fill("佑全2025年營益率多少");prompt.press("Enter")
    expect(chat).to_contain_text("-2.11%")
    page.get_by_role("button",name="關閉AI小助手").click()
    expect(page.locator(".bs-ai-launcher")).to_be_visible()
    expect(page.locator(".bs-ai-calculator")).to_have_count(0)
    context.close()
   browser.close()
finally:
 srv.shutdown()
print("Complete seven-page toolbar, navigation and shared return-to-top checks passed")
