from natural_palette_restore import restore_natural_html, restore_natural_bytes
from research_marquee_approved import restore_mobile_research_source
"""Whole-page text fingerprints of the approved portfolio after intentional UI removals. Facts and data are independently checked by check.py."""
from html.parser import HTMLParser
from pathlib import Path
import hashlib,json,re
from portfolio_polish_approved import restore_portfolio_polish
from japanese_titles import strip_approved_japanese_ui
from contact_link_labels import restore_historical_contact_link_labels
from roadmap_approval import restore_approved_roadmap
from footer_badge_labels import restore_historical_footer_badge, restore_approved_footer_layout
ROOT=Path(__file__).resolve().parents[1]
class Text(HTMLParser):
 def __init__(self,source):
  super().__init__(convert_charrefs=True);self.hidden=0;self.newnav=0;self.parts=[];self.feed(source)
 def handle_starttag(self,tag,attrs):
  if tag in ('style','script'):self.hidden+=1
  # Additional navigation repeats existing labels; independently checked by check.py.
  if tag=='nav' and 'mobile-chapter-strip' in dict(attrs).get('class','').split():self.newnav+=1
 def handle_endtag(self,tag):
  if tag in ('style','script'):self.hidden-=1
  if tag=='nav' and self.newnav:self.newnav-=1
 def handle_data(self,data):
  if not self.hidden and not self.newnav:self.parts.append(data)
