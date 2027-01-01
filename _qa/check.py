from single_html import unbundle, verify as verify_single_html
from natural_palette_restore import restore_natural_html, restore_natural_bytes, restore_dock_cache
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
verify_single_html()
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
if resume_html!=(ROOT/'mobile-contact.html').read_text(encoding='utf-8').replace('前往個人作品集','前往個人及聯絡資訊').replace('前往作品集</a>','前往聯絡頁</a>'):
 errors.append('Legacy résumé must be a contact-only redirect')
contact_live=(ROOT/'contact.html').read_text(encoding='utf-8')
if any(term in contact_live for term in ('href="resume.html"','href="resume.pdf"','personal-resume-link','可列印的個人簡歷')):
 errors.append('Retired résumé entry still linked from contact')
for rel,old in base.items():
 if rel in RETIRED:continue
 f=ROOT/rel
 source=f.read_text(encoding='utf-8')
 p=Page(source if rel=='trend.html' else strip_approved_japanese_ui(rel, restore_natural_html(rel, source)))
 ids=[a['id'] for t,a in p.tags if 'id' in a]
 if len(ids)!=len(set(ids)):errors.append(rel+': duplicate id')
 # Exact source files supplied and approved by user replace only the two
 # research pages. Every other resume page remains checked against the
 # immutable original factual baseline.
 # The expanded eleven-chapter research is already published on main.
 # Pin exact Git blobs from main ec5bdddbe536094cc20f4b42e3356a944f68c09e.
 # Keep the older six-chapter fingerprint for historical verification.
 if rel=='trend.html':
  same=hashlib.sha256(restore_dock_cache(rel,unbundle(source)).encode()).hexdigest()==json.loads((ROOT/'_qa/industry-study-approved.json').read_text())['trend.html']
  if not same:errors.append(rel+': research differs from approved industry edition')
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
  for literal in (['萬能科技大學','企業管理系','2026.10','2030.06'] if rel == 'contact.html' else []):
   if literal not in compact(''.join(p.text)):errors.append(rel+': education '+literal)
# Unified navigation and destination paths are static, including without JS.
home=(ROOT/'index.html').read_text(encoding='utf-8')
wanted_nav=[('index.html','首頁'),('trend.html#top','市場研究'),('calculator.html','損益試算'),('dashboard.html','財務分析'),('pitch.html','策略提案'),('contact.html','關於我')]
for name in ('index.html','trend.html','contact.html','calculator.html','dashboard.html','data-visualization.html','pitch.html'):
 layout=(ROOT/name).read_text(encoding='utf-8')
 nav=re.search(r'<nav aria-label="網站導覽" class="lp-nav">(.*?)</nav>',layout)
 if not nav or re.findall(r'<a href="([^"]+)"[^>]*>([^<]+)</a>',nav.group(1))!=wanted_nav:
  errors.append(name+': inconsistent common navigation')
 if layout.count('class="portfolio-back-to-top__link"')!=1 or 'href="#top" class="portfolio-back-to-top__link"' not in layout:
  errors.append(name+': missing common return-to-top')
 if 'assets/ai-assistant.js?v=20270102-deep-research' not in layout or 'assets/ai-assistant.css?v=20261229-single-dock' not in layout or 'assets/portfolio-site-controls.css?v=20261229-brand' not in layout:
  errors.append(name+': missing common controls')
 if '<meta name="robots" content="noindex,follow">' not in unbundle(layout):
  errors.append(name+': indexing privacy must match all seven public pages')
 if 'data-keycap-marquee' in layout:
  errors.append(name+': obsolete duplicated chapter strip')
pitch_source=unbundle((ROOT/"pitch.html").read_text(encoding="utf-8"))
if pitch_source.count('<button type="button" id="print" class="js-only">列印 / 匯出 PDF</button>')!=1 or 'id="download-pdf"' in pitch_source or 'document.querySelector("#print").addEventListener("click",()=>window.print());' not in pitch_source:
 errors.append("pitch.html: handbook print/export control is not restored")
