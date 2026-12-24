# 交接紀錄

> 格式見 `AGENTS.md` §1：最新在最上方，每筆約 5 行，只留 3 筆。舊方向的紀錄在 `docs/archive/HANDOFF_LEGACY.md` 與 `HANDOFF_ARCHIVE.md`。

## 2026-12-24 · Claude Opus 5.6（籠邊五段重做）
- 壓上籠邊、頂膝、籠邊抱摔、換位脫離、靠籠起身改成自己擺關鍵格，已放回試看頁：https://claude.ai/artifact/8UFC2bPo9ukueJK5gyM1e3 （也換成定案身體）。腳本在 `pipeline/stock_test/keyed/`（`cage.py` 是共用抓法），做法和坑在同資料夾 README。遊戲本體沒動。
- 驗證：`check.cjs` 五段全過、都從頭播到尾；兩輪獨立挑錯，必修項目已改，最後一次的修改只有自己近拍看過。沒在真 iPhone 上看過，使用者還沒看。
- 已知小缺點：換位時紅方直起身的速度偏快；貼身處仍有幾公分小重疊。
- 下一步：同一套重做抱起摔、絆摔、裸絞、三角絞。

## 2026-12-24 · Claude Opus 5.6（寫實精細版：Makhachev、Topuria 新身體完成）
- 使用者說「身體是從建模就有問題了」→ 換成 Blender 官方 human base meshes（CC0）雕成的新身體，沿用原本的頭、手、手套、短褲、mixamorig 骨架和動作。引擎同意用 Unity，畫風等他看完再選。
- 換選手流程和體型設定做好了：`pipeline/stock_test/real/newbody/README.md`、`body.json`。備份和兩人的 GLB：專案檔案 `fighters/<makhachev|topuria>_work/new_body/`。
- 肩膀是必過項目（他圈過轉身後踢肩膀凹掉）：兩人八招取樣最扁處 0.92（舊身體 0.73），肩頭尖凸、頭頂破洞修了；脖子重做成單層皮膚，48 段動作近拍看過（轉身肘頭轉到極限時下巴下方還有一小段鋸齒）。這些修正在試看頁程式裡，GLB 沒有，搬 Unity 要重做。
- 試看頁等使用者看：https://claude.ai/artifact/RhHgzNBAEaJxLh85e3kwyZ 。沒在真 iPhone 上跑。遊戲本體沒動。
- 下一步：使用者選定畫風和體型 → 把肩膀修正烤進模型、減面，搬進 Unity。

## 2026-12-24 · Claude Opus 5.6（全防守、推開脫離、十字固重做）
- 三段照 EA UFC 重擺，已放回試看頁：https://claude.ai/artifact/8PP7Lj59UfRoGXcJioxBr7 。腳本 `pipeline/stock_test/keyed/` 的 `grd.py`、`brk.py`、`tap.py`，做法和坑在同資料夾 README。遊戲本體沒動。
- 驗證：`check.cjs` 三段全過、八段都從頭播到尾；三輪獨立挑錯，必修項目已改，最後一次的修改只有自己近拍看過。沒在真 iPhone 上看過，使用者還沒看。
- 已知小缺點：全防守抱頭時手掌偏高、十字固挺髖幅度小。
- 下一步：同一套重做籠邊五段，再來抱起摔、絆摔、裸絞、三角絞。
