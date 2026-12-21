"""Run BI dashboard with pinned vendor bytes and synthetic local import files."""
import base64
import hashlib
import http.server
import os
import re
import sys
import threading
import urllib.error
import urllib.request
import zipfile
from io import BytesIO
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
LAYOUT_PATH = "/assets/home-about-layout.css?v=20261221"

class LocalDashboard(http.server.BaseHTTPRequestHandler):
    """Serve the exact two public files; never expose arbitrary local files."""
    def log_message(self, *_):
        pass

    def do_GET(self):
        files = {
            "/dashboard.html": (ROOT / "dashboard.html", "text/html; charset=utf-8"),
            LAYOUT_PATH: (ROOT / "assets/home-about-layout.css", "text/css; charset=utf-8"),
        }
        if self.path not in files:
            self.send_error(404)
            return
        path, content_type = files[self.path]
        body = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

CHART = "https://cdn.jsdelivr.net/npm/chart.js@4.4.7/dist/chart.umd.min.js"
SHEET = "https://cdn.sheetjs.com/xlsx-0.20.3/package/dist/xlsx.full.min.js"
SHA384 = {
    CHART: "vsrfeLOOY6KuIYKDlmVH5UiBmgIdB1oEf7p01YgWHuqmOHfZr374+odEv96n9tNC",
    SHEET: "EnyY0/GSHQGSxSgMwaIPzSESbqoOLSexfnSMN2AP+39Ckmn92stwABZynq1JyzdT",
}
MIRROR = {
    CHART: ["https://fastly.jsdelivr.net/npm/chart.js@4.4.7/dist/chart.umd.min.js"],
    SHEET: ["https://cdn.jsdelivr.net/npm/@e965/xlsx@0.20.3/dist/xlsx.full.min.js",
            "https://unpkg.com/@e965/xlsx@0.20.3/dist/xlsx.full.min.js"],
}
HEADER = "年度,季度,營業收入,營業毛利,營業利益,稅後淨利\r\n"
NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PREL = "http://schemas.openxmlformats.org/package/2006/relationships"


def js(url):
    def checked(blob, source):
        digest=base64.b64encode(hashlib.sha384(blob).digest()).decode()
        if digest!=SHA384[url]:
            raise ValueError(f"Unexpected SRI at {source}")
        return blob

    folder=os.environ.get("BI_CDN_DIR")
    if folder:
        return checked((Path(folder)/url.rsplit("/",1)[-1]).read_bytes(),folder)
    errors=[]
    for candidate in [url,*MIRROR[url]]:
        try:
            req=urllib.request.Request(candidate,headers={"User-Agent":"Mozilla/5.0 (compatible; portfolio dashboard CI)"})
            with urllib.request.urlopen(req,timeout=20) as response:
                return checked(response.read(),candidate)
        except (urllib.error.URLError, TimeoutError, ValueError) as exc:
            errors.append(f"{candidate}: {exc}")
    raise RuntimeError("No byte-identical test library was obtainable: "+"; ".join(errors))


