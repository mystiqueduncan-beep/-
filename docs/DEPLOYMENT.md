# 部署、權限與回復

正式環境是 GitHub Pages 專案網站 `https://mystiqueduncan-beep.github.io/-/`。發布來源為 `main` 的 `/(root)`，GitHub 管理 Pages 建置；沒有 Netlify、自建伺服器、AI 平台發布程式或必要的私密金鑰。不要把 source 換成 `/docs`。管理員可在 Settings → Pages 查來源；讀不到設定不代表需重設，仍可從 [github-pages Deployments](https://github.com/mystiqueduncan-beep/-/deployments/github-pages) 及公開檔案核對。

## 人工／CLI 流程

1. GitHub 開 repo、[Actions](https://github.com/mystiqueduncan-beep/-/actions) 與 Deployments，記錄最新 `main`、Pages 部署 SHA 與狀態。若不同，查工作是否待發布、出現失敗或最近有 PDF bot commit，不能用較舊分支覆蓋。
2. 有乾淨工作目錄後，從最新基準開分支。只改當次已授權檔案；用預覽、[測試](TESTING.md)、`git diff --check` 及 `git diff --stat` 核對。
3. 只 stage 變更檔案，`git diff --cached` 檢查機密、無關改動與文件同步，commit 後推**工作分支**。用 GitHub 網頁的 Compare & pull request，或 `gh pr create --base main --fill`。描述改動範圍、基準 SHA、證據、預期發布及回復。
4. 在 PR 的 Checks 看**最新 head**。有 `gh` 可跑 `gh pr view <PR>`、`gh pr checks <PR> --watch`。確認 main 沒有造成新衝突、核准審查符合 repo 設定。有新提交就重新確認測試結果，不以舊 head 綠燈合併。
5. 已授權且檢查全通過才選 GitHub 網頁 *Squash and merge*（若現行分支政策要求其他方式，按規則），或 `gh pr merge <PR> --squash --match-head-commit <reviewed-head-sha>`。禁止 `--admin`、force push、手動停用工作流或跳過 required checks。只有建立 PR 授權就停在 PR。
6. 合併不等於已上線。確認 GitHub Pages 這次部署為 success 且 SHA 符合；核對 main Actions 全通過，然後從實際網址打開受影響頁與互動。純文件 PR 的 HTML/CSS/JS/PDF 應與原基準相同；文件則以 GitHub main 連結核對。
7. 回報 PR、工作分支或 head SHA、合併 SHA、Actions、Pages 部署、實際頁面與未完成項。若遇權限、分支保護或機器環境限制，報告具體卡點及下一位能接手的命令。

```sh
git status --short
git fetch origin
git rev-parse origin/main
git log -1 --oneline origin/main
git switch -c work/short-scope origin/main
# 編輯、測試，再逐一 git add 已審查的檔案
git diff --cached --check
git commit -m "Describe the scoped change"
git push -u origin HEAD
```

[GitHub Pages 官方文件](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site) · [GitHub CLI 合併說明](https://cli.github.com/manual/gh_pr_merge)

## 發布後逐檔核對

在乾淨 checkout 以預期部署 SHA 執行 `python3 _qa/live_site_smoke.py`。現有 smoke 只覆蓋其常數列出的十個 HTML 及共用資產、並非所有頁面逐位元（不涵蓋試算、圖表索引或 PDF；簡歷 HTML 只查可載入及 icon）。因此補驗六頁、受影響的版號資產與 PDF。除非要重現 PR base，不用 `EXPECTED_BASE_SHA` 覆寫比較對象。

```sh
sha=$(git rev-parse HEAD)  # 先確認這是此次發布的 SHA
base='https://mystiqueduncan-beep.github.io/-'
out=$(mktemp)
for f in index.html contact.html trend.html data-visualization.html calculator.html resume.html resume.pdf; do
  curl -fsSL --retry 2 "$base/$f?verify=$sha" -o "$out" && cmp "$f" "$out" ||
    { printf '發布檔案待確認：%s\n' "$f"; rm -f "$out"; exit 1; }
done
rm -f "$out"
```

差異先區分傳播延遲、編譯轉換、舊快取、較新部署或檔案真的落後。不用 query 繞到測試站冒充正式站。另按 HTML 真正引用的 `?v=` 檢查改過的資產。Pages 的部署記錄和現場呈現兩者都要看。

## Actions 與 PDF 例外

- [.github/workflows/quality.yml](../.github/workflows/quality.yml)：唯讀，PR/main/手動觸發；品質測試不是發布動作。
- [resume-pr-validation.yml](../.github/workflows/resume-pr-validation.yml)：變更指定履歷路徑的 PR 或手動觸發，渲染兩頁 A4，留下 artifact。
- [resume-pdf.yml](../.github/workflows/resume-pdf.yml)：指定路徑推入 main 或手動觸發時，驗證 PDF，變動才由 Actions bot 推 PDF commit。因此履歷發布後另查最新 SHA，不要只看 PR 合併 SHA。GitHub 文件指出以 `GITHUB_TOKEN` 的 push 一般不會觸發 Pages build；即使已有 PDF commit 也要比對線上 bytes。必要時由有權限的維護者透過已核准 PR 交付產物／觸發正常發布，不索取廣泛權限或繞過規則。不要為純文件變更手動觸發 PDF 重產。

## 回復

記錄最後可信的線上 SHA、問題 SHA 和差異。從**最新 main**開回復分支；若為 squash／單一 commit，`git revert <sha>`；若確為 Git merge commit，核對第一父節點是 main 後用 `git revert -m 1 <merge-sha>`。PDF bot 後續 commit 若有影響，先檢查涉及哪個檔案，再決定是否精準回復，不連帶撤銷他人修正。跑原有驗收、提 revert PR、獲准後合併；重新冷載入、查部署 SHA 與實際內容。保留 Git 歷史，不 reset main、不刪工作流。
