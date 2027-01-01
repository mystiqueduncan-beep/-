# 網站架構

盤點基準：`e588a408cf3037c67058f451fa97bd3a775f04d8`（當時 main 與 Pages SHA；含下載版 PDF 的自動更新）。這是歷史快照，開始新任務仍須查現行版本。

## 路由與檔案責任

| 位置 | 內容、執行入口與注意事項 |
| --- | --- |
| `index.html` | 封面、作品集簡介、管理能力、職涯故事與站內導覽；部分基本 CSS 和內容在頁內。跨頁引用含 `#career`、`#competencies`、`#motivation`、`#proposal`。 |
| `contact.html` | 關於我：`#career`、`#education`、`#contact-methods` 與原有照片；`contact.js` 提供剪貼簿與失敗訊息，`contact-portrait-*` 管理照片揭示。 |
| `trend.html` | 正式研究正文、原生 HTML/SVG 圖表與註腳、解讀限制、各段來源；`mk-inspired.js` 增強編排和章節導覽，`regional-analysis.js` 增強研究互動。 |
| `data-visualization.html` | 三個圖表解讀入口；資料由研究頁維護。使用 `assets/data-visualization.css`。 |
| `calculator.html` | 原生輸入、行內 CSS 與公式 JS；載入固定版本 Chart.js CDN 做畫圖，公式與文字結果不依賴 CDN。沒有後端、送出操作或登入。 |
| `resume.html` | 舊簡歷相容網址，導向聯絡頁；不再發布獨立簡歷或 PDF。 |
| `mobile.html`、`mobile-contact.html`、`mobile-trend.html`、`mobile/{index,contact,trend}.html` | 相容轉址，保留 `noindex,follow`、canonical、可點連結和 meta refresh；`legacy-mobile-redirect.js` 保留雜湊與其他查詢值，移除舊 `view`，首頁 `#profile` 轉 `#top`、聯絡頁舊 `#top` 清除。 |
| `assets/site.css`、`desktop-compact.css`、`accessibility-overrides.css` | 共用響應式、鍵盤與換行基礎；實際載入以各 HTML 的 link 順序為準。class 名中的 `desktop` / `mobile` 可能只是同頁樣式或窄版元件。 |
| `assets/{retro-editorial,pastel-details,portfolio-polish,mk-inspired}.css` | 共用日雜視覺的多層覆寫；`research-editorial.css`、`research-marquee-pastel.css` 管研究專屬樣式。不要全站重排載入順序。 |
| `assets/{research-cta,trend-marquee,career-images,page-transitions}.*`、`print-layout.css` | 研究 CTA、章節導航、工作照、各頁揭示、列印等具名子系統；詳見 [互動](INTERACTIONS.md)。 |
| `assets/ai-assistant.{js,css}` | 七個正式頁共用 AI 小助手及氣泡；損益試算是獨立頁面，主導覽及首頁作品卡皆可直達。 |
| `assets/view-router.js`、`view-mode-switch.*`、`mobile-home.bundle.css` 等 | 歷史相容或單獨驗證用，並非六個正式頁的載入依據。不得因看似閒置就刪除，也不要重新掛載。 |
| `assets/` 與根目錄圖檔、`favicon.ico` | 視覺素材、照片、標誌，包含歷次保留檔；照片要按實際 DOM/網路請求確認來源。 |
| `_qa/`、`_audit/` | Python/Node 測試、批准差異與基準雜湊、歷史證據，供開發，不是前端依賴。部分測試仍使用歷史檔名以確保相容。 |
| `.github/workflows/` | 通用 CI、A4 預檢、PDF 更新；正式發布由 GitHub Pages 管理。 |
| `docs/` | 現行維護規範及歷史驗收/示範；不要把 GitHub Pages source 改為這個目錄。 |

## 修改時先查依賴

