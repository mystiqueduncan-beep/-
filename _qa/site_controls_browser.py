import functools,http.server,threading
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(ROOT)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{srv.server_port}/"
PAGES=("index.html","trend.html","dashboard.html","pitch.html","contact.html","calculator.html","data-visualization.html")
try:
 with sync_playwright() as p:
  for engine in (p.chromium,p.webkit):
   browser=engine.launch()
   for w,h in ((1440,900),(390,844),(320,650),(844,390)):
    context=browser.new_context(viewport={"width":w,"height":h},has_touch=w<900,reduced_motion="reduce")
    page=context.new_page(); page.route("https://**/*",lambda r:r.abort())
    errs=[]; page.on("pageerror",lambda e:errs.append(str(e)))
    styles=None
    for name in PAGES:
     page.goto(base+name)
     expect(page.locator("nav.lp-nav a")).to_have_text(["首頁","市場研究","財務分析","策略提案","關於我"])
     expect(page.locator("nav.lp-nav a[href='pitch.html']")).to_have_count(1)
     expect(page.locator(".bs-ai-calculator")).to_be_visible()
     expect(page.locator(".bs-ai-launcher")).to_be_visible()
     assert page.locator(".bs-ai-calculator").get_attribute("href")=="calculator.html"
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
     expect(page.get_by_role("button",name="介紹商務策略提案")).to_be_visible()
     page.get_by_role("button",name="關閉AI小助手").click()
     assert not errs,(name,w,errs)
    context.close()
   browser.close()
finally:
 srv.shutdown()
print("Complete seven-page toolbar, navigation and shared return-to-top checks passed")
