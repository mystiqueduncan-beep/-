"""Validate the standalone pitch, source data, keyboard, print and fallback."""
import functools, http.server, threading, tempfile, re, json, hashlib, base64, os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from dashboard_browser import js, CHART
ROOT=Path(__file__).resolve().parents[1]
source=(ROOT/'pitch.html').read_text()
dashboard=(ROOT/'dashboard.html').read_text()
rows=json.loads(re.search(r'const DEMO=Object.freeze\((\[[\s\S]+?\])\.map',dashboard)[1])
assert json.loads(re.search(r'const DATA = (\[[^;]+\]);',source)[1])==rows
script=re.search(r'<script>(.*?)</script>',source,re.S)[1]
assert 'sha256-'+base64.b64encode(hashlib.sha256(script.encode()).digest()).decode() in source
server=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}/"
try:
    with sync_playwright() as p:
        for name in ('chromium','webkit'):
            browser=getattr(p,name).launch()
            for width,height in [(1440,900),(390,844),(320,650),(844,390)]:
                context=browser.new_context(viewport={'width':width,'height':height},reduced_motion='reduce')
                page=context.new_page()
                # Install the print spy before the pitch document loads; the
                # HTML button has id="print", so a late window property
                # assignment is not reliable across browser named properties.
                page.add_init_script("""(() => {
                    Object.defineProperty(window, "print", {
                        configurable: true,
                        writable: true,
                        value: () => {
                            const el = document.documentElement;
                            el.dataset.qaPrintCalls = String(Number(el.dataset.qaPrintCalls || 0) + 1);
                        }
                    });
                })()""")
                page.route('https://**/*',lambda route:route.abort())
                errors=[]
                page.on('pageerror',lambda e:errors.append(str(e)))
                page.goto(base+'index.html')
                page.locator('#research a[href="pitch.html"]').click()
                expect(page.locator('.slide:visible')).to_have_count(1)
                expect(page.locator('#slide-1')).to_be_visible()
                print_button=page.get_by_role("button",name="列印 / 匯出 PDF",exact=True)
                expect(print_button).to_be_visible()
                assert page.locator("#download-pdf").count()==0
                # Verify that the actual click invokes the instrumented
                # native print function, not merely that the button exists.
                assert page.evaluate('typeof window.print === "function"'), (name,width,errors)
                print_button.click()
                expect(page.locator("html")).to_have_attribute("data-qa-print-calls","1")

                expect(page.locator('#prev')).to_be_disabled()
                page.locator('#next').click()
                expect(page.locator('#slide-2')).to_be_visible()
                assert '32.22' in page.locator('#slide-2').inner_text()
                page.keyboard.press('Space')
                expect(page.locator('#slide-3')).to_be_visible()
                assert page.locator('#exact-data tbody tr').count()==8
                expect(page.locator('#chart-status')).to_be_visible()
                for i in range(3,7):
                    expect(page.locator(f'#slide-{i}')).to_be_visible()
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(name,width,i)
                    page.locator(f'#slide-{i} .refs a').first.scroll_into_view_if_needed()
                    assert page.locator(f'#slide-{i} .refs a[target="_blank"][rel="noopener noreferrer"]').count()==5
                    if i<6: page.keyboard.press('ArrowRight')
                expect(page.locator('#next')).to_be_disabled()
                page.keyboard.press('ArrowLeft')
                expect(page.locator('#slide-5')).to_be_visible()
                assert page.locator('.phase').count()==3
                page.emulate_media(media='print')
                expect(page.locator('.slide:visible')).to_have_count(6)
                assert page.locator('#slide-6 .refs a').count()==5
                page.emulate_media(media='screen')
                page.get_by_role('link',name='返回個人首頁').click()
                expect(page).to_have_url(base+'index.html')
                assert not errors,(name,width,errors)
                context.close()
            browser.close()
        # Real Chart.js CDN and actual PDF page count: same exact data as dashboard.
        browser=p.chromium.launch()
        page=browser.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce')
        chart_bytes=js(CHART)
        page.route(CHART,lambda route:route.fulfill(content_type="application/javascript",headers={"access-control-allow-origin":"*"},body=chart_bytes))
        page.goto(base+'pitch.html#slide-3')
        page.locator('#chart-box.ready').wait_for(timeout=20000)
        assert page.evaluate('Chart.getChart("trends").data.datasets[0].data.length')==8
        # Printed chart must stay inside its grid column even after the explicit
        # beforeprint resize; otherwise it covers the right-hand insight text.
        page.emulate_media(media="print")
        page.evaluate('() => window.dispatchEvent(new Event("beforeprint"))')
        canvas=page.locator('#trends').bounding_box()
        frame=page.locator('.chart-frame').bounding_box()
        assert canvas['x']+canvas['width']<=frame['x']+frame['width']+1
        pdf=page.pdf(prefer_css_page_size=True,print_background=True)
        assert len(re.findall(rb'/Type\s*/Page\b',pdf))==6
        if os.environ.get('PITCH_PDF_OUTPUT'):
            Path(os.environ['PITCH_PDF_OUTPUT']).write_bytes(pdf)
        browser.close()
finally:
    server.shutdown()
print('Pitch: responsive navigation, financial data, citations, print and real chart passed')
