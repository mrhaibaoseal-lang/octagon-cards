# 交接紀錄

> 格式見 `AGENTS.md` §1：最新在最上方，每筆約 5 行，只留 3 筆。舊方向的紀錄在 `docs/archive/HANDOFF_LEGACY.md` 與 `HANDOFF_ARCHIVE.md`。

## 2026-12-24 · Claude Opus 5.6（寫實精細版 Makhachev 第一版，引擎改 Unity）
- 使用者要成果最好，畫風重新評估中；同意用 Unity（「那我們可以用unity」），正在自己電腦上安裝。先把模型做好再搬。
- 重做臉、毛髮、膚色、肌肉的貼圖，動作和骨架沒動。試看頁 https://claude.ai/artifact/RhHgzNBAEaJxLh85e3kwyZ 。
- 腳本、做法、沒修完的：`pipeline/stock_test/real/README.md`；備份：專案檔案 `gameplay/寫實精細試作/`。
- 驗證：近拍多角度、高踢和被擊倒連續播放、手機直橫式；其他動作只抽看幾格，真 iPhone 沒測。
- 下一步：等使用者看方向；他裝好 Unity 後，先打一個空專案的未簽名 IPA，確認流程走得通。使用者也在用 Hitem3D 試做一顆頭，拿到後同角度比對。

## 2026-12-23 · Claude Opus 5.6（接入 GPT 的騎乘砸拳、修好播放卡住）
- 使用者說 GPT 做的騎乘砸拳「非常好」，已用 `ground/impglb.py` 接進地面試看頁，節奏和姿勢沒改。動畫主要仍由我們做，方向在工作串「規劃 EA UFC 風格動畫方向」。
- 修好播放器的撞擊停頓：舊寫法會讓重擊停 2～3 秒，第三版砸拳更是永遠卡在最後一拳。交件前必跑 `ground/live.cjs`。地面、籠邊、前四段三個試看頁都已修（只換播放器，動作沒動；舊檔備份在專案檔案 `gameplay/舊版播放器備份/`）。站立頁用另一套播放器，停頓最長 0.155 秒，沒有這個錯。
- 抱摔、防摔、推開脫離、起身站著時的低頭和長脖子已修（`ground/stand.cjs`），地面八段全部通過 `check.cjs`。
- 還沒做：籠邊五段手臂慢慢轉圈、腳滑、側壓轉騎乘身體重疊。

## 2026-12-23 · Claude Opus 5.6（動畫改由使用者外包給 GPT）
- 砸拳第三版也不過（「比之前更糟糕」），使用者決定把動畫外包給 GPT，這邊停止修動畫。試看頁已拿掉砸拳，其他段維持原樣。
- 交接包在專案檔案 `gameplay/GPT動畫交接/`（規格、選手模型、16 段範例 GLB），不進 repo。範例由 `pipeline/stock_test/grapple/ground/exglb.py` 從 `takes.json` 轉出，60fps、雙人、Mixamo 骨頭名稱。
- 下一步：GPT 交回 GLB 後，寫反向匯入（GLB → `takes.json`），用交件檢查 `check.cjs` 跑過，再放試看頁。
- 沒做完：抱摔、防摔、推開脫離的低頭和脖子；籠邊手臂轉圈（新算法套了一半，會快速翻轉，沒放上線）。
