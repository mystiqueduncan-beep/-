# 跨 AI 平台接手指南

同一份 repo 就是交接來源。不需要 Dot、ChatGPT 歷史、私人記憶、專屬外掛或生成式 API。專案分支、測試命令、發布與回復也適用沒有 AI 的維護者。

## 選擇工作環境與最小權限

| 環境 | 接手做法 | 權限不足時 |
| --- | --- | --- |
| Gemini（網頁對話或其他 Gemini 介面） | 把下方指令貼上；讓具有程式碼工具的環境讀取 repo，或提供乾淨 clone。不能當作已經具備終端、瀏覽器或 GitHub 寫入 | 只有聊天即提供審查或 patch；由有權限的人執行、測試及建 PR |
| Google Antigravity | 在已簽入正確帳號的 IDE 開啟 repo 或 clone，先確認 agent 終端與瀏覽器權限，再貼同一指令 | 缺 shell、瀏覽器或 push 時，記錄該步未執行，交給本機或 GitHub |
| Claude（例如 Claude Code） | 從工作目錄啟動，明確要求閱讀 `AGENTS.md`，不要假設工具會自動載入；用本機 Git、Playwright 與 GitHub CLI 或網頁 | 如只能讀取，交可套用 diff、基準 SHA 和未跑檢查 |
| Codex／其他 coding agent | 選擇正確 repo 與分支；確認是否為可寫工作目錄、有測試網路／依賴、GitHub 是否只可開 PR | 手動補有權限的操作；不要因連上帳號就推論可直接合併 |
| 不使用 AI | 使用 [部署](DEPLOYMENT.md) 的 Git + GitHub UI 指令、[測試](TESTING.md) 命令與人工驗收表 | 找 repo 管理者補缺少的權限／審查，別停用保護規則 |

公開 repo 讀取可匿名；push 需要該 repo 的內容寫入權，建立 PR 需要對應 PR 能力（也可依允許的 fork 流程），查 Actions 或部署需相應讀權；合併另受 repo 權限、rulesets、審查及當次授權。使用 GitHub App、已授權的 GitHub CLI 或組織核准的最小權限憑證；只有維護者在獲准時調整 Pages 設定。不同工具權限不同，沒有寫入或合併能力時停在可交付點，列出仍需人工執行的步驟。不要把 Token 貼進對話、commit、遠端網址或測試輸出。

## 可直接貼給新平台的完整指令

```text
請接手維護 GitHub 儲存庫 mystiqueduncan-beep/-。
正式網站：https://mystiqueduncan-beep.github.io/-/
本次目標：[填入要修改、調查或回復的項目]
本次授權：[只檢查／修改並開 PR、不合併／修改、測試、合併並部署]

1. 在儲存庫根目錄讀 AGENTS.md、README.md、CHANGELOG.md、docs/AI_HANDOVER.md，及 DESIGN_SYSTEM、INTERACTIONS、ARCHITECTURE、CONTENT_POLICY、TESTING、DEPLOYMENT 中與本次目標有關的部分。無需任何其他 AI 的聊天或記憶。先核對可使用的 GitHub 讀／寫、PR、CI、合併、瀏覽器權限。
2. 取得 origin/main 並記錄 SHA，核對 GitHub Pages 最新成功部署與線上內容。必要時先釐清部署差異。從最新乾淨基準建工作分支，分析要改的頁面、共享資產、響應式、讀屏／鍵盤、列印及測試影響，不覆蓋他人更新。
3. 只做明確授權的最小變更。不改個資、學歷、經歷、履歷事實、已核准設計或未涉及頁；不加動畫、按鈕、懸浮效果或裝飾，不恢復獨立手機版，不刪功能、測試、安全機制。研究若獲准更新，優先用臺灣政府同口徑公開原始數據，保留單位、統計期間、來源與限制，不捏造。不要寫入憑證或私人資料。其他問題另記。
4. 交叉檢查 diff、來源、文字和程式。依 docs/TESTING.md 與實際 .github/workflows 執行現有測試，驗桌面、手機瀏覽器、版面、互動、動態、無障礙、效能及相關 A4。修正後重測，更新規範與 CHANGELOG，記錄未驗項、原因和回復方法。
5. 依 docs/DEPLOYMENT.md 開 PR，核對最新 head、base 及所有適用檢查。未通過或沒有明確合併部署授權，不合併、不直推 main、不繞過測試。若授權且全通過，照 GitHub 流程合併，查 main Actions、Pages 部署紀錄與正式網站實際呈現。
6. 由執行者持續追蹤 PR 檢查、Pages 發布與正式站驗收，卡點、修正重測與關鍵狀態即時回報，不以排程提醒代替。上一版驗收完成前，先記錄下一批需求，不提前修改。分別標明本機實際瀏覽器測試、GitHub Actions 和正式站驗收。最後回報修改檔案、實際驗收、基準／PR／合併 SHA、Actions／部署連結與狀態，以及未解限制。沒有寫入、合併或瀏覽器權限，停在可完成的步驟，提供 patch 或 PR 與精確人工下一步，不能聲稱測試或部署完成。
```
