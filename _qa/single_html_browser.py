"""Open one copied HTML at a time, without any local shared assets."""
import os, shutil, tempfile
from pathlib import Path
from playwright.sync_api import expect, sync_playwright
from single_html import ROOT, PAGES
from dashboard_browser import CHART, SHEET, js, HEADER, spreadsheet

def test_file_pages(browser, chart, sheet):
    for width,height in ((1440,900),(390,844)):
        for name in PAGES:
            with tempfile.TemporaryDirectory() as tmp:
                path=Path(tmp)/name
                shutil.copy2(ROOT/name,path)
                page=browser.new_page(viewport={"width":width,"height":height},reduced_motion="reduce")
                errors=[]; requests=[]
                page.on("pageerror",lambda e:errors.append(str(e)))
                page.on("request",lambda req:requests.append(req.url))
                page.route("https://**/*",lambda route:route.abort())
                vendors={CHART:chart,SHEET:sheet}
                for url in vendors:
                    page.route(url,lambda route:route.fulfill(body=vendors[route.request.url],content_type="application/javascript",headers={"access-control-allow-origin":"*"}))
                page.goto(path.as_uri(),wait_until="domcontentloaded")
                expect(page.locator(".bs-ai-launcher")).to_be_visible()
                if name=="calculator.html":
                    expect(page.locator(".bs-ai-calculator")).to_have_count(0)
                else:
                    expect(page.locator(".bs-ai-calculator")).to_be_visible()
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(name,width)
                if name=="trend.html":
                    expect(page.locator("#market-cagr")).to_contain_text("2.76%")
                    page.locator("#market .panel.graph").first.scroll_into_view_if_needed()
                    expect(page.locator("#market-revenue-chart")).to_be_visible()
                    page.locator("#product-mix-chart .inline-research-viz__caption").scroll_into_view_if_needed()
                    expect(page.locator("#market-mix-chart")).to_be_visible()
                    assert page.evaluate('Chart.getChart("market-mix-chart").data.datasets[0].data')==[48.2,22.1,13.6,7.8,5.9,2.4]
                elif name=="calculator.html":
                    expect(page.locator("input[type=range]")).to_have_count(4)
                    assert "60,000" in page.locator("main").inner_text()
                    page.locator("#p-number").fill("200")
                    assert "160,000" in page.locator("main").inner_text()
                    page.wait_for_function('typeof Chart!=="undefined" && Chart.getChart("chart")')
                elif name=="dashboard.html":
                    expect(page.locator("#k-revenue")).to_have_text("6,491,007")
                    page.wait_for_function('typeof Chart!=="undefined" && Chart.getChart("income")')
                    page.locator("#file").set_input_files({"name":"sample.xlsx","mimeType":"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet","buffer":spreadsheet()})
                    expect(page.locator("#k-revenue")).to_have_text("1,100")
                    expect(page.locator("#banner-state")).to_contain_text("使用者自行匯入")
                else:
                    page.locator("#next").click()
                    expect(page.locator("#slide-2")).to_be_visible()
                    page.keyboard.press("ArrowRight")
                    expect(page.locator("#slide-3")).to_be_visible()
                    page.wait_for_function('typeof Chart!=="undefined" && Chart.getChart("trends")')
                    assert page.evaluate('Chart.getChart("trends").data.datasets[0].data.length')==8
                # A standalone page's other-page links resolve to the real portfolio.
                page.locator(".lp-nav a").first.evaluate("(a)=>{a.addEventListener('click',e=>e.preventDefault(),{once:true})}")
                page.locator(".lp-nav a").first.click()
                assert page.locator(".lp-nav a").first.get_attribute("href")=="https://mystiqueduncan-beep.github.io/-/index.html"
                assert all(not u.startswith("file:") or u==path.as_uri() for u in requests),requests
                assert not errors,(name,width,errors)
                page.close()
                print("Standalone",name,width,"OK",flush=True)
if __name__=="__main__":
    chart,sheet=js(CHART),js(SHEET)
    with sync_playwright() as p:
        for browser_type in (p.chromium,p.webkit):
            if os.environ.get("LOCAL_CHROMIUM"):
                if browser_type.name!="chromium":continue
                browser=browser_type.launch(executable_path=os.environ["LOCAL_CHROMIUM"],args=["--no-sandbox"])
            else:browser=browser_type.launch()
            try:test_file_pages(browser,chart,sheet)
            finally:browser.close()
