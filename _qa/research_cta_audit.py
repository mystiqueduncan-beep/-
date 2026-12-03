"""Browser checks for every cross-page link to the drugstore research report."""
import functools
import http.server
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

root = Path(__file__).resolve().parents[1]
pages = {
    "index": (1, "trend.html"),
    "contact": (1, "trend.html"),
}
class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args): pass
server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(root)))
threading.Thread(target=server.serve_forever, daemon=True).start()
with sync_playwright() as p:
    browser = p.chromium.launch()
    shared_appearance = {}
    for name, width in ((name, width) for name in pages for width in (320, 390, 1440)):
        count, href = pages[name]
        mobile = width == 390
        url = f'http://127.0.0.1:{server.server_port}/{name}.html?view={"mobile" if mobile else "desktop"}'
        page = browser.new_page(viewport={"width": width, "height": 844})
        page.route("https://**/*", lambda route: route.abort())
        page.goto(url, wait_until="domcontentloaded")
        links = page.locator(f'a[href="{href}"]')
        assert links.count() == count, (name, links.count())
        for link in links.all():
            assert "藥妝專題研究" in link.inner_text(), name
            style = link.evaluate("""e => {
              const c=getComputedStyle(e);
              return {background:c.backgroundImage,border:c.borderBottomWidth,
                before:getComputedStyle(e,"::before").content,
                after:getComputedStyle(e,"::after").content,
                color:c.color,radius:c.borderRadius,topBorder:c.borderTop,shadow:c.boxShadow,
                textSize:c.fontSize,weight:c.fontWeight,minHeight:c.minHeight};
            }""")
            # Preserve the pill/elevation while removing the decorative tape and heart.
            assert "rgb(253, 251, 246)" in style["background"], (name, width, style)
            assert style["color"] == "rgb(64, 85, 66)" and style["radius"] == "999px", (name, width, style)
            assert style["border"] == "8px" and style["shadow"] == "none", (name, width, style)
            assert style["before"] == style["after"] == "none", (name, width, style)
            expected = shared_appearance.setdefault(width, style)
            assert style == expected, (name, width, expected, style)
            assert link.evaluate('(e)=>e.classList.contains("site-button-motion")'),(name,"shared button contract")
            assert link.locator(".research-meteor").count() == 1, (name, "meteor")
            assert link.evaluate("""e => {
                const overlay=e.querySelector(".research-meteor");
                return overlay.getBoundingClientRect().width >= e.getBoundingClientRect().width*.6;
            }"""), (name, "full button light beam")
            # Animation assertions run after the button enters the viewport,
            # when its one-time entrance and four-second satin sweep are active.
            # Reveals once when scrolled to, then stays revealed.
            link.evaluate('(e)=>e.scrollIntoView({block:"center",behavior:"instant"})')
            expect(link).to_have_class(__import__("re").compile(".*research-pop-in.*"), timeout=5000)
            expect(link).to_have_css("opacity", "1", timeout=5000)
            expect(link).to_have_class(__import__("re").compile(".*site-button-active.*"),timeout=5000)
            animated=link.evaluate("""e=>({
              names:getComputedStyle(e).animationName,
              iterations:getComputedStyle(e).animationIterationCount,
              durations:getComputedStyle(e).animationDuration,
              shine:getComputedStyle(e.querySelector(".research-meteor"),"::before").animationName,
              shineIterations:getComputedStyle(e.querySelector(".research-meteor"),"::before").animationIterationCount,
              flow:getComputedStyle(e.querySelector(".research-meteor"),"::after").animationName,
              flowIterations:getComputedStyle(e.querySelector(".research-meteor"),"::after").animationIterationCount,
              sweepDuration:getComputedStyle(e.querySelector(".research-meteor"),"::before").animationDuration,
              sweepBackground:getComputedStyle(e.querySelector(".research-meteor"),"::before").backgroundImage,
              flowContent:getComputedStyle(e.querySelector(".research-meteor"),"::after").content
            })""")
            assert animated["names"] == "site-button-pop-once", (name, width, animated)
            assert animated["iterations"] == "1" and animated["durations"] == "0.52s", (name, width, animated)
            assert animated["shine"] == "research-satin-sweep", (name, width, animated)
            assert animated["sweepDuration"] == "4s" and animated["shineIterations"] == "infinite", (name, width, animated)
            assert "linear-gradient" in animated["sweepBackground"] and animated["flowContent"] == "none", (name, width, animated)
            link.focus()
            assert link.evaluate('(e)=>getComputedStyle(e).outlineStyle') == 'solid', (name, width)
            assert link.evaluate("""e=>getComputedStyle(e.querySelector('.research-meteor'),'::before').animationPlayState""") == "paused", (name, width)
            link.blur()
        page.evaluate("scrollTo({top:0,behavior:'instant'})")
        for link in links.all():
            assert "research-pop-in" in (link.get_attribute("class") or ""), name
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), name
        link.press("Enter")
        page.wait_for_url("**/trend.html", timeout=8000)
        page.close()

        reduced = browser.new_page(
            viewport={"width": width, "height": 844},
            reduced_motion="reduce"
        )
        reduced.route("https://**/*", lambda route: route.abort())
        reduced.goto(url, wait_until="domcontentloaded")
        for link in reduced.locator(f'a[href="{href}"]').all():
            assert "research-pop-wait" not in (link.get_attribute("class") or ""), name
            state = link.evaluate("(e)=>({opacity:getComputedStyle(e).opacity,animation:getComputedStyle(e).animationName})")
            assert state == {"opacity":"1","animation":"none"}, (name, state)
            assert link.locator(".research-meteor").evaluate("e=>getComputedStyle(e).display")=="none",(name,width)
        reduced.close()

        fallback = browser.new_page(viewport={"width":width,"height":844})
        fallback.add_init_script("window.IntersectionObserver=undefined;")
        fallback.route("https://**/*", lambda route: route.abort())
        fallback.goto(url, wait_until="domcontentloaded")
        fallback.wait_for_timeout(650)
        for link in fallback.locator(f'a[href="{href}"]').all():
            assert "research-pop-wait" not in (link.get_attribute("class") or ""), name
            assert link.evaluate("(e)=>getComputedStyle(e).opacity") == "1", name
        fallback.close()
        print(name + ": research CTAs, glow, one-time entrance, reduced motion, and no-observer fallback verified")
    # The same pop/glimmer rhythm covers utility and chapter controls on
    # all six desktop/mobile editions; a long article never strobe-flashes
    # all its navigation keys at the same instant.
    for name in ("index","trend","contact"):
        mobile=name.startswith("mobile")
        url=f'http://127.0.0.1:{server.server_port}/{name}.html?view={"mobile" if mobile else "desktop"}'
        page=browser.new_page(viewport={"width":390 if mobile else 1440,"height":844})
        page.route("https://**/*",lambda r:r.abort())
        page.goto(url,wait_until="domcontentloaded")
        controls=page.locator(".site-button-motion")
        assert controls.count()>=3,(name,controls.count())
        first=page.locator('.site-button-motion:visible:not(a[href="trend.html"])').first
        assert first.count()==1,name
        first.evaluate('(e)=>e.scrollIntoView({block:"center",behavior:"instant"})')
        expect(first).to_have_class(__import__("re").compile(".*site-button-active.*"),timeout=5000)
        animation=first.evaluate('''e=>{
          const s=getComputedStyle(e);
          return {name:s.animationName,duration:s.animationDuration,
             iteration:s.animationIterationCount,delay:s.animationDelay};
        }''')
        assert "site-button-pop-once" in animation["name"],(name,animation)
        assert "site-button-blush-pulse" in animation["name"],(name,animation)
        assert "6.4s" in animation["duration"],(name,animation)
        assert "infinite" in animation["iteration"],(name,animation)
        first.hover(force=True)
        assert "paused" in first.evaluate('e=>getComputedStyle(e).animationPlayState'),name
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),name
        page.close()
        reduced=browser.new_page(viewport={"width":390 if mobile else 1440,"height":844},reduced_motion="reduce")
        reduced.route("https://**/*",lambda r:r.abort())
        reduced.goto(url,wait_until="domcontentloaded")
        controls=reduced.locator(".site-button-motion")
        assert controls.count()>=3,name
        assert controls.evaluate_all('''els=>els.every(e=>
          getComputedStyle(e).animationName==='none'
        )'''),(name,"reduced motion must disable recurring button animation")
        reduced.close()
        print(name+": site-wide pop, stagger, gentle repeated glow and reduced motion passed")
    browser.close()
server.shutdown()
