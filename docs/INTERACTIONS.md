# 互動與動畫

| 功能 | 觸發與結果 | 主要實作／回歸 |
| --- | --- | --- |
| 首頁章節列 | 追蹤 hash／捲動，對應項目有 `aria-current`。窄版僅使用者觸控或鍵盤橫滑；不自動跑馬、不複製導航項目、不以 JS 自動捲到選中項 | `trend-marquee.js/css`，`_qa/marquee_banner_audit.py` |
| 章節及聯絡進場 | 既有 reveal 在進入畫面時播放一次；切回同頁或移開不重播。聯絡照在其進入畫面後揭示；CTA 絲緞掃光與其他揭示不互相覆蓋。保留無 JS、減少動態和列印備援 | `mk-inspired.js`、`page-transitions.js`、`contact-portrait-reveal.js`、`research-cta.js/css`；`_qa/section_reveal_audit.py`、`_qa/research_cta_audit.py` |
| 研究目錄 | 正文 11 章原本就可讀。完整目錄的每個章節色彩一致；只有緊湊浮動索引追蹤閱讀章節。點章節可走既有 hash。「單章閱讀」需使用者主動開啟，退出還原正文，列印顯示所有章；不用彈窗替代正文 | `mk-inspired.js/css`、`portfolio-polish.css`；`_qa/reader_first_browser.py` |
| 研究卡片／圖表／計畫 | 摘要、五力卡片及其他單純閱讀區塊不因 hover 浮起、也不裝成展開按鈕。真正可操作的方針篩選、詳情、圖例、計畫階段才提供 click／鍵盤狀態。保留來源連結與無 JS 原始內容 | `regional-analysis.js`、`research-editorial.css`、`portfolio-polish.css`；`_qa/research_visual_system.py`、`_qa/roadmap_interactions.py` |
| 聯絡、簡歷、試算 | 剪貼簿失敗有文字備援；列印只叫出系統對話，下載用實際 PDF。試算數值欄與滑桿同步，輸出／圖更新，重設回預設；不可用的損益兩平值顯示說明而非 NaN 或 0 假值 | `contact.js`、`resume.html`、`calculator.html` |
| AI 小助手與試算 dock | 兩按鈕共用位移時鐘，試算在左、AI 小助手在右、導覽提醒氣泡在上。固定命中區與預留氣泡尺寸，等待首輪佈局穩定才顯示，不因逐字顯示整組跳位。桌機保留既有控件避讓；粗指標且寬 ≤960px 或寬 ≤760px、高 ≤500px 的視窗固定右下角，不因捲動和章節而改位。頁尾留可捲空間讓按鈕下方的連結能移出遮擋；開啟對話時以 visual viewport 和 safe-area 因應軟鍵盤。動畫週期 2.7 秒、垂直振幅最大 6px，開啟對話、頁面隱藏、hover、鍵盤焦點或減少動態時停止推進 | `ai-assistant.js/css` 的 `mount`、`animateMotion`、`placeDock`；`_qa/ai-assistant_browser.py`、`_qa/unified_public_browser.py` |

## 小助手：對話與閱讀提醒是兩套狀態

- 這是前端規則與關鍵字比對，不是外接生成式 AI。輸入去空白、限 200 字，正規化大小寫、符號與全半形（NFKC）；中英文使用各自比對條件，依命中詞長度及數量排序。主要資料為 `knowledge`、`patterns`、`aliases`、`extra`、`shortSubjects`；主入口 `answerFor(question, context)`。資料只能來自已批准的公開頁面。
- 先辨識可獨立理解的新主題（例如「能力？」、「你的教育背景是什麼？」）；有明確關聯的追問（例如先問 Tomod’s 再問「那當店長多久？」）才使用上一主題。明確改問築心不能套用 Tomod’s。含糊就只問一句澄清，不編造、不強迫使用固定口令。
- 先用一至兩句回答，再附至多一個相關頁／章連結；非本站問題說明範圍。例：「缺貨怎麼處理？」→ `trend.html#strategy-01`；「查松本清的競爭分析」→ `trend.html#competition`；「研究資料是哪一年？」→ 說明不同統計期間，不合成同年。
- 對話上方保留四個指定快捷：自我介紹、產業分析、企管專長、聯絡方式；同時保留自由輸入、送出及關閉。快捷與自由輸入共用回覆與導覽。鍵盤 Escape 關閉並回焦點；同頁連結跳章，跨頁連結保留閱讀目標提示。QA 驗證 320px 及一般手機與桌機的遮擋、焦點、朗讀與 reduced motion。
- 聊天輸入和對話狀態留在當前頁記憶體，不寫進網站儲存、不上傳。閱讀提醒則可使用 sessionStorage 保存輪替時間／歷次提示狀態，以及章節高亮交接；這些不是對話內容。提醒依當前章與候選目的地避開重複引導；首次排程、打字、停留及間隔由程式的 `timing` 控制。減少動態時不逐字顯示。
- 已批准開場：「你好！我是黃博詩的 AI 數位分身，可以為您介紹他的企管專長、門市營運經歷與產業專案。想先了解哪一部分？」底部：「作品集問答｜依本站公開資料回答。」圓形機器人入口使用既有外圈微光；回覆先顯示打字提示再呈現完整文字（減少動態時跳過等待）。
