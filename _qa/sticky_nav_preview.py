"""Capture unified navigation, work links and moved section at actual breakpoints."""
import argparse, functools, http.server, json, os, threading
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument("--out",required=True,type=Path)
out=parser.parse_args().out
out.mkdir(parents=True,exist_ok=True)
class Server(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Server,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}/"
rows=[]
with sync_playwright() as api:
    browser=api.chromium.launch(executable_path=os.environ.get("CHROME_PATH"),args=["--no-sandbox"])
    for width in (320,390,768,1280,1440,1920):
        page=browser.new_page(viewport={"width":width,"height":900},reduced_motion="reduce")
        page.route("https://**/*",lambda r:r.abort())
        for file in ("index.html","trend.html","contact.html"):
            page.goto(base+file)
            nav=page.locator("nav.lp-nav")
            expect(nav.locator("a")).to_have_count(3)
            assert nav.locator("a").all_text_contents()==["首頁","專題研究","關於我"]
            expect(nav.locator("a[aria-current=page]")).to_have_count(1)
            assert nav.locator("a").evaluate_all("es=>es.every(e=>e.getBoundingClientRect().right<=innerWidth)")
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
            if width in (390,1440):
                page.screenshot(path=str(out/f"{file}-{width}.png"))
        page.goto(base+"index.html#career")
        expect(page).to_have_url(base+"contact.html#career")
        expect(page.locator("#career .career-photo img")).to_have_count(3)
        page.goto(base+"index.html#cases")
        expect(page).to_have_url(base+"trend.html#cases")
        expect(page.locator("#cases .wide-star-case")).to_have_count(3)
        rows.append({"width":width,"matches":3})
        page.close()
    page=browser.new_page(java_script_enabled=False,reduced_motion="reduce")
    page.route("https://**/*",lambda r:r.abort())
    page.goto(base+"index.html#career")
    expect(page.locator("a#career")).to_be_visible();page.locator("a#career").press("Enter")
    expect(page).to_have_url(base+"contact.html#career")
    expect(page.locator("#career .career-photo img")).to_have_count(3)
    browser.close()
server.shutdown()
print(json.dumps(rows))
