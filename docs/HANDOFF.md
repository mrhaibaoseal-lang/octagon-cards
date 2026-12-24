# 交接紀錄

> 格式見 `AGENTS.md` §1：最新在最上方，每筆約 5 行，只留 3 筆。舊方向的紀錄在 `docs/archive/HANDOFF_LEGACY.md` 與 `HANDOFF_ARCHIVE.md`。

## 2026-12-24 · Claude Opus 5.6（寫實精細版：Makhachev、Topuria 新身體完成）
- 使用者說「身體是從建模就有問題了」→ 換成 Blender 官方 human base meshes（CC0）雕成的新身體，沿用原本的頭、手、手套、短褲、mixamorig 骨架和動作。引擎同意用 Unity，畫風等他看完再選。
- 換選手流程和體型設定做好了：`pipeline/stock_test/real/newbody/README.md`、`body.json`。備份和兩人的 GLB：專案檔案 `fighters/<makhachev|topuria>_work/new_body/`。
- 肩膀是必過項目（他圈過轉身後踢肩膀凹掉）：兩人八招取樣最扁處 0.92（舊身體 0.73），肩頭尖凸、脖子裂片、頭頂破洞都修了。這些修正在試看頁程式裡，GLB 沒有，搬 Unity 要重做。
- 試看頁等使用者看：https://claude.ai/artifact/RhHgzNBAEaJxLh85e3kwyZ 。沒在真 iPhone 上跑。遊戲本體沒動。
- 下一步：使用者選定畫風和體型 → 把肩膀修正烤進模型、減面，搬進 Unity。

## 2026-12-24 · Claude Opus 5.6（站立動作用新標準重驗穿模，含手腳插進自己身體）
- 第 3 批修了轉身肘、勝利慶祝（改單人）、進場（抬頭）：https://claude.ai/artifact/Nj8LPktRu8kgAZ5RLoTe6M 。被擊倒修了倒地後浮空：https://claude.ai/artifact/PRwt3cBF6r7X3wcejjgNYe 。其他 13 段沒有看得出來的穿模，沒改。
- 新工具 `strike3/` 的 `skin.cjs`、`low.cjs`、`settle.cjs`，說明在同資料夾 README。遊戲本體沒動。
- 驗證：`check.cjs` 除 GPT 站不穩的低頭（屬動作本身）外全過，近拍多角度看過。沒在真 iPhone 上跑。
- 下一步：新身體定案後，站立動作一次重套；轉身後踢的肩膀凹陷等那時再看。

## 2026-12-24 · Claude Opus 5.6（接入 GPT 的「站不穩」）
- GPT 交回的 `站不穩.glb` 格式全對，已用 `strike/defense/addwob.py` 接進站立防守試看頁，姿勢和節奏沒改：https://claude.ai/artifact/FS4fgVwBYipmgpoCTrxc5k 。遊戲本體沒動。
- 驗證：手臂扭轉、抽動、穿模、腳滑、脖子都過；`check.cjs` 只剩踉蹌時低頭一項 ✗，屬於動作本身，保留。其他四段重跑全過。沒在真 iPhone 上跑、聲音沒聽過，沒做獨立審查。
- 使用者 2026-12-24 看過說「可以」。下一步：第 3 批（轉身後踢、轉身肘、飛膝、假動作、進場、勝利慶祝）已做好，見下一筆。
