# 交接紀錄

> 格式見 `AGENTS.md` §1：最新在最上方，每筆約 5 行，只留 3 筆。舊方向的紀錄在 `docs/archive/HANDOFF_LEGACY.md` 與 `HANDOFF_ARCHIVE.md`。

## 2026-12-25 · Claude Opus 5.6（Holloway、Poirier、Pereira 套上標準身體）
- 三位都套上鎖定的標準身體，只改每人可調的項目；底模、關節、權重、脖子沒動。姿勢重解、刺青重投、短褲重修。遊戲本體沒動，還沒放進寫實試看頁。
- 做法、設定、沒修完的：`pipeline/stock_test/real/newbody/README.md`「三位套標準身體」。圖和備份在專案檔案 `fighters/batch1/standard_body/`。
- 驗證：四面站姿、胸口後頸近拍、跟照片同角度並排、高踢／轉身後踢／砸拳／站架，獨立評審三輪（最後一輪 Holloway、Poirier 有條件可以，Pereira 不行，之後換掉短褲布料，沒再評）。沒驗證：全部動作的穿模檢查、真 iPhone；共用程式的改動限定只影響這三位，但沒有重跑 Makhachev、Topuria。
- 已知：高踢時胸口擠出一條稜，五位都有，是共用身體的問題。
- 下一步：協調者看過圖後給使用者看；放進寫實試看頁；臉型來源等使用者決定。

## 2026-12-25 · Claude Opus 5.6（高踢：支撐腳膝蓋、上身、腳滑）
- 協調者看標準身體的圖，說高踢支撐膝折得不自然、上身歪。確認寫實試看頁用的就是最新版，所以改動作：支撐腿接近打直、腳踩定只轉、上身約 68→45 度、踢中後看對手。遊戲本體沒動。
- 做法：`pipeline/stock_test/newbody_takes/high2.py`、`high2.sh`，說明在同資料夾 README 最後一節。動作檔在專案檔案 `gameplay/站立新身體/`，對照圖 `高踢修正前後_*.jpg`。
- 驗證：關節範圍、打中距離、外皮穿模、拖腳、整段播放都過；標準身體四個方向、頭和腳近拍看過。`high2.sh` 從頭重跑，結果跟定案檔一樣。沒驗證：真 iPhone、聲音。
- 已知：踢中那一格腳陷進對方約 2 公分；對手的手指和手互碰約 2 公分，各 1～2 格。
- 下一步：寫實試看頁由「試做寫實精細版選手」換上新動作檔；等使用者看。

## 2026-12-25 · Claude Opus 5.6（標準身體鎖定，套到 Topuria）
- 使用者看過 Makhachev 的額頭、肩膀、四面圖後說「現在很棒」：這個身體鎖定，所有選手共用，之後只調比例、膚色、刺青、頭。Topuria 已套上，寫實試看頁已更新：https://claude.ai/artifact/RhHgzNBAEaJxLh85e3kwyZ 。遊戲本體沒動。
- 可調項目、範圍、哪些鎖住、怎麼重跑：`pipeline/stock_test/real/newbody/README.md`「標準身體」；成品和原始檔在專案檔案 `fighters/標準身體/`。`newhead.json` 併進 `body.json`。
- 驗證：兩人四面、近拍、八招動作看過，12 段站立檢查跑過；合併後的程式重跑兩人（Topuria 從頭、Makhachev 雕身體那步另外跑），輸出跟定案檔完全一樣。沒驗證：真 iPhone、三位新選手在合併後的程式上。
- 已知：格擋時前臂碰小腿、被擊倒時手臂碰小腿各重疊約 1～2 公分（動作造成）；Topuria 左臂背面刺青是正面照鏡射的；Makhachev 鬢角和鬍子邊緣偏黑偏硬。
- 下一步：Holloway、Poirier、Pereira 套標準身體；使用者選畫風（寫實或 2000 年風）；之後搬 Unity。
