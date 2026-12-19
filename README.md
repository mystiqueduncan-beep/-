# 黃博詩個人作品集

[開啟正式網站](https://mystiqueduncan-beep.github.io/-/) · [GitHub Actions](https://github.com/mystiqueduncan-beep/-/actions)

以門市營運、產業研究與財務分析為主題的日系雜誌風個人作品集。採靜態 HTML、CSS、JavaScript，透過 GitHub Pages 發布；前台沒有伺服器程式、資料庫、生成式 AI 服務或必要的 Node 建置。桌機、平板及手機使用同一份頁面，六個舊手機網址只為保留相容。

| 頁面 | 用途 |
| --- | --- |
| [首頁](index.html) | 作品集介紹、核心能力、工作經歷及相關入口 |
| [個人與聯絡](contact.html) | 個人資料、教育背景、聯絡與簡歷入口 |
| [藥妝產業研究](trend.html) | 市場、品牌、消費、區域營運提案、圖表與來源 |
| [圖表索引](data-visualization.html) | 三類資料的閱讀提示，連回原圖表，非第二份資料 |
| [線上損益試算](calculator.html) | 檢視藥妝門市損益兩平及敏感度 |
| [企業財報戰情室](dashboard.html) | 統一超 2024–2025 合併單季財報、季度篩選、圖表及本機資料匯入 |
| [個人簡歷](resume.html) | 網頁預覽、系統列印、下載兩頁 A4 的 [PDF](resume.pdf) |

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

開啟 <http://127.0.0.1:8000/> 預覽，勿以 `file://` 代替；本機根路徑與正式站的 `/-/` 不同，部署仍須驗專案子路徑。GitHub 網站上的 Markdown 連結用來找原始檔，完整畫面請從正式站或 HTTP 預覽開啟。

本文件取代舊版 README 對雙版本路由及舊版問答設計等過時做法的說明。舊測試、[稽核報告](_audit/report.md)和 [Git 歷史](https://github.com/mystiqueduncan-beep/-/commits/main/)保留供比對，不作為重建舊設計的指示。
