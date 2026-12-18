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

Linux 缺系統庫按 workflow 用 `python -m playwright install --with-deps chromium webkit` 或請管理員協助安裝。不要把瀏覽器、npm 套件或截圖暫存加進 Git。上述是核心與補充測試，**不是完整 CI 的替代品**；其餘瀏覽器項逐列照 `quality.yml` 重現。完整 `browser_audit.py` 含三個主要頁各十種寬度（320–1920）；六個正式頁仍需逐頁驗。額外覆蓋真機 iPhone Safari／Android Chrome（無實機時註明模擬及瀏覽器引擎）、320px、390px、768px、1440px、手機橫向。用 Tab／Shift+Tab／Enter／Escape、純觸控與系統減少動態驗證，不只看截圖。

| 檢查情境 | 應交付／應通過 |
| --- | --- |
| 六個頁與相容連結 | 不整頁橫捲、無本機壞圖、未捕獲例外、重複 ID、失效站內 hash；舊路徑轉址仍可用。外部資源須另外聯網驗。 |
| AI 小助手 | 愛心膠囊入口、星點及標籤、四個指定快捷、歡迎詞、專案導覽；關鍵字、短問題、上下文及換話題、疑義澄清、最多一個有效站內連結；氣泡與兩按鈕同步且焦點可恢復。iPhone 模擬及短視窗捲過完整目錄時，兩入口同列、固定右下；驗章節連結實際可點、頁尾可捲出遮擋、橫向短視窗仍可操作輸入。 |
| 研究 | 11 章及來源不遺失，完整目錄顏色一致、緊湊索引才追蹤；五力不需點擊，原有可展開項保留。驗採用的官方原表、圖例數值與統計期間。 |
| 試算 | 預設 150、60、120000、2000 → 1,334 件、理論損益兩平營收 NT$200,000、預估獲利 NT$60,000、安全邊際 33.33%；另驗售價≤變動成本、銷量 0、重設、刻意延遲 CDN 時欄位和文字結果須先可操作，圖表稍後採用最新輸入；阻斷 CDN 時保留文字結果及備援。 |
| 企業財報戰情室 | `python _qa/dashboard_browser.py`：驗證統一超八季合計、同季年比、雙軸圖、CSV 範本、CSV／XLSX 匯入、失敗保留與還原、列印來源，以及 CDN 阻斷時的文字備援。 |
| 無障礙 | 手動查焦點順序、skip link、ARIA/可存取名稱、讀屏、觸控、放大、對比與減少動態；axe 或 Lighthouse 不等於完整 WCAG 認證。現有簡歷螢幕對比回歸在 390 和 1440px。 |
| 效能 | 用 workflow 同版本跑 `_qa/release_audit.py --out /tmp/portfolio-release-audit`（腳本使用 Lighthouse 12.8.2、每裝置三次並留 JSON）；比較同網路／瀏覽器條件下的基準、截圖、載入、位移及第三方資源。基準步驟允許失敗以收集候選證據，不能把基準失敗說成比較通過。 |

## 紙本

列印預覽選 A4、100%，檢查兩頁、頁界、文字、照片與下載是否分開；必要時用 PDF 閱讀器核對兩頁的紙張尺寸。純文件改動看 PDF 與 HTML 原始檔未變，仍點列印與下載煙霧測試；不需要提交 PDF 重產結果。履歷改動照 [A4 PR workflow](../.github/workflows/resume-pr-validation.yml) 安裝 Noto Sans/Serif TC、Playwright、pypdf、PyMuPDF，在工作分支執行 `python3 _qa/export_resume_pdf.py` 及 `python3 _qa/resume_print_preflight.py`，檢視處理後兩張頁圖與文字完整性。

## 通過才合併

在 PR 檢查當前 head 的 `source-integrity`、`browser-accessibility`、`release-audit`、`published-site`，及本次觸發的 A4 等額外檢查。PR 的 `published-site` 驗的是**已發布的 base**，不是尚未上線的 PR；候選版由 CI 本機 HTTP 測試。合併後還需驗 Actions 與 Pages。失敗先讀 log，判斷是候選版回歸、基準/外部網路失敗、環境限制或仍在等發布；保留證據，修正並重跑。不得用降低標準、手動跳過或舊綠燈結案。
