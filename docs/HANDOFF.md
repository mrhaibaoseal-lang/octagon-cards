# 交接紀錄

> 格式見 `AGENTS.md` §1：最新在最上方，每筆約 5 行，只留 3 筆。舊方向的紀錄在 `docs/archive/HANDOFF_LEGACY.md` 與 `HANDOFF_ARCHIVE.md`。

## 2026-12-24 · Claude Opus 5.6（站立動作用新標準重驗穿模，含手腳插進自己身體）
- 第 3 批修了轉身肘、勝利慶祝（改單人）、進場（抬頭）：https://claude.ai/artifact/Nj8LPktRu8kgAZ5RLoTe6M 。被擊倒修了倒地後浮空：https://claude.ai/artifact/PRwt3cBF6r7X3wcejjgNYe 。其他 13 段沒有看得出來的穿模，沒改。
- 新工具 `strike3/` 的 `skin.cjs`、`low.cjs`、`settle.cjs`，說明在同資料夾 README。遊戲本體沒動。
- 驗證：`check.cjs` 除 GPT 站不穩的低頭（屬動作本身）外全過，近拍多角度看過。沒在真 iPhone 上跑。
- 下一步：新身體定案後，站立動作一次重套；轉身後踢的肩膀凹陷等那時再看。

## 2026-12-24 · Claude Opus 5.6（接入 GPT 的「站不穩」）
- GPT 交回的 `站不穩.glb` 格式全對，已用 `strike/defense/addwob.py` 接進站立防守試看頁，姿勢和節奏沒改：https://claude.ai/artifact/FS4fgVwBYipmgpoCTrxc5k 。遊戲本體沒動。
- 驗證：手臂扭轉、抽動、穿模、腳滑、脖子都過；`check.cjs` 只剩踉蹌時低頭一項 ✗，屬於動作本身，保留。其他四段重跑全過。沒在真 iPhone 上跑、聲音沒聽過，沒做獨立審查。
- 使用者 2026-12-24 看過說「可以」。下一步：第 3 批（轉身後踢、轉身肘、飛膝、假動作、進場、勝利慶祝）已做好，見下一筆。

## 2026-12-23 · Claude Opus 5.6（站立第 3 批：轉身後踢、後旋踢、轉身肘、飛膝、假動作、進場、勝利慶祝）
- 七段都用真人動捕，試看頁做好等使用者看：https://claude.ai/artifact/Nj8LPktRu8kgAZ5RLoTe6M 。遊戲本體沒動。
- 腳本、片段編號、做法：`pipeline/stock_test/strike3/README.md`；備份與可進 Unity 的 GLB：專案檔案 `gameplay/站立第3批試作/`。
- 驗證：`check.cjs` 七段無 ✗、`regress.cjs` 對照組全對、正面側面和手機直式從頭播放看過。沒在真 iPhone 上跑、聲音沒聽過。
- 下一步：等新身體底模定案，從 `strike.json` 重套，再修穿模、手指、脖子。
