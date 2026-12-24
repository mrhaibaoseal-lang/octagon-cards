# 交接紀錄

> 格式見 `AGENTS.md` §1：最新在最上方，每筆約 5 行，只留 3 筆。舊方向的紀錄在 `docs/archive/HANDOFF_LEGACY.md` 與 `HANDOFF_ARCHIVE.md`。

## 2026-12-24 · Claude Opus 5.6（地面打擊九段、地面轉換六段）
- 地面打擊在 https://claude.ai/artifact/AwEknn6JAADMYBid7Quaum ；使用者看過，只嫌「打身體」怪，要自己拿給 GPT 重做：`bod` 不要改，等檔案回來用 `grapple/ground/impglb.py` 接。
- 新增半防守過腿、橋式翻身、半防守翻身、龜式取背、跳進砸拳、躺著上踢：https://claude.ai/artifact/WKMWx1XWPgJcJHFZk2fUXA 。腳本和坑在 `pipeline/stock_test/keyed/README.md`「第六批」。舊的騎乘砸拳和遊戲本體沒動。
- 驗證：`check.cjs` 六段全過、`live.cjs` 都播到尾，自己兩個角度近看過。沒有另外找人挑錯，沒在真 iPhone 上看過，使用者還沒看這六段。
- 已知：貼身處有幾公分重疊；跳進砸拳落地時左腳滑約 15 公分。
- 下一步：纏抱（進入、單邊抱、雙邊抱、抱頭頂膝、後抱、各種摔、短拳和肘擊）。

## 2026-12-24 · Claude Opus 5.6（寫實精細版：Makhachev 換上照片做的頭）
- 舊的頭醜，主因是臉型被放大，不是光影。Makhachev 已改成真實比例、五官取自照片，放進試看頁：https://claude.ai/artifact/RhHgzNBAEaJxLh85e3kwyZ 。背溝、後頸髒塊、臉頰黑痕也修了。遊戲本體沒動。
- 做法：`pipeline/stock_test/real/newbody/README.md`「換上照片做的頭」；設定 `pipeline/fighter/configs/makhachev_real.json`；備份在專案檔案 `fighters/makhachev_work/photo_v3/`。
- 驗證：同鏡頭跟照片並排、八招各抽三格近拍。沒驗證：真 iPhone、其他動作、`check.py` 沒重跑。
- 已知：鬍子比本人薄；脖子側面近看有一條淡細線；頭轉到極限時下巴下方一小段鋸齒。
- 同日再修：背溝改成約 0.6 公分並放寬（兩人），播放時每格修正脊椎過彎（`hd.js` 的 `posture`）。使用者還沒回覆這版。轉身後踢的動作由另一個工作串重做，做好要換進試看頁再檢查。
- 下一步：Topuria 用同一套做法重做頭（在等臉型資料重算），`hd.js` 的 `REAL` 加 `t`。畫風（寫實或 2000 年）、體型、要不要買 Tripo 等使用者決定。

## 2026-12-24 · Claude Opus 5.6（抱起摔、絆摔、裸絞、三角絞重做）
- 四段改成自己擺關鍵格，已放回試看頁：https://claude.ai/artifact/RaGTboToW1sAXp8M9uiFbz （也換成定案身體）。腳本在 `pipeline/stock_test/keyed/`，新增 `tune.py` 自動清重疊、`why.py` 找穿模，做法和坑在同資料夾 README。遊戲本體沒動。
- 驗證：`check.cjs` 四段全過、都從頭播到尾；兩輪獨立挑錯，指出的必修項目已改，最後一次的修改只有自己近拍看過。沒在真 iPhone 上看過，使用者還沒看。
- 已知小缺點：降伏技貼身處仍有幾公分小重疊；絆摔的勾腿從背面看不太明顯。
- 還沒驗證：17 段用的是定案的舊身體，寫實版新身體還沒套上。雙腿抱摔換 Makhachev 新身體時，抱腿那下大腿會陷約 12 公分，等使用者定了體型再對；其他段換身體後也要重跑 `check.cjs`。
- 下一步：地面打擊、其餘地面轉換、纏抱由新工作串接手，先讀 `pipeline/stock_test/keyed/README.md`。GPT 的騎乘砸拳已定案，不要動。使用者看完三頁 17 段的回饋由「製作纏鬥與地面動畫」工作串處理。
