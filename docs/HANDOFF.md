# 交接紀錄

> 格式見 `AGENTS.md` §1：最新在最上方，每筆約 5 行，只留 3 筆。舊方向的紀錄在 `docs/archive/HANDOFF_LEGACY.md` 與 `HANDOFF_ARCHIVE.md`。

## 2026-12-23 · Claude Opus 5.6（量產選手工具：頭）
- 使用者同意加速計畫：Opus 5.6 製作、出圖前先檢查與認人、一批 3 位一起看；像本人優先於速度。做法見 `pipeline/fighter/README.md`。
- 驗證：設定檔重建的 Makhachev 跟認可版逐位元相同；故意做壞的 5 種都抓得到；認人測試大圖與小圖都選中本人。
- Makhachev 的頭髮和鬍子改過，使用者說「超好看」，定案為 `configs/makhachev.json`，也是新選手的預設畫法；成品在 project files `fighters/makhachev_work/v2_hair/`（多一個 `Tufts` 網格＝鬍子邊緣短毛）。
- 下一步：接上身體（另一工作串在做）的設定，再試做 Holloway、Poirier、Pereira；先確認五官換算在第二張臉上正確。

## 2026-12-23 · Claude Sonnet（第二位選手 Makhachev：頭定案）
- 使用者看過上色版說「很像了」，頭就定這版；做法與備份位置見 `pipeline/gnm_test/makhachev/README.md`。
- 使用者決定：骨架、身體、動畫全部共用；每人只改體型（輕／中／重範本）、膚色、刺青，加上頭和短褲；不做女選手；專屬動作第一版不做。
- 驗證：同鏡頭疊照片比過、多角度放大看過；還沒接身體、沒在真 iPhone 上跑。Makhachev 左架，打算用鏡像動作（未實測）。
- 下一步：做身體（`docs/NEW_FIGHTER.md` 步驟 5～7），以 Topuria 的身體為共用基底調體型；★身體灰模或上色先給使用者看。

## 2026-12-23 · Claude（打擊感第二版、交接到 Claude Code 專案）
- 拆招試玩改了打擊感：四種真人受擊動作、輕中重三級停格、鏡頭推近、打擊光與汗水、拳頭拖影、重拳背景壓暗、新音效。**使用者說「太猛了、我超愛」，已通過，之後的招式照這個標準。**
- 驗證：隨機連打 60 秒約 280 招沒有異常格、直橫向按鈕可按；聲音只看過頻率沒聽過，沒在真 iPhone 上跑。
- 使用者要把工作搬到 Claude Code 專案，接下來兩件事：做其他選手的模型（看 `docs/NEW_FIGHTER.md`）、重新討論玩法（看 `docs/GAMEPLAY_RESET.md`）。
- 照片、模型、動作檔不在 repo，在使用者的私人備份 artifact，取回方法見 `docs/NEW_FIGHTER.md`。
- 下一步：先定玩法再決定要補哪些動作；選手模型可以同時做，先請使用者選第二位。
