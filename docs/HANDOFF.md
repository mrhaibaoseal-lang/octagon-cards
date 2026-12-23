# 交接紀錄

> 格式見 `AGENTS.md` §1：最新在最上方，每筆約 5 行，只留 3 筆。舊方向的紀錄在 `docs/archive/HANDOFF_LEGACY.md` 與 `HANDOFF_ARCHIVE.md`。

## 2026-12-23 · Claude Opus 5.6（第一批三位的頭：Holloway、Poirier、Pereira）
- 使用者看第一版說「三個頭型都有問題、都不夠像、Pereira 眼皮腫」。已改第二版：照照片輪廓修頭型（`shape.py`）、重畫眼睛、鬢角髮線；**等使用者看**，對照圖在 project files `fighters/batch1/heads_vs_photos_v2.jpg`。
- 驗證：頭型輪廓、眼皮、五官比例改成硬性檢查，三位全過，上一版 Pereira 會被擋下；獨立挑錯 1 次；Makhachev 重建仍完全相同。沒重跑認人測試（太鬆）、沒在真 iPhone 上跑。
- 使用者接著說「佩雷拉人中的鬍子不像」：三位的上唇鬍和嘴唇都改成照照片量的形狀，放大圖 `fighters/batch1/mustache_vs_photos.jpg`，等他看。
- 沒修完：Holloway 嘴角略往下、Pereira 眉頭略尖。Pereira 是光頭（比賽造型）。備份在 `fighters/<名字>_work/`。
- 下一步：使用者認可後，接 main 的 `pipeline/gnm_test/fighters/` 身體（PR 4 已合併），把頭和身體的設定檔合成一份；本檔會跟 main 衝突，合併時處理。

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
