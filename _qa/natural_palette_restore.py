"""Reverse ONLY the exact user-approved color replacements in HTML style regions.
The existing content hashes remain unchanged; unexpected color edits fail.
No visible words, data values, links, layout or script changes are exempted.
"""
import json
import re
from pathlib import Path

from mobile_font_subset import subset_page
from home_css_scope import restore_home_css

EDITORIAL_PATCHES=json.loads(Path(__file__).with_name("editorial_style_approved.json").read_text(encoding="utf-8"))
CONTACT_PATCHES=json.loads(Path(__file__).with_name("contact_specs_approved.json").read_text(encoding="utf-8"))
PATCHES=json.loads(Path(__file__).with_name("natural_palette_html.json").read_text(encoding="utf-8"))
REGIONS=re.compile(r'<style\b[^>]*>[\s\S]*?</style>|\bstyle="[^"]*"',re.I)

UNIFIED_NAVIGATION=json.loads(Path(__file__).with_name("unified_navigation_approved.json").read_text(encoding="utf-8"))

CONTENT_DEDUP=json.loads(Path(__file__).with_name("content_dedup_approved.json").read_text(encoding="utf-8"))
TAIWAN_PUBLIC_SOURCES=json.loads(Path(__file__).with_name("taiwan_public_sources_approved.json").read_text(encoding="utf-8"))

PERSONAL_PORTFOLIO=json.loads(Path(__file__).with_name("personal_portfolio_approved.json").read_text(encoding="utf-8"))

RETIRED_RESUME=json.loads(Path(__file__).with_name("retired_resume_approved.json").read_text(encoding="utf-8"))

READING_LAYOUT = json.loads(Path(__file__).with_name("editorial_reading_approved.json").read_text(encoding="utf-8"))

def restore_about_layout(name, html):
    if name != "contact.html":
        return html
    # Recover only the author-approved section order and exact affected fragments.
    markers=('<div class="container about-subsection"><section class="education-profile"',
             '<div class="container about-subsection"><section id="competencies"',
             '  <div class="container lp-career">',
             '<section class="container about-subsection final-contact"')
    assert all(html.count(m)==1 for m in markers),(name,"about section anchors")
    a,b,c,d=(html.index(m) for m in markers)
    assert a<b<c<d,(name,"approved about order")
    html=html[:a]+html[c:d]+html[b:c]+html[a:b]+html[d:]
    changes=json.loads(Path(__file__).with_name("about-layout-approved.json").read_text(encoding="utf-8"))
    for original, current in reversed(changes):
        assert html.count(current)==1,(name,"approved about fragment",current[:90])
        html=html.replace(current,original,1)
    return html