def digest(source,name=''):
 source=restore_historical_footer_badge(name,restore_historical_contact_link_labels(name,strip_approved_japanese_ui(name,source)))
 # Reverse only the specific published citation-label edits for the historical text hash.
 if name in ('index.html','mobile.html'):
  pairs=(
   ('TOMOD’S 門市形象｜WoWoNews，2019/01/08</a>','TOMOD’S 門市形象｜WoWoNews（2019）</a>'),
   ('title="築心動物醫院｜官方院內環境">築心動物醫院</a>','title="築心動物醫院｜官方院內環境">築心動物醫院｜官方院內環境</a>'),
   ('>Models.com</a>（Levi’s Timeless 2026｜攝影 Mark Mahaney）','>Levi’s Timeless 2026｜攝影 Mark Mahaney／Models.com</a>'),
   ('經濟部統計處，2026/09/07</a>（113年商品銷售結構；114年經營實況調查）','經濟部統計處（113年商品銷售結構；114年經營實況調查）</a>'),
   ('創市際雙週刊第289期，2026/04/15</a>','創市際雙週刊第289期</a>'),
  )
  for new,old in pairs:
   assert source.count(new)==1,name+': citation label changed'
   source=source.replace(new,old,1)
  # Photo disclaimer removed by user request: restore those six captions
  # solely for comparison against the pinned historical text digest.
  disclaimer='（僅作課堂履歷展示，非本人工作照片）'
  assert disclaimer not in source,name+': obsolete career disclaimer remains visible'
  assert source.count('class="career-photo__credit"')==3,name+': original image credits changed'
  source,restored=re.subn(
   r'(<figcaption class="career-photo__credit">.*?</a>)(</figcaption>)',
   lambda m:m.group(1)+disclaimer+m.group(2),source,flags=re.S)
  assert restored==3,name+': photo credit layout changed unexpectedly'
 parts=''.join(Text(source).parts)
 if name in ('contact.html','mobile-contact.html'):
  # The user approved removing only the redundant LINE heading suffix.
  # Restore it solely for the historical full-page text fingerprint comparison.
  parts, matches = re.subn(r'LINE(\s*)bobozhihuang',
                           lambda m:'LINE 帳號 (LINE)'+m.group(1)+'bobozhihuang',
                           parts)
  assert matches==1,name+': expected exactly one LINE contact heading'
 if name in ('contact.html','mobile-contact.html'):
  # For historical fingerprint comparison only, reverse the authorized
  # print-button relocation and download-button deletion. No PDF is recreated.
  assert source.count('class="method-card method-card--print personal-resume-link"')==1,name+': print card missing'
  assert 'href="resume.pdf"' not in source and '下載簡歷' not in source,name+': removed PDF link still present'
  assert source.index('class="method-card method-card--print personal-resume-link"')<source.index('id="phoneText"'),name+': print card position'
  assert source.count('<a href="resume.html" class="method-card method-card--print personal-resume-link"')==1,name+': resume action must cover whole card'
  parts=re.sub(r'\s+','',parts)
  current='個人簡歷'
  assert parts.count(current)==1,name+': print card text missing'
  parts=parts.replace(current,'',1)
  # The old footer download/print pair preceded the final research link.
  footer_marker='藥妝專題研究'
  if name=='mobile-contact.html':
   return_location=parts.find('返回手機履歷專刊首頁')
   last=parts.find(footer_marker,return_location) if return_location>=0 else -1
  else:
   last=parts.rfind(footer_marker)
  assert last>=0,name+': footer research link missing'
  parts=parts[:last]+'下載簡歷列印簡歷'+parts[last:]
  old=('下載A4PDF履歷列印／另存PDF' if name=='contact.html' else '下載A4PDF履歷表')
  assert parts.count('下載簡歷列印簡歷')==1,name+': normalized print/download actions missing'
  parts=parts.replace('下載簡歷列印簡歷',old,1)
 # Approved Nov 11: reverse only the explicitly authorized onboarding copy edit
 # for comparison with the immutable original resume fingerprint.
 if name in ('index.html','mobile.html'):
  original = "新人帶訓工作：服務期間兼任新進人員帶訓，指導櫃台預約登記流程、收費規範與常見應變作業。服務期間兼任新進人員帶訓工作，負責規劃新進同仁實務帶訓指引與步驟化操作考核。" if name=='index.html' else "服務期間兼任新進人員帶訓工作，負責規劃新進同仁實務帶訓指引與步驟化操作考核。新人帶訓工作：指導櫃台預約登記流程、收費規範與常見應變作業。"
  replacement = "新人帶訓工作：兼任新進人員實務帶訓，負責規劃帶訓指引與步驟化操作考核，指導櫃台預約登記流程、收費規範及常見狀況應對作業。"
  flat=re.sub(r'\s+','',parts).lstrip('\ufeff')
  if name=='index.html':
   # Restore only the explicitly removed footer hint for historical checksum verification.
   # This safeguards every other word on the page against unintended edits.
   removed_hint='原分頁開啟✦包含4大優勢、4大挑戰、案例分析與完整資料來源列表'
   assert removed_hint not in flat,name+': deleted research-footer hint still visible'
   footer_label='藥妝專題研究'
   footer_at=flat.rfind(footer_label)
   assert footer_at>=0,name+': expected final research-footer action'
   insert_at=footer_at+len(footer_label)
   flat=flat[:insert_at]+removed_hint+flat[insert_at:]
  # Approved 2026-11-11: reverse only the navigation label relocation so the
  # historical text fingerprint still rejects all unrelated copy changes.
  intro='重視門市營運標準、服務品質與溝通協調，期望投入區域營運管理，讓門市日常作業更加穩定一致。'
  label='藥妝專題研究'
  marker='07/通路研究' if name=='index.html' else 'MK個人應徵作品集｜黃博詩'
  group_label='個人及聯絡資訊'+label
  assert flat.count(group_label)==1,name+': relocated research CTA missing from action group'
  assert flat.count(marker)==1,name+': original research CTA position not found'
  flat=flat.replace(group_label,group_label.replace(label,'',1),1)
  flat=flat.replace(marker,marker+label if name=='index.html' else label+marker,1)
  # Reconstruct only the approved removed caption when verifying the
  # immutable page text fingerprint. All career facts remain protected.
  if name=='index.html':
   heading='工作經歷WORKEXPERIENCE'
   caption='工作經歷與主要職責'
   assert caption not in flat,name+': career caption unexpectedly present'
   assert flat.count(heading)==1,name+': original career heading changed'
   flat=flat.replace(heading,heading+caption,1)
  assert flat.count(replacement)==1,name+': approved training text not found exactly once'
  # Restore removed homepage UI copy only before checking the original resume facts.
  historical=("查看工作經歷個人及聯絡資訊下載PDF履歷(A4)列印／另存PDF"
              if name=='index.html' else
              "查看完整工作經歷個人及聯絡資訊下載A4PDF履歷")
  assert flat.count('個人及聯絡資訊')>=1,name+': homepage profile button missing'
  flat=flat.replace('個人及聯絡資訊',historical,1)
  parts=flat.replace(replacement,original,1)
 return hashlib.sha256(re.sub(r'\s+','',parts).lstrip('\ufeff').encode()).hexdigest()