contact_source=(ROOT/'contact.html').read_text(encoding='utf-8')
if '2026 年入學 ｜ 預計 2030 年畢業' not in contact_source or '持續累積管理知識，結合門市營運實務。' in contact_source or '2026.10 入學' in contact_source:
 errors.append('contact.html: current approved education year-only text')
if not re.search(r'<section id="career"|<section id="career" ', contact_source) or 'href="contact.html#career"' not in home:
 errors.append('career content or former home fallback missing')
if re.search(r'<section id="career" ',home):
 errors.append('career section still duplicated on home')
for marker in ('href="calculator.html"','href="dashboard.html"','href="contact.html#competencies"'):
 if marker not in home:errors.append('index.html: missing '+marker)
if re.search(r'<section\b[^>]*id="competencies"',home):
 errors.append('competencies section still duplicated on home')
if '<nav class="lp-index"' in contact_source:errors.append('about: removed secondary section shortcuts still present')
positions=[contact_source.find('id="'+k+'"') for k in ('education','competencies','career','contact-methods')]
if min(positions)<0 or positions!=sorted(positions):errors.append('about: approved section order missing')
if 'id="career-goals"' in contact_source or '職涯與學習方向' in contact_source or '作品中的數位工具應用' in contact_source:errors.append('about: removed career/learning block reappeared')
if '<div class="candidate-specs-box">' in contact_source or '<p class="candidate-intro-lead">' in contact_source:errors.append('about: removed profile blocks reappeared')
if len(re.findall(r'<section\b[^>]*id="competencies"',contact_source))!=1:errors.append('about: expected one competencies section')
# Verify all visible version-switch and contact-link labels are consistent.
for rel in ('index.html','contact.html','trend.html'):
 html=(ROOT/rel).read_text(encoding='utf-8')
 if '?view=mobile' in html or 'assets/view-router.js' in html:
  errors.append(rel+': retired mobile routing still present')
 contact_refs=re.findall(r'<a\b[^>]*href="(?:mobile-)?contact\.html"[^>]*>(.*?)</a>',html,re.S)
 for body in contact_refs:
  label=re.sub(r'<[^>]*>','',body).strip()
  if label!='關於我':
   errors.append(rel+': inconsistent contact link '+label)
 if rel in ('index.html','mobile.html'):
  if re.search(r'<section\b[^>]*id="education"',html):
   errors.append(rel+': school information still on homepage')
 if rel in ('contact.html','mobile-contact.html'):
  if len(re.findall(r'<section\b[^>]*id="education"',html))!=1:
   errors.append(rel+': missing consolidated education panel')
# The owner approved removal of all execution sections; check their replacements.
research_owner=unbundle((ROOT/'trend.html').read_text(encoding='utf-8'))
page=Page(research_owner)
sections=[a.get('id') for t,a in page.tags if t=='section']
if sections!=['background','market','products','consumer','competition','international','conclusion','sources']:
 errors.append('trend.html: unexpected research section inventory')
toc=re.search(r'<nav class="toc lp-index" aria-label="本頁目錄">(.*?)</nav>',research_owner)
if not toc or re.findall(r'href="#([^"]+)"',toc.group(1))!=sections:
 errors.append('trend.html: research contents do not match section order')
for token in ('4.5%','4751','4752','2,160','2,049','2.76%','47.7%','21.4%','45.2%','42.5%','48.2%','22.1%','48.9%','76.5%','46.3%','79.7%','33.5%','66.1%','28.3%','61.0%','136.6%','32.8%','191 億元','1.5%','5.2%','81.1%','70.3%','57.6%','51.7%','64.1%','62.9%','697','1.0 個百分點','1.2 個百分點'):
 if token not in ''.join(page.text):errors.append('trend.html: missing verified data '+token)
