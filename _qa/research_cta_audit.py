"""Check that the approved quiet research links remain usable, without added movement."""
import functools,http.server,os,threading
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
root=Path(__file__).resolve().parents[1]
class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Handler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}/"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get("CHROME_PATH"))
    for width in (320,390,1440):
        for reduce in ("reduce","no-preference"):
            for name,count in (("index.html",2),("contact.html",1)):
                page=b.new_page(viewport={"width":width,"height":844},reduced_motion=reduce)
                page.route("https://**/*",lambda r:r.abort())
                page.goto(base+name)
                links=page.locator('a[href="trend.html#top"]')
                expect(links).to_have_count(count)
                for link in links.all():
                    assert link.inner_text().strip()
                    assert link.evaluate("e=>getComputedStyle(e).animationName")=="none"
                    expect(link.locator(".research-meteor")).to_have_count(0)
                    link.focus()
                    expect(link).to_be_focused()
                    assert link.evaluate("e=>getComputedStyle(e).outlineStyle")=="solid"
                links.last.press("Enter")
                expect(page).to_have_url(base+"trend.html#top")
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
                page.close()
    b.close()
server.shutdown()
