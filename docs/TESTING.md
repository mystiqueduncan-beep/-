# 測試與驗收

GitHub 的 [.github/workflows/quality.yml](../.github/workflows/quality.yml) 是執行命令、安裝版本、順序及觸發條件的可執行來源。以下在儲存庫根目錄，以 Linux/macOS 的 shell（Windows 可用 WSL）執行；Git、Python 3、Node/npm、相容 Playwright 瀏覽器及網路是測試依賴，非前台依賴。

## 快速原始碼檢查

```sh
git diff --check
python3 _qa/check.py
python3 _qa/editorial_content.py
python3 _qa/favicon_consistency.py
python3 _qa/mobile_font_subset.py --check
python3 _qa/resource_security.py
for f in assets/*.js; do node --check "$f" || exit 1; done
node --test _qa/device-routing.test.cjs _qa/view-selector.test.cjs _qa/marquee-interaction.test.cjs _qa/trend-charts.test.cjs
npx --yes --package=html-validate@11.18.0 html-validate --config _qa/htmlvalidate.json *.html mobile/*.html
```

歷史基準、全文雜湊與安全檢查不能以擴大例外處理。既有 HTML validator 允許的規則見 `_qa/htmlvalidate.json`，新增例外需另審。執行 `node --test` 如有歷史相容頁測試由程式標示跳過，與手動跳過當前必要測試不同；讀輸出查原因。

## 瀏覽器與效能

```sh
python3 -m venv /tmp/portfolio-qa-venv
. /tmp/portfolio-qa-venv/bin/activate
python -m pip install playwright==1.51.0
python -m playwright install chromium webkit
npm install --no-save --package-lock=false axe-core@4.10.3
python _qa/ai-assistant_browser.py
python _qa/reader_first_browser.py
python _qa/browser_audit.py --out /tmp/portfolio-browser-audit --axe node_modules/axe-core/axe.min.js
python _qa/unified_public_browser.py
```

Linux 缺系統庫按 workflow 用 `python -m playwright install --with-deps chromium webkit` 或請管理員協助安裝。不要把瀏覽器、npm 套件或截圖暫存加進 Git。上述是核心與補充測試，**不是完整 CI 的替代品**；其餘瀏覽器項逐列照 `quality.yml` 重現。完整 `browser_audit.py` 含三個主要頁各十種寬度（320–1920）；七個正式頁仍需逐頁驗。額外覆蓋真機 iPhone Safari／Android Chrome（無實機時註明模擬及瀏覽器引擎）、320px、390px、768px、1440px、手機橫向。用 Tab／Shift+Tab／Enter／Escape、純觸控與系統減少動態驗證，不只看截圖。

| 檢查情境 | 應交付／應通過 |
| --- | --- |
| 七個頁與相容連結 | 不整頁橫捲、無本機壞圖、未捕獲例外、重複 ID、失效站內 hash；舊路徑轉址仍可用。外部資源須另外聯網驗。 |
| AI 小助手 | 愛心膠囊入口、星點及標籤、四個指定快捷及商務策略提案、歡迎詞、專案導覽；關鍵字、短問題、上下文及換話題、疑義澄清、最多一個有效站內連結；氣泡與小助手同步且焦點可恢復。七頁、桌機與窄版捲動時僅小助手固定右下；試算以主導覽及作品卡進入；驗章節連結實際可點、頁尾可捲出遮擋、橫向短視窗仍可操作輸入。 |
| 研究 | 八個可直達章節，不含執行方案。驗證兩張既有圖表可選取、新圖表以官方同口徑資料呈現、窄版不溢出、列印有來源、減少動態模式可讀。舊案例／提案連結移至研究結論，不恢復舊文案。 |
| 試算 | 預設 150、60、120000、2000 → 1,334 件、理論損益兩平營收 NT$200,000、預估獲利 NT$60,000、安全邊際 33.33%；另驗售價≤變動成本、銷量 0、重設、刻意延遲 CDN 時欄位和文字結果須先可操作，圖表稍後採用最新輸入；阻斷 CDN 時保留文字結果及備援。 |
| 企業財務分析 | `python _qa/dashboard_browser.py`：驗證佑全八季合計、同季年比、雙軸圖、CSV 範本、CSV／XLSX 匯入、失敗保留與還原、列印來源，以及 CDN 阻斷時的文字備援。 |
| 無障礙 | 手動查焦點順序、skip link、ARIA/可存取名稱、讀屏、觸控、放大、對比與減少動態；axe 或 Lighthouse 不等於完整 WCAG 認證。 |
| 效能 | 用 workflow 同版本跑 `_qa/release_audit.py --out /tmp/portfolio-release-audit`（腳本使用 Lighthouse 12.8.2、每裝置三次並留 JSON）；比較同網路／瀏覽器條件下的基準、截圖、載入、位移及第三方資源。基準步驟允許失敗以收集候選證據，不能把基準失敗說成比較通過。 |

