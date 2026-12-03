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
        "#location .mag-trade-selector > .mag-trade-choice": 4,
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
        expect(force.locator(":scope > span:nth-child(3)")).to_be_visible()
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
    chart.focus()
    expect(chart).to_have_attribute("aria-pressed", "false")
    chart.press("Space")
    expect(chart).to_have_attribute("aria-pressed", "true")
    chart.click()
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
    formula.locator("summary").click()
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

    store=page.locator("#location .mag-trade-selector > .mag-trade-choice")
    help_text=page.locator("#location .mag-trade-selector > .viz-caption > .mag-trade-help")
    assert help_text.count()==1 and help_text.is_visible()
    assert help_text.inner_text()=="點選卡片查看或收合營運方向，也可使用方向鍵切換。"
    assert store.locator(":scope > .mag-trade-hint").count()==0
    assert store.first.get_attribute("aria-expanded")=="true"
    assert store.nth(1).get_attribute("aria-expanded")=="false"
    for card in store.all():
        assert card.get_attribute("aria-describedby")==help_text.get_attribute("id")
    store.nth(1).click()
    assert store.nth(1).get_attribute("aria-expanded")=="true"
    assert store.first.get_attribute("aria-expanded")=="false"
    assert store.nth(1).locator("strong").is_visible()
    assert not store.first.locator("strong").is_visible()
    store.nth(1).click()
    assert store.nth(1).get_attribute("aria-expanded")=="false"
    assert not store.nth(1).locator("strong").is_visible()
    store.nth(1).focus()
    store.nth(1).press("ArrowRight")
    assert store.nth(2).get_attribute("aria-expanded")=="true"
    assert store.nth(2).evaluate("(el) => document.activeElement===el")
    assert store.nth(2).locator("strong").is_visible()
    assert store.nth(2).get_attribute("aria-controls") == store.nth(2).locator("strong").get_attribute("id")
    store.nth(2).press("Enter")
    assert store.nth(2).get_attribute("aria-expanded")=="false"

    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), (filename,width,"horizontal overflow")
    page.emulate_media(media="print")
    for response in forces.locator(":scope > span:nth-child(3)").all():
        assert response.is_visible(), (filename, "printed Five Forces response hidden")
    for card in store.all():
        assert card.locator("strong").is_visible(),(filename,"print hides original response")
    assert not help_text.is_visible(),(filename,"print displays interaction guidance")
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
        response.is_visible() for response in baseline_forces.locator(":scope > span:nth-child(3)").all()
    ), (filename, "no-JS Five Forces response hidden")
    assert static.locator("#market .viz-comparison .compare-row:visible").count()==4
    assert static.locator("#location .viz-comparison .compare-row:visible").count()==4
    for result in static.locator("#location .viz-comparison .compare-row > strong").all():
        assert result.is_visible(),(filename,"no-JS source hidden")
    context.close()
    print(f"{filename}@{width}: diagrams, keyboard, touch, print, reduced-motion and no-JS OK")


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
            browser.close()
    finally:
        server.shutdown()


if __name__=="__main__":
    main()