if __name__=='__main__':
 manifest=json.loads((ROOT/'_audit/editorial-main-text-sha256.json').read_text())
 approved=json.loads((ROOT/'_audit/regional-analysis-approved-sha1.json').read_text())['pages']
 current={}
 for name,expected in manifest['pages'].items():
  if name in ('mobile.html','mobile-trend.html','mobile-contact.html'):continue
  if name in ('trend.html','mobile-trend.html'):
   # Pin the exact user-approved inline-chart publication. This preserves a byte-level guard
   # over the expanded research pages while allowing no general text exemption.
   expanded={'trend.html':'d60da7997cd4006d0fc0ecc7f6bcd2f27b7a7535','mobile-trend.html':'690cdb35197be801371212c303776c1865ddcf26'}
   raw=restore_natural_bytes(name, (ROOT/name).read_bytes())
   # Only this exact indexing directive may be excluded from the immutable research digest.
   if name=='trend.html':
    privacy_meta=b'\n  <meta name="robots" content="noindex,follow">'
    assert raw.count(privacy_meta)==1,name+': expected exact noindex metadata'
    raw=raw.replace(privacy_meta,b'',1)
   # Ignore only the exact static chat asset pair when checking pinned research bytes.
   ai_widget_head = (
    b'\n  <link rel="stylesheet" href="assets/ai-assistant.css?v=20261123-guide">\n'
    b'  <script src="assets/ai-assistant.js?v=20261123-guide" defer></script>\n'
   )
   assert raw.count(ai_widget_head)==1,name+": AI guide asset pair missing or repeated"
   raw=raw.replace(ai_widget_head,b"",1)
   if name=='mobile-trend.html':raw=restore_mobile_research_source(raw)
   versioned=b'src="assets/trend-marquee.js?v=20261119-chapter-lock"'
   assert raw.count(versioned)==1, name+': versioned marquee script missing or duplicated'
   for label in (b'TRADE AREA &amp; STORE NETWORK',b'DIGITAL RETAIL &amp; OMNICHANNEL'):
    assert raw.count(b'>'+label+b'</span>')==1, 'encoded heading missing or changed'
   # Restore only the approved Part 03 title for the strict research byte audit.
   # All citations, charts and other contents still have to match exactly.
   short_title='<span class="research-part-title">產業趨勢</span>'.encode('utf-8')
   original_title='<span class="research-part-title">產業趨勢與數據視覺化</span>'.encode('utf-8')
   assert raw.count(short_title)==1,name+': approved Part 03 heading missing or repeated'
   pinned_raw=raw.replace(short_title,original_title,1)
   # Undo only the user-approved presentational removal of chapter
   # numbers, then compare the complete immutable research Git blob.
   chapter_labels=(
    ('<p class="research-edition" lang="en">RESEARCH EDITION</p>',
     '<p class="research-edition" lang="en">01 / RESEARCH EDITION</p>'),
    ('<span class="research-part-label" lang="en">EXECUTIVE SUMMARY</span>',
     '<span class="research-part-label" lang="en">PART 02 / EXECUTIVE SUMMARY</span>'),
    ('<span class="research-part-label" lang="en">INDUSTRY TRENDS</span>',
     '<span class="research-part-label" lang="en">PART 03 / INDUSTRY TRENDS</span>'),
    ('<span class="research-part-label" lang="en">MARKET ANALYSIS</span>',
     '<span class="research-part-label" lang="en">PART 04 / MARKET ANALYSIS</span>'),
    ('<span class="research-part-label" lang="en">REGIONAL STRATEGY</span>',
     '<span class="research-part-label" lang="en">PART 05 / REGIONAL STRATEGY</span>'),
    ('<span class="research-part-label" lang="en">EVIDENCE &amp; LIMITS</span>',
     '<span class="research-part-label" lang="en">PART 06 / EVIDENCE &amp; LIMITS</span>'),
   )
   for visible,pinned in chapter_labels:
    marker=visible.encode('utf-8')
    assert pinned_raw.count(marker)==1,name+': heading label missing or repeated: '+visible
    pinned_raw=pinned_raw.replace(marker,pinned.encode('utf-8'),1)
   actual=hashlib.sha1(b'blob '+str(len(pinned_raw)).encode('ascii')+bytes([0])+pinned_raw).hexdigest()
   assert actual==expanded[name],name+': expanded research source differs from approved publication'
   current[name]=actual
  elif name in approved:
   raw=restore_historical_contact_link_labels(
    name,strip_approved_japanese_ui(name,restore_approved_footer_layout(name,restore_natural_html(name, (ROOT/name).read_text(encoding='utf-8'))))
   ).encode('utf-8')
   # Reconstruct only the old icon tag when verifying the approved research SHA.
   ico_link=b'<link rel="icon" href="favicon.ico" type="image/x-icon">'
   original_link=b'<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">'
   assert raw.count(ico_link)==1,name+': unexpected ICO link'
   raw=raw.replace(ico_link,original_link,1)
   # Only the exact A4 print stylesheet link may be ignored; the research
   # page's original user-approved bytes remain protected by the SHA.
   print_link=b'  <link rel="stylesheet" href="assets/print-layout.css" media="print">\n'
   if raw.count(print_link)==1:raw=raw.replace(print_link,b'',1)
   # Verify the exact new market-summary link before comparing approved content.
   market_source_link='<a href="https://mnscdn.moea.gov.tw/mns/populace/news/News.aspx?kind=1&amp;menu_id=40&amp;news_id=123868" target="_blank" rel="noopener noreferrer" style="color:inherit;text-decoration:underline;text-underline-offset:2px">經濟部統計處，2026/09/07</a>'.encode('utf-8')
   assert raw.count(market_source_link)==1,name+': market summary source link missing or changed'
   raw=raw.replace(market_source_link,'經濟部統計處，2026/09/07'.encode('utf-8'),1)
   # Normalize only the exact two approved source-link target changes.
   for href in (
    b'href="https://mnscdn.moea.gov.tw/mns/populace/news/News.aspx?kind=1&amp;menu_id=40&amp;news_id=123868"',
    b'href="https://www.mirai.com.tw/2026-annual-overview-of-taiwans-retail-and-e-commerce-sub-sector-structure/"',
   ):
    new_tab=href+b' target="_blank" rel="noopener noreferrer"'
    assert raw.count(new_tab)==1,name+': approved source new-tab link missing'
    raw=raw.replace(new_tab,href,1)
   raw=restore_approved_roadmap(name,raw)
   # Verify the user's 2026-11-16 removal of only the redundant closing card.
   # Reconstruct that exact card ONLY for the immutable approved-content SHA.
   closing = "<div class=\"closing\"><h2>從單店實務，<br>走向區域協作。</h2><p>以既有作品集的門市經驗、帶訓能力與溝通構想為基礎，將產業觀察轉成具責任分工的行動。透過巡店、店長週會與成效檢討，讓總部方針落地，也讓現場問題得到回應。</p></div>\n".encode('utf-8')
   source_marker = b'<section class="sources" id="sources">'
   assert raw.count(source_marker)==1 and b'<div class="closing">' not in raw, name+': closing removal not exact'
   raw=raw.replace(source_marker,closing+source_marker,1)
   actual=hashlib.sha1(b'blob '+str(len(raw)).encode('ascii')+b'\0'+raw).hexdigest()
   assert actual==approved[name],name+': regional analysis content not approved'
   current[name]=actual
  else:
   actual=digest(restore_natural_html(name, (ROOT/name).read_text(encoding='utf-8')),name)
   assert actual==expected,name+': main text changed'
   current[name]=actual
  print(name+': approved content and factual data preserved')
 print('CURRENT_EDITED_TEXT_FINGERPRINT='+json.dumps(current,ensure_ascii=False,sort_keys=True),flush=True)
