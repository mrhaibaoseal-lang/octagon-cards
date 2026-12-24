# 交接紀錄

> 格式見 `AGENTS.md` §1：最新在最上方，每筆約 5 行，只留 3 筆。舊方向的紀錄在 `docs/archive/HANDOFF_LEGACY.md` 與 `HANDOFF_ARCHIVE.md`。

## 2026-12-24 · Claude Opus 5.6（寫實精細版：Makhachev、Topuria 新身體完成）
- 使用者說「身體是從建模就有問題了」→ 換成 Blender 官方 human base meshes（CC0）雕成的新身體，沿用原本的頭、手、手套、短褲、mixamorig 骨架和動作。引擎同意用 Unity，畫風等他看完再選。
- 換選手流程和體型設定做好了：`pipeline/stock_test/real/newbody/README.md`、`body.json`。備份和兩人的 GLB：專案檔案 `fighters/<makhachev|topuria>_work/new_body/`。
- 肩膀是必過項目（他圈過轉身後踢肩膀凹掉）：兩人八招取樣最扁處 0.92（舊身體 0.73），肩頭尖凸、頭頂破洞修了；脖子重做成單層皮膚，48 段動作近拍看過（轉身肘頭轉到極限時下巴下方還有一小段鋸齒）。這些修正在試看頁程式裡，GLB 沒有，搬 Unity 要重做。
- 試看頁等使用者看：https://claude.ai/artifact/RhHgzNBAEaJxLh85e3kwyZ 。沒在真 iPhone 上跑。遊戲本體沒動。
- 下一步：使用者選定畫風和體型 → 把肩膀修正烤進模型、減面，搬進 Unity。

## 2026-12-24 · Claude Opus 5.6（全部站立動作套到新身體）
- 22 招 × 兩人出手＝44 段一次套到 Makhachev、Topuria 新身體，體型改了可整套重跑。做法和重跑指令在 `pipeline/stock_test/newbody_takes/README.md`。遊戲本體沒動。
- 驗證：用外皮量穿模和踩地、44 段連續畫面看過、最難的幾段近拍多角度；手臂插入最深約 2 公分（格擋交叉處約 3）。沒在真 iPhone 上看過。
- 脖子已換成修好的版本，試看頁 https://claude.ai/artifact/R5hpSp1txbriNvvFiit8d9 已交給使用者，等他看身材和動作。
- 下一步：身材有調就整套重跑；轉身肘 0.46 秒下巴下方還有一小段鋸齒（屬身體）。

## 2026-12-24 · Claude Opus 5.6（抱摔與地面改成自己擺關鍵格）
- 雙腿抱摔、防摔、側壓轉騎乘、倒地起身照 EA UFC 重擺，不再套動捕：https://claude.ai/artifact/8PP7Lj59UfRoGXcJioxBr7 。做法和坑在 `pipeline/stock_test/keyed/README.md`。遊戲本體沒動。
- `check.cjs` 新增硬性規則「手腳插進身體」（骨頭中線在身體裡超過 6 公分就不過），對照組全部正確。
- 驗證：四段檢查全過、從頭播過、近拍多角度看過；兩輪獨立挑錯的必修項目已改。沒在真 iPhone 上看過，使用者還沒看。
- 下一步：同一套重做全防守、推開脫離、十字固（已從試看頁收起），再來籠邊五段、抱起摔、絆摔、裸絞、三角絞。Makhachev 新身體抱腿時大腿還會陷約 12 公分，體型定案後再對。