def restore_signature_palette(name, html):
    # Reverse only the explicitly approved deep-research changes, then retain all historical guards.
    if name in ("index.html","contact.html","data-visualization.html","trend.html","calculator.html","dashboard.html","pitch.html"):
        current="assets/ai-assistant.js?v=20270102-deep-research"
        prior="assets/ai-assistant.js?v=20270101-site-optimization"
        assert html.count(current)==1 and prior not in html,(name,"approved research assistant cache key")
        html=html.replace(current,prior,1)
    if name=="trend.html":
        approved=json.loads(Path(__file__).with_name("deep-research-approved.json").read_text(encoding="utf-8"))
        for prior,current in reversed(approved):
            assert html.count(current)==1,(name,"exact approved deep-research fragment")
            html=html.replace(current,prior,1)
    # Reverse only the approved shared assistant cache key; the career section was removed.
    final_review=json.loads(Path(__file__).with_name("final-review-approved.json").read_text(encoding="utf-8"))
    for prior,current in reversed(final_review.get(name, [])):
        assert html.count(current)==1,(name,"approved final-review fragment")
        html=html.replace(current,prior,1)
    # Reverse only the user-approved A1 favicon metadata, before positional locks.
    favicon_changes=json.loads(Path(__file__).with_name("favicon-a1-approved.json").read_text(encoding="utf-8"))
    if name in favicon_changes:
        prior,current=favicon_changes[name]
        assert html.count(current)==1,(name,"approved A1 favicon links")
        html=html.replace(current,prior,1)
    # The approved 2026-12-29 home signature and all-page muted colors are
    # exact, position-based edits. Reconstruct only these bytes before the
    # older immutable content checks; every other byte remains guarded.
    # Restore the exact approved vector markup and version keys before
    # historical byte locks. All other HTML remains unchanged.
    if name == "index.html":
        vector = json.loads(Path(__file__).with_name("home-signature-vector-approved.json").read_text(encoding="utf-8"))
        for prior, current in reversed(vector):
            assert html.count(current)==1 and prior not in html,(name,"approved vector signature")
            html=html.replace(current,prior,1)
    # Roll back only the approved high-resolution logo resource references.
    if name == "index.html":
        for current, prior in (
            ('src="assets/home-signature.png?v=20261230-hires" alt="" width="2802" height="1324"', 'src="assets/home-signature.png" alt="" width="1401" height="662"'),
            ('src="assets/home-signature.js?v=20261230-hires"', 'src="assets/home-signature.js?v=20261229"'),
        ):
            assert html.count(current)==1 and prior not in html,(name,"approved high-resolution signature")
            html=html.replace(current,prior,1)
    # Reverse the exact approved education, quiet card and assistant-key changes.
    hint_approved=json.loads(Path(__file__).with_name("hint-clean-approved.json").read_text(encoding="utf-8"))
    for offset,current,prior in reversed(hint_approved.get(name,[])):
        assert html[offset:offset+len(current)]==current,(name,offset,"unapproved hint or education change")
        html=html[:offset]+prior+html[offset+len(current):]
    # Restore only the approved six-item navigation, single-dock cache keys and font additions.
    nav_approved=json.loads(Path(__file__).with_name("calculator-nav-approved.json").read_text(encoding="utf-8"))
    for offset,current,prior in reversed(nav_approved.get(name,[])):
        assert html[offset:offset+len(current)]==current,(name,offset,"unapproved calculator navigation change")
        html=html[:offset]+prior+html[offset+len(current):]
    # Undo the exact approved 2025 official-data and trilingual text edits.
    # Only the unbundled current document is used, as for the prior palette fixture.
    latest = json.loads(Path(__file__).with_name("market2025-trilingual-approved.json").read_text(encoding="utf-8"))
    for offset, current, prior in reversed(latest.get(name, [])):
        assert html[offset:offset+len(current)] == current,(name,offset,"unapproved product or translation edit")
        html=html[:offset]+prior+html[offset+len(current):]
    # Undo only the exact new assistant cache key before position-based palette checks.
    if name in ("index.html", "contact.html", "data-visualization.html", "trend.html", "calculator.html", "dashboard.html", "pitch.html"):
        current = "assets/ai-assistant.js?v=20261229-line-icons"
        prior = "assets/ai-assistant.js?v=20261229-education-label"
        # Input to these historical checks is the unbundled document for trend;
        # other historical checks that use raw HTML only inspect external assets.
        if current in html:
            assert html.count(current)==1 and prior not in html,(name,"approved icon cache key")
            html=html.replace(current,prior,1)
    approved = json.loads(Path(__file__).with_name("home-signature-palette-approved.json").read_text(encoding="utf-8"))
    for offset, current, prior in reversed(approved.get(name, [])):
        assert html[offset:offset+len(current)] == current, (name, offset, "unapproved signature or palette change")
        html = html[:offset] + prior + html[offset+len(current):]
    return html

