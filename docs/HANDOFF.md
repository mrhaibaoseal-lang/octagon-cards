# 交接紀錄

> 格式見 `AGENTS.md` §1：最新在最上方，每筆約 5 行，只留 3 筆。舊方向的紀錄在 `docs/archive/HANDOFF_LEGACY.md` 與 `HANDOFF_ARCHIVE.md`。

## 2026-12-24 · Claude Opus 5.6（Holloway、Poirier、Pereira 接上新身體）
- 三位的身體、刺青、短褲都從本人官方全身照投影，接上照片做的頭。成品圖在專案檔案 `fighters/batch1/body_vs_photos.jpg`、`body_motion.jpg`；GLB、貼圖備份在 `fighters/<名字>_work/new_body/`。遊戲本體沒動。
- 做法和坑：`pipeline/stock_test/real/newbody/README.md`「全身照片流程」，新選手照這套做。Topuria 臉型也重推好了（`configs/topuria.json`），頭由寫實版工作串接手。
- 驗證：跟照片同角度並排；高踢、轉身後踢、騎乘砸拳、格擋正側背面近拍；三輪獨立挑錯（最後的 Pereira 補修只有自己看過）。沒驗證：真 iPhone、其他動作、`check.cjs`、2000 年風輸出。
- 下一步：等使用者看像不像。過了就把五位放進同一個試看頁。

## 2026-12-24 · Claude Opus 5.6（地面打擊九段）
- 新增全防守、打身體、半防守、側壓、膝壓腹、十字壓制、騎乘砸肘、背後、下位防守反擊，在新的試看頁：https://claude.ai/artifact/AwEknn6JAADMYBid7Quaum 。腳本 `pipeline/stock_test/keyed/`（共用出拳 `hit.py`），做法和坑在同資料夾 README。舊的騎乘砸拳和遊戲本體沒動。
- 驗證：`check.cjs` 九段全過、`live.cjs` 都從頭播到尾，自己換角度逐格看過。這次沒有另外找人挑錯，也沒在真 iPhone 上看過，使用者還沒看。
- 下一步：其餘地面轉換（半防守、龜式、一站一躺、過腿、翻身反轉），再做纏抱。

## 2026-12-24 · Claude Opus 5.6（寫實精細版：Makhachev 換上照片做的頭）
- 舊的頭醜，主因是臉型被放大，不是光影。Makhachev 已改成真實比例、五官取自照片，放進試看頁：https://claude.ai/artifact/RhHgzNBAEaJxLh85e3kwyZ 。背溝、後頸髒塊、臉頰黑痕也修了。遊戲本體沒動。
- 做法：`pipeline/stock_test/real/newbody/README.md`「換上照片做的頭」；設定 `pipeline/fighter/configs/makhachev_real.json`；備份在專案檔案 `fighters/makhachev_work/photo_v3/`。
- 驗證：同鏡頭跟照片並排、八招各抽三格近拍。沒驗證：真 iPhone、其他動作、`check.py` 沒重跑。
- 已知：鬍子比本人薄；脖子側面近看有一條淡細線；頭轉到極限時下巴下方一小段鋸齒。
- 同日再修：背溝改成約 0.6 公分並放寬（兩人），播放時每格修正脊椎過彎（`hd.js` 的 `posture`）。使用者還沒回覆這版。轉身後踢的動作由另一個工作串重做，做好要換進試看頁再檢查。
- 下一步：Topuria 用同一套做法重做頭（在等臉型資料重算），`hd.js` 的 `REAL` 加 `t`。畫風（寫實或 2000 年）、體型、要不要買 Tripo 等使用者決定。