## 舊簡歷網址

原獨立簡歷與 PDF 已退役。測試有／無 JavaScript 時 `resume.html` 都導向聯絡頁，聯絡頁無簡歷入口，`resume.pdf` 回傳 HTTP 404。其他頁面列印回歸仍保留。

## 通過才合併

在 PR 檢查當前 head 的 `source-integrity`、`browser-accessibility`、`release-audit`、`published-site`，及本次觸發的舊簡歷轉址等額外檢查。PR 的 `published-site` 驗的是**已發布的 base**，不是尚未上線的 PR；候選版由 CI 本機 HTTP 測試。合併後還需驗 Actions 與 Pages。失敗先讀 log，判斷是候選版回歸、基準/外部網路失敗、環境限制或仍在等發布；保留證據，修正並重跑。不得用降低標準、手動跳過或舊綠燈結案。

## 研究改版回歸

關於我已核准依教育背景、核心管理能力、工作經歷、聯絡方式排序；保留三段工作經歷、四項能力、三項聯絡方式及既有原圖來源。公開頁與小助手不再提供居住區域。

既有提案及其互動測試保留在 CI 的固定前版樣本（Git SHA `67106842b6ad0c762b54b8c793c7cb753cd2b8d6`）；正式版用 `_qa/industry_study_browser.py`、頁面雜湊及全站公開／無障礙檢查。兩組都必須通過。

## 商品品類及高端美妝比較

目前市場研究為八章；九個 figure 含八個既有 figure 與一個獲准的歷史進口比較。新增檢查包含六領域、五筆進口資料、三國五列比較、來源連結、計畫日期、手機不溢出及小助手三類問答；保留既有動態、歷史 fixture 與全部 CI。

## 商務策略簡報

`python3 _qa/pitch_browser.py` 檢驗桌機與窄版、鍵盤、首頁入口、財報八季一致、引用、CDN 阻斷備援、Chart.js 真實載入及六頁 PDF；小助手新增提案與追問路由的單元／瀏覽器測試，並保留原四快問、既有研究和財報問答。

`python3 _qa/site_controls_browser.py` 檢查七頁共同六項導覽（依手冊順序）、固定右下小助手尺寸與捲動位置、無試算懸浮鈕、回頂端樣式與功能及新提案快捷。

`python3 _qa/market_chartjs_browser.py` 用實際 SRI 匹配的 Chart.js 驗證兩個圖表的滑鼠 tooltip、圖例鍵盤操作、窄版、九圖總數與原圖列印備援；`_qa/finance-demo-6929.json` 是核准財報來源及八季數值的驗證基準。

## 消費市場版驗收

industry_study_browser.py 確認八章標題、九個既有 figure、通路移位及深連結、兩張消費需求數據表的真實可讀性、查證來源、四視口及兩引擎。assistant-content.test.cjs 驗證消費需求、香氛分類、實購與國際報告獨立路由，並保留財務問答與手冊要求。

消費市場補充：新增四個資料區塊及最新單月營業額的直接覆核、697 購買管道題分母，保持圖表、CAGR、章節、來源新分頁安全與原視口；問答檢查新增五項自然問句及跨境市占不可推斷。

## 期末單檔驗收