def restore_dock_cache(name, html, *, restore_signature=True):
    if restore_signature:
        html = restore_signature_palette(name, html)

    # Preserve historical file locks by reversing the two exact approved asset keys.
    if name in ("index.html", "contact.html", "data-visualization.html", "trend.html"):
        for current, prior in (("assets/ai-assistant.js?v=20261229-education-label", "assets/ai-assistant.js?v=20261229-six-chapters"), ("assets/ai-assistant.css?v=20261229-fixed-dock", "assets/ai-assistant.css?v=20261228-portfolio-guide")):
            assert html.count(current)==1 and prior not in html,(name,"fixed dock release key")
            html=html.replace(current,prior,1)
    return html

def restore_natural_html(name, html):
    if name == "index.html":
        html = restore_home_css(html)
    html = restore_signature_palette(name, html)
    if name == "index.html":
        # Reverse only the approved four-card markup and its stylesheet link.
        approved=json.loads(Path(__file__).with_name("home-work-cards-approved.json").read_text(encoding="utf-8"))
        assert html.count(approved["after"])==1 and approved["before"] not in html,(name,"approved entry cards")
        assert html.count(approved["css"])==1,(name,"approved entry card stylesheet")
        html=html.replace(approved["after"],approved["before"],1).replace(approved["css"],"",1)
        from urllib.parse import quote, unquote
        def reverse_cards_font(m):
            chars=unquote(m[1]);assert set("始讀開閱")<=set(chars)
            return "&text="+quote("".join(c for c in chars if c not in "始讀開閱"),safe="")
        html,count=re.subn(r'&text=([^"<>]*)',reverse_cards_font,html);assert count==2
    html=restore_dock_cache(name, html, restore_signature=False)
    html=restore_about_layout(name, html)
    # Exact approved homepage tagline and its added font glyphs.
    if name == "index.html":
        from urllib.parse import quote, unquote
        current='<p>萬能科技大學・企業管理系</p>'
        prior='<p>從門市現場到營運分析。</p>'
        assert html.count(current)==1 and prior not in html,(name,"approved homepage tagline")
        html=html.replace(current,prior,1)
        current_names='<div class="cover-sub"><span>黃博詩</span></div>'
        prior_names='<div class="cover-sub"><span>黃博詩</span><span lang="en">HUANG BO-SHIH</span></div>'
        assert html.count(current_names)==1 and prior_names not in html,(name,"approved homepage cover name")
        html=html.replace(current_names,prior_names,1)
        def reverse_tagline_font(m):
            chars=unquote(m[1]);assert set("・大技科萬")<=set(chars)
            return "&text="+quote("".join(c for c in chars if c not in "・大技科萬"),safe="")
        html,count=re.subn(r'&text=([^"<>]*)',reverse_tagline_font,html);assert count==2
    # Reverse only the approved shared masthead and its cache key for historical locks.
    if name in {"index.html","contact.html","data-visualization.html","trend.html"}:
        current='<a class="lp-mark" href="index.html" lang="en">HUANG BO-SHIH <span>/ PORTFOLIO</span></a>'
        old=('<a class="brand" href="trend.html"><span>RESEARCH MINI ZINE</span><b>藥妝研究手帖</b></a>' if name=="data-visualization.html" else '<a class="lp-mark" href="index.html">黃博詩 <span lang="en">/ PORTFOLIO</span></a>')
        assert html.count(current)==1,(name,"approved portfolio masthead")
        html=html.replace(current,old,1)
        cache="assets/portfolio-site-controls.css?v=20261229-brand"
        assert html.count(cache)==1,(name,"approved brand cache key")
        html=html.replace(cache,"assets/portfolio-site-controls.css?v=20261228",1)
    if name=="contact.html":
        old='<nav class="lp-index" aria-label="本頁目錄"><a href="#career">工作經歷 <span aria-hidden="true">↓</span></a><a href="#competencies">核心管理能力 <span aria-hidden="true">↓</span></a><a href="#education">教育背景 <span aria-hidden="true">↓</span></a><a href="#contact-methods">聯絡方式 <span aria-hidden="true">↓</span></a></nav>'
        current="<h1>關於我</h1>"
        assert html.count(current)==1 and old not in html,(name,"approved removal of about shortcuts")
        html=html.replace(current,current+old,1)
    if name in {"index.html","contact.html","data-visualization.html","trend.html"}:
        current="assets/ai-assistant.js?v=20261229-six-chapters"
        assert html.count(current)==1,(name,"consumer research assistant key")
        html=html.replace(current,"assets/ai-assistant.js?v=20261228-portfolio-guide",1)
    if name=="data-visualization.html":
        current='href="trend.html#purchase-channels">看購買管道圖與樣本說明'
        assert html.count(current)==1
        html=html.replace(current,'href="trend.html#consumer">看購買管道圖與樣本說明',1)
    if name in {"index.html","contact.html","data-visualization.html","trend.html"}:
        for asset, prior in (("css","20261218-assistant-style"),("js","20261228-market-cagr")):
            current=f"assets/ai-assistant.{asset}?v=20261228-portfolio-guide"
            assert html.count(current)==1,(name,"portfolio guide release key")
            html=html.replace(current,f"assets/ai-assistant.{asset}?v={prior}",1)
    if name=="index.html":
        from urllib.parse import quote, unquote
        added=set('佑')
        if added:
            def remove_company_glyphs(m):
                chars=unquote(m[1]);assert added<=set(chars)
                return "&text="+quote("".join(c for c in chars if c not in added),safe="")
            html,count=re.subn(r'&text=([^"<>]*)',remove_company_glyphs,html);assert count==2
        for old,new in (("以統一超財報為例","以佑全財報為例"),("以統一超財報洞察","以佑全財報洞察")):
            assert html.count(new)==1,(name,new)
            html=html.replace(new,old,1)
    if name in {"index.html","contact.html","data-visualization.html","trend.html"}:
        current="assets/ai-assistant.js?v=20261228-market-cagr"
        assert html.count(current)==1,(name,"market CAGR assistant release")
        html=html.replace(current,"assets/ai-assistant.js?v=20261228-pitch-tools",1)
    approved=json.loads(Path(__file__).with_name("pitch-tools-approved.json").read_text(encoding="utf-8"))
    if name=="index.html" and approved["font_additions"]:
        from urllib.parse import quote,unquote
        added=set(approved["font_additions"])
        def reverse_tools_font(m):
            chars=unquote(m[1])
            assert added<=set(chars)
            return "&text="+quote("".join(c for c in chars if c not in added),safe="")
        html,count=re.subn(r'&text=([^"<>]*)',reverse_tools_font,html)
        assert count==2
    for old,new in reversed(approved["patches"].get(name,[])):
        assert html.count(new)==1,(name,"approved unified controls",new[:100])
        html=html.replace(new,old,1)
    # Exact candidate pitch release: reverse the authorized additions only.
    if name in {"index.html", "contact.html", "data-visualization.html"}:
        current="assets/ai-assistant.js?v=20261228-pitch"
        assert html.count(current)==1,(name,"pitch assistant cache key")
        html=html.replace(current,"assets/ai-assistant.js?v=20261228-product-categories",1)
    if name=="index.html":
        from urllib.parse import quote, unquote
        added=set("互入全呈営幕年式戦洞略簡経螢")
        def restore_pitch_font(match):
            chars=unquote(match[1])
            assert added<=set(chars)
            return "&text="+quote("".join(c for c in chars if c not in added),safe="")
        html,count=re.subn(r'&text=([^"<>]*)',restore_pitch_font,html)
        assert count==2
        card='<article class="lp-project work-pitch"><a class="lp-work-link" href="pitch.html"><div class="lp-work-label"><h3>互動式商務策略提案</h3><div class="lp-meta"><span lang="en">WEB PITCH DECK</span><span lang="ja">経営戦略提案</span></div><span class="lp-pitch-cta">進入全螢幕簡報</span></div><span class="lp-work-arrow" aria-hidden="true">↗</span></a><p class="lp-work-description">以統一超財報洞察、SWOT 與年度行動方案，呈現互動式商務簡報。</p></article>'
        assert html.count(card)==1,(name,"pitch card")
        html=html.replace(card,"",1)
        for before,after,count in (
            ("損益試算與財務分析。","損益試算、財務分析與商務策略提案。",2),
            ("assets/home-about-layout.css?v=20261221","assets/home-about-layout.css?v=20261228-pitch",1),
        ):
            assert html.count(after)==count,(name,after)
            html=html.replace(after,before,count)
    # 2026-12-28: remove only the exact approved shared assistant cache key.
    if name in {"index.html", "contact.html", "data-visualization.html"}:
        current = "assets/ai-assistant.js?v=20261228-product-categories"
        assert html.count(current)==1, (name, "approved product category assistant release")
        html=html.replace(current, "assets/ai-assistant.js?v=20261227-nav-names", 1)
    # 2026-12-27: reverse the approved navigation/title and cache-label changes only.
    labels = json.loads(Path(__file__).with_name("portfolio-nav-names-approved.json").read_text(encoding="utf-8"))
    if name in {"index.html", "contact.html", "data-visualization.html"}:
        for old, new, count in reversed(labels[name]):
            assert html.count(new) == count, (name, "approved navigation wording", new)
            html = html.replace(new, old, count)
    if name in {"index.html","contact.html","data-visualization.html"}:
        version = 'assets/ai-assistant.js?v=20261227-industry-retail'
        assert html.count(version) == 1, (name, "approved answer revision")
        html = html.replace(version, 'assets/ai-assistant.js?v=20261221-home-layout', 1)
    if name in {"index.html","contact.html","data-visualization.html"}:
        approved = json.loads(Path(__file__).with_name(name.split(".")[0]+"-home-layout-approved.json").read_text(encoding="utf-8"))
        for before, after in reversed(approved):
            assert html.count(after) == 1, (name, "approved home/about layout content")
            html=html.replace(after,before,1)
    # Exact, scoped release-key and home-card changes; keep all other locks.
    if name in {"index.html", "contact.html", "data-visualization.html"}:
        version = 'src="assets/ai-assistant.js?v=20261221-content-sync"'
        assert html.count(version) == 1, (name, "industry edition assistant")
        html = html.replace(version, 'src="assets/ai-assistant.js?v=20261219-editorial-career"', 1)
    if name == "index.html":
        for old, new, count in (
            ("從市場與消費資料，整理門市營運改善方向。", "從市場與消費資料，分析藥妝產業及品牌。", 1),
            ('href="trend.html#cases">門市營運改善構想', 'href="trend.html#cases">看產業研究結論', 1),
            ('href="trend.html#proposal">門市營運改善提案', 'href="trend.html#proposal">看產業研究結論', 1),
        ):
            assert html.count(new) == count, (name, "industry edition copy")
            html = html.replace(new, old, count)
    if name == "index.html":
        work_stylesheet = '<link rel="stylesheet" href="assets/home-work-links.css?v=20261220">\n'
        assert html.count(work_stylesheet) == 1, (name, "selected work stylesheet")
        html = html.replace(work_stylesheet, "", 1)
        works = json.loads(Path(__file__).with_name("home_work_links_approved.json").read_text(encoding="utf-8"))
        for before, after in works:
            assert html.count(after) == 1 and before not in html, (name, "approved work link")
            html = html.replace(after, before, 1)
    if name == "trend.html":
        accepted = json.loads(Path(__file__).with_name("research_dedup_approved.json").read_text(encoding="utf-8"))
        for before, after in reversed(accepted):
            assert html.count(after) == 1, (name, "approved research deduplication")
            html = html.replace(after, before, 1)
    # Representation only: exact original source text/sequence still audited below.
    if name in {"index.html", "trend.html"}:
        page = "home" if name == "index.html" else "trend"
        if page == "trend":
            layout = '<link rel="stylesheet" href="assets/research-unified-layout.css?v=20261220">\n'
            assert html.count(layout) == 1, (name, "approved research layout stylesheet")
            html = html.replace(layout, "", 1)
            versioned = 'href="assets/quiet-reading.css?v=20261220-appendix-all-cases"'
            assert html.count(versioned) == 1, (name, "appendix stylesheet version")
            html = html.replace(versioned, 'href="assets/quiet-reading.css"', 1)
        for before, after in (
            (f'page-{page} page-desktop layout-preview"', f'page-{page} page-desktop layout-preview quiet-reading"'),
            ('assets/page-transitions.js?v=20261219-reading"', 'assets/page-transitions.js?v=20261219-quiet-reading"'),
            ('assets/mk-inspired.js' + ('' if page == "home" else '?v=20261219-reading') + '"',
             'assets/mk-inspired.js?v=20261219-quiet-reading"'),
            ('</head>', '<link rel="stylesheet" href="assets/quiet-reading.css">\n</head>'),
        ):
            assert html.count(after) == 1, (name, "quiet-reading assets")
            html = html.replace(after, before, 1)
        if page == "trend":
            asset = 'assets/regional-analysis.js?v=20261219-quiet-reading"'
            assert html.count(asset) == 1, (name, "quiet-reading chart asset")
            html = html.replace(asset, 'assets/regional-analysis.js?v=20261203-short-research"', 1)
            moves = json.loads(Path(__file__).with_name("quiet_reading_approved.json").read_text())
            for section, lead, old, anchor, previous in moves:
                assert html.count(lead) == 1 and html.count(anchor) == 1, (name, section, "approved lead")
                html = html.replace(lead, "", 1).replace(anchor, previous, 1)
            for i, title in enumerate(("既有作品集｜工作經歷與通路研究", "管理提案｜適用範圍與權責", "資料解讀與適用限制"), 1):
                tag = f"{i:02d}　{title}"
                pattern = (r'<div class="lp-source-note"><h3>' + re.escape(tag)
                           + r'</h3>((?:(?!</div>).)*)</div>')
                details = "<details open>" if i == 1 else "<details>"
                html, count = re.subn(pattern, lambda m: details + f"<summary>{tag}</summary>" + m[1] + "</details>", html, flags=re.S)
                assert count == 1, (name, "approved static source note", tag)
    # Reverse the approved reading-layout edits only, preserving earlier locks.
    for before, after in reversed(READING_LAYOUT.get(name, [])):
        assert html.count(after) == 1, (name, "approved reading layout fragment missing", after[:65])
        html = html.replace(after, before, 1)
    if name in {"index.html", "trend.html", "contact.html", "data-visualization.html"}:
        current = 'assets/ai-assistant.js?v=20261219-retire-resume"'
        previous = 'assets/ai-assistant.js?v=20261219-personal-portfolio"'
        assert html.count(current) == 1 and previous not in html
        html = html.replace(current, previous, 1)
    if name == "contact.html":
        p = RETIRED_RESUME
        assert html.count(p["intro_after"]) == 1 and p["intro_before"] not in html
        assert html.count(p["phone_marker"]) == 1 and p["card"] not in html
        html = html.replace(p["intro_after"], p["intro_before"], 1)
        html = html.replace(p["phone_marker"], p["card"] + p["phone_marker"], 1)
    # Normalize only the exact owner-approved portfolio copy and release keys.
    for change in reversed(PERSONAL_PORTFOLIO.get(name, [])):
        before, after = change["before"], change["after"]
        assert html.count(after) == 1 and before not in html, (name, "approved personal portfolio copy")
        html = html.replace(after, before, 1)
    if name == "contact.html":
        # Reverse only the approved portrait URL in the three exact elements;
        # retain the historical byte offsets and all unrelated content locks.
        portrait = "assets/portrait-contact-20261204.webp"
        previous_portrait = "assets/portrait-cafe-iphone17.webp"
        assert html.count(portrait) == 3 and previous_portrait not in html, (name, "approved portrait references")
        for fragment in (
            '<meta property="og:image" content="https://mystiqueduncan-beep.github.io/-/{portrait}">',
            '<link rel="preload" as="image" href="{portrait}" fetchpriority="high">',
            '<img decoding="async" fetchpriority="high" width="320" height="400" class="contact-portrait-photo" src="{portrait}" alt="黃博詩 (HUANG BO-SHIH)">',
        ):
            current = fragment.format(portrait=portrait)
            assert html.count(current) == 1, (name, "approved portrait markup")
            html = html.replace(current, fragment.format(portrait=previous_portrait), 1)
    if name == "trend.html":
        # Apply only exact citation/denomination changes authorized for the
        # equivalent Taiwan government releases, before historic hashes.
        for change in reversed(TAIWAN_PUBLIC_SOURCES):
            before, after = change["before"], change["after"]
            assert html.count(after) == 1 and before not in html, (name, "approved Taiwan public source")
            html = html.replace(after, before, 1)
    if name in {"index.html", "contact.html"}:
        current = 'assets/portfolio-polish.css?v=20261203-unified-research-pill"'
        previous = 'assets/portfolio-polish.css?v=20261120-unified-v3"'
        assert html.count(current) == 1 and previous not in html, (name, "research satin-sweep release key")
        html = html.replace(current, previous, 1)
    if name in {"index.html", "trend.html", "contact.html", "data-visualization.html"}:
        for asset, previous in (("css", "20261202-shared-clock"), ("js", "20261203-cross-section")):
            current = "20261218-assistant-style"
            new = f'assets/ai-assistant.{asset}?v={current}"'
            assert html.count(new) == 1, (name, "shared tools release key")
            html = html.replace(new, f'assets/ai-assistant.{asset}?v={previous}"', 1)
    if name == "index.html":
        # Validate both current font URLs against the live HTML, then restore
        # only their historical query payload so all old offsets still apply.
        pattern = r'(&display=swap&text=)[^"<>]*'
        historical = Path(__file__).with_name("historical_home_font_subset.txt").read_text().strip()
        assert html == subset_page(html), (name, "unapproved font subset change")
        html, count = re.subn(pattern, lambda m: m[1] + historical, html)
        assert count == 2, (name, "expected two homepage font subset URLs")
    if name == "trend.html":
        # Reverse only exact cache keys; keep the complete research content guard.
        for before, after in (
            ('assets/mk-inspired.css"', 'assets/mk-inspired.css?v=20261203-click-only"'),
            ('assets/research-editorial.css?v=20261125-connectors"', 'assets/research-editorial.css?v=20261203-click-only"'),
            ('assets/portfolio-polish.css?v=20261120-unified-v3"', 'assets/portfolio-polish.css?v=20261203-neutral-toc"'),
            ('assets/mk-inspired.js"', 'assets/mk-inspired.js?v=20261203-neutral-toc"'),
            ('assets/page-transitions.js?v=20261126-isolated-motion"', 'assets/page-transitions.js?v=20261203-static-five-forces"'),
            ('assets/regional-analysis.js?v=20261125-charts"', 'assets/regional-analysis.js?v=20261203-short-research"'),
        ):
            assert html.count(after) == 1 and before not in html, (name, "research asset version")
            html = html.replace(after, before, 1)
    for change in reversed(CONTENT_DEDUP.get(name, [])):
        old, new = change["before"], change["after"]
        assert html.count(new) == 1 and old not in html, (name, "approved content consolidation")
        html = html.replace(new, old, 1)
    for anchor, old in reversed(UNIFIED_NAVIGATION.get(name, [])):
        assert html.count(anchor) == 1 and old not in html, (name, "retired version switch")
        html = html.replace(anchor, old + anchor, 1)
    # Project 02 is an explicitly requested additive navigation entry.
    # Verify the exact new link and target, then reconstruct the original
    # homepage for all historical offset, text and content integrity checks.
    project_classes = {"index.html": "mag-btn mag-btn-primary",
                       "mobile.html": "btn-action-primary"}
    if name in project_classes:
        project_link = ('\n<a class="' + project_classes[name]
                        + ' home-action-pill home-action-pill--project" href="calculator.html">'
                        + '<span>損益分析專題 02</span></a>')
        assert html.count(project_link) == 1, (name, "Project 02 entry missing or changed")
        assert (Path(__file__).resolve().parents[1] / "calculator.html").is_file(), "Project 02 file missing"
        html = html.replace(project_link, "", 1)
    if name == "index.html":
        # Remove only the approved dashboard entry for historical comparisons.
        dashboard_link = ('\n<a class="home-action-pill home-action-pill--outline" href="dashboard.html">'
                          '<span>企業財報戰情室</span></a>')
        assert html.count(dashboard_link) == 1 and html.count('href="dashboard.html"') == 1, (name, "approved dashboard entry")
        assert (Path(__file__).resolve().parents[1] / "dashboard.html").is_file(), "Dashboard file missing"
        html = html.replace(dashboard_link, "", 1)
    # Exact cache-key-only release normalization; preserve the immutable
    # historical offsets, hashes, approved content and all subsequent checks.
    widget_pages = {"index.html", "mobile.html", "contact.html", "mobile-contact.html", "trend.html", "mobile-trend.html", "data-visualization.html"}
    if name in widget_pages:
        current = 'href="assets/ai-assistant.css?v=20261202-shared-clock"'
        previous = 'href="assets/ai-assistant.css?v=20261125-shared-bubble"'
        assert html.count(current) == 1 and previous not in html, (name, "reading widget CSS release key")
        html = html.replace(current, previous, 1)
        current = 'src="assets/ai-assistant.js?v=20261203-cross-section"'
        previous = 'src="assets/ai-assistant.js?v=20261125-shared-bubble"'
        assert html.count(current) == 1 and previous not in html, (name, "reading widget JS release key")
        html = html.replace(current, previous, 1)
    if name in widget_pages - {"data-visualization.html"}:
        current = 'src="assets/page-transitions.js?v=20261126-isolated-motion"'
        previous = 'src="assets/page-transitions.js?v=20261125-editorial"'
        assert html.count(current) == 1 and previous not in html, (name, "page transitions JS release key")
        html = html.replace(current, previous, 1)
    # Reverse only exact, user-approved editorial fragments; leave all original guards in force.
    for offset, old, new in reversed(EDITORIAL_PATCHES.get(name, [])):
        assert html[offset:offset+len(new)] == new, (name, offset, "unapproved editorial change")
        html = html[:offset] + old + html[offset+len(new):]
    # Reconstruct only the exact user-approved shortened contact card before
    # reversing color edits by ordinal. The complete historical content guard remains.
    if name in CONTACT_PATCHES:
        change=CONTACT_PATCHES[name]
        assert html.count(change["now"])==1,(name,"approved contact card missing or altered")
        html=html.replace(change["now"],change["old"],1)
    patches=dict(PATCHES.get(name, []))
    if not patches:
        return html
    ordinal=0
    def restore(match):
        nonlocal ordinal
        i=ordinal
        ordinal+=1
        region=match.group()
        if i not in patches:
            return region
        edits=patches.pop(i)
        if region.startswith("<"):
            split=region.index(">")+1
            prefix,body,suffix=region[:split],region[split:-8],region[-8:]
        else:
            prefix,body,suffix=region[:7],region[7:-1],region[-1:]
        for offset,current,previous in reversed(edits):
            assert body[offset:offset+len(current)]==current,(name,i,offset,"unapproved theme change")
            body=body[:offset]+previous+body[offset+len(current):]
        return prefix+body+suffix
    restored=REGIONS.sub(restore,html)
    assert not patches,(name,"missing approved style region")
    return restored

def restore_natural_bytes(name, raw):
    return restore_natural_html(name,raw.decode("utf-8")).encode("utf-8")
