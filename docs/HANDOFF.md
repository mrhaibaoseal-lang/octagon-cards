# 交接紀錄

> 格式見 `AGENTS.md` §1：最新在最上方，每筆約 5 行，只留 3 筆。舊方向的紀錄在 `docs/archive/HANDOFF_LEGACY.md` 與 `HANDOFF_ARCHIVE.md`。

## 2026-12-24 · Claude Opus 5.6（寫實精細版：Makhachev、Topuria 新身體完成）
- 使用者說「身體是從建模就有問題了」→ 換成 Blender 官方 human base meshes（CC0）雕成的新身體，沿用原本的頭、手、手套、短褲、mixamorig 骨架和動作。引擎同意用 Unity，畫風等他看完再選。
- 換選手流程和體型設定做好了：`pipeline/stock_test/real/newbody/README.md`、`body.json`。備份和兩人的 GLB：專案檔案 `fighters/<makhachev|topuria>_work/new_body/`。
- 肩膀是必過項目（他圈過轉身後踢肩膀凹掉）：兩人八招取樣最扁處 0.92（舊身體 0.73），肩頭尖凸、脖子裂片、頭頂破洞都修了。這些修正在試看頁程式裡，GLB 沒有，搬 Unity 要重做。
- 試看頁等使用者看：https://claude.ai/artifact/RhHgzNBAEaJxLh85e3kwyZ 。沒在真 iPhone 上跑。遊戲本體沒動。
- 下一步：使用者選定畫風和體型 → 把肩膀修正烤進模型、減面，搬進 Unity。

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
