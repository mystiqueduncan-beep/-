"""Browser acceptance tests for the no-API portfolio assistant."""
import functools
import re
import subprocess
import sys
import http.server
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
subprocess.run([sys.executable, str(ROOT / '_qa' / 'unified_public_browser.py')], check=True)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


server = http.server.ThreadingHTTPServer(
    ("127.0.0.1", 0), functools.partial(QuietHandler, directory=str(ROOT))
)
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}"

def check_pinned_phone_dock(engine, profile):
    phone = engine.new_page(**profile, reduced_motion="reduce")
    phone.route("https://**/*", lambda route: route.abort())
    phone.goto(f"{base}/trend.html", wait_until="networkidle")
    launch = phone.locator(".bs-ai-launcher")
    expect(launch).to_be_visible()
    group = phone.locator(".reader-index-group").first
    expect(group).to_be_visible()
    origin = group.evaluate("(e) => e.getBoundingClientRect().top + scrollY")
    # The first group is wider than the room beside the tools. On the
    # previous build, this drove the dock 300px or more above the edge.
    for step in (90, 180, 270, 360, 450, 540):
        pos = phone.evaluate("""async ([origin, step]) => {
          scrollTo({top: origin - innerHeight + step, behavior:'instant'});
          await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
          const root = document.querySelector('.bs-ai-root');
          const ai = root.querySelector('.bs-ai-launcher').getBoundingClientRect();
          const calc = root.querySelector('.bs-ai-calculator').getBoundingClientRect();
          return [innerHeight-ai.bottom, innerWidth-ai.right, ai.bottom-calc.bottom,
                  ai.left-calc.right, getComputedStyle(root).translate];
        }""", [origin, step])
        assert 10 <= pos[0] <= 42 and 8 <= pos[1] <= 48, (engine.browser_type.name, step, pos)
        assert abs(pos[2]) < .5 and pos[3] > 0 and pos[4] == "none", pos

    content_link = group.locator('a[href="#competition"]')
    expect(content_link).to_be_visible()
    content_link.evaluate("(e) => e.scrollIntoView({block:'center',behavior:'instant'})")
    content_link.click()
    expect(phone).to_have_url(re.compile(r"#competition$"))

    # On a phone, the final link also has enough scroll space to clear the
    # tool and its reminder when the visitor reaches the page's very end.
    phone.goto(f"{base}/index.html", wait_until="networkidle")
    expect(phone.locator(".bs-ai-launcher")).to_be_visible()
    end = phone.locator('a[href="#top"]').first.evaluate("""async e => {
      scrollTo({top:document.body.scrollHeight,behavior:'instant'});
      await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
      const r = e.getBoundingClientRect();
      const hint = document.querySelector('.bs-ai-guide-hint').getBoundingClientRect();
      return [r.bottom <= hint.top, e.contains(document.elementFromPoint(
        r.left + r.width/2, r.top + r.height/2))];
    }""")
    assert end == [True, True], (engine.browser_type.name, end)

    phone.set_viewport_size({"width":640,"height":360})
    phone.locator(".bs-ai-launcher").click()
    prompt = phone.get_by_role("textbox", name="輸入作品集相關問題")
    expect(prompt).to_be_visible()
    can_type = prompt.evaluate("""e => {
      const r = e.getBoundingClientRect();
      return e === document.elementFromPoint(r.left + r.width/2, r.top + r.height/2);
    }""")
    assert can_type, (engine.browser_type.name, "input clipped in a short phone viewport")
    phone.close()


