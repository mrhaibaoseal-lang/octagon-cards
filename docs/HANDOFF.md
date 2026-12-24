# 交接紀錄

> 格式見 `AGENTS.md` §1：最新在最上方，每筆約 5 行，只留 3 筆。舊方向的紀錄在 `docs/archive/HANDOFF_LEGACY.md` 與 `HANDOFF_ARCHIVE.md`。

## 2026-12-24 · Claude Opus 5.6（抱起摔、絆摔、裸絞、三角絞重做）
- 四段改成自己擺關鍵格，已放回試看頁：https://claude.ai/artifact/RaGTboToW1sAXp8M9uiFbz （也換成定案身體）。腳本在 `pipeline/stock_test/keyed/`，新增 `tune.py` 自動清重疊、`why.py` 找穿模，做法和坑在同資料夾 README。遊戲本體沒動。
- 驗證：`check.cjs` 四段全過、都從頭播到尾；兩輪獨立挑錯，指出的必修項目已改，最後一次的修改只有自己近拍看過。沒在真 iPhone 上看過，使用者還沒看。
- 已知小缺點：降伏技貼身處仍有幾公分小重疊；絆摔的勾腿從背面看不太明顯。
- 還沒驗證：17 段用的是定案的舊身體，寫實版新身體還沒套上。雙腿抱摔換 Makhachev 新身體時，抱腿那下大腿會陷約 12 公分，等使用者定了體型再對；其他段換身體後也要重跑 `check.cjs`。
- 下一步：地面打擊、其餘地面轉換、纏抱由新工作串接手，先讀 `pipeline/stock_test/keyed/README.md`。GPT 的騎乘砸拳已定案，不要動。使用者看完三頁 17 段的回饋由「製作纏鬥與地面動畫」工作串處理。

## 2026-12-24 · Claude Opus 5.6（寫實精細版：新身體修背溝，頭要重做）
- Makhachev、Topuria 的新身體（Blender 官方 CC0 底模、沿用 mixamorig 骨架）已在試看頁，等使用者選畫風和體型：https://claude.ai/artifact/RhHgzNBAEaJxLh85e3kwyZ 。換選手流程、體型設定、檢查：`pipeline/stock_test/real/newbody/README.md`；備份和 GLB 在專案檔案 `fighters/<makhachev|topuria>_work/new_body/`。
- 使用者說背上的縫太誇張：背溝雕到 3.4 公分，改成約 1.3 公分；同時修掉上背橫線、肩頭尖角、側腰摺痕、Topuria 短褲穿出的皮膚、胸口髒斑。腋下後緣還有一點小摺角。這次只抽看試看頁的幾招，沒有重拍全部動作。
- 使用者說頭放在寫實版也醜：同一顆頭換打光、去貼圖比過，主因是臉型（當初為手繪風放大 1.15 倍），打光其次。Tripo 等他看過新的頭再決定。
- 肩膀、脖子的每格修正在試看頁程式裡，GLB 沒有，搬 Unity 要重做。沒在真 iPhone 上跑。遊戲本體沒動。
- 下一步：用 `pipeline/fighter` 的高解析照片貼圖重做兩顆頭（臉型 1.0），接上身體給他看。

## 2026-12-24 · Claude Opus 5.6（籠邊五段重做）
- 壓上籠邊、頂膝、籠邊抱摔、換位脫離、靠籠起身改成自己擺關鍵格，已放回試看頁：https://claude.ai/artifact/8UFC2bPo9ukueJK5gyM1e3 （也換成定案身體）。腳本在 `pipeline/stock_test/keyed/`（`cage.py` 是共用抓法），做法和坑在同資料夾 README。遊戲本體沒動。
- 驗證：`check.cjs` 五段全過、都從頭播到尾；兩輪獨立挑錯，必修項目已改，最後一次的修改只有自己近拍看過。沒在真 iPhone 上看過，使用者還沒看。
- 已知小缺點：換位時紅方直起身的速度偏快；貼身處仍有幾公分小重疊。
- 下一步：同一套重做抱起摔、絆摔、裸絞、三角絞。
