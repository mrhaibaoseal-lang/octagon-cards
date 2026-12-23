# 交接紀錄

> 格式見 `AGENTS.md` §1：最新在最上方，每筆約 5 行，只留 3 筆。舊方向的紀錄在 `docs/archive/HANDOFF_LEGACY.md` 與 `HANDOFF_ARCHIVE.md`。

## 2026-12-23 · Claude Opus 5.6（站立第 3 批：轉身後踢、後旋踢、轉身肘、飛膝、假動作、進場、勝利慶祝）
- 七段都用真人動捕，試看頁做好等使用者看：https://claude.ai/artifact/Nj8LPktRu8kgAZ5RLoTe6M 。遊戲本體沒動。
- 腳本、片段編號、做法：`pipeline/stock_test/strike3/README.md`；備份與可進 Unity 的 GLB：專案檔案 `gameplay/站立第3批試作/`。
- 驗證：`check.cjs` 七段無 ✗、`regress.cjs` 對照組全對、正面側面和手機直式從頭播放看過。沒在真 iPhone 上跑、聲音沒聽過。
- 下一步：等新身體底模定案，從 `strike.json` 重套，再修穿模、手指、脖子。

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
