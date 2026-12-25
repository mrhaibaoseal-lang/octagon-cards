# 交接紀錄

> 格式見 `AGENTS.md` §1：最新在最上方，每筆約 5 行，只留 3 筆。舊方向的紀錄在 `docs/archive/HANDOFF_LEGACY.md` 與 `HANDOFF_ARCHIVE.md`。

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

## 2026-12-24 · Claude Opus 5.6（抱摔、地面、籠邊、降伏：關節拉回真人範圍）
- `romk.py` 抓到 17 段中 14 段腿抬太高、大腿或手肘折過頭，全部修好；防摔 `spr` 也換成兩膝跪地版。GPT 的騎乘砸拳沒動。
- 三頁已更新：抱摔降伏 https://claude.ai/artifact/RaGTboToW1sAXp8M9uiFbz 、地面 https://claude.ai/artifact/8PP7Lj59UfRoGXcJioxBr7 、籠邊 https://claude.ai/artifact/8UFC2bPo9ukueJK5gyM1e3 。
- 新工具 `pipeline/stock_test/keyed/rt.py`，用法和坑在同資料夾 README。舊動作備份在專案檔案 `gameplay/擺關鍵格/關節修正前/`。
- 驗證：`romk.py`、`check.cjs` 沒有 ✗，14 段每段 6 個時刻、兩個角度看過，又重擺了全防守和推開脫離開頭的鎖腿；圖在專案檔案 `gameplay/關節修正對照圖/`。沒有另外找人挑錯，沒在真 iPhone 上看過，使用者還沒看。
- 第二輪：雙腿抱摔、抱起摔、絆摔的收尾改成塌下來壓住（`settle.py`），靠籠起身改成後腳蹬直，全防守腿鎖低；圖在 `關節修正對照圖/第二輪/`。
- 下一步：等使用者看三頁；新身體定案後，接觸點要在新身體上重算（雙腿抱摔抱腿處先對）。
