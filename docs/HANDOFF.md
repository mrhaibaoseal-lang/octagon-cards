# 交接紀錄

> 格式見 `AGENTS.md` §1：最新在最上方，每筆約 5 行，只留 3 筆。舊方向的紀錄在 `docs/archive/HANDOFF_LEGACY.md` 與 `HANDOFF_ARCHIVE.md`。

## 2026-12-24 · Claude Opus 5.6（寫實精細版：Makhachev 新身體底模完成）
- 使用者說「身體是從建模就有問題了」→ 換成 Blender 官方 human base meshes（CC0）雕成的新身體，沿用原本的頭、手、手套、短褲、mixamorig 骨架和動作。引擎同意用 Unity，畫風等他看完再選。
- 肩膀是必過項目（他圈過轉身後踢肩膀凹掉）：加輔助骨和形狀還原，八招每招抽 8 個時間點，最扁處 0.92 以上（舊身體 0.73）。輔助骨和還原只在試看頁，GLB 還沒有，搬 Unity 要重做或烤成修正形狀。
- 試看頁已更新、等使用者看：https://claude.ai/artifact/RhHgzNBAEaJxLh85e3kwyZ 。沒在真 iPhone 上跑。遊戲本體沒動。
- 做法：`pipeline/stock_test/real/newbody/README.md`；備份：專案檔案 `fighters/makhachev_work/new_body/`。
- 下一步：同一個底模做 Topuria（刺青重貼），再把體型、肌肉做成每位選手的設定檔。

## 2026-12-24 · Claude Opus 5.6（接入 GPT 的「站不穩」）
- GPT 交回的 `站不穩.glb` 格式全對，已用 `strike/defense/addwob.py` 接進站立防守試看頁，姿勢和節奏沒改：https://claude.ai/artifact/FS4fgVwBYipmgpoCTrxc5k 。遊戲本體沒動。
- 驗證：手臂扭轉、抽動、穿模、腳滑、脖子都過；`check.cjs` 只剩踉蹌時低頭一項 ✗，屬於動作本身，保留。其他四段重跑全過。沒在真 iPhone 上跑、聲音沒聽過，沒做獨立審查。
- 使用者 2026-12-24 看過說「可以」。下一步：第 3 批（轉身後踢、轉身肘、飛膝、假動作、進場、勝利慶祝）已做好，見下一筆。

## 2026-12-23 · Claude Opus 5.6（站立第 3 批：轉身後踢、後旋踢、轉身肘、飛膝、假動作、進場、勝利慶祝）
- 七段都用真人動捕，試看頁做好等使用者看：https://claude.ai/artifact/Nj8LPktRu8kgAZ5RLoTe6M 。遊戲本體沒動。
- 腳本、片段編號、做法：`pipeline/stock_test/strike3/README.md`；備份與可進 Unity 的 GLB：專案檔案 `gameplay/站立第3批試作/`。
- 驗證：`check.cjs` 七段無 ✗、`regress.cjs` 對照組全對、正面側面和手機直式從頭播放看過。沒在真 iPhone 上跑、聲音沒聽過。
- 下一步：等新身體底模定案，從 `strike.json` 重套，再修穿模、手指、脖子。

