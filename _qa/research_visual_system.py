"""Source-preserving research visualization regression checks.

The improved presentations retain original five forces and all research copy.
Run on both desktop/mobile with JavaScript, reduced motion and no-JS fallbacks.
"""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import os

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def assert_ready(page):
    page.locator("#market .mag-strategy-flow").wait_for()
    checks = {
        "#market .mag-strategy-flow > .compare-row": 4,
        "#competition .mag-swot .feature-card": 4,
        "#consumer .mag-customer-journey > .compare-row": 5,
        "#location .editorial-trade-diagram > .compare-row": 4,
        "#digital a[href^='#strategy-']": 3,
        "#people .mag-people-methods > .feature-card": 3,
        "#strategy .mag-strategy-board > .strategy": 6,
        "#strategy .swim-grid": 0,
        "#roadmap article[data-phase-card]": 3,
        "#metrics .mag-metric-pairs > .metric-tile": 6,
        "#metrics .mag-branching": 1,
        "#competition .editorial-five-forces": 1,
    }
    for selector, expected in checks.items():
        got = page.locator(selector).count()
        assert got == expected, (selector, expected, got)

    assert page.locator("#market .mag-strategy-flow").inner_text().count("清楚介紹差異與核准優惠") == 1
    assert page.locator("#consumer .mag-customer-journey").inner_text().count("需求式分類與導引") == 1


