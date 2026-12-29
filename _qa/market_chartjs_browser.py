"""Verify real pinned Chart.js enhancement, no duplicated figures, source math and fallback."""
import functools,http.server,threading,math,re,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from dashboard_browser import CHART,SHEET,js
from single_html_browser import test_file_pages
ROOT=Path(__file__).resolve().parents[1]
server=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}/"
vendor=js(CHART)
sheet=js(SHEET)
assert round(((2049+194*1.042)/2132)**.5*100-100,2)==2.76
try:
 with sync_playwright() as p:
  for engine in (p.chromium,p.webkit):
   browser=engine.launch()
   for width,height in ((1440,900),(390,844),(320,650)):
    page=browser.new_page(viewport={"width":width,"height":height},reduced_motion="reduce")
    errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.route("https://**/*",lambda route:route.abort())
    page.route(CHART,lambda route:route.fulfill(body=vendor,content_type="application/javascript",headers={"access-control-allow-origin":"*"}))
    page.goto(base+"trend.html",wait_until="domcontentloaded")
    expect(page.locator("main figure")).to_have_count(9)
    expect(page.locator("#market-cagr")).to_contain_text("2.76%")
    expect(page.locator("#market-cagr")).to_contain_text("非政府全年實績或預測")
    assert page.locator("#market-cagr a[target='_blank'][rel='noopener noreferrer']").count()==1
    page.locator("#market .panel.graph").first.scroll_into_view_if_needed()
    expect(page.locator("#market-revenue-chart")).to_be_visible(timeout=15000)
    expect(page.locator("svg.turnover")).to_be_hidden()
    assert page.evaluate('Chart.getChart("market-revenue-chart").data.datasets[0].data')==[1908,2019,2068,2132,2160]
    page.locator("#market-revenue-chart").scroll_into_view_if_needed()
    # Actual pointer at the plotted final value triggers a tooltip.
    point=page.evaluate('''()=>{const chart=Chart.getChart("market-revenue-chart");const p=chart.getDatasetMeta(0).data[4],r=chart.canvas.getBoundingClientRect();return{x:r.x+p.x,y:r.y+p.y}}''')
    page.mouse.move(point["x"],point["y"])
    page.wait_for_function('Chart.getChart("market-revenue-chart").tooltip.opacity>0')
    page.locator("#product-mix-chart .inline-research-viz__caption").scroll_into_view_if_needed()
    expect(page.locator("#market-mix-chart")).to_be_visible(timeout=15000)
    expect(page.locator("svg.viz-ring")).to_be_hidden()
    assert page.evaluate('Chart.getChart("market-mix-chart").data.datasets[0].data')==[48.2,22.1,13.6,7.8,5.9,2.4]
    expect(page.locator("#product-mix-chart .viz-ring-year")).to_have_text("2025")
    expect(page.locator("#product-mix-chart .inline-research-viz__caption")).to_contain_text("2025 年商品銷售結構")
    assert page.locator("#product-mix-chart .viz-key b").all_text_contents()==["48.2%","22.1%","13.6%","7.8%","5.9%","2.4%"]
    assert page.locator("#product-mix-chart .viz-ring-arc").evaluate_all("els=>els.map(e=>Number(e.getAttribute('stroke-dasharray').split(' ')[0]))")==[48.2,22.1,13.6,7.8,5.9,2.4]
    assert page.locator("figure:has(#product-mix-chart) figcaption a[href*='file_id=40164'][target='_blank'][rel='noopener noreferrer']").count()==1
    key=page.locator(".viz-key").first;key.click()
    expect(key).to_have_attribute("aria-pressed","true")
    assert page.evaluate('Chart.getChart("market-mix-chart").data.datasets[0].offset[0]')==9
    key.press("Space");expect(key).to_have_attribute("aria-pressed","false")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),width
    page.emulate_media(media="print")
    expect(page.locator("svg.turnover")).to_be_visible()
    expect(page.locator("svg.viz-ring")).to_be_visible()
    expect(page.locator("#market-revenue-chart")).to_be_hidden()
    assert not errors,(width,errors)
    page.close()
   test_file_pages(browser,vendor,sheet)
   browser.close()
finally:
 server.shutdown()
print("Two interactive Chart.js graphs, accessible selection, source math, nine-figure layout and print fallback passed")
