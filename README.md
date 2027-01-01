# 黃博詩個人作品集

[開啟正式網站](https://mystiqueduncan-beep.github.io/-/) · [GitHub Actions](https://github.com/mystiqueduncan-beep/-/actions)

以門市營運、產業研究與財務分析為主題的日系雜誌風個人作品集。採靜態 HTML、CSS、JavaScript，透過 GitHub Pages 發布；前台沒有伺服器程式、資料庫、生成式 AI 服務或必要的 Node 建置。桌機、平板及手機使用同一份頁面，六個舊手機網址只為保留相容。

| 頁面 | 用途 |
| --- | --- |
| [首頁](index.html) | 簡介、精選作品 |
| [關於我](contact.html) | 教育背景、核心管理能力、工作經歷與聯絡方式 |
| [市場研究](trend.html) | 產業背景、市場走勢與商品結構、消費需求、消費通路、市場展望與研究結論及來源 |
| [圖表索引](data-visualization.html) | 三類資料的閱讀提示，連回原圖表，非第二份資料 |
| [線上損益試算](calculator.html) | 檢視藥妝門市損益兩平及敏感度 |
| [企業財務分析](dashboard.html) | 佑全 2024–2025 個別單季財報、季度篩選、圖表及本機資料匯入 |
| [商務策略提案](pitch.html) | 佑全公開個別財報延伸的六頁互動提案、SWOT 與策略驗證方案；[六頁 PDF](assets/pitch-6929-2024-2025.pdf) |
| 舊簡歷網址 | 導向聯絡頁；不再提供獨立簡歷與 PDF。 |

## 期末作業單一 HTML

市場研究、線上損益試算、企業財務分析與商務策略提案的正式頁均為可分別下載、直接開啟的單一 HTML，內嵌本地 CSS／JavaScript、圖示與資料。Chart.js、SheetJS 及字型仍按原本的 CDN 方式載入；跨頁導覽在本機檔案模式會帶往正式網站，原有站內導覽不變。無網路時保留原 HTML、圖表備援或文字試算。策略提案的專用下載／列印控制使用網站同一份版本化 PDF；單檔本機開啟時可連至正式站 PDF（需要網路），離線仍支援瀏覽器原生網頁列印六頁。

維護共用資產仍在 `assets/`；四個頁面標有 `data-single-tag` 的區塊是產生內容，不直接修改。新增或修改共用資產後執行 `python3 _qa/single_html.py`，再執行 `python3 _qa/single_html.py --check` 與完整 CI；不要保留不同步的內嵌副本。

## 維護入口

- [AGENTS.md 核心規則](AGENTS.md)：人工與 AI 都先讀。
- [架構](docs/ARCHITECTURE.md) · [設計系統](docs/DESIGN_SYSTEM.md) · [互動](docs/INTERACTIONS.md)
- [內容與來源](docs/CONTENT_POLICY.md) · [測試](docs/TESTING.md) · [部署及回復](docs/DEPLOYMENT.md)
- [跨平台接手指令](docs/AI_HANDOVER.md) · [版本紀錄](CHANGELOG.md)

```sh
git clone https://github.com/mystiqueduncan-beep/-.git portfolio
cd portfolio
python3 -m http.server 8000 --bind 127.0.0.1
```

開啟 <http://127.0.0.1:8000/> 預覽，完整網站測試勿以 `file://` 代替（四項單檔作品另驗本機開啟）；本機根路徑與正式站的 `/-/` 不同，部署仍須驗專案子路徑。GitHub 網站上的 Markdown 連結用來找原始檔，完整畫面請從正式站或 HTTP 預覽開啟。

本文件取代舊版 README 對雙版本路由及舊版問答設計等過時做法的說明。舊測試、[稽核報告](_audit/report.md)和 [Git 歷史](https://github.com/mystiqueduncan-beep/-/commits/main/)保留供比對，不作為重建舊設計的指示。

七個正式頁共用六項主導覽：首頁、市場研究、損益試算、財務分析、策略提案、關於我。依手冊步驟，AI 小助手保持全站唯一懸浮入口；首頁四張作品卡按市場研究、損益試算、財務分析、策略提案排列，不新增編號。