def spreadsheet():
    book = BytesIO()
    matrix = [HEADER.strip().split(","), [2024, "Q2", 1100, 490, 270, 230]]
    with zipfile.ZipFile(book, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>')
        archive.writestr("_rels/.rels", f'<Relationships xmlns="{PREL}"><Relationship Id="rId1" Type="{REL}/officeDocument" Target="xl/workbook.xml"/></Relationships>')
        archive.writestr("xl/workbook.xml", f'<workbook xmlns="{NS}" xmlns:r="{REL}"><sheets><sheet name="Q2" sheetId="1" r:id="rId1"/></sheets></workbook>')
        archive.writestr("xl/_rels/workbook.xml.rels", f'<Relationships xmlns="{PREL}"><Relationship Id="rId1" Type="{REL}/worksheet" Target="worksheets/sheet1.xml"/></Relationships>')
        rows = []
        for i, row in enumerate(matrix, 1):
            cells = []
            for col, v in zip("ABCDEF", row):
                value = f'<v>{v}</v>' if isinstance(v, int) else f'<is><t>{v}</t></is>'
                cell_type = "" if isinstance(v, int) else ' t="inlineStr"'
                cells.append(f'<c r="{col}{i}"{cell_type}>{value}</c>')
            rows.append(f'<row r="{i}">{"".join(cells)}</row>')
        archive.writestr("xl/worksheets/sheet1.xml", f'<worksheet xmlns="{NS}"><dimension ref="A1:F2"/><sheetData>{"".join(rows)}</sheetData></worksheet>')
    return book.getvalue()


def test(browser, profile, vendors, full):
    page = browser.new_page(**profile, accept_downloads=True, reduced_motion="reduce")
    errors, requests = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("request", lambda request: requests.append(request.url))
    page.route("**/*", lambda route: route.abort())
    page.route(URL, lambda route: route.continue_())
    page.route(LAYOUT, lambda route: route.continue_())
    for url in vendors:
        page.route(url, lambda route: route.fulfill(content_type="application/javascript", headers={"access-control-allow-origin": "*"}, body=vendors[route.request.url]))
    page.goto(URL, wait_until="domcontentloaded")
    expect(page.locator("#k-revenue")).to_have_text("688,666,988")
    expect(page.locator("#k-gross")).to_have_text("235,969,066")
    expect(page.locator("#k-net")).to_have_text("27,075,721")
    expect(page.locator("#growth")).to_contain_text("2025 年較上年同期")
    expect(page.locator("#pivot tr")).to_have_count(10)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
    for section in ("#banner-refs", "#table-refs", "#footer-refs"):
        expect(page.locator(section+" a")).to_have_count(3)
    # Internal shared navigation stays in the same tab; every external
    # financial citation still requires the original new-tab security attributes.
    nav = page.get_by_role("navigation", name="網站導覽")
    expect(nav.locator("a")).to_have_count(4)
    for a, (label, href) in zip(nav.locator("a").all(), [
        ("首頁", "index.html"), ("專題研究", "trend.html#top"),
        ("戰情室", "dashboard.html"), ("關於我", "contact.html")
    ]):
        expect(a).to_have_text(label)
        expect(a).to_have_attribute("href", href)
        assert a.get_attribute("target") in (None, "_self")
    expect(nav.locator('[aria-current="page"]')).to_have_text("戰情室")
    for a in page.locator("a:not(nav[aria-label='網站導覽'] a)").all():
        if not a.get_attribute("href").startswith("#"):
            expect(a).to_have_attribute("target","_blank")
            expect(a).to_have_attribute("rel","noopener noreferrer")
    old=page.locator("#years").get_by_role("button",name="2025",exact=True)
    old.focus()
    page.keyboard.press("Enter")
    expect(page.locator("#years").get_by_role("button",name="2025",exact=True)).to_be_focused()
    page.get_by_role("button",name="Q4",exact=True).click()
    expect(page.locator("#k-revenue")).to_have_text("89,784,563")
    expect(page.locator("#k-net")).to_have_text("2,884,377")
    expect(page.locator("#pivot tr")).to_have_count(2)
    if CHART in vendors:
        page.wait_for_function("Chart.getChart('income').data.labels.join() === '2025 Q4'")
        assert page.evaluate("Chart.getChart('income').data.datasets[1].yAxisID === 'net-axis'")
        assert page.evaluate("Chart.getChart('margin').data.datasets[1].data[0] > 2")
    else:
        expect(page.locator("#chart-status")).to_contain_text("無法載入")
    if full:
        with page.expect_download() as downloaded:
            page.get_by_role("button",name=re.compile("下載標準資料範本")).click()
        assert downloaded.value.suggested_filename=="dashboard-template.csv"
        assert downloaded.value.path().read_bytes().decode("utf-8-sig")==HEADER
        f=page.locator("#file")
        f.set_input_files({"name":"demo.csv","mimeType":"text/csv","buffer":("\ufeff"+HEADER+'2024,Q1,"3,001",300,50,-10\r\n2025,Q1,4000,440,120,20\r\n').encode()})
        expect(page.locator("#status")).to_have_text("已匯入 2 季資料。")
        expect(page.locator("#k-revenue")).to_have_text("7,001")
        expect(page.locator("#banner-refs")).to_be_hidden()
        expect(page.locator("#table-refs")).to_be_hidden()
        expect(page.locator("#footer-refs")).to_be_visible()
        expect(page.locator("#growth")).to_contain_text("上期非正值")
        f.set_input_files({"name":"invalid.csv","mimeType":"text/csv","buffer":(HEADER+"2025,Q1,1,1,1,1\n2025,Q1,2,2,2,2").encode()})
        expect(page.locator("#status")).to_contain_text("重複")
        expect(page.locator("#k-revenue")).to_have_text("7,001")
        if SHEET in vendors:
            f.set_input_files({"name":"demo.xlsx","mimeType":"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet","buffer":spreadsheet()})
            expect(page.locator("#status")).to_have_text("已匯入 1 季資料。")
            expect(page.locator("#k-revenue")).to_have_text("1,100")
            expect(page.locator("#k-margin")).to_have_text("44.55%")
        page.get_by_role("button",name="切回上市櫃示範財報").click()
        expect(page.locator("#banner-refs")).to_be_visible()
        expect(page.locator("#k-net")).to_have_text("27,075,721")
        page.emulate_media(media="print")
        expect(page.locator("#footer-refs")).to_be_visible()
        expect(page.locator("#issuer-refs")).to_be_visible()
        assert "https://" in page.locator("#footer-refs a").first.evaluate("(a)=>getComputedStyle(a,'::after').content")
        axe=ROOT/"node_modules/axe-core/axe.min.js"
        if axe.exists():
            page.emulate_media(media="screen")
            page.evaluate(axe.read_text())
            violations=page.evaluate("async () => (await axe.run()).violations.map(v=>[v.id,v.nodes.map(n=>n.target)])")
            assert not violations,violations
    assert not errors, errors
    # A real loopback server gives WebKit the normal same-origin CSS security model.
    page.wait_for_function("(href) => Array.from(document.styleSheets).some(s => s.href === href && s.cssRules.length > 0)", arg=LAYOUT)
    assert nav.evaluate("(el) => getComputedStyle(el).flexWrap") == "wrap"
    assert all(url in [URL, LAYOUT, CHART, SHEET] for url in requests), requests
    print("BI dashboard OK",browser.browser_type.name,profile["viewport"]["width"],"real CDN" if vendors else "CDN blocked")
    page.close()


if __name__=="__main__":
    vendors={url:js(url) for url in (CHART,SHEET)}
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), LocalDashboard)
    base = f"http://127.0.0.1:{server.server_port}"
    URL, LAYOUT = base + "/dashboard.html", base + LAYOUT_PATH
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as p:
            local="--local" in sys.argv
            if local:
                cases=[(p.chromium,{"viewport":{"width":1440,"height":900}},vendors,True),
                       (p.chromium,{"viewport":{"width":320,"height":760},"has_touch":True},vendors,True),
                       (p.chromium,{"viewport":{"width":390,"height":844}}, {}, True)]
            else:
                cases=[(p.chromium,{"viewport":{"width":1440,"height":900}},vendors,True),
                       (p.webkit,p.devices["iPhone 13"],vendors,True),
                       (p.chromium,{"viewport":{"width":320,"height":740}}, {}, True)]
            for engine, profile, assets, full in cases:
                browser=engine.launch(args=["--no-zygote","--single-process"] if local else [])
                test(browser,profile,assets,full)
                browser.close()
    finally:
        server.shutdown()
        server.server_close()
