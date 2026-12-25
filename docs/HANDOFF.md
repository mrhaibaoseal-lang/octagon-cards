# 交接紀錄

> 格式見 `AGENTS.md` §1：最新在最上方，每筆約 5 行，只留 3 筆。舊方向的紀錄在 `docs/archive/HANDOFF_LEGACY.md` 與 `HANDOFF_ARCHIVE.md`。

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

## 2026-12-24 · Claude Opus 5.6（站立動作定案版：手、打中位置、整套播放）
- 使用者說轉身後踢兩個人的手不知道在幹嘛：兩人的手重擺，其他招同樣問題一起修。放大檢查又修：九招沒真的碰到對手、低踢踢進兩腿中間、高踢沒把頭帶開、拖腳、結尾突然定住。站立試看頁：https://claude.ai/artifact/R5hpSp1txbriNvvFiit8d9 。遊戲本體沒動。
- 做法和檢查工具：`pipeline/stock_test/newbody_takes/README.md` 後半（`hit.cjs`、`touch.cjs`、`react.py`、`play.cjs`…）。動作檔在專案檔案 `gameplay/站立新身體/duo_takes_人體範圍版.json`。
- 驗證：關節範圍、外皮穿模、打中距離、整套每 1/60 秒走一遍都量過，連續畫面看過。沒驗證：真 iPhone、聲音、`contact.sh`／`lowhigh.sh` 從頭整支重跑。
- 已知：站不穩腳踝 61 度（GPT 做的，不改）；高踢出腳的人支撐腳轉滑約 15～18 公分。
- 下一步：等使用者看；寫實試看頁由「試做寫實精細版選手」換上同一份動作檔。

