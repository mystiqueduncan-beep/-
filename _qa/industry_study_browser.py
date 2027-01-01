"""Published industry edition: interactive charts, compatibility and shared tools."""
import functools
import http.server
import os
import subprocess
from pathlib import Path
import threading
from playwright.sync_api import sync_playwright, expect

ROOT=Path(__file__).resolve().parents[1]
subprocess.run(["node","--test",str(ROOT/"_qa/assistant-content.test.cjs")],check=True,cwd=ROOT)
class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*_): pass
    def translate_path(self,path): return super().translate_path(path.removeprefix('/-'))
server=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Handler,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}/-/"
sections=["background","market","products","consumer","competition","international","conclusion","sources"]
try:
    with sync_playwright() as p:
        for engine in os.environ.get('INDUSTRY_BROWSERS','chromium,webkit').split(','):
            browser=getattr(p,engine).launch(**({'executable_path':os.environ['CHROME_PATH']} if engine=='chromium' and 'CHROME_PATH' in os.environ else {}))
            for width,height in [(1440,900),(390,844),(320,650),(844,390)]:
                context=browser.new_context(viewport={"width":width,"height":height},has_touch=width<900)
                page=context.new_page()
                page.route("https://**/*",lambda r:r.abort())
                errors=[]
                page.on("pageerror",lambda e:errors.append(str(e)))
                page.goto(base+"index.html")
                assert page.locator('nav.lp-nav a').all_text_contents()==["首頁","市場研究","損益試算","財務分析","策略提案","關於我"]
                assert page.locator('section#competencies').count()==0
                assert page.locator('#research .lp-project').count()==4
                assert page.locator('#research a[href="pitch.html"]').count()==1
                page.locator('nav.lp-nav a[href="contact.html"]').click()
                expect(page).to_have_url(base+"contact.html")
                expect(page.locator("#career,#competencies,#education,#contact-methods")).to_have_count(4)
                expect(page.locator("nav.lp-index")).to_have_count(0)
                expect(page.locator(".candidate-furigana")).to_have_text("HUANG BO-SHIH")
                expect(page.locator(".candidate-specs-box,.candidate-intro-lead")).to_have_count(0)
                assert page.locator('#career .career-entry-card').count()==3
                assert page.locator('#career,#competencies,#education,#contact-methods').evaluate_all("(els)=>els.map(x=>x.id)")==["education","competencies","career","contact-methods"]
                assert page.locator('#competencies .editorial-card').count()==4
                expect(page.locator("#career-goals")).to_have_count(0)
                expect(page.get_by_role("heading",name="職涯與學習方向")).to_have_count(0)
                assert page.locator('#contact-methods .method-card').count()==3
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
                page.locator('nav.lp-nav a[href="dashboard.html"]').click()
                expect(page).to_have_url(base+"dashboard.html")
                page.locator('nav.lp-nav a[href="index.html"]').click()
                page.locator('#research a[href="trend.html#top"]').click()
                expect(page).to_have_url(base+"trend.html#top")
                assert page.locator('main > section').evaluate_all("(list)=>list.map(x=>x.id)")==sections
                assert page.locator('.lp-index a').evaluate_all("(list)=>list.map(x=>x.hash.slice(1))")==sections
                assert page.locator('main figure').count()==9
                expect(page.locator('main > section > header h2')).to_have_text(["產業背景","市場規模與走勢","商品與技術趨勢","消費者行為","通路與競爭格局","國際市場觀察","研究結論與展望","資料來源與限制"])
                for target, texts in [
                    ("#consumer-decisions",["46.3%","79.7%","33.5%","66.1%","28.3%","61.0%","1,106","價格及成分"]),
                    ("#beauty-purchases",["2024 年第三季","約 102","2026 年第三季約回到 100","未完整揭露","−5.2%"]),
                    ("#category-interest",["1.0 個百分點","1.2 個百分點","不代表交易"]),
                    ("#shopping-experience",["81.1%","70.3%","57.6%","51.7%","656"]),
                    ("#cross-border-beauty",["545","473","64.1%","62.9%","並非全臺"]),
                    ("#purchase-channels",["697","1,106","複選"]),
                    ("#fragrance-trend",["265","627","136.6%","32.8%","香水、香粉"]),
                    ("#global-beauty-trends",["18%","7.8%","5.8%","單一公司財報"]),
                ]:
                    block=page.locator(target)
                    for t in texts:expect(block).to_contain_text(t)
                    assert block.evaluate("(e)=>e.scrollWidth<=e.clientWidth+1"),(engine,width,target)
                    assert block.locator('a[target="_blank"][rel="noopener noreferrer"]').count()>=1
                for table in page.locator(".demand-table").all():
                    assert table.evaluate("(e)=>e.scrollWidth<=e.clientWidth+1"),(engine,width,"demand table overflow")
                assert page.locator("#competition #purchase-channels").count()==1
                assert page.locator("#competition #online-sales").count()==1
                assert page.locator("#international #premium-beauty").count()==1
                assert page.locator("#products #product-categories").count()==1
                assert page.locator("#market #product-mix-chart, #products #beauty-imports").count()==2
                assert page.locator("#consumer #consumer-decisions, #consumer #beauty-purchases, #products #category-interest, #products #fragrance-trend").count()==4
                expect(page.locator("#background")).to_contain_text("4.5%")
                assert page.locator("#background a[href*='stat.gov.tw'][target='_blank'][rel='noopener noreferrer']").count()==1
                assert page.locator("#brand-landscape .format-brand").count()==11
                assert page.locator("#background #industry-chain li").count()==4
                assert page.locator("#products #product-technology .technology-grid article").count()==3
                assert page.locator("#international #global-beauty-trends").count()==1
                assert page.locator("#product-technology a[target='_blank'][rel='noopener noreferrer']").count()==5
                assert page.locator('main figure:not(.category-trends)').count()==8
                assert page.locator('#product-categories .category-grid li').count()==6
                assert page.locator('#beauty-imports .category-growth-row').count()==5
                assert page.locator('#premium-beauty .premium-table tbody tr').count()==5
                assert page.locator('#premium-beauty .premium-table tbody td').count()==15
                assert page.locator('#premium-beauty .premium-table tbody a[target="_blank"][rel="noopener noreferrer"]').count()==6
                for link in page.locator("#premium-beauty .premium-sources a").all():
                    assert link.evaluate("(el)=>el.getBoundingClientRect().height>=24"),(engine,width,"citation target size")
                assert '預計 2027/01/30 開幕' in page.locator('#premium-beauty').inner_text()
                for block in page.locator('#product-categories .category-grid, #beauty-imports .category-trends, #premium-beauty .premium-table').all():
                    assert block.evaluate('(el)=>el.scrollWidth<=el.clientWidth+1'),(engine,width,'category or comparison overflow')
                assert page.locator('.research-format-table tbody tr').count()==5
                assert page.locator('.format-brand').count()==11
                assert page.locator('.format-brand strong').all_text_contents()==[
                    '屈臣氏','康是美','松本清','Tomod’s（三友藥妝）','日藥本舖','札幌藥粧','寶雅','大樹藥局','丁丁藥局','佑全保健藥妝','杏一']
                assert page.locator('.format-brand a[target="_blank"][rel="noopener noreferrer"]').count() >= 11
                for card in page.locator('.research-format-table tbody tr').all():
                    assert card.evaluate("(el)=>el.scrollWidth<=el.clientWidth+1"),(engine,width,'brand card overflow')
                assert not page.locator('.preview-note').count()
                assert '研究頁完整預覽' not in page.locator('body').inner_text()
                assert page.locator('[data-phase-card], [data-owner], .metric-tile').count()==0
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"),(engine,width,'overflow')
                page.locator('.lp-index a[href="#consumer"]').click()
                expect(page).to_have_url(base+"trend.html#consumer")
                # The eight chapter links remain the only chapter navigation.
                # Verify their pinned reading position and that anchor headings
                # lie below the sticky band; compact/short viewports stay in flow.
                band=page.locator(".research-toc-band")
                assert band.locator(".lp-index a").count()==8
                pinned=(width>=901 and height>=560) or (width<=900 and height>=700)
                if pinned:
                    assert band.evaluate("(e)=>getComputedStyle(e).position")=="sticky"
                    page.wait_for_function("Math.abs(document.querySelector('.research-toc-band').getBoundingClientRect().top)<2")
                    assert page.locator("#consumer-title").evaluate("(e)=>e.getBoundingClientRect().top")>=band.bounding_box()["height"]-1
                    band.locator('a[href="#market"]').click()
                    expect(page).to_have_url(base+"trend.html#market")
                    page.wait_for_function("document.querySelector('#market-title').getBoundingClientRect().top >= document.querySelector('.research-toc-band').getBoundingClientRect().bottom - 1")
                else:
                    assert band.evaluate("(e)=>getComputedStyle(e).position")=="relative"
                if width>=1200:
                    ring=page.locator("#product-mix-chart .viz-ring")
                    legend=page.locator("#product-mix-chart .viz-ring-legend")
                    assert ring.bounding_box()["x"]+ring.bounding_box()["width"]<=legend.bounding_box()["x"]+1
                    assert page.locator("#product-mix-chart").evaluate("(e)=>e.scrollWidth<=e.clientWidth+1")
                for css, count in [(".viz-key",6),(".viz-channel-button",4)]:
                    collection=page.locator(css)
                    assert collection.count()==count
                    choice=collection.first
                    if width<900: choice.tap()
                    else: choice.press('Enter')
                    expect(choice).to_have_attribute('aria-pressed','true')
                    choice.press('Space')
                    expect(choice).to_have_attribute('aria-pressed','false')
                page.locator('.folio .ledger').scroll_into_view_if_needed()
                expect(page.locator('.folio').filter(has=page.locator('.ledger'))).to_have_class('panel folio play')
                for frag in ('cases','proposal','roadmap','strategy-01'):
                    page.goto(base+'trend.html#'+frag)
                    assert page.locator('#'+frag).evaluate("(el)=>el.closest('section').id")=='conclusion'
                calc=page.locator('nav.lp-nav a[href="calculator.html"]')
                ai=page.locator('.bs-ai-launcher')
                expect(calc).to_be_visible()
                expect(page.locator(".bs-ai-calculator")).to_have_count(0)
                expect(ai).to_be_visible()
                if width<400:
                    bounds=ai.bounding_box()
                    assert bounds['x']+bounds['width']<=width+1 and bounds['y']+bounds['height']<=height+1
                ai.click()
                page.get_by_role('button',name='介紹市場研究').click()
                expect(page.get_by_role('link',name='閱讀完整市場研究')).to_have_attribute('href','trend.html#background')
                prompt=page.get_by_role('textbox',name='輸入作品集相關問題')
                prompt.fill('研究資料是哪一年？')
                prompt.press('Enter')
                expect(page.get_by_role('link',name='查看統計年份與來源')).to_have_attribute('href','trend.html#sources')
                prompt.fill('前三個月會做什麼？')
                prompt.press('Enter')
                expect(page.get_by_role('link',name='查看市場研究結論')).to_have_attribute('href','trend.html#conclusion')
                for question, value, target in [
                    ("商品結構怎麼變？","48.2%","trend.html#product-mix-chart"),
                    ("網路銷售占比？","162 億元","trend.html#online-sales"),
                    ("藥妝有哪些商品品類？","六大領域","trend.html#product-categories"),
                    ("化妝品進口趨勢？","48.3%","trend.html#beauty-imports"),
                    ("產業價值鏈是什麼？","四個環節","trend.html#industry-chain"),
                    ("商品與技術趨勢","產品標示","trend.html#product-technology"),
                    ("SPF和PA有什麼不同？","UVB","trend.html#product-technology"),
                    ("什麼是化粧品PIF？","不是政府","trend.html#product-technology"),
                    ("成膜與控油粉體差異","成膜與吸附","trend.html#product-technology"),
                    ("國際市場觀察","Ulta","trend.html#international"),
                    ("日本藥妝店引進專櫃品牌嗎？","預計 2027/01/30","trend.html#premium-beauty"),
                    ("藥局和美粧店家數？","17,590","trend.html#competition"),
                    ("市場成長與整體零售比較？","1.3%","trend.html#market"),
                    ("消費者選購考量","價格、產品成分","trend.html#consumer-decisions"),
                    ("男性保養品使用率","46.3%","trend.html#consumer-decisions"),
                    ("香氛零售銷售額趨勢","136.6%","trend.html#fragrance-trend"),
                    ("美妝保養銷售指數","2026 Q3 約 100","trend.html#beauty-purchases"),
                    ("Ulta Beauty","5.8%","trend.html#global-beauty-trends"),
                    ("2026年11月藥妝零售營業額","191 億元","trend.html#market"),
                    ("保養品旺季銷售下滑嗎","5.2%","trend.html#beauty-purchases"),
                    ("護髮關注度","站內注意力","trend.html#category-interest"),
                    ("專櫃試用的購物體驗","81.1%","trend.html#shopping-experience"),
                    ("跨境美妝購買動機","64.1%","trend.html#cross-border-beauty"),
                    ("藥妝市場 CAGR","2.76%","trend.html#market-cagr"),
                    ("研究結論是什麼？","成長率放緩","trend.html#conclusion"),
                    ("購買管道調查？","複選","trend.html#purchase-channels"),
                    ("佑全財報","6929","dashboard.html"),
                    ("損益兩平怎麼算？","邊際貢獻","calculator.html"),
                    ("核心管理能力","四項核心管理能力","contact.html#competencies"),
                    ("你未來的職涯目標是什麼？","尚未設定特定職涯目標","contact.html#education"),
                    ("你有哪些作品？","四項作品","index.html#research"),
                    ("互動式商務策略提案","示範目標","pitch.html#slide-1"),
                    ("策略提案的行動方案","Q1","pitch.html#slide-5"),
                    ("財務分析","6929","dashboard.html"),
                    ("戰情室","6929","dashboard.html"),
                    ("那2025年呢","3,221,803","dashboard.html#table-title"),
                    ("市場研究","藥妝市場研究","trend.html#background"),
                    ("藥妝產業背景","4.5%","trend.html#background"),
                    ("2025 年臺灣藥妝市場營收是多少？","2,160 億元","trend.html#market"),
                    ("2025 年臺灣藥妝市場的毛利率是多少？","沒有提供全產業毛利率","trend.html#market"),
                    ("松本清 2025 年營益率多少？","沒有公開該品牌","trend.html#competition"),
                    ("佑全 2025 年營益率多少？","營益率 -2.11%","dashboard.html#table-title"),
                    ("毛利率怎麼算？","營業毛利÷營業收入","dashboard.html#chart-margin-title"),
                    ("安全邊際率","33.33%","calculator.html"),
                    ("網購佔比","162 億元","trend.html#online-sales"),
                    ("那2019年呢","4.0%","trend.html#online-sales"),
                    ("屈臣氏和康是美差異","OPENPOINT","trend.html#competition"),
                    ("台灣藥妝店有哪些","寶雅","trend.html#competition"),
                    ("日藥本舖特色","日本特色商品","trend.html#competition"),
                    ("大樹藥局","處方領藥","trend.html#competition"),
                    ("寶雅 2025 年營收","沒有公開該品牌","trend.html#competition"),
                    ("札幌藥粧與佑全的關係","旗下通路品牌","trend.html#competition"),
                    ("缺貨要怎麼處理","定期盤點","contact.html#competencies"),
                    ("聯絡方式","電話、Email 或 LINE","contact.html#contact-methods"),
                ]:
                    prompt.fill(question);prompt.press('Enter')
                    latest=page.locator('.bs-ai-message--bot').last
                    expect(latest).to_contain_text(value)
                    assert '戰情室' not in latest.inner_text()
                    expect(latest.locator('a')).to_have_attribute('href',target)
                    assert latest.locator('a').count()==1
                prompt.fill("佑全上半年營收");prompt.press('Enter')
                latest=page.locator('.bs-ai-message--bot').last
                expect(latest).to_contain_text("這段期間財報")
                assert latest.locator('a').count()==0
                prompt.fill("2025年");prompt.press('Enter')
                latest=page.locator('.bs-ai-message--bot').last
                expect(latest).to_contain_text("1,614,712")
                expect(latest.locator('a')).to_have_attribute('href','dashboard.html#table-title')
                for question, value, target in [
                    ("你做了哪些專案？","四項作品","index.html#research"),
                    ("佑全2025年第二季的營收","2025 Q2","dashboard.html#table-title"),
                    ("那毛利率呢？","33.57%","dashboard.html#table-title"),
                    ("那稅後淨利呢？","-6,660","dashboard.html#table-title"),
                    ("那第四季呢？","817,542","dashboard.html#table-title"),
                    ("佑全2025年上半年營收","1,614,712","dashboard.html#table-title"),
                    ("2025年11月藥妝市場營業額是多少？","194 億元","trend.html#market"),
                    ("2026年10月藥妝市場營業額是多少？","205 億元","trend.html#market"),
                    ("2025年跨境美妝購買調查","未收錄你詢問的其他期間","trend.html#cross-border-beauty"),
                    ("專櫃試用購物體驗","656","trend.html#shopping-experience"),
                    ("那調查的樣本多少人？","656","trend.html#shopping-experience"),
                    ("簡報可以下載PDF嗎","儲存為 PDF","pitch.html#slide-1"),
                    ("我想把固定成本調成十萬，要賣幾件？","自訂試算條件","calculator.html"),
                ]:
                    prompt.fill(question);prompt.press('Enter')
                    latest=page.locator('.bs-ai-message--bot').last
                    expect(latest).to_contain_text(value)
                    expect(latest.locator('a')).to_have_attribute('href',target)
                    assert latest.locator('a').count()==1
                    if "固定成本" in question: assert "1,334" not in latest.inner_text()
                assert not errors,(engine,width,errors)
                context.close()
            limited=browser.new_context(viewport={"width":390,"height":844},reduced_motion='reduce')
            page=limited.new_page();page.goto(base+'trend.html')
            assert page.locator('.turnover').evaluate('(x)=>getComputedStyle(x.querySelector("polyline")).animationName')=='none'
            limited.close()
            static=browser.new_context(java_script_enabled=False)
            page=static.new_page();page.goto(base+'trend.html#cases')
            expect(page.get_by_role('heading',name='研究結論與展望',exact=True)).to_be_visible()
            assert page.locator('.viz-key:disabled').count()==6
            assert page.locator('.ledger-cell').count()==7
            assert page.locator('.format-brand').count()==11
            assert page.locator('.category-growth-row').count()==5
            assert page.locator('.premium-table tbody td').count()==15
            page.emulate_media(media='print')
            expect(page.locator('#sources')).to_be_visible()
            static.close();browser.close()
            print(f'{engine}: four desktop / phone / landscape widths; routing, charts, dock, no JS, reduced motion and print PASS')
finally:
    server.shutdown();server.server_close()