`python3 _qa/single_html.py --check` 驗證四頁完整生成結果及 SHA hash，不移除原始內容指紋檢查。`_qa/single_html_browser.py`（亦由現有 market_chartjs_browser 測試執行）把每頁單獨複製到空目錄，以 file:// 開啟並用原 SRI 核對的 CDN 資源驗證圖表、試算、XLSX 匯入、簡報切換、依頁面顯示懸浮工具、站內跳轉及桌機手機視口。完整網站 HTTP／瀏覽器、PDF 和發布驗證仍必須通過。

來源稽核版：source-integrity 額外驗證經濟部三個精確表頁、屈臣氏及康是美精確來源、財務分析三處／簡報五處個別損益表及三個指定來源，以及研究、財務、簡報全部外部引用的新分頁安全屬性。維持完整原測試和歷史內容鎖。

首頁 HBS 標誌：七頁瀏覽器驗收需確認標誌透明、完整可見，減少動態時呈現靜態完成稿；正常動態須等待一次手寫完成，檢查後續 2.7 秒單次珠光的筆畫完全一致、漸層由左往右移動，完成後完全恢復原墨綠色、無固定亮斑，至少兩個原週期不再變化；桌機與窄版最終 Logo 截圖須與減少動態的靜態 Logo 一致，卡片邊緣靜態並保留浮動工具。全站配色変更使用精準逆向核對已核准的 HTML 變更，不重設歷史內容指紋。

現行氣泡提醒應以實際頁面主題及知識庫有效連結為準。新增逐項核對提醒目標、桌機及窄版氣泡出現與點擊開啟、2025 商品結構問答及站內跳轉；教育背景只顯示年份，首頁四卡無彩色上緣但保留淡色細邊、入口及 Logo。

## 手冊的策略提案列印／匯出與期別問答（2027-01-01）

- `python3 _qa/pitch_browser.py` 確認只有一個「列印 / 匯出 PDF」按鈕，點擊確實呼叫原生列印，並維持 Chromium / WebKit 四種視口、六頁 A4 橫式、圖表及可點擊引用驗收。獨立 PDF 下載按鈕與網站 PDF 資產已依擁有者指示撤回；用瀏覽器列印介面儲存 PDF。
- 如需另交作業 PDF，依測試環境使用 `PITCH_PDF_OUTPUT=/tmp/pitch-new.pdf python3 _qa/pitch_browser.py` 產出 PDF，逐頁確認六張 A4 橫式頁面、圖表及原始引用。此檔非網站運行依賴，不自動發布。
- `node _qa/assistant-content.test.cjs` 增加月份、季度、半年、年度比較、CAGR、網銷金額／占比、錯年份及錯資料集拒答、相關追問和提案 PDF 回答；現行研究瀏覽器測試同步操作代表案例。保留所有已核准問答、快捷、82 個既有知識連結及歷史測試。

### 全站操作再驗收（2027-01-01）

以 `_qa/industry_study_browser.py` 驗證八章目錄於桌機與手機長視窗黏附且錨點不遮標題、短橫向視窗維持文流、寬桌面圖例與圖並排及原有互動。以 `_qa/assistant-content.test.cjs` 驗證營業成本／費用、研究 PDF、匯入資料邊界；`_qa/check.py` 確保七頁一致 noindex,follow。

首頁專用 CSS 以 `python3 _qa/home_css_scope.py --check` 驗證；精簡前後須比對 320/390/768/1440 寬度、一般及減少動態、禁用 JavaScript 的可見畫面與互動。在同環境及相同冷快取、網路節流條件多次比較，避免以單次 Lighthouse 分數宣稱正式站或實機速度。

## 深度研究八章驗收（2027-01-02）

保留九個原 figure（通路案例改以同一 figure 的緊湊表格表示）、全部原圖表及既有深連結。檢查八章導覽、四環節價值鏈、三類商品技術、五列十一品牌、五個技術來源、新舊問答與 88 個連結；新章節需符合桌機與手機目錄定位，且無新增動效或快捷問題。以 `_qa/deep-research-approved.json` 的精確核准片段逆向重建原研究頁，保留原歷史內容指紋。
