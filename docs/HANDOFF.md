# 交接紀錄

> 格式見 `AGENTS.md` §1：最新在最上方，每筆約 5 行，只留 3 筆。舊方向的紀錄在 `docs/archive/HANDOFF_LEGACY.md` 與 `HANDOFF_ARCHIVE.md`。

## 2026-12-24 · Claude Opus 5.6（抱摔與地面改成自己擺關鍵格）
- 雙腿抱摔、防摔、側壓轉騎乘、倒地起身照 EA UFC 重擺，不再套動捕：https://claude.ai/artifact/8PP7Lj59UfRoGXcJioxBr7 。做法和坑在 `pipeline/stock_test/keyed/README.md`。遊戲本體沒動。
- `check.cjs` 新增硬性規則「手腳插進身體」（骨頭中線在身體裡超過 6 公分就不過），對照組全部正確。
- 驗證：四段檢查全過、從頭播過、近拍多角度看過；兩輪獨立挑錯的必修項目已改。沒在真 iPhone 上看過，使用者還沒看。
- 下一步：同一套重做全防守、推開脫離、十字固（已從試看頁收起），再來籠邊五段、抱起摔、絆摔、裸絞、三角絞。Makhachev 新身體抱腿時大腿還會陷約 12 公分，體型定案後再對。

## 2026-12-24 · Claude Opus 5.6（Unity 打包流程）
- 新增 `unity/`（Unity 6000.7.1f1 測試專案）和 `.github/workflows/unity-ios.yml`（雲端輸出，另有 Windows 輸出的備用做法）。說明見 `unity/README.md`。舊 App 和舊打包流程沒動。
- 驗證：腳本對著 6000.7.1f1 的程式庫編譯過；映像檔下載、IPA 檢查、Windows 腳本用假資料自測過。**還沒用真的 Unity 輸出過，也還沒有 IPA**。
- 要使用者做：在 GitHub Secrets 設 `UNITY_EMAIL`、`UNITY_PASSWORD`，或選擇從他的電腦輸出。
- 下一步：設好後手動執行 workflow，IPA 裝到手機確認，再決定私人素材怎麼進雲端。

## 2026-12-24 · Claude Opus 5.6（站立動作用新標準重驗穿模，含手腳插進自己身體）
- 第 3 批修了轉身肘、勝利慶祝（改單人）、進場（抬頭）：https://claude.ai/artifact/Nj8LPktRu8kgAZ5RLoTe6M 。被擊倒修了倒地後浮空：https://claude.ai/artifact/PRwt3cBF6r7X3wcejjgNYe 。其他 13 段沒有看得出來的穿模，沒改。
- 新工具 `strike3/` 的 `skin.cjs`、`low.cjs`、`settle.cjs`，說明在同資料夾 README。遊戲本體沒動。
- 驗證：`check.cjs` 除 GPT 站不穩的低頭（屬動作本身）外全過，近拍多角度看過。沒在真 iPhone 上跑。
- 下一步：新身體定案後，站立動作一次重套；轉身後踢的肩膀凹陷等那時再看。