def test_view(browser, base, filename, width):
    mobile = width < 720
    page=browser.new_page(viewport={"width": width, "height": 900},
                          is_mobile=mobile,has_touch=mobile)
    page.route("https://**/*", lambda r: r.abort())
    view="mobile" if mobile else "desktop"
    page.goto(f"{base}/{filename}?view={view}",wait_until="load")
    assert_ready(page)

    entries = page.locator(".lp-hero .lp-index a")
    expect(entries).to_have_count(3)
    assert entries.evaluate_all("els=>els.map(e=>e.getAttribute('href'))")==[
        "#overview-market","#overview-plan","#sources"]
    assert all(e.bounding_box()["height"]>=44 for e in entries.all())
    y = [e.bounding_box()["y"] for e in entries.all()]
    assert (y[0]<y[1]<y[2]) if width<=650 else (y[0]==y[1]==y[2])
    assert len(page.locator("#market .stats").evaluate(
        "e=>getComputedStyle(e).gridTemplateColumns.split(' ')"))==(1 if width<=650 else 3)
    assert page.locator("#market .sec-title-main").evaluate(
        "e=>getComputedStyle(e).fontFamily.includes('Noto Serif')")
    expect(page.locator("#overview-market .lp-number")).to_be_visible()
    page.emulate_media(media="print")
    expect(page.locator(".lp-hero .lp-index")).to_be_hidden()
    expect(page.locator("#market .sec-title-main")).to_be_visible()
    page.emulate_media(media="screen")

    case_layout = page.locator("#cases .case-stack")
    assert case_layout.evaluate("e=>getComputedStyle(e).gridTemplateColumns.split(' ').length")==(
        3 if width>980 else 1)
    expect(page.locator("#cases .research-case-detail > div")).to_have_count(6)
    expect(page.locator("#proposal .proposal-stages-grid")).to_have_count(0)
    expect(page.locator("#proposal .research-proposal-direct")).to_have_attribute("href","#roadmap")
    expect(page.locator("#sources h2:visible")).to_have_count(1)
    if not mobile:
        # Run with normal motion, not the reduced-motion fallback. Wait for
        # the one-time scroll entrance before comparing real pointer hover.
        for selector in (
            "#market .mag-strategy-flow .compare-row",
            "#competition .mag-swot .feature-card",
            "#consumer .mag-customer-journey .compare-row",
            "#digital .research-inline-source",
            "#people .mag-people-methods .feature-card",
            "#experience .exp.feature-card",
            "#strategy .mag-strategy-board .strategy",
            "#metrics .mag-metric-pairs .metric-tile",
            "#metrics .mag-branching .decision-question",
            ".reader-guide .reader-index-link",
        ):
            item = page.locator(selector).first
            item.evaluate("e=>e.scrollIntoView({block:'center',behavior:'instant'})")
            page.mouse.move(0, 0)
            page.wait_for_timeout(900)
            style = """e=>{const s=getComputedStyle(e);
                return [s.transform,s.translate,s.scale,s.boxShadow,s.opacity,s.filter]}"""
            before=item.evaluate(style)
            item.hover()
            page.wait_for_timeout(300)
            assert item.evaluate(style)==before, (width,selector,before,item.evaluate(style))

    # The Five Forces diagram is static, including on small screens.
    diagram = page.locator("#competition .editorial-five-forces")
    forces = diagram.locator(".editorial-five-forces__node")
    expect(forces).to_have_count(5)
    expect(diagram.locator("button, [role=button], [tabindex], [aria-expanded], [aria-pressed]")).to_have_count(0)
    state = """e=>{const s=getComputedStyle(e);return [s.transform,s.opacity,
        s.animationName,s.transitionDuration,s.borderColor,s.backgroundColor,s.boxShadow]}"""
    for force in forces.all():
        expect(force.locator(":scope > :nth-child(3)")).to_be_visible()
        assert force.evaluate("(e)=>getComputedStyle(e).cursor") == "default"
    first = forces.first
    first.evaluate("e=>e.scrollIntoView({block:'center',behavior:'instant'})")
    before = first.evaluate(state)
    assert before[:4] == ["none", "1", "none", "0s"], (width,before)
    if not mobile:
        first.hover()
        assert first.evaluate(state) == before, (width,"hover changed the force card")
    first.click()
    assert first.evaluate(state) == before, (width,"pointer activation changed the force card")
    expect(diagram.locator(".is-active")).to_have_count(0)
    chart=page.locator("#market .viz-key").first
    if not mobile:
        chart.hover()
        assert not page.locator("#market .viz-key.is-selected, #market .viz-key.is-hovered").count()
    expect(chart.locator("b")).to_have_css("opacity", "1")
    chart.focus()
    expect(chart).to_have_attribute("aria-pressed", "false")
    chart.press("Space")
    expect(chart).to_have_attribute("aria-pressed", "true")
    (chart.tap if mobile else chart.click)()
    expect(chart).to_have_attribute("aria-pressed", "false")

    page.locator('#strategy [data-filter="hq"]').click()
    expect(page.locator("#strategy-01")).to_be_hidden()
    for source,target in (
        ("#digital", "#strategy-01"), ("#digital", "#strategy-05"),
        ("#digital", "#strategy-06"), ("#people", "#strategy-03"),
        ("#strategy", "#roadmap"),
    ):
        link=page.locator(f'{source} a[href="{target}"]')
        expect(link).to_have_count(1)
        link.click()
        page.wait_for_url(f"**/*{target}")
        expect(page.locator(target)).to_be_visible()
    formula=page.locator("#metrics .formula-details")
    expect(formula).not_to_have_attribute("open", "")
    formula.locator("summary").press("Enter")
    expect(formula.locator("tbody tr")).to_have_count(6)
    expect(formula.locator("tbody tr").last).to_be_visible()

    flow=page.locator("#market .mag-strategy-flow > .compare-row").first
    display=flow.evaluate("(el) => getComputedStyle(el).display")
    assert display=="grid",(filename,width,"strategy flow",display)
    if width>850:
        columns=flow.evaluate("(el) => getComputedStyle(el).gridTemplateColumns")
        assert len(columns.split())==3,(filename,width,columns)

    journey=page.locator("#consumer .mag-customer-journey")
    columns=journey.evaluate("(el) => getComputedStyle(el).gridTemplateColumns")
    if width<=690:
        assert len(columns.split())==1,(filename,"journey small",columns)
    elif width>1050:
        assert len(columns.split())==5,(filename,"journey desktop",columns)

    store=page.locator("#location .editorial-trade-diagram > .compare-row")
    expect(store).to_have_count(4)
    assert page.locator("#location .mag-trade-help,[aria-controls^=mag-trade-response]").count()==0
    for card in store.all():
        assert card.get_attribute("aria-expanded") is None
        assert card.get_attribute("tabindex") is None
        assert card.locator("strong").is_visible() and card.locator("strong").inner_text().strip()
    notes=page.locator("#sources .lp-source-note")
    expect(notes).to_have_count(3)
    for note in notes.all():
        assert note.locator("p").first.is_visible()
    for key in ("competition","consumer","location","digital","people","experience"):
        expect(page.locator(f"#{key} .section-editorial-header + .lp-reading-lead")).to_have_count(1)
    assert page.locator("main details").count()==1

    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), (filename,width,"horizontal overflow")
    page.emulate_media(media="print")
    for response in forces.locator(":scope > :nth-child(3)").all():
        assert response.is_visible(), (filename, "printed Five Forces response hidden")
    for card in store.all():
        assert card.locator("strong").is_visible(),(filename,"print hides original response")
    page.emulate_media(media="screen",reduced_motion="reduce")
    animation=page.locator("#market .mag-strategy-flow > .compare-row").first.evaluate(
        "(el) => getComputedStyle(el).animationName")
    assert animation=="none", (filename,"reduced motion",animation)
    page.close()

    context=browser.new_context(viewport={"width":width,"height":900},java_script_enabled=False)
    static=context.new_page()
    static.goto(f"{base}/{filename}",wait_until="load")
    baseline_forces=static.locator("#competition .viz-comparison .compare-row:visible")
    assert baseline_forces.count()==5 and all(
        response.is_visible() for response in baseline_forces.locator(":scope > :nth-child(3)").all()
    ), (filename, "no-JS Five Forces response hidden")
    assert static.locator("#market .viz-comparison .compare-row:visible").count()==4
    assert static.locator("#location .viz-comparison .compare-row:visible").count()==4
    assert static.locator("#sources .lp-source-note:visible").count()==3
    for result in static.locator("#location .viz-comparison .compare-row > strong").all():
        assert result.is_visible(),(filename,"no-JS source hidden")
    context.close()
    print(f"{filename}@{width}: diagrams, keyboard, touch, print, reduced-motion and no-JS OK")