def check_delayed_calculator(engine, profile):
    """Text inputs work before Chart.js and the chart starts with current values."""
    page = engine.new_page(**profile, reduced_motion="reduce")
    held = []
    page.route("https://**/*", lambda route: route.abort())
    page.route("https://cdn.jsdelivr.net/npm/chart.js@4.4.7/dist/chart.umd.min.js", lambda route: held.append(route))
    page.goto(f"{base}/calculator.html", wait_until="commit")
    expect(page.locator("#units")).to_have_text("1,334", timeout=3000)
    expect(page.locator("#margin")).to_have_text("33.33%")
    page.locator("#q-number").focus()
    page.keyboard.press("ArrowUp")
    expect(page.locator("#q-range")).to_have_value("2001")
    expect(page.locator("#profit")).to_have_text("+NT$ 60,090")
    expect(page.locator("#chart-status")).to_be_hidden()
    assert len(held) == 1, "Expected one pending Chart.js request"
    # Stub only the library boundary; no dependency on external CDNs in CI.
    held[0].fulfill(content_type="application/javascript", body="""
      window.Chart=class {
        static defaults={font:{}};
        constructor(canvas, config){ this.data=config.data; this.options=config.options; this.update(); }
        update(){window.testChartData=this.data.datasets;}
      };
    """)
    page.wait_for_function("""() => {
        const lines=window.testChartData;
        return lines[0].data.some(({x,y}) => x===2001 && y===300150) &&
               lines[1].data.some(({x,y}) => x===2001 && y===240060) &&
               lines[2].data.some(({x,y}) => Math.abs(x-120000/90)<1e-9 && y===200000);
    }""")
    page.get_by_role("button", name="還原試算條件").click()
    expect(page.locator("#profit")).to_have_text("+NT$ 60,000")
    page.wait_for_function("window.testChartData[0].data.some(({x,y}) => x===2000 && y===300000)")
    page.close()


try:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        for file_name, width, height, variant in (
            ("index.html", 1440, 900, "desktop"),
            ("index.html", 390, 844, "mobile"),
            ("trend.html", 1440, 900, "desktop"),
            ("trend.html", 390, 844, "mobile"),
            ("contact.html", 1440, 900, "desktop"),
            ("contact.html", 390, 844, "mobile"),
            ("data-visualization.html", 390, 844, None),
        ):
            page = browser.new_page(viewport={"width": width, "height": height})
            page.route("https://**/*", lambda route: route.abort())
            mode = f"?view={variant}" if variant else ""
            page.goto(f"{base}/{file_name}{mode}", wait_until="domcontentloaded")
            opener = page.locator(".bs-ai-launcher")
            expect(opener).to_be_visible()
            tools = page.get_by_role("navigation", name="作品集工具")
            calc = tools.get_by_role("link", name=re.compile("線上損益試算"))
            expect(calc).to_have_count(1)
            expect(calc).to_have_attribute("href", "calculator.html")
            assert calc.bounding_box()["x"] + calc.bounding_box()["width"] < opener.bounding_box()["x"]
            if file_name == "index.html":
                expect(page.locator("a.home-action-pill--project")).to_have_count(0)
            expect(opener.locator(".bs-ai-launcher-label")).to_have_text("AI小助手")
            expect(opener.locator(".bs-ai-launcher-caption")).to_have_text("找資料・直達章節")
            expect(opener.locator(".bs-ai-launcher-emblem")).to_have_text("♥")
            expect(opener.locator(".bs-ai-launcher-star")).to_have_count(2)
            assert opener.locator(".bs-ai-launcher-face").evaluate("e=>getComputedStyle(e).animationName")=="none"
            assert opener.locator(".bs-ai-launcher-emblem").evaluate("e=>getComputedStyle(e).animationName")=="bs-ai-heartbeat"
            assert opener.locator(".bs-ai-launcher-star").first.evaluate("e=>getComputedStyle(e).animationIterationCount")=="infinite"
            assert opener.locator(".bs-ai-launcher-face").evaluate("e=>getComputedStyle(e,'::after').animationName")=="bs-ai-halo"
            expect(page.locator(".bs-ai-guide-hint")).to_have_attribute("aria-hidden", "true")
            opener.click()
            assert opener.locator(".bs-ai-launcher-face").evaluate("e=>getComputedStyle(e).transform")=="none"
            assert opener.locator(".bs-ai-launcher-emblem").evaluate("e=>getComputedStyle(e).animationName")=="none"
            panel = page.get_by_role("region", name="黃博詩的AI小助手")
            expect(panel).to_be_visible()
            expect(panel.locator(".bs-ai-header-icon")).to_have_text("✦")
            expect(panel.locator("button")).to_have_count(6)
            expect(panel.locator(".bs-ai-disclaimer")).to_have_text("作品集問答｜依本站公開資料回答。")
            expect(page.locator(".bs-ai-guide-hint")).to_have_attribute("aria-hidden", "true")
            expect(panel.locator(".bs-ai-message--bot .bs-ai-message-text").first).to_have_text("你好！我是黃博詩的 AI 數位分身，可以為您介紹他的企管專長、門市營運經歷與產業專案。想先了解哪一部分？")
            box = panel.bounding_box()
            assert box is not None
            assert box["x"] >= -1 and box["x"] + box["width"] <= width + 1, (file_name, box)
            assert box["y"] >= -1 and box["y"] + box["height"] <= height + 1, (file_name, box)
            prompt = panel.get_by_role("textbox", name="輸入作品集相關問題")
            chips = panel.get_by_role("group", name="快速提問")
            expect(chips.get_by_role("button")).to_have_count(4)
            chips.get_by_role("button", name="請自我介紹", exact=True).focus()
            page.keyboard.press("Enter")
            expect(panel.get_by_text("目前就讀萬能科技大學企業管理系", exact=False)).to_be_visible(timeout=3000)
            chips.get_by_role("button", name="介紹你的產業分析專案", exact=True).click()
            expect(panel.get_by_text("改善提案，不代表已實施", exact=False)).to_be_visible(timeout=3000)
            assert panel.get_by_role("link", name="閱讀完整產業研究").get_attribute("href") == "trend.html#market"
            chips.get_by_role("button", name="你的企管核心專長", exact=True).click()
            expect(panel.get_by_role("link", name="閱讀核心管理能力")).to_have_attribute("href", "index.html#competencies")
            chips.get_by_role("button", name="如何聯絡你", exact=True).click()
            expect(panel.get_by_role("link", name="前往關於我")).to_have_attribute("href", "contact.html")
            prompt.fill("介紹企業財報戰情室")
            prompt.press("Enter")
            expect(panel.get_by_role("link", name="開啟企業財報戰情室")).to_have_attribute("href", "dashboard.html")
            prompt = panel.get_by_role("textbox", name="輸入作品集相關問題")
            prompt.fill("Levi's 的工作內容")
            prompt.press("Enter")
            expect(panel.get_by_text("在 Levi's 任職約 2 年", exact=False)).to_be_visible(timeout=3000)
            prompt.fill("今天台北的天氣如何")
            prompt.press("Enter")
            expect(panel.get_by_text("作品集沒有提供這項資訊", exact=False)).to_be_visible(timeout=3000)
            page.keyboard.press("Escape")
            expect(panel).to_be_hidden()
            expect(page.get_by_role("button", name="開啟AI小助手")).to_be_visible()
            page.close()

        # Reproduce obstruction points without scrolling the link itself into
        # view or moving the pointer. Hit testing proves the page, not a dock
        # tool, actually receives pointer input where overlap used to occur.
        for file_name, width, height, selector, footer in (
            ("index.html", 320, 568, '#research a[href="trend.html#top"]', False),
            ("index.html", 320, 568, '.lp-nav a[href="contact.html"]', False),
            ("trend.html", 390, 844, '.lp-index a[href="#overview-plan"]', False),
            ("index.html", 390, 844, 'a[href="#top"]', True),
            ("data-visualization.html", 390, 844, 'a[href$="#product-mix-chart"]', False),
            ("contact.html", 1440, 900, "#copyPhoneBtn", False),
        ):
            check = browser.new_page(viewport={"width":width,"height":height}, reduced_motion="reduce")
            check.route("https://**/*", lambda route: route.abort())
            check.goto(f"{base}/{file_name}", wait_until="networkidle")
            expect(check.locator(".bs-ai-launcher")).to_be_visible()
            if footer:
                check.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            check.evaluate("new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))")
            target = check.locator(selector).first
            points = target.evaluate("""e => {
              const r = e.getBoundingClientRect();
              return [[.5,.5],[.25,.25],[.75,.75]].map(([a,b]) => {
                const x = r.x+a*r.width, y = r.y+b*r.height;
                if (x < 0 || x >= innerWidth || y < 0 || y >= innerHeight) return null;
                return e.contains(document.elementFromPoint(x,y));
              });
            }""")
            assert True in points and False not in points, (file_name,width,selector,points)
            bounds = check.locator(".bs-ai-dock").bounding_box()
            assert bounds and bounds["x"] >= 0 and bounds["y"] >= 0, (file_name,width,bounds)
            if width <= 600:
                assistant = check.locator(".bs-ai-launcher").bounding_box()
                calc_box = check.locator(".bs-ai-calculator").bounding_box()
                assert assistant and calc_box and bounds["height"] == assistant["height"] == calc_box["height"] == 44
                assert assistant["width"] > assistant["height"] and bounds["width"] < width*.86
                assert abs(assistant["y"]-calc_box["y"]) < .5
            check.close()

        # Real chat turns: independent phrasing, short questions, contextual
        # follow-ups, and a clarifying response without scripted commands.
        for width in (390, 1440):
            freeform = browser.new_page(viewport={"width": width, "height": 844}, reduced_motion="reduce")
            freeform.route("https://**/*", lambda route: route.abort())
            freeform.goto(f"{base}/index.html", wait_until="domcontentloaded")
            freeform.locator(".bs-ai-launcher").click()
            panel = freeform.locator("#bs-ai-panel")
            prompt = panel.get_by_role("textbox", name="輸入作品集相關問題")
            turns = [
                ("下載履歷", "不再提供獨立簡歷", "contact.html#career"),
                ("能力？", "四項核心管理能力", "index.html#competencies"),
                ("缺貨怎麼處理？", "配送延遲", "trend.html#strategy-01"),
                ("你的教育背景是什麼？", "目前就讀萬能科技大學企業管理系", "contact.html#education"),
                ("研究資料是哪一年？", "商品結構採 2024 年銷售資料", "trend.html#market"),
                ("查一下松本清的競爭分析", "獨家品牌與會員經營", "trend.html#competition"),
                ("有沒有研究報告？", "六項門市改善提案", "trend.html#market"),
                ("自我介紹", "目前就讀萬能科技大學", "contact.html#career"),
                ("能力？", "四項核心管理能力", "index.html#competencies"),
                ("專業能力？", "四項核心管理能力", "index.html#competencies"),
                ("你有什麼本事", "四項核心管理能力", "index.html#competencies"),
                ("可以再多說一點嗎？", "以人力調度為例", "index.html#competencies"),
                ("那如果顧客一直抱怨，你怎麼處理？", "會先聽完整", "index.html#competencies"),
                ("以前在哪上班？", "築心動物醫院 4 年", "contact.html#career"),
                ("那 Tomod’s 呢？", "從門市正職走向門市店長", "contact.html#career"),
                ("那當店長多久？", "約 3 年擔任門市店長", "contact.html#career"),
                ("那 Levi’s 的工作內容？", "在 Levi's 任職約 2 年", "contact.html#career"),
                ("那在那裡做了多久？", "在 Levi’s 約 2 年", "contact.html#career"),
                ("那畢業了嗎？", "預計 2030 年 6 月畢業", "contact.html#education"),
                ("那當店長多久？", "你想知道哪一段做了多久", None),
                ("能說說前三個月會做什麼嗎？", "90 天計畫分三階段", "trend.html#roadmap"),
                ("第二階段呢？", "第二階段選店試行", "trend.html#roadmap"),
                ("工作？", "築心動物醫院 4 年", "contact.html#career"),
                ("請問怎麼寄信給你？", "複製信箱地址", "contact.html"),
                ("賣多少才會打平？", "固定成本除以每件的邊際貢獻", "calculator.html"),
                ("管理？", "還是作品集提出的跨店管理構想", None),
                ("學歷和聯絡方式？", "預計 2030 年 6 月畢業", "contact.html"),
                ("今天台北會下雨，天氣如何？", "作品集沒有提供這項資訊", None),
            ]
            for count, (question, snippet, href) in enumerate(turns, 2):
                prompt.fill(question)
                prompt.press("Enter")
                replies = panel.locator(".bs-ai-message--bot .bs-ai-message-text")
                expect(replies).to_have_count(count)
                expect(replies.last).to_contain_text(snippet)
                expect(replies.last).not_to_contain_text("可以改問")
                last = panel.locator(".bs-ai-message--bot").last
                assert len(replies.last.inner_text()) <= 90, question
                if href:
                    expect(last.locator("a")).to_have_count(1)
                    expect(last.locator("a").first).to_have_attribute("href", href)
                else:
                    expect(last.locator("a")).to_have_count(0)
            expect(panel.locator("button")).to_have_count(6)
            freeform.close()

        # Virtual clock exercises real production intervals without a long sleep.
        guide = browser.new_page(viewport={"width": 390, "height": 844})
        guide.route("https://**/*", lambda route: route.abort())
        guide.clock.install()
        guide.goto(f"{base}/trend.html?view=mobile", wait_until="domcontentloaded")
        hint=guide.locator(".bs-ai-guide-hint")
        words=hint.locator(".bs-ai-guide-hint-text")
        guide.clock.run_for(2100)
        expect(hint).to_have_class("bs-ai-guide-hint is-visible")
        guide.clock.run_for(1400)
        expect(words).to_have_text("想找什麼嗎？")
        box=hint.bounding_box()
        assert box and 0<=box["x"] and box["x"]+box["width"]<=390,box
        assert box["width"]<125,box
        guide.clock.run_for(9000)
        expect(hint).to_have_class("bs-ai-guide-hint is-visible")
        guide.clock.run_for(2000)
        expect(hint).to_have_attribute("aria-hidden","true")
        # Cross-page session timing does not reset to the first greeting.
        guide.goto(f"{base}/contact.html?view=mobile", wait_until="domcontentloaded")
        hint=guide.locator(".bs-ai-guide-hint")
        words=hint.locator(".bs-ai-guide-hint-text")
        guide.clock.run_for(3000)
        expect(hint).to_have_attribute("aria-hidden","true")
        guide.clock.run_for(20000)
        assert re.fullmatch(r"想[^我]+嗎？", words.inner_text()), words.inner_text()
        assert hint.get_attribute("data-target")
        # Sample throughout a full cycle on the real browser clock (not a forced phase).
        check_delayed_calculator(browser, {"viewport":{"width":1440,"height":900}})
        safari = playwright.webkit.launch()
        check_delayed_calculator(safari, playwright.devices["iPhone 13"])
        for engine in (browser, safari):
            check_pinned_phone_dock(engine, playwright.devices["iPhone 13"])
        # A narrow laptop window with short usable height also pins the dock,
        # even when its mouse remains the primary pointer.
        check_pinned_phone_dock(browser, {"viewport":{"width":500,"height":480}})
        for engine,file,view,width,height in ((browser,"index.html","desktop",1440,900),(browser,"index.html","mobile",390,844),(safari,"index.html","mobile",390,844)):
            if engine==safari:
                live_motion=engine.new_page(**playwright.devices["iPhone 13"])
            else:
                live_motion=engine.new_page(viewport={"width":width,"height":height})
            live_motion.route("https://**/*",lambda route:route.abort())
            live_motion.goto(f"{base}/{file}?view={view}",wait_until="domcontentloaded")
            # Positions are committed while the dock is still hidden. Sample
            # from its first visible frame, through the first bubble typing.
            expect(live_motion.locator(".bs-ai-launcher")).to_be_visible()
            # The site-wide pop/glimmer must never attach to the widget.
            initial=live_motion.evaluate("""async()=>{const a=document.querySelector('.bs-ai-launcher'),b=document.querySelector('.bs-ai-guide-hint'),out=[];for(let i=0;i<26;i++){out.push([a.getBoundingClientRect().top,b.getBoundingClientRect().top,getComputedStyle(a).animationName,getComputedStyle(b).animationName,a.classList.contains('site-button-motion'),b.classList.contains('site-button-motion')]);await new Promise(r=>setTimeout(r,100));}return out;}""")
            assert all(row[2:]==["none","none",False,False] for row in initial), (file,initial)
            assert all(max(row[i] for row in initial)-min(row[i] for row in initial)<0.5 for i in (0,1)), (file,initial)
            expect(live_motion.locator(".bs-ai-guide-hint-text")).to_have_text("想找什麼嗎？",timeout=6000)
            # Keep the pointer away from the widget during passive playback sampling.
            # No animation clock or phase is modified.
            if view=="desktop":
                live_motion.mouse.move(10,10)
            dock=live_motion.locator(".bs-ai-dock")
            samples=live_motion.evaluate("""async()=>{const a=document.querySelector('.bs-ai-launcher .bs-ai-launcher-face'),b=document.querySelector('.bs-ai-guide-face'),c=document.querySelector('.bs-ai-calculator .bs-ai-launcher-face'),out=[];for(let i=0;i<16;i++){out.push([a.getBoundingClientRect().top,b.getBoundingClientRect().top,a.parentElement.getBoundingClientRect().top,b.parentElement.getBoundingClientRect().top,c.getBoundingClientRect().top,c.parentElement.getBoundingClientRect().top]);await new Promise(r=>setTimeout(r,180));}return out;}""")
            assert 5.2<=max(x[0] for x in samples)-min(x[0] for x in samples)<=6.5,samples
            assert max(x[0]-x[1] for x in samples)-min(x[0]-x[1] for x in samples)<0.5,samples
            assert max(x[0]-x[4] for x in samples)-min(x[0]-x[4] for x in samples)<0.5,samples
            assert all(max(x[i] for x in samples)-min(x[i] for x in samples)<0.5 for i in (2,3,5)),samples
            assert all(x[1]+32 <= min(x[0],x[4]) for x in samples),samples
            if view=="desktop":
                offset_stays_fixed = """async e => {
                  const positions = () => [...e.querySelectorAll('.bs-ai-launcher-face,.bs-ai-guide-face')]
                    .map(face => face.getBoundingClientRect().top);
                  const initial = positions();
                  for (let i = 0; i < 3; i++) {
                    await new Promise(resolve => setTimeout(resolve, 120));
                    if (positions().some((top, j) => Math.abs(top - initial[j]) >= 0.1)) return false;
                  }
                  return true;
                }"""
                live_motion.locator(".bs-ai-calculator").hover()
                assert dock.evaluate(offset_stays_fixed), (file, "the shared motion should pause")
                live_motion.mouse.move(10,10)
                live_motion.keyboard.press("Tab")
                live_motion.locator(".bs-ai-launcher").focus()
                assert dock.evaluate(offset_stays_fixed), (file, "the shared motion should pause")
            live_motion.close()
        safari.close()
        hint.click()
        expect(guide.locator("#bs-ai-panel")).to_be_visible()
        expect(hint).to_have_attribute("aria-hidden","true")
        guide.clock.run_for(35000)
        expect(hint).to_have_attribute("aria-hidden","true")
        guide.keyboard.press("Escape")
        guide.clock.run_for(15000)
        expect(hint).to_have_attribute("aria-hidden","true")
        guide.clock.run_for(7000)
        expect(hint).to_have_class("bs-ai-guide-hint is-visible")
        guide.close()

        # Real scroll events and real typing time: do not assume the browser
        # dispatched the scroll event at the moment scrollIntoView returned.
        contextual = browser.new_page(viewport={"width":390,"height":844})
        contextual.add_init_script("Math.random = () => 0")
        contextual.route("https://**/*",lambda route:route.abort())
        contextual.goto(f"{base}/trend.html?view=mobile",wait_until="domcontentloaded")
        hint=contextual.locator(".bs-ai-guide-hint")
        words=hint.locator(".bs-ai-guide-hint-text")
        expect(words).to_have_text("想找什麼嗎？",timeout=6000)
        expect(hint).to_have_attribute("aria-hidden","true",timeout=12000)
        contextual.evaluate("""() => {
          const h=document.querySelector('.bs-ai-guide-hint'), t=h.querySelector('.bs-ai-guide-hint-text');
          const trace=window.__qaHintTrace={scrolls:[],shows:[],hides:[],chars:[]};
          window.addEventListener('scroll', e=>{
            if (!document.querySelector('.bs-ai-root').contains(e.target)) trace.scrolls.push(performance.now());
          },{capture:true,passive:true});
          new MutationObserver(()=>{
            (h.classList.contains('is-visible')?trace.shows:trace.hides).push(performance.now());
          }).observe(h,{attributes:true,attributeFilter:['class']});
          new MutationObserver(()=>{if(t.textContent)trace.chars.push({at:performance.now(),text:t.textContent});})
            .observe(t,{childList:true,characterData:true,subtree:true});
          document.getElementById('roadmap').scrollIntoView({behavior:'instant',block:'start'});
        }""")
        expect(hint).to_have_class("bs-ai-guide-hint is-visible",timeout=5000)
        expect(words).to_have_text("想了解個人背景嗎？",timeout=3500)
        assert hint.get_attribute("data-target") == "introduction"
        geometry=contextual.evaluate("""()=>{const r=document.getElementById('roadmap').getBoundingClientRect();return {top:r.top,bottom:r.bottom,y:innerHeight*.32}}""")
        assert geometry["top"]<=geometry["y"]<=geometry["bottom"],geometry
        trace=contextual.evaluate("window.__qaHintTrace")
        assert len(trace["shows"])==1 and trace["scrolls"],trace
        revealed=trace["shows"][0]
        last_scroll=max(t for t in trace["scrolls"] if t<=revealed)
        assert 1950<=revealed-last_scroll<=3000,trace
        phrase=words.inner_text()
        letters=trace["chars"]
        assert [x["text"] for x in letters]==[phrase[:i] for i in range(1,len(phrase)+1)],trace
        assert 500<=letters[0]["at"]-revealed<=1200,trace
        assert all(110<=b["at"]-a["at"]<=600 for a,b in zip(letters,letters[1:])),trace
        # Crossing two sections quickly must not interrupt the current
        # question. Only the final stable section is queued.
        contextual.evaluate("document.getElementById('strategy').scrollIntoView({behavior:'instant',block:'start'})")
        contextual.wait_for_timeout(300)
        contextual.evaluate("document.getElementById('consumer').scrollIntoView({behavior:'instant',block:'start'})")
        contextual.wait_for_timeout(2300)
        assert words.inner_text()==phrase,contextual.evaluate("window.__qaHintTrace")
        assert contextual.evaluate("window.__qaHintTrace.shows.length")==1
        expect(hint).to_have_attribute("aria-hidden","true",timeout=12000)
        expect(hint).to_have_class("bs-ai-guide-hint is-visible",timeout=3500)
        expect(words).to_have_text("想了解作品集嗎？",timeout=3500)
        assert hint.get_attribute("data-target") == "motivation"
        trace=contextual.evaluate("window.__qaHintTrace")
        assert len(trace["shows"])==2 and len(trace["hides"])==1,trace
        assert 9800<=trace["hides"][0]-letters[-1]["at"]<=11000,trace
        assert 550<=trace["shows"][1]-trace["hides"][0]<=1500,trace
        contextual.evaluate("document.getElementById('roadmap').scrollIntoView({behavior:'instant',block:'start'})")
        # Both children have the same positioned ancestor and no individual float.
        assert hint.evaluate("e=>e.parentElement.classList.contains('bs-ai-dock')")
        assert contextual.locator(".bs-ai-launcher").evaluate("e=>e.parentElement.classList.contains('bs-ai-dock')")
        contextual.locator(".bs-ai-launcher").click()
        composer = contextual.get_by_role("textbox", name="輸入作品集相關問題")
        composer.fill("90 天如何執行？")
        composer.press("Enter")
        expect(contextual.locator(".bs-ai-message--bot .bs-ai-message-text")).to_have_count(2)
        expect(contextual.locator("#bs-ai-panel button")).to_have_count(6)
        contextual.close()

        # A fixed random value makes each active-topic exclusion observable.
        # Seed tab history so each visible topic would be picked first unless excluded.
        for path, selector, forbidden, expected in (
            ("contact.html", "#career", "experience", "proposal"),
            ("trend.html", "#market", "market", "competition"),
            ("contact.html", "#education", "education", "region"),
        ):
            guide_page = browser.new_page(viewport={"width":1440,"height":900}, reduced_motion="reduce")
            guide_page.route("https://**/*", lambda route: route.abort())
            guide_page.add_init_script(f"""(() => {{
                Math.random = () => 0;
                const candidates = ['{forbidden}','{expected}'];
                const topics = ["introduction","motivation","skills","cases","experience","proposal","research","market","competition","consumer","location","digital","people","strategy","roadmap","metrics","sources","education","region","contact","data"];
                sessionStorage.setItem("bs-ai-guide-timing-v1", JSON.stringify({{
                  seen:true, nextAt:Date.now()+1200, last:"", lastTarget:"",
                  used:[], usedTargets:topics.filter(topic => !candidates.includes(topic))
                }}));
            }})()""")
            guide_page.goto(f"{base}/{path}?view=desktop", wait_until="domcontentloaded")
            guide_page.locator(selector).evaluate("""e=>{
                document.body.style.paddingBottom='100vh';
                const box=e.getBoundingClientRect();
                window.scrollBy({top:box.top+Math.min(20,box.height/2)-innerHeight*.32,behavior:'instant'});
            }""")
            active_geometry=guide_page.locator(selector).evaluate("""e=>{
                const box=e.getBoundingClientRect(), sample=innerHeight*.32;
                return box.top<=sample && sample<=box.bottom;
            }""")
            assert active_geometry, (path,selector)
            expect(guide_page.locator(".bs-ai-guide-hint")).to_have_attribute("data-target",expected,timeout=6000)
            guide_page.close()

        narrow = browser.new_page(viewport={"width": 320, "height": 568}, reduced_motion="reduce")
        narrow.goto(f"{base}/index.html?view=mobile", wait_until="domcontentloaded")
        narrow_opener=narrow.get_by_role("button", name="開啟AI小助手")
        assert narrow_opener.locator(".bs-ai-launcher-face").evaluate("e=>getComputedStyle(e).transform")=="none"
        narrow_opener.click()
        box = narrow.locator("#bs-ai-panel").bounding_box()
        assert box and box["x"] >= -1 and box["y"] >= -1, box
        assert box["x"] + box["width"] <= 321, box
        assert box["y"] + box["height"] <= 569, box
        narrow.get_by_role("textbox", name="輸入作品集相關問題").fill("如何聯絡")
        narrow.get_by_role("textbox", name="輸入作品集相關問題").press("Enter")
        expect(narrow.get_by_role("link", name="前往關於我")).to_be_visible(timeout=1500)
        assert narrow.get_by_role("link", name="前往關於我").get_attribute("href") == "contact.html"
        narrow.close()
        # The new entry reaches the real calculator. Test the network-free
        # fallback, defaults, numeric/range sync, losses, zero contribution and reset.
        trial = browser.new_page(viewport={"width":320,"height":640}, reduced_motion="reduce")
        trial.route("https://**/*", lambda route: route.abort())
        trial.goto(f"{base}/index.html")
        trial.get_by_role("link",name=re.compile("線上損益試算")).click()
        trial.wait_for_url("**/calculator.html")
        expect(trial.get_by_role("heading",name="線上損益試算",exact=True)).to_be_visible()
        assert not re.search(r"課堂|作業|經營實作|PROJECT\s*02", trial.locator("body").inner_text(), re.I)
        for group, heading_count in ((".hero", 1), (".controls", 1), (".kpis", 3), (".results > section.panel", 3)):
            titles = trial.locator(f"{group} .calc-title-block")
            expect(titles).to_have_count(heading_count)
            for title in titles.all():
                for language in ("en", "ja"):
                    expect(title.locator(f'.calc-title-meta [lang="{language}"]')).to_be_visible()
        expect(trial.locator(".hero .calc-title-block .calc-title-meta [lang=en]")).to_have_text("ONLINE PROFIT & LOSS CALCULATOR")
        expect(trial.locator(".hero .calc-title-block .calc-title-meta [lang=ja]")).to_have_text("オンライン損益シミュレーション")
        expect(trial.locator(".scenario")).to_have_text("情境｜商圈藥妝門市")
        expect(trial.locator("#v-number")).to_have_accessible_description(re.compile("包材"))
        expect(trial.locator("#f-range")).to_have_accessible_description(re.compile("門市租金"))
        expect(trial.locator("#units")).to_have_text("1,334")
        expect(trial.locator("#revenue")).to_have_text("NT$ 200,000")
        expect(trial.locator("#profit")).to_have_text("+NT$ 60,000")
        trial.locator("#q-number").fill("1000")
        expect(trial.locator("#q-range")).to_have_value("1000")
        expect(trial.locator("#profit")).to_have_text("−NT$ 30,000")
        expect(trial.locator("#advice")).to_contain_text("再賣 334 件")
        trial.locator("#p-number").fill("60")
        expect(trial.locator("#units")).to_have_text("無法達成")
        expect(trial.locator("#chart-status")).to_be_visible()
        trial.get_by_role("button", name="還原試算條件").click()
        expect(trial.locator("#profit")).to_have_text("+NT$ 60,000")
        trial.locator(".formula summary").click()
        expect(trial.locator(".formula p").first).to_contain_text("固定成本 ÷ 單位邊際貢獻")
        assert trial.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
        trial.close()
        browser.close()
finally:
    server.shutdown()