- 用 `git grep -n '檔名或 class'` 查所有 include、測試和批准清單，再查 computed style（不只看第一個宣告）、DOM 實際可見狀態及命中區。
- 相對路徑服務 `/-/` 專案根目錄，勿引入 `/assets/...`；canonical、OG 與 sitemap 既有絕對網址按用途維護。保留現行 meta robots 政策，`noindex` 不等於存取限制。專案的 `robots.txt` 不控制整個 github.io 網域。
- 主要共用 JS、CSS 有 `?v=` 快取版本；改資產時核對受影響頁面的引用、測試及對應精確批准清單。只改文件時不刷新資產版本。
- 外部字體、部分照片及試算圖表為外部資源依賴，不是任何 AI 平台依賴。字體失敗應回退系統字型、研究正文及 HTML/SVG 圖表保有本地資料、試算須保有數字／文字備援。

## 研究章節契約與載入

`trend.html` 正式正文順序為 `background`（產業背景與價值鏈）、`market`（規模、走勢與商品結構）、`products`（商品版圖、進口、品類關注及技術）、`consumer`（消費者行為）、`competition`（通路與競爭格局）、`international`（國際市場與高端通路案例）、`conclusion`（研究結論與展望）、`sources`（資料來源與限制）。八個主章節目錄與正文 ID 一一對應。既有圖表 ID 及舊錨點不刪除；以前的門市執行方案深連結（如 `#cases`、`#proposal`）仍落於研究結論。現行資料與互動由 `industry-study.css/js`、`industry-categories.css`、`market-chartjs.css/js` 增強；九個 figure 保留且 Chart.js 互動有 SVG 備援，不載入舊版十一章腳本。

頁內先提供可讀語意 HTML，再由 JS 補上操作；既有圖片使用適合的 WebP／延遲載入與尺寸設定，外部 Google Fonts 保有字型備援，延後載入的 JS 及資產版號應保留。效能修改優先減少冗餘載入、位移和重複計算，不在整頁範圍新增 JS 框架或不必要的遮罩。

三個主要頁共用 `assets/editorial-reading.css`；保留原網址 `contact.html`。首頁原 `#career`、`#cases`、`#proposal` 由 `editorial-legacy-links.js` 導到新位置，停用 JS 仍可使用原錨點處的連結。

## 商務策略提案

`pitch.html` 為獨立單檔 HTML（內嵌 CSS／JS、固定版本且 SRI 驗證的 Chart.js）。首頁第四張作品卡及 AI 小助手連入六頁簡報；七個正式頁均載入同一套浮動工具，簡報播放器控制列與右下工具分開避免遮擋。八季 DATA 必須與 dashboard DEMO 完全一致；更新資料時同步 KPI、洞察、備援表格、引用及測試。

## 期末單一 HTML 正式版

`trend.html`、`calculator.html`、`dashboard.html`、`pitch.html` 是四個可離開 repo 個別開啟的正式 HTML，不另設重複的手機版本或公開頁面。以同一頁原 HTML 及 `assets/` 作為編輯來源。 `_qa/single_html.py` 依原載入順序把本地 stylesheet、defer JS 與 icon 內嵌；生成標記能無損還原原始標籤，`--check` 比較完整生成檔。原 CSP 只增加該頁精確 inline script hash，原 CDN SRI／CSP 與資料安全限制均保留。下載檔模式仍可操作本頁；跨頁連結會導向同一正式網站。

### 首頁樣式載入

首頁的 pastel-details.css 與 portfolio-polish.css 使用保守、可重現的首頁專用精簡檔，只移除所有選擇器明確正向限定其他頁 body 的區塊；共用來源檔及其他頁的引用不變。修改這兩份來源 CSS 後執行 `python3 _qa/home_css_scope.py` 重新生成，再執行 `python3 _qa/home_css_scope.py --check` 驗證。不要直接修改產生檔。保留 CSS 順序、列印、內嵌樣式與獨立 HTML。