for origin in ('moea.gov.tw','ixresearch.com','tomods.com.tw','watsons.com.tw','cosmed.com.tw','matsumotokiyoshi-tw.com','poya.com.tw','jpmed.com.tw','yourchance.com.tw','tpex.org.tw','greattree.com.tw','norbelbaby.com.tw','medfirst.com.tw','service.mof.gov.tw','invosdata.com','dentsu.com','nielseniq.com','ulta.com','cmri.itrue.com.tw','fda.gov.tw','ec.europa.eu'):
 if origin not in research_owner:errors.append('trend.html: missing source '+origin)
for brand in ('屈臣氏','康是美','松本清','Tomod’s（三友藥妝）','日藥本舖','札幌藥粧','寶雅','大樹藥局','丁丁藥局','佑全保健藥妝','杏一'):
 if not re.search(r'<strong><a [^>]+>'+re.escape(brand)+r'</a></strong>',research_owner):errors.append('trend.html: missing representative brand '+brand)
if research_owner.count('class="format-brand compact-brand"')!=11 or research_owner.count('class="panel research-format-table"')!=1:errors.append('trend.html: retail-format atlas incomplete')
for name in ('index.html','contact.html','trend.html','calculator.html','dashboard.html','data-visualization.html','pitch.html'):
 visible=Page((ROOT/name).read_text(encoding='utf-8'))
 if any(term in ''.join(visible.text) for term in ('尚未更新 GitHub','研究頁完整預覽','這張環圖保留','作品集已整合為同一個版本')):errors.append(name+': internal preview or maintenance note visible')
if any(term in research_owner for term in ('data-phase-card','data-owner=','metric-tile','90 天','新人帶訓','尖峰排班')):
 errors.append('trend.html: retired execution content still present')
# Exact, verified reference targets and new-tab behavior from 2026-12-29 source audit.
report_url="https://www.moea.gov.tw/MNS/DOS/Publish/wHandPublish_File.ashx?pub_id=3409#page="
goodinfo="https://goodinfo.tw/tw/StockFinDetail.asp?LAST_RPT_CAT=IS_QUAR&QRY_TIME=20261&RPT_CAT=IS_QUAR&STOCK_ID=6929"
for filename in ("trend.html","dashboard.html","pitch.html"):
 reference_source=unbundle((ROOT/filename).read_text(encoding="utf-8"))
 references=[a for t,a in Page(reference_source).tags if t=="a" and a.get("href","").startswith(("http://","https://"))]
 for a in references:
  if a.get("target")!="_blank" or not {"noopener","noreferrer"}<=set(a.get("rel","").split()):
   errors.append(filename+": unsafe external citation "+a["href"])
 hrefs=[a["href"] for a in references]
 if filename=="trend.html":
  for required in ("https://www.stat.gov.tw/StandardIndustrialClassificationContent.aspx?Level=3&PID=NDc1&RID=11&n=3144&sms=11195","https://www.moea.gov.tw/Mns/populace/news/wHandNews_File.ashx?file_id=128488#page=16",report_url+"2",report_url+"9",report_url+"11","https://www.watsons.com.tw/clickandcollect","https://shop.cosmed.com.tw/v2/official/SalePageCategory/461476","https://www.watsons.com.tw/member-point","https://www.norbelbaby.com.tw/InvestorZone/product.jsp?lang=zh"):
   if required not in hrefs:errors.append(filename+": missing verified citation "+required)
  if report_url+"3" in hrefs or "2026 年 1–11 月・初步統計" not in reference_source or "預計 2027/01/30 開幕（尚未營運）" not in reference_source:
   errors.append(filename+": preliminary statistics/planned opening misrepresented")
 else:
  count=3 if filename=="dashboard.html" else 5
  for required in (goodinfo,"https://mops.twse.com.tw/","https://statementdog.com/analysis/6929"):
   if hrefs.count(required)!=count:errors.append(filename+": wrong reference or count "+required)
  if any("RPT_CAT=IS_M_QUAR" in h for h in hrefs):errors.append(filename+": consolidated instead of individual Goodinfo statement")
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
 if len(re.findall(r'<img\b',html))!=4 or html.count('data-career-reveal')!=3:
  errors.append(rel+': expected one portrait plus three work photos')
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
