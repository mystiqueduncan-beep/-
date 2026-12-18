# 設計系統

以已發布的日系雜誌作品集為準：奶油紙色、低飽和鼠尾草、自然墨色、編輯式中英日小標、切齊的行距與留白、細線及克制的刺繡花紋。不要照舊預覽恢復滿版粉彩、裝飾膠帶或多餘浮動。下列值是現有元件的參考，不是重設全站的單一 token 表。

| 元件 | 現行值或行為 | 實作位置 |
| --- | --- | --- |
| 作品集紙／卡／墨 | `--portfolio-paper:#fdfbf6`、`--portfolio-card:#fdfdfd`、`--portfolio-ink:#433e36`；主綠 `#57745a`、淡綠 `#e4eae2`、線色 `#c1cdbd` | `portfolio-polish.css` 的編輯區塊，各頁仍有自己的覆寫 |
| 研究閱讀 | 紙 `#f4f1e9`、卡 `#fdfbf6`、正文 `#403c34`、附註 `#62564d`、線 `#d7cfc1`、淡綠 `#ecf0eb` | `portfolio-polish.css` 的 reader 區域 |
| 標題、正文、數字 | 主要頁使用 Noto Serif TC 標題、Noto Sans TC 正文與 UI，英文小標／編號常用 Space Mono。保留各頁 fallback，日文與英文字標 `lang="ja"`／`lang="en"`，不可假定所有頁都載入同一組字體 | `index.html`、`trend.html`、`contact.html` 及各自 CSS；試算、A4 有不同 fallback |
| 橫向尺度 | 首頁原始主容器上限 1140px；編輯版分區有 1120px 覆寫，研究閱讀區依元件有 820／1160px 上限、正文約 75–86ch；避免把個別上限套全站 | 頁內 CSS、`portfolio-polish.css`、`desktop-compact.css` |
| 間距與 RWD | 保留區段現行 margin、padding、grid gap，優先以容器而非固定畫布安排。試算容器 `min(1120px, calc(100% - 32px))`、主格 16px、面板 20px 內距及 18px 圓角，≤780px 直排，≤460px 邊緣留 12px、KPI 單欄。研究主要 720px 附近換欄，其他區另有 540/900/1050px 等條件，不用一個斷點取代 | `calculator.html`、`portfolio-polish.css` |
| 導覽透光 | 主頁 sticky 導覽有效背景與研究緊湊章節入口為 `rgba(253,251,246,.05)`，即約 **95% 透明**、5% 不透明；兩者單一 `blur(12px)`。不要對父元素設整體 `opacity:.05`；文字、圖示及導覽按鈕應保持原有可讀性 | `.keycap-marquee`、`.reader-compact` 以當前 computed style 為準 |
| 研究 CTA A 款 | 只有首頁、聯絡頁指定的研究專題圓角入口共用奶油／鼠尾草絲緞掃光，保留清楚外框與 focus；不加膠帶、心形等裝飾，不套至所有研究連結 | `research-cta.css/js` 與 `portfolio-polish.css` 的最終 `.portfolio-home-pill` 覆寫 |
| 浮動工具 | AI 小助手使用原本的愛心膠囊、星點及外圈微光，桌機顯示「找資料・直達章節」副標；奶油至淡綠面 `#f9f8f6 → #d9e1d5`、`#536457` 邊線，並置的試算用同家族語彙；氣泡在入口上方，文字與命中區不被蓋住 | 僅 `.bs-ai-root` 範圍；`ai-assistant.css/js` |
| 研究／試算／紙本 | 研究被動卡片保持靜態，整份目錄不把第一項預設染綠。試算使用 `#f7f4ee` 紙底、`#293c35` 墨色，標題三語，定位為網站工具。簡歷螢幕小字需足夠對比；A4 保留兩頁及原本分頁 | `portfolio-polish.css`、`calculator.html`、`resume.html` |

## 視覺驗收

1. 先以改動前同一瀏覽器／寬度截圖比對，至少包含首屏、相關元件互動前後、手機窄版；若改浮動工具，必須有**實際整頁**，含氣泡、兩入口及下面可能被遮的連結。
2. 保留原本工作照的構圖與來源，不任意換圖。花卉／刺繡只在既有位置。字與背景依 WCAG AA 原則驗證，一般文字至少 4.5:1、大字至少 3:1，不用單一顏色作為唯一訊號。
3. 同一份 DOM 的窄版可以換欄或控制導覽橫滑，但不裁切正文、不整頁橫捲、不用判斷 UA 導去第二套畫面。保留 safe-area、可聚焦區、觸控與 200% 縮放。去動態、列印與沒有 JS 時重點內容仍可讀。
4. 檢查共享 CSS 受影響的其他頁與列印，不能只驗目標頁。既有試算輸入控制、圖表與紙本屬功能，不因統一外觀而移除。
