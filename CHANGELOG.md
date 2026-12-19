# 重要版本與修改紀錄

時間用臺灣日期（UTC+8），依近期更新至較早排列。這份檔案記重要功能、決策與維護變更，不代替 Git 歷史。新增紀錄應寫變更目的、影響頁與 PR；若 commit 尚無法知道，可先寫 PR，避免把預期部署誤記為成功。

## 2026-12-19｜統一作品集閱讀版面

- 首頁先看三件作品，保留簡介與核心能力；完整工作經歷及原有照片移到「關於我」，與原學歷、聯絡方式合在同一頁。
- 研究入口整理為「市場觀察、營運提案、資料與限制」，保留十一章、圖表、數字與來源。原營運構想與提案移入研究附錄。
- 三頁統一上方導覽，保留既有工具、研究操作、公開路徑與舊章節轉連。

## 2026-12-19｜移除獨立簡歷

- 聯絡頁撤下簡歷入口與 PDF；舊簡歷網址導向聯絡頁。AI 小助手改指往首頁工作經歷。
- 保留作品、工作經歷、學歷、照片與聯絡資訊，不再自動產生獨立 PDF。

## 2026-12-19｜個人作品集定位

- 拿掉指定應徵公司、職位與求職條件；首頁、聯絡資訊、A4 個人簡歷與 AI 小助手的公開文字同步更新。
- 保留日系雜誌風格、工作與學歷事實、產業研究、試算及財報工具；松本清仍為研究對象。

## 2026-12-18｜還原 AI 小助手外觀

- 恢復原本愛心膠囊、星點及對話框的星形圖示；試算入口與導覽氣泡仍同步。
- 保留履歷問答、四個快速提問、自由輸入及專案導覽。

## 2026-12-18｜AI 數位履歷分身

- 沿用現有小助手與試算 dock，小助手改為圓形機器人入口；對話加上本人名稱的歡迎詞、四個指定快速提問，以及公開研究和企業財報戰情室導覽。
- 自由輸入、打字提示、鍵盤與減少動態模式保留；純前端，不要求 API Key、不上傳對話。

## 2026-12-18｜企業財報戰情室

- 首頁新增企業財報戰情室入口。單一 HTML 以統一超兩個完整年度合併財報示範，提供四項指標、兩張圖表、季別樞紐及本機 CSV／XLSX 匯入。
- 頁首、表格下方及列印頁尾保留查核來源；匯入後標明資料由上傳者提供，並可還原公開財報。

## 2026-12-18｜線上損益試算情境與圖表

- 明示商圈藥妝門市情境、成本構成和財務指標用途；預設值、公式、站內入口和其餘頁面維持不變。
- Chart.js 提示同時顯示同一銷量下的營收、成本與損益，保留理論交點及無 CDN 時的文字試算。

## 2026-12-04｜損益試算載入

- 試算欄位與文字結果不再等待外部圖表程式；圖表載入後使用當下的數值，載入失敗仍保留原本的文字備援。介面、公式與其他頁不變。
- 新增桌機 Chromium、手機 WebKit 的延遲圖表載入驗證。

## 2026-12-04｜聯絡頁個人照

- 換成本人確認的原照近裁版、輕調奶油暖色與飽和度，保留本人五官、手勢與條紋襯衫，不使用換臉。
- 同步聯絡頁的圖片預載、Open Graph 與完整性驗證；只發布已裁切的 WebP，不把原始私人上傳檔加入 repo。其他頁、簡歷及原進場效果不變。

## 2026-12-04｜手機浮動工具固定右下

- iPhone 等窄觸控畫面及短視窗不再因研究目錄的避讓邏輯將兩入口推至畫面中間；同列右下、同步動效與氣泡保留，頁尾可捲出，桌機保留避讓。
- 增加 Chromium、WebKit 的目錄捲動、章節跳轉、頁尾與短視窗對話輸入回歸。

## 2026-12-04｜跨 AI 維護與交接

- 新增 `AGENTS.md`、七份主題文件及本紀錄，更新 README 為現況入口，取代舊雙版本與快捷按鈕說明。
- 盤點基準 `e588a40`；保留 HTML/CSS/JS、研究數值、圖片、PDF、測試與 GitHub 工作流。所發現的限制見 [測試](docs/TESTING.md)、[部署](docs/DEPLOYMENT.md) 和下節。

## 2026-12-03｜站內工具、研究及簡歷

- [#195](https://github.com/mystiqueduncan-beep/-/pull/195)：小助手改善缺貨、教育、研究期間與松本清競爭分析；提高螢幕簡歷小字對比；研究改引同口徑臺灣政府資料，網銷數字不變。`e588a40` 為後續下載 PDF bot commit。
- [#193](https://github.com/mystiqueduncan-beep/-/pull/193)、[#194](https://github.com/mystiqueduncan-beep/-/pull/194)：問題可獨立辨識，僅相關追問延續上下文；先短答，至多一個站內連結。[#187](https://github.com/mystiqueduncan-beep/-/pull/187)、[#192](https://github.com/mystiqueduncan-beep/-/pull/192)：核准開場及底部說明。
- [#188](https://github.com/mystiqueduncan-beep/-/pull/188)、[#190](https://github.com/mystiqueduncan-beep/-/pull/190)、[#191](https://github.com/mystiqueduncan-beep/-/pull/191)：五力卡片成為靜態，改善浮動工具首次展現，研究全目錄保持中性色、進度只由緊湊目錄提示。
- [#183](https://github.com/mystiqueduncan-beep/-/pull/183)、[#184](https://github.com/mystiqueduncan-beep/-/pull/184)：首頁與聯絡頁研究 CTA 統一 A 款絲緞掃光。
- [#178](https://github.com/mystiqueduncan-beep/-/pull/178)、[#179](https://github.com/mystiqueduncan-beep/-/pull/179)：研究取消被動 hover 浮動、保留點擊展開，合併重複提案段落，保留原圖表與 11 章。
- [#180](https://github.com/mystiqueduncan-beep/-/pull/180)、[#181](https://github.com/mystiqueduncan-beep/-/pull/181)、[#182](https://github.com/mystiqueduncan-beep/-/pull/182)：試算與小助手共用浮動區、自由文字問答、試算中英日整合和無障礙 landmark。
- `d0e7f49`：單一響應式網頁取代雙版本，舊手機網址轉址。[#176](https://github.com/mystiqueduncan-beep/-/pull/176)、[#177](https://github.com/mystiqueduncan-beep/-/pull/177)：首頁、個人頁與研究頁去重；保留實質經歷、年資與簡歷。

## 歷史證據與待追蹤限制

- 舊版 [編輯／配色](docs/retro-editorial-validation.md)、[色調版](docs/pastel-campaign-validation.md)、[圖表](docs/trend-chart-validation.md)及[原始稽核](_audit/report.md)僅供追溯，現行維護以 README 和新規範為準。
- 既有外部工作照片重用授權未證實；部分官方網站依環境會回傳 403／503，不能僅以回應碼判定失效。
- axe 的某些對比與 ARIA 結果需人工複核，模擬不能取代 iPhone 實機和 VoiceOver。既有線上 smoke 未逐位元涵蓋所有六頁及 PDF；請補做部署文件的逐檔驗證。以上不在文件交接 PR 內改程式、素材或測試。
