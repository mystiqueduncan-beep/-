import functools,http.server,threading,os,re,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(ROOT)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{srv.server_port}/"
SIGNATURE_HASH="820920c701e41788ef643c3599130367ec037d308bb0f3694197e07dec581ba8"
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
      expect(page.locator(".hero [lang=ja]")).to_contain_text("台湾のドラッグストア・美容産業調査")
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
      vector=cover.locator(".pearl-vector")
      expect(vector).to_be_visible()
      expect(vector.locator("canvas,image,mask")).to_have_count(0)
      assert hashlib.sha256(vector.locator(".signature-ink").get_attribute("d").encode()).hexdigest()==SIGNATURE_HASH
      assert vector.evaluate("""e=>{const r=e.getBoundingClientRect(),p=e.querySelector('.signature-ink'),s=getComputedStyle(e);return e instanceof SVGSVGElement && p instanceof SVGPathElement && p.getTotalLength()>2000 && r.width>0 && r.left>=0 && r.right<=innerWidth+1 && s.backgroundColor==='rgba(0, 0, 0, 0)' && s.filter==='none' && !p.hasAttribute('mask') && !p.hasAttribute('clip-path') && p.getAttribute('fill')==='#26493e'}"""),(engine.name,w,"transparent, static reduced-motion signature")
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
   for w,h,target,phrase,question,answer,link_label,anchor in (
       (1440,900,"productMix","想看看商品銷售結構嗎？","2025 年商品銷售結構","48.2%","查看商品結構圖","product-mix-chart"),
       (390,844,"productMix","想看看商品銷售結構嗎？","2025 年商品銷售結構","48.2%","查看商品結構圖","product-mix-chart"),
       (1440,900,"productTechnology","想了解商品技術嗎？","商品與技術趨勢","成品試驗","查看商品與配方技術","product-technology"),
       (390,844,"international","想看看國際市場嗎？","國際市場觀察","Ulta","查看國際市場觀察","international")):
    context=browser.new_context(viewport={"width":w,"height":h},has_touch=w<900,reduced_motion="reduce")
    page=context.new_page();page.route("https://**/*",lambda r:r.abort())
    # Mark every other current reminder used so that the real widget offers the requested topic.
    targets=['introduction','motivation','skills','experience','research','industryBackground','market','productMix','productTechnology','international','competition','consumerDecisions','conclusion','sources','calculator','dashboard','pitch','education','contact']
    used=[t for t in targets if t!=target]
    import json
    page.add_init_script("""(()=>{try{sessionStorage.setItem('bs-ai-guide-timing-v1',JSON.stringify({seen:true,nextAt:Date.now()+1500,last:'',lastTarget:'',used:[],usedTargets:"""+json.dumps(used)+"""}))}catch(e){}})()""")
    page.goto(base+"calculator.html")
    hint=page.locator(".bs-ai-guide-hint")
    expect(hint).to_have_class("bs-ai-guide-hint is-visible",timeout=15000)
    expect(hint).to_have_attribute("data-target",target)
    expect(hint.locator(".bs-ai-guide-hint-text")).to_have_text(phrase)
    assert hint.evaluate("""e=>{const r=e.getBoundingClientRect(),a=document.querySelector('.bs-ai-launcher').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth+1&&r.bottom<=a.top+2&&r.top>=0}"""),(engine.name,w,"reminder geometry")
    hint.click();expect(page.locator(".bs-ai-panel")).to_be_visible()
    prompt=page.get_by_role("textbox",name="輸入作品集相關問題")
    prompt.fill(question);prompt.press("Enter")
    expect(page.get_by_role("log")).to_contain_text(answer)
    link=page.get_by_role("link",name=link_label)
    expect(link).to_have_attribute("href","trend.html#"+anchor)
    link.click();expect(page).to_have_url(base+"trend.html#"+anchor)
    context.close()
   # Observe each actual DOM animation frame from document startup. A future
   # segment cannot appear before the pen reaches it: every intermediate path
   # contains a prefix of completed outlines and at most one partial outline.
   context=browser.new_context(viewport={"width":1440,"height":900},reduced_motion="no-preference")
   page=context.new_page();page.route("https://**/*",lambda r:r.abort())
   page.add_init_script("""window.signatureFrames=[];new MutationObserver(records=>{for(const r of records){const e=r.target;if(e.matches?.('.signature-ink')){window.signatureFrames.push({d:e.getAttribute('d'),mask:e.hasAttribute('mask'),clip:e.hasAttribute('clip-path')})}}}).observe(document,{subtree:true,attributes:true,attributeFilter:['d']})""")
   page.goto(base+"index.html")
   cards=page.locator("#research .portfolio-covers .lp-project")
   assert cards.evaluate_all("""els=>els.every(e=>{const a=getComputedStyle(e,'::before'),c=getComputedStyle(e);return a.animationName==='none' && c.transform==='none' && a.pointerEvents==='none' && a.content==='none' && a.display==='none' && c.borderTopWidth==='1px' && c.borderTopColor===c.borderLeftColor})""")
   wrap=page.locator(".pearl-vector-logo");ink=wrap.locator(".signature-ink")
   expect(wrap).to_have_attribute("data-vector-ready","true")
   expect(wrap).to_have_attribute("data-writing-complete","true",timeout=7000)
   full=ink.get_attribute("d")
   assert hashlib.sha256(full.encode()).hexdigest()==SIGNATURE_HASH
   segments=full.split(" ")
   # Each subpath begins with M and ends Z; spaces within cubic coordinates
   # are not delimiters, so split only at the next move command.
   segments=re.split(r" (?=M)",full)
   frames=page.evaluate("window.signatureFrames")
   assert len(frames)>12,(engine.name,"animation frames",len(frames))
   previous=0
   for frame in frames:
    assert not frame["mask"] and not frame["clip"],(engine.name,"mask leak")
    d=frame["d"]; assert "NaN" not in d and "Infinity" not in d
    drawn=re.split(r" (?=M)",d) if d else []
    assert previous<=len(drawn)<=len(segments),(engine.name,previous,len(drawn))
    assert drawn[:-1]==segments[:max(0,len(drawn)-1)],(engine.name,"future or reordered segment")
    previous=len(drawn)
   assert frames[-1]["d"]==full
   assert len(segments)==19 and any(0<f["d"].count("M")<4 for f in frames)
   # The pearl gradient travels completely out of the logo, then returns to solid ink.
   # Preserve geometry and the independent moving dock.
   sample="""()=>{const e=document.querySelector('.pearl-vector'),p=e.querySelector('.signature-ink'),g=e.querySelector('linearGradient');return {d:p.getAttribute('d'),x1:g.getAttribute('x1'),x2:g.getAttribute('x2'),fill:p.getAttribute('fill'),mask:p.hasAttribute('mask'),filter:getComputedStyle(e).filter,dock:document.querySelector('.bs-ai-dock')?.style.getPropertyValue('--bs-reading-offset')}}"""
   first=page.evaluate(sample)
   assert first['d']==full and first['dock'] and first['fill']=='url(#hbs-signature-pearl)' and not first['mask'] and first['filter']=='none',first
   positions=[float(first['x1'])]
   for _ in range(5):
    page.wait_for_timeout(400)
    now=page.evaluate(sample)
    assert now['d']==full and not now['mask'] and now['filter']=='none'
    positions.append(float(now['x1']))
   assert positions==sorted(positions) and positions[-1]>positions[0],(engine.name,positions)
   expect(wrap).to_have_attribute("data-pearl-complete","true",timeout=4500)
   settled=page.evaluate(sample)
   assert settled['x1']=='2332' and settled['x2']=='3192' and settled['fill']=='#26493e'
   # All four viewBox corners are before the gradient start at the final
   # frame; the fallback fill must be exactly the original ink.
   assert wrap.evaluate("""e=>{const svg=e.querySelector('svg'),g=svg.querySelector('linearGradient'),b=svg.viewBox.baseVal,x=+g.getAttribute('x1'),y=+g.getAttribute('y1'),dx=+g.getAttribute('x2')-x,dy=+g.getAttribute('y2')-y;return [b.x,b.x+b.width].every(i=>[b.y,b.y+b.height].every(j=>(i-x)*dx+(j-y)*dy<0))}""")
   final_logo=wrap.locator("svg").screenshot()
   # Observe two old cycles: no repeat and no effect on the dock.
   dock_positions=[]
   for _ in range(6):
    page.wait_for_timeout(930)
    now=page.evaluate(sample)
    assert all(now[k]==settled[k] for k in ('d','x1','x2','fill','mask','filter'))
    dock_positions.append(now['dock'])
   assert len(set(dock_positions))>1,(engine.name,dock_positions)
   page.emulate_media(media="print")
   expect(ink).to_have_attribute("d",full)
   expect(ink).to_have_css("fill","rgb(38, 73, 62)")
   page.emulate_media(media="screen")
   expect(ink).to_have_attribute("fill","#26493e")
   page.emulate_media(reduced_motion="reduce")
   expect(ink).to_have_attribute("fill","#26493e")
   assert wrap.locator("svg").screenshot()==final_logo,(engine.name,"final solid logo differs from reduced-motion logo")
   page.emulate_media(reduced_motion="no-preference")
   expect(ink).to_have_attribute("fill","#26493e")
   page.wait_for_timeout(400)
   assert all(page.evaluate(sample)[k]==settled[k] for k in ('d','x1','x2','fill'))
   context.close()
   # Direct native vector at each pixel density, before/after viewport resize.
   for w,h,dpr in ((1440,900,2),(1440,900,3),(390,844,3)):
    context=browser.new_context(viewport={"width":w,"height":h},device_scale_factor=dpr,reduced_motion="reduce")
    page=context.new_page();page.route("https://**/*",lambda r:r.abort());page.goto(base+"index.html")
    expect(page.locator(".pearl-vector-logo")).to_have_attribute("data-writing-complete","true",timeout=7000)
    vector=page.locator(".pearl-vector")
    def quality():
     return vector.evaluate("""e=>{const r=e.getBoundingClientRect(),p=e.querySelector('.signature-ink');return {native:e instanceof SVGSVGElement,rect:r.toJSON(),box:[e.viewBox.baseVal.width,e.viewBox.baseVal.height],d:p.getAttribute('d'),mask:p.hasAttribute('mask'),filter:getComputedStyle(e).filter,bitmap:e.querySelectorAll('canvas,image,mask').length}}""")
    q=quality()
    assert q["native"] and q["box"]==[1401,662] and not q["mask"] and q["filter"]=="none" and q["bitmap"]==0 and q["d"]==full,(engine.name,w,dpr)
    assert q["rect"]["left"]>=0 and q["rect"]["right"]<=w+1 and q["rect"]["width"]>0,(engine.name,w,dpr)
    if w==1440:
     page.set_viewport_size({"width":800,"height":700})
     expect(page.locator(".pearl-vector-logo")).to_have_attribute("data-writing-complete","true")
     q=quality()
     assert q["native"] and q["d"]==full and not q["mask"] and q["bitmap"]==0 and q["rect"]["right"]<=801
    context.close()
   context=browser.new_context(viewport={"width":390,"height":844},device_scale_factor=3,has_touch=True,reduced_motion="no-preference")
   page=context.new_page();page.route("https://**/*",lambda r:r.abort());page.goto(base+"index.html")
   expect(page.locator(".pearl-vector-logo")).to_have_attribute("data-pearl-complete","true",timeout=9000)
   settled=page.evaluate(sample)
   assert settled['d']==full and settled['x1']=='2332' and settled['fill']=='#26493e'
   mobile_logo=page.locator(".pearl-vector").screenshot()
   page.wait_for_timeout(2800)
   assert all(page.evaluate(sample)[k]==settled[k] for k in ('d','x1','x2','fill'))
   page.emulate_media(reduced_motion="reduce")
   expect(page.locator(".signature-ink")).to_have_attribute("fill","#26493e")
   assert page.locator(".pearl-vector").screenshot()==mobile_logo,(engine.name,"mobile logo has residual sheen")
   context.close()
   # Static fallback is native vector, even with script disabled.
   context=browser.new_context(viewport={"width":1440,"height":900},java_script_enabled=False)
   page=context.new_page();page.route("https://**/*",lambda r:r.abort());page.goto(base+"index.html")
   expect(page.locator(".pearl-vector")).to_be_visible()
   assert page.locator(".signature-ink").get_attribute("d")==full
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
   # Only the painted capsule floats. Opening the panel must keep all four effects.
   for w,h,path in ((390,844,"trend.html"),(1440,900,"index.html")):
    context=browser.new_context(viewport={"width":w,"height":h},has_touch=w<900,reduced_motion="no-preference")
    page=context.new_page();page.route("https://**/*",lambda r:r.abort())
    page.goto(base+path,wait_until="domcontentloaded")
    launcher=page.locator(".bs-ai-launcher")
    launcher.click()
    expect(page.locator(".bs-ai-panel")).to_be_visible()
    expect(page.locator(".bs-ai-header-icon")).to_have_text("♥")
    expect(launcher.locator(".bs-ai-launcher-emblem")).to_have_text("♥")
    assert launcher.evaluate("""e=>{
      const face=e.querySelector('.bs-ai-launcher-face');
      const stars=e.querySelectorAll('.bs-ai-launcher-star');
      return getComputedStyle(face,'::after').animationName==='bs-ai-halo' &&
        getComputedStyle(e.querySelector('.bs-ai-launcher-emblem')).animationName==='bs-ai-heartbeat' &&
        stars.length===2 && [...stars].every(s=>getComputedStyle(s).animationName==='bs-ai-star');
    }"""),(engine.name,w,"open launcher effects")
    page.wait_for_timeout(400)
    spans=launcher.evaluate("""async e=>{
      const nodes=[e.querySelector('.bs-ai-launcher-face'),e,document.querySelector('.bs-ai-panel')];
      const samples=nodes.map(()=>[]);
      for(let i=0;i<20;i++){
        nodes.forEach((n,j)=>samples[j].push(n.getBoundingClientRect().top));
        await new Promise(resolve=>setTimeout(resolve,100));
      }
      return samples.map(a=>Math.max(...a)-Math.min(...a));
    }""")
    assert 2 < spans[0] <= 6.1 and max(spans[1:]) < .5,(engine.name,w,spans)
    page.locator(".bs-ai-close").click()
    expect(launcher).to_have_attribute("aria-expanded","false")
    context.close()
   browser.close()
finally:
 srv.shutdown()
print("Complete seven-page toolbar, navigation and shared return-to-top checks passed")