def test_case_appendix(browser, base, width):
    page = browser.new_page(viewport={"width": width, "height": 844},
                            is_mobile=True, has_touch=True)
    page.route("https://**/*", lambda route: route.abort())
    page.goto(f"{base}/trend.html#cases", wait_until="load")
    # Let the browser complete its initial fragment jump before simulating a
    # user's next scroll. An immediate scroll can race that native jump.
    page.wait_for_function("""() => {
      const heading = document.querySelector("#cases .section-editorial-header");
      const {top, bottom} = heading.getBoundingClientRect();
      return bottom > 0 && top < innerHeight;
    }""")
    cards = page.locator("#cases .wide-star-case")
    expect(cards).to_have_count(3)
    flows = cards.locator(":scope > :is(.magazine-training-flow,.editorial-case-flow)")
    expect(flows).to_have_count(3)
    original_steps = [
        ["重點觀摩", "步驟演練", "陪同操作"],
        ["觀察尖峰排隊與排面空缺", "調整交班時段與提前查補", "機動開台，納入巡店檢核"],
        ["整理總部檔期與陳列指引", "轉成每週行動清單", "門市例會雙向確認與回饋"],
    ]
    for i, card in enumerate(cards.all()):
        flow = card.locator(":scope > :is(.magazine-training-flow,.editorial-case-flow)")
        expect(flow).to_have_count(1)
        steps = flow.locator("ol > li")
        assert steps.all_text_contents() == original_steps[i]
        expect(flow).to_have_css("animation-name", "none")
        for step in steps.all():
            expect(step).to_have_css("list-style-position", "inside", timeout=1500)
            expect(step).to_have_css("list-style-type", "decimal")
        assert card.evaluate("""card=>{
          const r=card.getBoundingClientRect();
          const figure=card.querySelector('figure');
          const f=figure.getBoundingClientRect();
          const children=[...card.querySelectorAll('.case-header-row,.card-heading,.research-case-detail > div,figure,figure li')];
          const steps=[...figure.querySelectorAll('li')];
          return steps.length===3 && steps.every(li=>{
            const box=li.getBoundingClientRect();
            return box.left>=f.left+10 && box.right<=f.right-10;
          }) && children.length===8 && children.every(node=>{
            const box=node.getBoundingClientRect();
            return box.width>0 && box.left>=r.left+10 && box.right<=r.right-10 &&
              node.scrollWidth<=node.clientWidth+1;
          });
        }"""), (width, i+1, "case text or steps touch or extend beyond the card")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"), width
    page.locator(".bs-ai-dock-ready").wait_for(state="attached")
    page.evaluate("""async () => {
      await document.fonts.ready;
      await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    }""")
    last = cards.last.locator(".research-case-detail > div").last
    last.evaluate("""e => {
      const r = e.getBoundingClientRect();
      window.scrollBy({top:(r.top+r.bottom-innerHeight)/2, behavior:"instant"});
    }""")
    page.wait_for_function("""()=>{
      const r=[...document.querySelectorAll('#cases .research-case-detail > div')].at(-1).getBoundingClientRect();
      const dock=document.querySelector('.bs-ai-dock').getBoundingClientRect();
      return r.top>=0 && r.bottom<dock.top;
    }""", timeout=3000)
    page.emulate_media(media="print")
    for marker in flows.locator("li").all():
        assert marker.evaluate("e=>getComputedStyle(e).listStylePosition")=="outside"
    page.close()
    print(f"all three case cards at {width}px: internal markers, no overflow, clear scroll and print fallback")


def main():
    server=ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=str(ROOT)))
    Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as playwright:
            browser=playwright.chromium.launch(
                executable_path=os.environ.get("CHROME_PATH"),
                args=["--no-sandbox"]
            )
            base=f"http://127.0.0.1:{server.server_port}"
            for filename,width in (
                ("trend.html",1440),
                ("trend.html",1024),
                ("trend.html",390),
                ("trend.html",640),
            ):
                test_view(browser,base,filename,width)
            for width in (320, 390, 430):
                test_case_appendix(browser, base, width)
            browser.close()
    finally:
        server.shutdown()


if __name__=="__main__":
    main()
