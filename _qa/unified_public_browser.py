"""Verify the canonical public site and retired mobile aliases in real browsers."""
import functools
import http.server
import threading
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import Error, sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
server = http.server.ThreadingHTTPServer(
    ("127.0.0.1", 0), functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
)
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}"
aliases = (
    ("mobile.html", "index.html", "profile", "top"),
    ("mobile/index.html", "contact.html", "career", "career"),
    ("mobile-trend.html", "trend.html", "market", "market"),
    ("mobile/trend.html", "trend.html", "roadmap", "roadmap"),
    ("mobile-contact.html", "contact.html", "top", ""),
    ("mobile/contact.html", "contact.html", "education", "education"),
    ("resume.html", "contact.html", "education", "education"),
)
try:
    with sync_playwright() as pw:
        for engine in (pw.chromium, pw.webkit):
            browser = engine.launch()
            device = pw.devices["iPhone 13"] if engine == pw.webkit else {"viewport":{"width":1440,"height":900}}
            page = browser.new_page(**device, reduced_motion="reduce")
            page.route("https://**/*", lambda r:r.abort())
            page.add_init_script('localStorage.setItem("portfolioPreferredView","mobile")')
            for old, canonical, fragment, expected in aliases:
                try:
                    page.goto(f"{base}/{old}?view=mobile&ref=bookmark#{fragment}", wait_until="commit")
                except Error as exc:
                    if "ERR_ABORTED" not in str(exc) and "interrupted" not in str(exc).lower():
                        raise
                end = f"{base}/{canonical}?ref=bookmark"+("#"+expected if expected else "")
                expect(page).to_have_url(end)
                if expected:
                    expect(page.locator(f"[id='{expected}']")).to_have_count(1)
            for path in ("index.html","trend.html","contact.html"):
                page.goto(f"{base}/{path}?view=mobile", wait_until="domcontentloaded")
                expect(page.locator("h1")).to_have_count(1)
                expect(page.locator(".view-mode-switch, .mobile-bottom-bar")).to_have_count(0)
                assert urlsplit(page.url).path == f"/{path}", page.url
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), (path, page.viewport_size)
            page.close()
            no_js = browser.new_page(**device, java_script_enabled=False)
            no_js.route("https://**/*", lambda r:r.abort())
            no_js.goto(f"{base}/mobile/trend.html", wait_until="domcontentloaded")
            expect(no_js).to_have_url(f"{base}/trend.html")
            no_js.goto(f"{base}/resume.html", wait_until="domcontentloaded")
            expect(no_js).to_have_url(f"{base}/contact.html")
            expect(no_js.locator("a[href$='resume.html'], a[href$='resume.pdf']")).to_have_count(0)
            assert no_js.request.get(f"{base}/resume.pdf").status == 404
            no_js.close()
            browser.close()
finally:
    server.shutdown()
