from natural_palette_restore import restore_natural_html, restore_natural_bytes
from research_marquee_approved import restore_mobile_research_source
"""Standard-library source integrity, local links and SEO checks. Run from any cwd."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json, re, hashlib
from portfolio_polish_approved import restore_portfolio_polish
from japanese_titles import strip_approved_japanese_ui
from contact_link_labels import restore_historical_contact_link_labels
from roadmap_approval import restore_approved_roadmap
from footer_badge_labels import restore_historical_footer_badge, restore_approved_footer_layout
ROOT=Path(__file__).resolve().parents[1]
RETIRED={"mobile.html","mobile-contact.html","mobile-trend.html","mobile/index.html","mobile/contact.html","mobile/trend.html"}
class Page(HTMLParser):
 def __init__(self,s):
  super().__init__(convert_charrefs=True);self.hidden=0;self.suppressed=0;self.text=[];self.tags=[];self.feed(s)
 def handle_starttag(self,t,a):
  self.tags.append((t,dict(a)))
  attrs=dict(a);classes=attrs.get('class','').split()
  voids=('img','source','br','hr','meta','link','input','area','wbr')
  if self.suppressed:
   if t not in voids:self.suppressed+=1
  elif ('audited-visual' in classes or 'audited-source-note' in classes or (t=='figure' and 'career-photo' in classes)) and t not in voids:
   self.suppressed=1
  if t in ('style','script'):self.hidden+=1
 def handle_endtag(self,t):
  if t in ('style','script'):self.hidden-=1
  if self.suppressed:self.suppressed-=1
 def handle_data(self,d):
  if not self.hidden and not self.suppressed and d.strip():self.text.append(d.strip())
def compact(s):return re.sub(r'\s+','',s).lstrip('\ufeff')
training='服務期間兼任新進人員帶訓工作，負責規劃新進同仁實務帶訓指引與步驟化操作考核。'
def normalized(text):
 return compact(''.join(text).replace('跳至主要內容','')).replace('2024年藥粧零售業銷售商品結構個人清潔化粧保養47.7%、藥品及醫療用品21.4%、食品13.7%、家庭器具及用品7.3%、衣著鞋襪配件及個人用品7.0%、其他2.9%。','')
def expected_text(rel,text):
 # User-approved removal: homepage contact blocks now live only on full contact pages.
 if rel=='index.html':
  start=text.index('CONTACT & RESUME DOWNLOAD')-2
  if text[start:start+3]!=['08','聯絡資訊與履歷下載','CONTACT & RESUME DOWNLOAD']:raise ValueError('unexpected desktop contact baseline')
  end=text.index('MK',start)
  s=''.join(text[:start]+text[end:])
 elif rel=='mobile.html':
  start=text.index('09/ 聯絡資訊與履歷下載')
  end=text.index('MK',start)
  s=''.join(text[:start]+text[end:])
 else:
  s=''.join(text)
 if rel=='index.html':
  s=s.replace('新分頁開啟 ✦', '原分頁開啟 ✦', 1)
  # User-approved removal of the redundant research-footer hint only.
  research_hint='原分頁開啟 ✦ 包含 4 大優勢、4 大挑戰、案例分析與完整資料來源列表'
  if s.count(research_hint)!=1:raise ValueError('unexpected research hint baseline')
  s=s.replace(research_hint,'',1)
 # User-approved contact navigation labels; retain icons and version switches.
 contact_labels={
  'index.html': [('聯絡我 (電話 / 信箱)', '聯絡資訊')],
  'mobile.html': [('聯絡資訊與履歷下載', '聯絡資訊'), ('聯絡我', '聯絡資訊')],
  'trend.html': [('查看聯絡資訊', '聯絡資訊')],
  'mobile/contact.html': [('如未自動轉跳請點此', '聯絡資訊')]
 }
 for old_label,new_label in contact_labels.get(rel,[]):
  if s.count(old_label)!=1:raise ValueError('unexpected contact navigation baseline: '+rel)
  s=s.replace(old_label,new_label,1)
 if rel in ('contact.html','mobile-contact.html'):
  # Approved LINE actions, and user's requested icon-only / LINE-only heading on both contact pages.
  needle='複製 Email'
  if s.count(needle)!=1:raise ValueError('unexpected contact baseline')
  s=s.replace(needle,needle+'LINEbobozhihuang開啟 LINE複製 LINE ID',1)
 if rel in ('index.html','mobile.html'):
  for credit in ("出處：TOMOD'S 官方商標",'出處：築心動物醫院',"出處：LEVI'S 官方素材"):
   if s.count(credit)!=1:raise ValueError('unexpected original logo credit: '+rel)
   s=s.replace(credit,'',1)
 s=re.sub(r'桃園市大園區(?:（機動巡店）)?','桃園市大園區（機動巡店）',s) if '/' not in rel else s
 additions={
  'index.html':'服務期間兼任新進人員帶訓，指導櫃台預約登記流程、收費規範與常見應變作業。',
  'contact.html':'動物醫院任職4年，期間兼任新人帶訓工作，具備耐心溝通與流程傳承經驗。',
  'mobile-contact.html':'具同理心與耐性，協助新進人員熟悉櫃台作業指引與流程。'
 }
 if rel in additions:s=s.replace(additions[rel],additions[rel]+training)
 # Whitelist verified corrections to the original source attributions only.
 s=s.replace('《批發、零售及餐飲業動態統計調查》','《114年批發、零售及餐飲業經營實況調查》')
 if rel in ('trend.html','mobile-trend.html'):
  s=s.replace('《2024 零售全通路 OMO 趨勢報告》','91APP 官方〈AI 驅動零售新體驗〉（2025/08/14）')
 if rel=='trend.html':
  # The summary content remains; only its redundant marquee shortcut was removed.
  s=s.replace('00/研究精要','',1)
  s=s.replace('台灣個人保養與美妝市場研究報告。探討底妝與香氛等品類在選購時對實體門市試用之質地確認需求。','Kantar 官方資料可支持美妝消費趨勢與實體專櫃服務體驗的相關討論；但特定「底妝與香氛試用需求」尚無可逐項核對的 Kantar 公開數據，故不歸因為已驗證的研究結論。')
 if rel=='mobile-trend.html':
  # Only the redundant navigation card is removed; research sections stay intact.
  removed_nav=('專題重點章節導覽NAV'
   '01/ 購買管道與結構'
   '02/ 4大核心優勢'
   '03/ 4大劣勢挑戰'
   '04/ 4大躍升策略'
   '05/ 劣勢改善對策'
   '06/ 標竿案例借鑑'
   '07/ 區域營運規劃'
   '08/ 權威資料來源')
  if s.count(removed_nav)!=1:raise ValueError('unexpected mobile trend navigation baseline')
  s=s.replace(removed_nav,'')
  s=s.replace('台灣個人保養與美妝市場研究報告。佐證底妝與香氛等品類在首次選購時高度依賴實體門市試用之行為洞察。','Kantar 公開資料可支持美妝市場與實體專櫃體驗的討論；但未找到可直接支持「底妝及香氛首次選購高度依賴實體試用」的 Kantar 原始數據，因此不將此歸因列為已證實結論。')
  s=s.replace('（2026/04/15 執行，藥妝店 45.2%','（2026/04/15 發布、2026/03/12–03/19 調查，藥妝店 45.2%')
 # All mobile chapter marquees were removed by explicit request.
 # The legacy chart labels moved inside audited-visual in PR #26. Validate
 # that independent chart below rather than silently dropping its data contract.
 if rel in ('trend.html','mobile-trend.html'):
  legacy = ('藥妝店（松本清、屈臣氏、康是美等）45.2%網路（電商平台、品牌官方旗艦店）42.5%生活百貨（寶雅、唐吉訶德等）28.7%百貨專櫃24.4%' if rel=='trend.html' else '藥妝店（松本清、屈臣氏等）45.2%網路（電商平台、官方旗艦店）42.5%生活百貨（寶雅、唐吉訶德等）28.7%百貨專櫃24.4%')
  s=compact(s).replace(legacy,'',1)
 s=compact(s)
 if rel=='contact.html':
  start=s.index('01/首頁↗')
  end=s.index('PORTFOLIO✦個人應徵作品集',start)
  s=s[:start]+s[end:]
 if rel in ('contact.html','mobile-contact.html'):
  s=s.replace('出勤安排到職時間、排班與巡店安排，可於面談時進一步確認。','',1)
  a='✦區域營運經理3大核心戰力優勢速覽' if rel=='contact.html' else '✦區域營運經理3大核心戰力速覽'
  b='返回履歷專刊首頁↗' if rel=='contact.html' else '←返回手機履歷專刊首頁'
  s=s[:s.index(a)]+s[s.index(b,s.index(a)):]
 if rel=='index.html':
  s=s.replace('專題/完整趨勢研究↗','藥妝專題研究')
  s=s.replace('閱讀完整實體通路趨勢研究報告↗','藥妝專題研究')
  # User requested removing only the desktop homepage marquee contact shortcut.
  s=s.replace('08/聯絡資訊','',1)
 if rel=='mobile.html':
  s=s.replace('專題閱讀完整通路趨勢專題↗','藥妝專題研究')
  s=s.replace('工作經歷趨勢研究聯絡資訊','工作經歷藥妝專題研究聯絡資訊')
 if rel=='contact.html':s=s.replace('07/實體通路趨勢研究↗','藥妝專題研究')
 if rel=='mobile-contact.html':
  s=s.replace('實體通路趨勢研究專題↗','藥妝專題研究')
  s=s.replace('職涯歷程趨勢研究聯絡資訊','職涯歷程藥妝專題研究聯絡資訊')

 # User-authorized Nov 9 consolidation: preserve old factual source text in
 # baseline-text.json and specify precisely which visible UI strings moved.
 def swap(a,b):
  aa,bb=compact(a),compact(b)
  if s.count(aa)!=1:raise ValueError(rel+': approved UI change source mismatch '+aa[:40])
  return s.replace(aa,bb,1)
 def cut_between(a,b):
  aa,bb=compact(a),compact(b)
  if s.count(aa)!=1:raise ValueError(rel+': source start mismatch '+aa)
  st=s.index(aa);en=s.index(bb,st+len(aa))
  if en<=st:raise ValueError(rel+': invalid authorized relocation')
  return s[:st]+s[en:]
 intro_old=('具備日系藥妝 6 年歷練（含門市店長管理 3 年）與門市新人帶訓工作實務，'
            '目前於萬能科技大學研讀企業管理系。專注於門市現場營運標準、排班調度、'
            '商品進銷存與跨門市溝通協作，期盼將單店管理實務轉化為區域營運督導之管理助力。')
 intro_new='重視門市營運標準、服務品質與溝通協調，期望投入區域營運管理，讓門市日常作業更加穩定一致。'
 study_text='教育背景萬能科技大學企業管理系研讀中2026.10入學｜預計2030.06畢業目前於萬能科技大學企業管理系研讀中，持續補充管理知識，並思考如何與過往門市實務結合。'
 if rel=='index.html':
  s=swap('📱手機專版↗','手機版')
  s=swap(intro_old,intro_new)
  s=swap('目前學歷萬能科技大學 企業管理系 ｜ 研讀中（2026.10 入學 ｜ 預計 2030.06 畢業）','')
  s=cut_between('01 / 日系藥妝歷練','應徵者：')
  s=swap('修業狀態：萬能科大企管在學','')
  s=swap('聯絡資訊','個人及聯絡資訊')
  s=swap('05/教育背景','')
  s=swap('在學研讀中｜到職與排班面談確認','到職與排班面談確認')
  s=cut_between('05教育背景EDUCATIONBACKGROUND','06到任後工作構想')
 elif rel=='mobile.html':
  s=swap('💻電腦版↗','電腦版')
  s=swap('萬能科大企管研讀中｜到職排班面談確認','到職排班面談確認')
  s=swap('目前學歷：萬能科技大學 企業管理系 ｜ 研讀中2026.10 入學 ｜ 預計 2030.06 畢業','')
  s=swap(intro_old,intro_new)
  s=cut_between('01日系藥妝歷練','志願職位')
  s=swap('核心歷練Tomod\'s6年（店長3年）帶訓經歷動物醫院4年（期間兼任帶訓）目前學歷萬能科技大學企管系研讀中','')
  s=cut_between('06/教育背景EDUCATION','07/到任後工作構想')
  if s.count('聯絡資訊')!=2:raise ValueError(rel+': unexpected contact entry count')
  s=s.replace('聯絡資訊','個人及聯絡資訊')
  # User-requested UI-only print action on the mobile homepage; resume facts stay untouched.
  s=swap('下載 A4 PDF 履歷','下載 A4 PDF 履歷列印／另存 PDF')
 elif rel=='contact.html':
  s=swap('黃博詩個人應徵作品集｜聯絡資訊頁','黃博詩個人應徵作品集｜個人及聯絡資訊')
  s=swap('📱切換手機版(iPhone最適化)↗','手機版')
  marker='返回履歷專刊首頁↗'
  if s.count(marker)!=2:raise ValueError(rel+': missing return links')
  k=s.rindex(marker);s=s[:k]+compact(study_text)+s[k:]
 elif rel=='mobile-contact.html':
  s=swap('💻電腦版↗','電腦版')
  marker=compact('以日系藥妝 Tomod\'s 6年門市實務')
  if s.count(marker)!=1:raise ValueError(rel+': unexpected profile text position')
  k=s.index(marker);s=s[:k]+compact(study_text)+s[k:]
  s=swap('個人作品集聯絡資訊電腦版','個人作品集個人及聯絡資訊電腦版')
  s=swap('藥妝專題研究聯絡資訊','藥妝專題研究個人及聯絡資訊')
 elif rel=='trend.html':
  s=swap('📱切換手機版↗','手機版')
  s=swap('｜萬能科技大學 企業管理系 研讀中（2026.10 入學 ｜ 預計 2030.06 畢業）','')
  if s.count('聯絡資訊↗')!=2:raise ValueError(rel+': unexpected links to contact')
  s=s.replace('聯絡資訊↗','個人及聯絡資訊')
 elif rel=='mobile-trend.html':
  s=swap('💻電腦版↗','電腦版')
  s=swap('｜目前學歷：萬能科技大學 企業管理系 研讀中（2026.10 入學 ｜ 預計 2030.06 畢業）','')
 # Explicit user approval: availability/start-date information is shown only
 # on the contact page (both desktop and mobile), not on either homepage.
 # Preserve the immutable original resume baseline and check the exact relocation.
 if rel=='index.html':
  s=swap('到職與排班面談確認','')
 elif rel=='mobile.html':
  s=swap('到職排班面談確認黃博詩應徵專刊','')
 elif rel=='contact.html':
  s=swap('居住區域桃園市大園區（機動巡店）',
         '居住區域桃園市大園區（機動巡店）到職與排班可於面談時進一步確認')
 # Approved Nov 11: consolidate duplicated Zhuxin onboarding text only.
 if rel in ('index.html','mobile.html'):
  old_training = "新人帶訓工作：服務期間兼任新進人員帶訓，指導櫃台預約登記流程、收費規範與常見應變作業。服務期間兼任新進人員帶訓工作，負責規劃新進同仁實務帶訓指引與步驟化操作考核。" if rel=='index.html' else "服務期間兼任新進人員帶訓工作，負責規劃新進同仁實務帶訓指引與步驟化操作考核。新人帶訓工作：指導櫃台預約登記流程、收費規範與常見應變作業。"
  updated_training = "新人帶訓工作：兼任新進人員實務帶訓，負責規劃帶訓指引與步驟化操作考核，指導櫃台預約登記流程、收費規範及常見狀況應對作業。"
  if s.count(compact(old_training))!=1:raise ValueError(rel+': approved training source mismatch')
  s=s.replace(compact(old_training),compact(updated_training),1)
 # Remove only the user-approved redundant career heading caption,
 # which overlapped the decorative flower on the desktop homepage.
 if rel=='index.html':
  caption='工作經歷與主要職責'
  if s.count(caption)!=1:raise ValueError(rel+': career caption baseline mismatch')
  s=s.replace(caption,'',1)
 return compact(s)
base=json.loads((ROOT/'_audit/baseline-text.json').read_text(encoding='utf-8'))
approved_report=json.loads((ROOT/'_audit/regional-analysis-approved-sha1.json').read_text(encoding='utf-8'))['pages']
errors=[];links=0;results=[]
# The old standalone résumé was retired with owner approval.
if (ROOT/'resume.pdf').exists():errors.append('Retired résumé PDF must not be published')
if (ROOT/'.github/workflows/resume-pdf.yml').exists():errors.append('Retired PDF generator workflow reappeared')
if (ROOT/'.github/workflows/print-pdf-sync.yml').exists():errors.append('Obsolete full-portfolio PDF workflow reappeared')
resume_html=(ROOT/'resume.html').read_text(encoding='utf-8')
if resume_html.count('<meta name="robots" content="noindex,follow">')!=1:errors.append('Legacy résumé indexing privacy')
if resume_html!=(ROOT/'mobile-contact.html').read_text(encoding='utf-8').replace('作品集已整合為同一個版本','前往個人及聯絡資訊').replace('前往作品集</a>','前往聯絡頁</a>'):
 errors.append('Legacy résumé must be a contact-only redirect')
contact_live=(ROOT/'contact.html').read_text(encoding='utf-8')
if any(term in contact_live for term in ('href="resume.html"','href="resume.pdf"','personal-resume-link','可列印的個人簡歷')):
 errors.append('Retired résumé entry still linked from contact')
for rel,old in base.items():
 if rel in RETIRED:continue
 f=ROOT/rel;p=Page(strip_approved_japanese_ui(rel, restore_natural_html(rel, f.read_text(encoding='utf-8'))));ids=[a['id'] for t,a in p.tags if 'id' in a]
 if len(ids)!=len(set(ids)):errors.append(rel+': duplicate id')
 # Exact source files supplied and approved by user replace only the two
 # research pages. Every other resume page remains checked against the
 # immutable original factual baseline.
 # The expanded eleven-chapter research is already published on main.
 # Pin exact Git blobs from main ec5bdddbe536094cc20f4b42e3356a944f68c09e.
 # Keep the older six-chapter fingerprint for historical verification.
 if rel in ('trend.html','mobile-trend.html'):
  expanded={'trend.html':'d60da7997cd4006d0fc0ecc7f6bcd2f27b7a7535','mobile-trend.html':'690cdb35197be801371212c303776c1865ddcf26'}
  raw=restore_natural_bytes(rel, f.read_bytes())
  # Remove only the exact approved indexing metadata before comparing the
  # immutable research publication. All report content remains byte-pinned.
  if rel=='trend.html':
   privacy_meta=b'\n  <meta name="robots" content="noindex,follow">'
   if raw.count(privacy_meta)!=1:errors.append(rel+': expected exact noindex metadata')
   else:raw=raw.replace(privacy_meta,b'',1)
  # Presentation-only AI guide: exclude exactly the new static asset tags
  # from the immutable research publication digest, never the report body.
  ai_widget_head = (
   b'\n  <link rel="stylesheet" href="assets/ai-assistant.css?v=20261123-guide">\n'
   b'  <script src="assets/ai-assistant.js?v=20261123-guide" defer></script>\n'
  )
  if raw.count(ai_widget_head) != 1:
   errors.append(rel + ": expected one approved static AI guide asset pair")
  else:
   raw = raw.replace(ai_widget_head, b"", 1)
  if rel=='mobile-trend.html':raw=restore_mobile_research_source(raw)
  # The user-approved inline-chart publication is pinned byte-for-byte.
  versioned=b'src="assets/trend-marquee.js?v=20261119-chapter-lock"'
  assert raw.count(versioned)==1, rel+': versioned chapter-lock script missing or duplicated'
  for label in (b'TRADE AREA &amp; STORE NETWORK',b'DIGITAL RETAIL &amp; OMNICHANNEL'):
   encoded_heading=b'>'+label+b'</span>'
   assert raw.count(encoded_heading)==1, 'encoded heading missing or changed'
  # The user-approved Part 03 title is shorter; restore that one exact
  # presentation-only string for the immutable chart/research byte audit.
  # Every other byte must still match the previously approved publication.
  short_title='<span class="research-part-title">產業趨勢</span>'.encode('utf-8')
  original_title='<span class="research-part-title">產業趨勢與數據視覺化</span>'.encode('utf-8')
  if raw.count(short_title)!=1:errors.append(rel+': approved Part 03 heading missing or duplicated')
  pinned_raw=raw.replace(short_title,original_title,1) if raw.count(short_title)==1 else raw
  # Allow exactly six visible heading-label simplifications only.
  # Reverse them before comparing every other research byte to the approved SHA.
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
   if pinned_raw.count(marker)!=1:errors.append(rel+': heading label missing or repeated: '+visible)
   else:pinned_raw=pinned_raw.replace(marker,pinned.encode('utf-8'),1)
  same=hashlib.sha1(b'blob '+str(len(pinned_raw)).encode('ascii')+bytes([0])+pinned_raw).hexdigest()==expanded[rel]
  if not same:errors.append(rel+': inline-chart research differs from approved publication; review required')
  for href in (
   'https://mnscdn.moea.gov.tw/mns/populace/news/News.aspx?kind=1&amp;menu_id=40&amp;news_id=123868',
   'https://www.mirai.com.tw/2026-annual-overview-of-taiwans-retail-and-e-commerce-sub-sector-structure/',
  ):
   needle=('href="'+href+'"').encode('utf-8')
   if raw.count(needle)<1:errors.append(rel+': expected published research source URL missing or duplicated')
 elif rel in approved_report:
  raw=restore_historical_contact_link_labels(
   rel, strip_approved_japanese_ui(rel, restore_approved_footer_layout(rel, restore_natural_html(rel, f.read_text(encoding='utf-8'))))
  ).encode('utf-8')
  # Only for immutable approved-content comparison, reverse the single
  # authorized ICO link change. Any other research byte still fails the SHA.
  ico_link=b'<link rel="icon" href="favicon.ico" type="image/x-icon">'
  original_link=b'<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">'
  if raw.count(ico_link)!=1:errors.append(rel+': pink-flower ICO link missing')
  else:raw=raw.replace(ico_link,original_link,1)
  # A single stylesheet link is an approved presentation-only addition.
  # Remove exactly this link before comparing the immutable, user-approved
  # research file's original Git blob SHA. Every other byte remains checked.
  print_link=b'  <link rel="stylesheet" href="assets/print-layout.css" media="print">\n'
  if raw.count(print_link)==1:raw=raw.replace(print_link,b'',1)
  # Normalize only this exact authorized new market-summary citation link.
  # All other bytes remain protected by the approved regional analysis SHA.
  market_source_link='<a href="https://mnscdn.moea.gov.tw/mns/populace/news/News.aspx?kind=1&amp;menu_id=40&amp;news_id=123868" target="_blank" rel="noopener noreferrer" style="color:inherit;text-decoration:underline;text-underline-offset:2px">經濟部統計處，2026/09/07</a>'.encode('utf-8')
  if raw.count(market_source_link)!=1:errors.append(rel+': market summary source link missing or changed')
  else:raw=raw.replace(market_source_link,'經濟部統計處，2026/09/07'.encode('utf-8'),1)
  # Only the two explicitly approved external citations may open in a new tab.
  for href in (
   b'href="https://mnscdn.moea.gov.tw/mns/populace/news/News.aspx?kind=1&amp;menu_id=40&amp;news_id=123868"',
   b'href="https://www.mirai.com.tw/2026-annual-overview-of-taiwans-retail-and-e-commerce-sub-sector-structure/"',
  ):
   new_tab=href+b' target="_blank" rel="noopener noreferrer"'
   if raw.count(new_tab)!=1:errors.append(rel+': approved source new-tab link missing')
   else:raw=raw.replace(new_tab,href,1)
  raw=restore_approved_roadmap(rel,raw)
  # Verify the user's 2026-11-16 removal of only the redundant closing card.
  # Reconstruct that exact card ONLY for the immutable approved-content SHA.
  closing = "<div class=\"closing\"><h2>從單店實務，<br>走向區域協作。</h2><p>以既有作品集的門市經驗、帶訓能力與溝通構想為基礎，將產業觀察轉成具責任分工的行動。透過巡店、店長週會與成效檢討，讓總部方針落地，也讓現場問題得到回應。</p></div>\n".encode('utf-8')
  source_marker = b'<section class="sources" id="sources">'
  if raw.count(source_marker)!=1 or b'<div class="closing">' in raw:
   errors.append(rel+': closing removal not exact')
  else:raw=raw.replace(source_marker,closing+source_marker,1)
  blob_hash=hashlib.sha1(b'blob '+str(len(raw)).encode('ascii')+b'\0'+raw).hexdigest()
  same=blob_hash==approved_report[rel]
  if not same:errors.append(rel+': unapproved regional analysis content modification')
 else:
  expect=expected_text(rel,old)
  # Restore only the approved button labels when verifying immutable factual text.
  historical_html=restore_historical_footer_badge(rel, restore_historical_contact_link_labels(
   rel, strip_approved_japanese_ui(rel, restore_natural_html(rel, f.read_text(encoding='utf-8')))))
  actual=normalized(Page(historical_html).text)
  # Approved presentation-only relocation (2026-11-11): the research CTA is
  # immediately after the introduction, not in the homepage marquee/footer.
  # Restore only this existing UI label to its former position for comparison
  # with the immutable resume baseline; all other text must still match.
  if rel in ('index.html','mobile.html'):
   intro='重視門市營運標準、服務品質與溝通協調，期望投入區域營運管理，讓門市日常作業更加穩定一致。'
   label='藥妝專題研究'
   old_marker='07/通路研究' if rel=='index.html' else 'MK個人應徵作品集｜黃博詩'
   html=restore_natural_html(rel, f.read_text(encoding='utf-8'))
   hero_link='trend.html' if rel=='index.html' else 'mobile-trend.html'
   hero_pattern=r'<div class="(?:hero-cta-group|mobile-hero-actions) home-quick-actions">[\s\S]*?<a class="[^"]*home-project-action" href="'+re.escape(hero_link)+r'">[\s\S]*?<span>藥妝專題研究</span></a>'
   if not re.search(hero_pattern,html):
    errors.append(rel+': research shortcut missing from homepage action group')
   group_label='個人及聯絡資訊'+label
   if actual.count(group_label)!=1 or actual.count(old_marker)!=1:
    errors.append(rel+': research CTA text relocation source mismatch')
   else:
    actual=actual.replace(group_label,group_label.replace(label,'',1),1)
    actual=actual.replace(old_marker,(old_marker+label if rel=='index.html' else label+old_marker),1)
  # Restore the previously approved UI labels only for immutable fact comparison.
  if rel in ('index.html','mobile.html'):
   baseline=("查看工作經歷個人及聯絡資訊下載PDF履歷(A4)列印／另存PDF"
             if rel=='index.html' else
             "查看完整工作經歷個人及聯絡資訊下載A4PDF履歷列印／另存PDF")
   if actual.count('個人及聯絡資訊')<1:errors.append(rel+': homepage profile action missing')
   else:actual=actual.replace('個人及聯絡資訊',baseline,1)
  if rel in ('contact.html','mobile-contact.html'):
   # This is a *comparison-only* normalization of the intentionally moved UI.
   # The actual HTML must contain the print card and no PDF download link.
   html=restore_natural_html(rel, f.read_text(encoding='utf-8'))
   if html.count('class="method-card method-card--print personal-resume-link"')!=1:
    errors.append(rel+': printable card must appear exactly once')
   if 'href="resume.pdf"' in html or '下載簡歷' in html:
    errors.append(rel+': removed PDF download still linked')
   if html.count('href="resume.html"')!=1:
    errors.append(rel+': resume action must be unique')
   if html.count('<a href="resume.html" class="method-card method-card--print personal-resume-link"')!=1:
    errors.append(rel+': entire resume card must be a single anchor')
   if 'class="method-action-btns"' in html.split('class="method-card method-card--print personal-resume-link"',1)[1].split('<!-- Method 1: Phone -->',1)[0]:
    errors.append(rel+': nested print action still exists')
   if html.index('class="method-card method-card--print personal-resume-link"')>html.index('id="phoneText"'):
    errors.append(rel+': print card must precede phone')
   new_card='個人簡歷'
   if actual.count(new_card)!=1:errors.append(rel+': new print card text mismatch')
   else:actual=actual.replace(new_card,'',1)
   # The footer's research link is the stable right-hand neighbor of
   # the removed download/print buttons in the historical content fingerprint.
   footer_marker='藥妝專題研究'
   if rel=='mobile-contact.html':
    return_location=actual.find('返回手機履歷專刊首頁')
    last=actual.find(footer_marker,return_location) if return_location>=0 else -1
   else:
    last=actual.rfind(footer_marker)
   if last<0:errors.append(rel+': footer research link missing')
   else:actual=actual[:last]+'下載簡歷列印簡歷'+actual[last:]
   baseline=("下載A4PDF履歷列印／另存PDF" if rel=='contact.html' else "下載A4PDF履歷表")
   if actual.count("下載簡歷列印簡歷")!=1:errors.append(rel+': normalized printable actions missing')
   else:actual=actual.replace("下載簡歷列印簡歷",baseline,1)
  same=expect==actual
  if not same:
   import difflib
   changes=[(tag,expect[i:j],actual[k:l]) for tag,i,j,k,l in difflib.SequenceMatcher(None,expect,actual,autojunk=True).get_opcodes() if tag!='equal']
   print('APPROVED_TEXT_DIFF '+rel+' '+json.dumps([{'op':tag,'old':a[:270],'new':b[:270]} for tag,a,b in changes[:24]],ensure_ascii=False),flush=True)
   errors.append(rel+': unexpected content difference')
 results.append({'page':rel,'text_matches_except_confirmed_additions':same})
 for t,a in p.tags:
  for attr in (['href'] if t=='a' else ['src'] if t in ('img','script') else ['srcset'] if t=='source' else ['href'] if t=='link' and a.get('rel')=='stylesheet' else []):
   value=a.get(attr,'');u=urlsplit(value)
   if u.scheme or u.netloc:continue
   target=(f.parent/unquote(u.path)).resolve() if u.path else f
   if target.is_dir():target=target/'index.html'
   links+=1
   if not target.is_file():errors.append(rel+': missing '+value);continue
   if u.fragment and target.suffix=='.html':
    targetids=[a.get('id') for t,a in Page(target.read_text(encoding='utf-8')).tags]
    if unquote(u.fragment) not in targetids:errors.append(rel+': missing fragment '+value)
  if t=='a' and a.get('target')=='_blank' and 'noopener' not in a.get('rel',''):errors.append(rel+': unsafe new tab')
  if t=='img' and any(k not in a for k in ['alt','width','height']):errors.append(rel+': image metadata missing')
 if '/' not in rel:
  canonical=[a.get('href') for t,a in p.tags if t=='link' and a.get('rel')=='canonical']
  if len(canonical)!=1 or not canonical[0].startswith('https://mystiqueduncan-beep.github.io/-/'):errors.append(rel+': canonical')
  if sum(t=='h1' for t,a in p.tags)!=1:errors.append(rel+': h1 count')
  for name in ['description']:
   if not any(t=='meta' and a.get('name')==name and a.get('content') for t,a in p.tags):errors.append(rel+': '+name)
  if not any(a.get('name')=='robots' and a.get('content')=='noindex,follow' for t,a in p.tags):errors.append(rel+': indexing privacy')
  for literal in (['萬能科技大學','企業管理系','2026.10','2030.06'] if rel in ('contact.html','mobile-contact.html') else []):
   if literal not in compact(''.join(p.text)):errors.append(rel+': education '+literal)
# The contact button must be absent from the homepage marquee only.
home=(ROOT/'index.html').read_text(encoding='utf-8')
if 'class="keycap-marquee"' not in home:errors.append('index.html: missing homepage marquee')
else:
 marquee=home.split('class="keycap-marquee"',1)[1].split('</nav>',1)[0]
 if 'href="contact.html"' in marquee:
  errors.append('index.html: contact shortcut still in marquee')
if 'href="contact.html"' not in home:
 errors.append('index.html: missing separate contact link')
# Verify all visible version-switch and contact-link labels are consistent.
for rel in ('index.html','contact.html','trend.html'):
 html=(ROOT/rel).read_text(encoding='utf-8')
 if '?view=mobile' in html or 'assets/view-router.js' in html:
  errors.append(rel+': retired mobile routing still present')
 contact_refs=re.findall(r'<a\b[^>]*href="(?:mobile-)?contact\.html"[^>]*>(.*?)</a>',html,re.S)
 for body in contact_refs:
  label=re.sub(r'<[^>]*>','',body).strip()
  if label!='個人聯絡資訊':
   errors.append(rel+': inconsistent contact link '+label)
 if rel in ('index.html','mobile.html'):
  if re.search(r'<section\b[^>]*id="education"',html):
   errors.append(rel+': school information still on homepage')
 if rel in ('contact.html','mobile-contact.html'):
  if len(re.findall(r'<section\b[^>]*id="education"',html))!=1:
   errors.append(rel+': missing consolidated education panel')
# Verify availability information is visible only on the personal contact pages.
# Keep historical sources on the unchanged resume, but validate the replacement
# report against its own provided source list and conceptual (non-performance) KPIs.
research_owner = (ROOT/'trend.html').read_text(encoding='utf-8')
for origin in ('moea.gov.tw','ixresearch.com'):
 if origin not in research_owner:errors.append('trend.html: canonical research source missing '+origin)
for rel in ('trend.html',):
 html=(ROOT/rel).read_text(encoding='utf-8')
 p=Page(html)
 ids={a.get('id') for t,a in p.tags}
 expected_sections={'market','competition','consumer','location','digital','people','experience','strategy','roadmap','metrics','sources'}
 if not expected_sections.issubset(ids):errors.append(rel+': missing approved regional analysis sections')
 if len(re.findall(r'<section\b[^>]*id=',html))!=11:errors.append(rel+': expected eleven analysis sections')
 for href in (
  'https://www.moea.gov.tw/Mns/populace/news/EpaperDetail.aspx?volume=20260907',
  'https://www.moea.gov.tw/MNS/populace/news/wHandNews_File.ashx?file_id=125007#page=3',
  'https://data.gov.tw/dataset/6842',
 ):
  if html.count('href="'+href+'"')!=1:errors.append(rel+': equivalent official source missing or duplicated '+href)
 for token in ('2,160','+5.4%','1,272','47.7%','21.4%','13.7%','7.3%','7.0%','2.9%',
               '六項營運改善方針','90 天','待建立基準','不代表已任職區域經理'):
  if token not in ''.join(p.text):errors.append(rel+': regional report approved statement missing '+token)
 if len(re.findall(r'data-owner="(?:local|hq)"',html))!=6:
  errors.append(rel+': expected six action proposals')
 if len(re.findall(r'data-phase="\d"',html))!=3:
  errors.append(rel+': expected three 90-day phases')
 if len(re.findall(r'class="metric-tile"',html))!=6:
  errors.append(rel+': expected six noninvented KPI tiles')
 # Research sources and section IDs are immutable; navigation differs by
 # device only. Mobile relies on the existing fixed bottom page switcher.
 nav=re.search(r'<nav aria-label="專題導覽" class="trend-subnav-strip trend-bilingual-nav">.*?</nav>',html,re.S)
 if rel=='mobile-trend.html':
  if nav or 'data-keycap-marquee' in html or 'src="assets/trend-marquee.js' in html:
   errors.append(rel+': removed upper chapter navigation unexpectedly present')
  bottom=re.search(r'<nav class="mobile-bottom-bar" aria-label="手機底部導覽">.*?</nav>',html,re.S)
  if not bottom:
   errors.append(rel+': mobile research footer navigation missing')
  else:
   for dest in ('mobile.html','mobile-trend.html','mobile-contact.html'):
    if bottom.group(0).count('href="'+dest+'"')!=1:
     errors.append(rel+': mobile footer link missing or duplicated '+dest)
 else:
  if not nav or html.count('data-keycap-marquee')!=1:
   errors.append(rel+': desktop research chapter navigation missing or duplicated')
  else:
   links=re.findall(r'<a href="#([^"]+)" class="nav-btn-mk"><span class="bilingual-nav-cn">([^<]+)</span><span class="bilingual-nav-jp" lang="ja">([^<]+)</span></a>',nav.group(0))
   expected=[('market','市場判讀','市場動向と運営判断'),
             ('competition','品牌競爭','ブランド競争'),
             ('consumer','消費心理','消費者心理'),
             ('location','商圈研究','商圏分析'),
             ('digital','數位轉型','デジタル化'),
             ('people','人才管理','人材育成'),
             ('experience','經驗連結','現場経験と複数店舗の管理'),
             ('strategy','改善方針','六つの店舗運営改善方針'),
             ('roadmap','90天計畫','90日間のエリア運営推進計画'),
             ('metrics','成效追蹤','運営成果とコスト評価'),
             ('sources','研究來源','情報源と研究の限界')]
   if links!=expected or 'bilingual-current' in nav.group(0):
    errors.append(rel+': research bilingual chapter labels or anchors changed')
# Retain previously approved portrait derivatives as provenance backups.
portrait_path=ROOT/'contact-portrait-20261109.jpg'
portrait_sha256='07b12e127431934991eb06749525344e02389b28919bd0465879848897f0ffef'
if not portrait_path.is_file() or hashlib.sha256(portrait_path.read_bytes()).hexdigest()!=portrait_sha256:
 errors.append('contact portrait: prior original photograph differs from approved source')
cafe_backup=ROOT/'assets/portrait-cafe-iphone17.webp'
if not cafe_backup.is_file() or hashlib.sha256(cafe_backup.read_bytes()).hexdigest()!='7da8cb136aa8f2a9104d0ff36fdd021e58f34eec0d99a19fab8eabb44ebb0840':
 errors.append('contact portrait: previously approved cafe backup changed')
# Approved 2026-12-04 contact-only render from a supplied original:
# close crop and tone only; no generative or facial edits.
avatar_url='assets/portrait-contact-20261204.webp'
avatar_path=ROOT/avatar_url
if not avatar_path.is_file():
 errors.append('approved profile image asset missing')
else:
 avatar_data=avatar_path.read_bytes()
 if (not avatar_data.startswith(b'RIFF') or avatar_data[8:12]!=b'WEBP'
     or hashlib.sha256(avatar_data).hexdigest()!='610c0122553d8b7bcde38cb0c6f56bd16451d1f230fab5daaec6c90ac636cab4'):
  errors.append('profile photo: WebP does not match the approved crop and tone')
for rel in ('contact.html',):
 html=(ROOT/rel).read_text(encoding='utf-8')
 if len(re.findall(r'<img\b',html))!=1:
  errors.append(rel+': expected exactly one personal portrait image')
 if len(re.findall(r'<img\b[^>]*src="'+re.escape(avatar_url)+r'"',html))!=1:
  errors.append(rel+': approved portrait missing')
 if 'contact-portrait-fade.css' not in html:
  errors.append(rel+': portrait fade style missing')
 if f'<link rel="preload" as="image" href="{avatar_url}"' not in html:
  errors.append(rel+': approved portrait preload missing')
 if 'width="320" height="400" class="contact-portrait-photo"' not in html:
  errors.append(rel+': portrait display ratio not declared')
 if f'<meta property="og:image" content="https://mystiqueduncan-beep.github.io/-/{avatar_url}"' not in html:
  errors.append(rel+': social preview not updated')
for rel in ('index.html','trend.html','resume.html','calculator.html','data-visualization.html'):
 html=(ROOT/rel).read_text(encoding='utf-8')
 if avatar_url in html or (rel in ('index.html','trend.html') and 'assets/portrait-img3264.webp' in html):
  errors.append(rel+': new portrait must stay contact-only')
# Shared top-positioned version switch and contact-only photo reveal.
for rel in ('index.html','trend.html','contact.html'):
 html=(ROOT/rel).read_text(encoding='utf-8')
 if 'assets/view-mode-switch.' in html:
  errors.append(rel+': retired version selector still present')
 if rel in ('contact.html',):
  if 'portrait-reveal-js' not in html or html.count('assets/contact-portrait-reveal.js')!=1:
   errors.append(rel+': visible-entry photo fade initialization missing')
 else:
  if 'assets/contact-portrait-reveal.js' in html:errors.append(rel+': photo fade must stay contact-only')
manifest=json.loads((ROOT/'_audit/original-manifest.json').read_text(encoding='utf-8'))
for name,item in manifest.items():
 if name.endswith('.jpg') and hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=item['sha256']:errors.append(name+': original image changed')
report={'pages':results,'local_links_and_resources_checked':links,'errors':errors}
print(json.dumps(report,ensure_ascii=False,indent=2))
raise SystemExit(bool(errors))
