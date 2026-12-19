"""Real-browser regression for one-time reveals on all six portfolio pages."""
import functools
import http.server
import json
import os
import re
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

root = Path(__file__).resolve().parents[1]
class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args): pass
server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Handler, directory=str(root)))
threading.Thread(target=server.serve_forever, daemon=True).start()
rows = []
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.environ.get('CHROME_PATH'), args=['--no-sandbox'])
    for name in ('index', 'trend', 'contact'):
        mobile = name.startswith('mobile')
        url = f'http://127.0.0.1:{server.server_port}/{name}.html?view={"mobile" if mobile else "desktop"}'
        page = browser.new_page(viewport={'width': 390 if mobile else 1440, 'height': 844})
        page.route('https://**/*', lambda r: r.abort())
        # The new editorial chapters intentionally slide in once; a held
        # observer may leave OFFSCREEN sections pending. Source text still
        # exists and above-fold content must never start blank.
        held = browser.new_page(viewport={'width':390 if mobile else 1440,'height':844})
        held.route('https://**/*', lambda r: r.abort())
        held.add_init_script('window.IntersectionObserver=class {observe(){} unobserve(){} disconnect(){}}; window.requestAnimationFrame=()=>0')
        held.goto(url)
        held.wait_for_timeout(350)
        units = held.locator('main section, main article, main .editorial-card, main .feature-card, main .method-card')
        readable = units.evaluate_all('''els=>els.filter(e=>!e.closest('[hidden],[aria-hidden="true"]') && !e.matches('.mobile-cover'))
            .map(e=>({opacity:getComputedStyle(e).opacity,
                 onscreen:e.getBoundingClientRect().top<innerHeight*.72 && e.getBoundingClientRect().bottom>0}))''')
        assert readable and all(float(unit['opacity']) > .99
                                for unit in readable if unit['onscreen']), (name, readable[:12])
        # Inspect the actual cover for this edition: a page can also carry
        # an offscreen legacy header with the same pending class.
        hero = held.locator('main .mobile-cover.mk-motion-pending' if mobile
                            else '.mag-header > .container.mk-motion-pending')
        if hero.count():
            opacity=hero.first.evaluate('(e)=>+getComputedStyle(e).opacity')
            assert opacity<.1,(name,'cover entrance blocked',opacity,hero.first.get_attribute('class'))
        held_readable=all(float(unit['opacity'])>.99 for unit in readable)
        assert held.evaluate('document.documentElement.scrollWidth<=innerWidth'), name
        held.close()

        page.goto(url)
        page.wait_for_timeout(550)
        items = page.locator('.mk-motion-item,.mk-pop-item')
        assert (items.count() > 0) == (name == "contact"), name
        # Only viewport-visible content must be immediately readable.
        # Below-fold content can animate once when reached.
        visible = page.locator('main section, main .editorial-card, main .feature-card').evaluate_all(
            '''els=>els.filter(e=>!e.closest('[hidden],[aria-hidden="true"]') &&
               !e.matches('.mobile-cover') && e.getBoundingClientRect().top<innerHeight*.7 &&
               e.getBoundingClientRect().bottom>0)
               .every(e=>+getComputedStyle(e).opacity>.99)''')
        assert visible, ('onscreen narrative visible', name)
        assert page.locator('html').evaluate('(e)=>e.classList.contains("magazine-motion-ready")') == (name == "contact"),name
        # Previously flattened transparent containers now have a painted paper
        # surface. Gradients report transparent backgroundColor; inspect both.
        surfaces = {
            'index': ['#competencies .editorial-card'],
            'mobile': ['main.mobile-content > #competencies','#competencies .adv-dim-card'],
            'trend': ['.trend-main > #competition','#competition > .cards-2x2-grid > .feature-card'],
            'mobile-trend': ['.trend-main > #competition','#competition > .cards-2x2-grid > .feature-card'],
            'contact': ['.candidate-details-col','.candidate-specs-box'],
            'mobile-contact': ['main.mobile-content > section.mobile-card']
        }
        for selector in surfaces[name]:
            surface=page.locator(selector).first
            expect(surface).to_have_count(1)
            painted=surface.evaluate('''e=>{
                const style=getComputedStyle(e);
                return style.backgroundImage!=='none' ||
                    !['transparent','rgba(0, 0, 0, 0)'].includes(style.backgroundColor);
            }''')
            assert painted,('transparent editorial panel',name,selector)
        assert page.locator('.tri-type-pending,.tri-type-active').evaluate_all(
            '''els=>els.every(e=>getComputedStyle(e).clipPath==='none')'''), ('instant multilingual headings',name)
        # Consistent presentation contract across all six portfolio pages:
        # no decorative 01/02 round badges in primary chapter headings.
        numbered_heading_tokens = page.locator(
            '.section-editorial-header .sec-number, '
            '.tri-heading-primary > .sec-number, '
            'h2.bilingual-mobile-heading .sec-number, '
            'h2.mobile-card-title .ui-code, '
            '#education-title .sec-number'
        )
        assert numbered_heading_tokens.evaluate_all(
            '''els=>els.every(e=>getComputedStyle(e).display==='none')'''), ('numbered heading badge visible',name)
        if name in ('trend','mobile-trend'):
            assert page.locator('.lp-hero h1').inner_text()=='藥妝產業趨勢研究'
            expect(page.locator('.trend-main .research-part')).to_have_count(0)
            assert page.locator('.trend-main .lp-section-head h2').all_text_contents()==['市場觀察','營運提案','資料與限制']
            headings = page.locator('.trend-main > section[id] .section-editorial-header h2.sec-title-main')
            expect(headings).to_have_count(11)
            assert headings.locator('.tri-heading-primary').count() == 0
            # The editorial research is a continuous, scrollable article.
            # No auto-generated disclosure controls or inert panels in cards.
            research_groups = {
                'competition':4, 'consumer':2, 'location':2,
                'digital':0, 'people':3
            }
            for section_id, expected in research_groups.items():
                cards=page.locator(f'#{section_id} > .cards-2x2-grid > .feature-card')
                expect(cards).to_have_count(expected)
                for card in cards.all():
                    expect(card.locator('.portfolio-disclosure-toggle,.portfolio-disclosure-panel')).to_have_count(0)
                    detail=card.locator('.feature-card-data')
                    expect(detail).to_have_count(1)
                    assert detail.inner_text().strip(),(name,section_id,'blank detail')
                    assert detail.evaluate('(e)=>!e.closest("[inert],[aria-hidden=true]")'),(name,section_id)
            strategies=page.locator('#strategy .strategies > .strategy.feature-card')
            expect(strategies).to_have_count(6)
            expect(page.locator('#strategy .portfolio-disclosure-toggle,#strategy .portfolio-disclosure-panel')).to_have_count(0)
            # Source-grounded diagrams replace the presentation of the
            # original trade-area and Porter tables, without changing cells.
            trade=page.locator('#location .editorial-trade-diagram')
            force=page.locator('#competition .editorial-five-forces')
            expect(trade).to_have_count(1)
            expect(force).to_have_count(1)
            trade_rows=trade.locator(':scope > .compare-row')
            force_rows=force.locator(':scope > .compare-row')
            expect(trade_rows).to_have_count(4)
            expect(force_rows).to_have_count(5)
            assert trade_rows.locator(':scope > span:first-child').all_text_contents()==[
                '住宅型','交通型','百貨／觀光型','辦公型'],name
            assert force_rows.locator(':scope > span:first-child').all_text_contents()==[
                '現有競爭者','潛在進入者','替代品／通路','買方議價','供應商議價'],name
            expect(force.locator('.editorial-five-center')).to_have_count(1)
            assert '不設定強弱分數' in force.inner_text(),name
            # The six diagrams read exact source-defined tracking and guard
            # lines, never guessed achievement percentages.
            diagram=page.locator('#strategy .editorial-measure-map')
            expect(diagram).to_have_count(1)
            linked=diagram.locator('.editorial-measure-map__row')
            expect(linked).to_have_count(6)
            for i in range(6):
                original=strategies.nth(i)
                mapped=linked.nth(i)
                assert original.locator('.feature-card-title').inner_text() in mapped.inner_text(),(name,i)
                raw=original.locator('.action-measure').inner_text()
                # Source text remains intact and appears automatically
                # after a one-time arrow-then-detail entrance. No click.
                mapped_text=mapped.text_content()
                expect(mapped.locator('.measure-reveal-trigger')).to_have_count(0)
                mapped.scroll_into_view_if_needed()
                assert not mapped.evaluate('e=>e.closest(".measure-story-ready")'), (name,i)
                expect(mapped.locator('.editorial-measure-map__measures')).to_be_visible()
                assert '追蹤：' in raw,(name,i)
                assert any(token in raw for token in ('保護條件：','啟動條件：')),(name,i)
                for line in raw.splitlines():
                    if line.startswith(('追蹤：','保護條件：','啟動條件：')):
                        assert line.split('：',1)[1].strip() in mapped_text,(name,i,line)
            page.locator('#strategy [data-filter="hq"]').click()
            assert linked.evaluate_all('(els)=>els.filter(e=>!e.hidden).length')==2,name
            page.locator('#strategy [data-filter="local"]').click()
            assert linked.evaluate_all('(els)=>els.filter(e=>!e.hidden).length')==4,name
            page.locator('#strategy [data-filter="all"]').click()
            assert linked.evaluate_all('(els)=>els.filter(e=>!e.hidden).length')==6,name
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),name
            print('EDITORIAL_RESEARCH_DIAGRAMS_PASS',name,flush=True)
            experience=page.locator('#experience .experience > .exp.feature-card')
            expect(experience).to_have_count(3)
            for card in experience.all():
                expect(card.locator('.exp-application')).to_have_css('opacity','1')
                assert not card.evaluate('e=>e.matches(".magazine-slide,.exp-story-ready")')
            print('RESEARCH_SCROLL_CARDS_PASS',name,research_groups,flush=True)
        if 'contact' in name:
            methods = page.locator('.contact-methods-stack > .method-card.mk-pop-item')
            expect(methods).to_have_count(3)
            for contact_id in ('phoneText', 'emailText', 'lineIdText'):
                expect(methods.locator(f'#{contact_id}')).to_have_count(1)
            expect(page.locator('.method-card--print, a[href="resume.html"], a[href="resume.pdf"]')).to_have_count(0)
        if name == 'trend':
            training = page.locator('#cases .magazine-training-flow')
            expect(training).to_have_count(1)
            assert training.locator('ol > li').all_text_contents()==['重點觀摩','步驟演練','陪同操作']
            other_flows=page.locator('#cases .editorial-case-flow')
            expect(other_flows).to_have_count(2)
            for flow in other_flows.all():
                expect(flow.locator('ol > li')).to_have_count(3)
                assert flow.locator('ol > li').evaluate_all('els=>els.every(e=>e.textContent.trim().length>=6)')
        if name == 'contact':
            cards = page.locator('#career .career-entry-card')
            expect(cards).to_have_count(3)
            expect(page.locator('#career .portfolio-disclosure-toggle, #career .portfolio-disclosure-panel')).to_have_count(0)
            duties = page.locator('#career .duty-bullet-list > li, #career .duty-list > li')
            assert duties.count() > 3
            assert duties.evaluate_all('(rows)=>rows.every(r=>getComputedStyle(r).color==="rgb(64, 60, 52)")')
            plain = browser.new_page(java_script_enabled=False, viewport={'width':1440,'height':844})
            plain.route('https://**/*', lambda route: route.abort())
            plain.goto(url)
            assert duties.all_text_contents()==plain.locator('#career .duty-bullet-list > li, #career .duty-list > li').all_text_contents()
            plain.close()
        if name == 'index':
            expect(page.locator("#research .portfolio-chart, #research .data-bars-container")).to_have_count(0)
            expect(page.locator('#research a[href="trend.html#top"]')).to_have_count(1)
            expect(page.locator('#research .lp-project')).to_have_count(3)
        inline_chart_specs = {
            'trend': [('.inline-research-viz--mix', [47.7, 21.4, 13.7, 7.3, 7.0, 2.9]),
                      ('.inline-research-viz--channels', [45.2, 42.5, 28.7, 24.4])],
            'mobile-trend': [('.inline-research-viz--mix', [47.7, 21.4, 13.7, 7.3, 7.0, 2.9]),
                             ('.inline-research-viz--channels', [45.2, 42.5, 28.7, 24.4])],
        }
        for chart_selector, values in inline_chart_specs.get(name, []):
            chart=page.locator(chart_selector)
            expect(chart).to_have_count(1)
            chart.evaluate('(e)=>e.scrollIntoView({block:"center",behavior:"instant"})')
            if chart_selector.endswith('--mix'):
                segments=chart.locator('.viz-ring-arc')
                expect(segments).to_have_count(len(values))
                shares=segments.evaluate_all('(els)=>els.map(e=>parseFloat(e.style.getPropertyValue("--share")))')
                legend=chart.locator('.inline-research-viz__legend b').all_text_contents()
                actual=[float(v.rstrip("%")) for v in legend]
                assert all(abs(a-b)<.01 for a,b in zip(shares,values)), (name,shares)
                assert all(abs(a-b)<.01 for a,b in zip(actual,values)), (name,actual)
                assert abs(sum(shares)-100)<.01, (name,shares)
                offsets=segments.evaluate_all('(els)=>els.map(e=>Number(e.getAttribute("stroke-dashoffset")))')
                assert all(abs(offset+sum(values[:i]))<.01 for i,offset in enumerate(offsets)), (name,offsets)
                controls=chart.locator('.viz-key')
                expect(chart).to_have_class(re.compile(r'.*chart-played.*'),timeout=5000)
                page.wait_for_timeout(1950)
                for segment,value in zip(segments.all(),values):
                    dash=segment.evaluate('(e)=>parseFloat(getComputedStyle(e).strokeDasharray)')
                    assert abs(dash-value)<.02,(name,dash,value)
            else:
                controls=chart.locator('.viz-channel-button')
                expect(controls).to_have_count(len(values))
                actual=[float(v.rstrip("%")) for v in controls.locator('b').all_text_contents()]
                scales=controls.evaluate_all('(els)=>els.map(e=>parseFloat(e.style.getPropertyValue("--value")))')
                assert all(abs(a-b)<.01 for a,b in zip(actual,values)),(name,actual)
                assert all(abs(a-b/50*100)<.15 for a,b in zip(scales,values)),(name,scales)
                expect(chart).to_have_class(re.compile(r'.*chart-played.*'),timeout=5000)
                page.wait_for_timeout(1600)
                for stem,scale in zip(chart.locator('.viz-channel-stem').all(),scales):
                    fraction=stem.evaluate('(e)=>e.getBoundingClientRect().height/e.parentElement.getBoundingClientRect().height')
                    assert abs(fraction-scale/100)<.02,(name,fraction,scale)
                assert chart.locator('.viz-channel-axis span').all_text_contents()==['50%','40%','30%','20%','10%','0%']
            controls.first.focus()
            controls.first.press('Enter')
            expect(controls.first).to_have_attribute('aria-pressed','true')
            controls.nth(1).press('Space')
            expect(controls.nth(1)).to_have_attribute('aria-pressed','true')
            expect(controls.first).to_have_attribute('aria-pressed','false')
            controls.nth(1).press('Space')
            expect(controls.nth(1)).to_have_attribute('aria-pressed','false')
            page.evaluate('scrollTo({top:0,behavior:"instant"})')
            chart.evaluate('(e)=>e.scrollIntoView({block:"center",behavior:"instant"})')
            expect(chart).to_have_class(re.compile(r'.*chart-played.*'))
            assert chart.evaluate('e=>e.scrollWidth<=e.clientWidth+2'),(name,chart_selector)
            print('INLINE_CHART_REGRESSION_PASS',name,chart_selector,values,flush=True)
        # Every magazine panel reveals after being scrolled into view, stays
        # revealed on revisit and never requires a repeated animation.
        # User-approved separation: big paper chapters and headings stay
        # static while their interior, individually meaningful cards enter.
        chapters=page.locator('main > section,main .contact-card-outer')
        assert chapters.count() >= 1,(name,'missing major chapters')
        for chapter in chapters.all():
            assert 'magazine-slide' not in (chapter.get_attribute('class') or '').split(),(name,'animated outer chapter')
            assert chapter.evaluate('''e=>{
                const s=getComputedStyle(e);
                return s.opacity==='1' && s.transform==='none' &&
                    (s.transitionDuration==='0s' || s.transitionDuration==='0s, 0s');
            }'''),(name,'outer chapter is not static',chapter.get_attribute('id'))
        headings=page.locator('main .section-editorial-header,main .mobile-card-title,main .lp-section-head')
        assert headings.evaluate_all('''els=>els.every(e=>{
            const s=getComputedStyle(e);
            return s.opacity==='1' && s.transform==='none';
        })'''),(name,'animated heading')
        magazine_panels=page.locator('main .magazine-slide-card')
        card_count=magazine_panels.count()
        if name == "contact":
            assert card_count >= 1
            # Interior cards alone share one timing vocabulary. The charts keep
            # their own numeric reveal while the chapters remain still.
            for panel in magazine_panels.all():
                panel.evaluate('(e)=>e.scrollIntoView({block:"center",behavior:"instant"})')
                expect(panel).to_have_class(re.compile(r'.*magazine-slide-in.*'),timeout=3500)
            animation=magazine_panels.first.evaluate('''e=>{
                const style=getComputedStyle(e);
                return {property:style.transitionProperty,duration:style.transitionDuration,
                        delay:style.transitionDelay};
            }''')
            assert animation['property']=='opacity, transform',(name,animation)
            assert animation['duration']=='0.56s, 0.62s',(name,animation)
            assert animation['delay']=='0s, 0s',(name,animation)
            page.evaluate('scrollTo({top:0,behavior:"instant"})')
            for panel in magazine_panels.all():
                expect(panel).to_have_class(re.compile(r'.*magazine-slide-in.*'))
        else:
            expect(magazine_panels).to_have_count(0)
            assert held_readable, (name, "offscreen reading copy relies on motion")
            expect(page.locator('main .mk-motion-pending, main .mag-reveal-pending, main .tri-type-pending')).to_have_count(0)
        rows.append({'page':name,'magazinePanelsRevealed':magazine_panels.count(),
                     'unifiedMotionCards':card_count,'preservedChartChecks':True,
                     'contactActions':page.locator('.mk-pop-item').count()})
        # Focus into an offscreen pending unit must reveal all ancestors.
        page.goto(url)
        focus = page.locator('main summary').last if name in ('trend', 'mobile-trend') else page.locator('main a, main button').last
        focus.evaluate('(e)=>e.focus({preventScroll:true})')
        assert focus.evaluate('(e)=>!e.closest(".mk-motion-pending,.mk-pop-pending,.magazine-slide-pending")')
        # Direct and changed hashes expose descendant targets and their ancestors.
        anchor = 'emailText' if 'contact' in name else ('competencies' if name=='index' else 'career' if name=='mobile' else 'market')
        page.goto(url + '#' + anchor)
        assert page.locator('#' + anchor).evaluate('(e)=>!e.closest(".mk-motion-pending,.mk-pop-pending,.magazine-slide-pending")')
        page.goto(url + '#%E0%A4%A')
        page.evaluate('(id)=>{location.hash=id}', anchor)
        page.wait_for_timeout(100)
        assert page.locator('#' + anchor).evaluate('(e)=>!e.closest(".mk-motion-pending,.mk-pop-pending,.magazine-slide-pending")')
        page.emulate_media(media='print')
        for item in page.locator('.mk-motion-item,.mk-pop-item').all():
            expect(item).to_have_css('opacity', '1')
            expect(item).to_have_css('transform', 'none')
        page.close()
        for mode in ('no-js', 'no-observer', 'observer-throws', 'observe-throws', 'reduced', 'runtime-reduced'):
            page = browser.new_page(viewport={'width':390 if mobile else 1440,'height':844}, java_script_enabled=mode!='no-js', reduced_motion='reduce' if mode=='reduced' else 'no-preference')
            page.route('https://**/*', lambda r: r.abort())
            if mode == 'no-observer': page.add_init_script('delete window.IntersectionObserver')
            if mode == 'observer-throws': page.add_init_script('window.IntersectionObserver=class {constructor(){throw Error("test")}}')
            if mode == 'observe-throws': page.add_init_script('window.IntersectionObserver=class {observe(){throw Error("test")} disconnect(){}}')
            page.goto(url)
            if mode == 'runtime-reduced': page.emulate_media(reduced_motion='reduce')
            expect(page.locator('.mk-motion-pending,.mk-pop-pending')).to_have_count(0)
            for item in page.locator('main > section, main .method-card').all():
                expect(item).to_have_css('opacity', '1')
            page.close()
    browser.close()
server.shutdown()
print(json.dumps(rows, indent=2))
print('Six pages: one-time scrolling, contact pops, focus, hashes, print and fallbacks passed.')
