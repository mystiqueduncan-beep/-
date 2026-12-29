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
     expect(page.locator("nav.lp-nav a")).to_have_text(["首頁","市場研究","財務分析","策略提案","關於我"])
     expect(page.locator("nav.lp-nav a[href='pitch.html']")).to_have_count(1)
     if name=="index.html":
      cards=page.locator("#research .portfolio-covers .lp-project")
      expect(cards).to_have_count(4)
      assert cards.locator(".lp-work-link").evaluate_all("els=>els.map(e=>e.getAttribute('href'))")==["trend.html#top","calculator.html","dashboard.html","pitch.html"]
      assert cards.locator(".lp-work-link").all_inner_texts()==["閱讀研究","開始試算","查看財報","進入全螢幕簡報"]
      expect(cards.locator(".lp-work-arrow,.lp-work-link h3,.lp-work-link .lp-work-description")).to_have_count(0)
      assert cards.evaluate_all("""els=>els.every(e=>{const link=e.querySelector('.work-entry-button'), label=e.querySelector('h3'), r=link.getBoundingClientRect(), card=e.getBoundingClientRect();return !label.closest('a') && e.querySelectorAll('a').length===1 && r.width<card.width && r.height<card.height && getComputedStyle(link,'::after').display==='none' && getComputedStyle(e,'::before').animationName==='none'})""")
     calculator=page.locator(".bs-ai-calculator")
     assistant=page.locator(".bs-ai-launcher")
     expect(assistant).to_be_visible()
     if name=="calculator.html":
      expect(calculator).to_have_count(0)
     else:
      expect(calculator).to_be_visible()
      assert calculator.get_attribute("href")=="calculator.html"
     # Both hit targets stay right/bottom anchored during scroll, and cannot
     # grow to page-wide buttons from a page-specific generic button rule.
     def dock_rects():
      return page.evaluate("""()=>[...document.querySelectorAll('.bs-ai-dock > .bs-ai-calculator,.bs-ai-dock > .bs-ai-launcher')].map(e=>{const r=e.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height,right:innerWidth-r.right,bottom:innerHeight-r.bottom}})""")
     initial=dock_rects()
     assert len(initial)==(1 if name=="calculator.html" else 2),(engine.name,name,w,initial)
     assert 8<=initial[-1]['right']<=24 and 12<=initial[-1]['bottom']<=32,(engine.name,name,w,initial)
     assert all(r['x']>=0 and r['y']>=0 and r['w']<240 and r['h']>=44 for r in initial),(engine.name,name,w,initial)
     if len(initial)==2:
      gap=initial[1]['x']-initial[0]['x']-initial[0]['w']
      assert 6<=gap<=13 and abs(initial[0]['y']-initial[1]['y'])<=1,(engine.name,name,w,initial)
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
     expect(page.get_by_role("button",name="介紹商務策略提案")).to_be_visible()
     page.get_by_role("button",name="關閉AI小助手").click()
     assert not errs,(name,w,errs)
    context.close()
   # The approved live motion is paint-only and honours reduced motion above.
   context=browser.new_context(viewport={"width":1440,"height":900},reduced_motion="no-preference")
   page=context.new_page();page.route("https://**/*",lambda r:r.abort());page.goto(base+"index.html")
   cards=page.locator("#research .portfolio-covers .lp-project")
   assert cards.evaluate_all("""els=>els.every(e=>{const accent=getComputedStyle(e,'::before'),card=getComputedStyle(e);return accent.animationName==='work-card-light-sweep' && accent.animationDuration==='8s' && card.transform==='none' && accent.pointerEvents==='none'})""")
   # A looping repeated background must travel an integer number of tiles,
   # otherwise CSS jumps to a different visual phase on animation restart.
   loop=page.evaluate(r"""()=>{const e=document.querySelector('#research .lp-project'),sty=getComputedStyle(e,'::before'),sheet=[...document.styleSheets].find(s=>s.href?.includes('home-work-cards.css')),scan=rules=>{for(const r of rules){if(r.name==='work-card-light-sweep')return r;if(r.cssRules){const found=scan(r.cssRules);if(found)return found}}},keyframes=scan(sheet.cssRules),first=keyframes.cssRules[0].style.backgroundPosition,last=keyframes.cssRules[keyframes.cssRules.length-1].style.backgroundPosition,tile=parseFloat(sty.backgroundSize)/100,travel=(1-tile)*(parseFloat(first)-parseFloat(last))/100;return {tile,travel,repeat:sty.backgroundRepeat,timing:sty.animationTimingFunction,colors:sty.backgroundImage.match(/rgba?\([^)]*\)/g)}}""")
   assert loop['repeat'] in ('repeat-x','repeat no-repeat') and loop['timing']=='linear',loop
   assert loop['tile']>1 and abs(loop['travel']/loop['tile']-round(loop['travel']/loop['tile']))<1e-8 and abs(loop['travel'])>0,loop
   assert loop['colors'][0]==loop['colors'][-1],loop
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
    expect(page.locator(".bs-ai-calculator")).to_be_visible()
    context.close()
   browser.close()
finally:
 srv.shutdown()
print("Complete seven-page toolbar, navigation and shared return-to-top checks passed")
