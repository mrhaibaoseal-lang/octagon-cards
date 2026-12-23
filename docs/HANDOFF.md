# 交接紀錄

> 格式見 `AGENTS.md` §1：最新在最上方，每筆約 5 行，只留 3 筆。舊方向的紀錄在 `docs/archive/HANDOFF_LEGACY.md` 與 `HANDOFF_ARCHIVE.md`。

## 2026-12-24 · Claude Opus 5.6（接入 GPT 的「站不穩」）
- GPT 交回的 `站不穩.glb` 格式全對，已用 `strike/defense/addwob.py` 接進站立防守試看頁，姿勢和節奏沒改：https://claude.ai/artifact/FS4fgVwBYipmgpoCTrxc5k 。遊戲本體沒動。
- 驗證：手臂扭轉、抽動、穿模、腳滑、脖子都過；`check.cjs` 只剩踉蹌時低頭一項 ✗，屬於動作本身，保留。其他四段重跑全過。沒在真 iPhone 上跑、聲音沒聽過，沒做獨立審查。
- 使用者 2026-12-24 看過說「可以」。下一步：第 3 批（轉身後踢、轉身肘、飛膝、假動作、進場、勝利慶祝）已提醒他，等他決定。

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

## 2026-12-23 · Claude Opus 5.6（近身打擊：勾拳、上勾拳、肘擊、膝撞、前踢）
- 五招試看頁完成，使用者 2026-12-23 看過說「還不錯」，認可：https://claude.ai/artifact/PXoK1xnzC8W1X94AZWF2ny 。遊戲本體沒動。
- 腳本、做法、教訓：`pipeline/stock_test/strike2/README.md`；備份：專案檔案 `gameplay/近身打擊試作/`。
- 驗證：自動檢查五招全過、手臂累積扭轉、手機直橫式與按鈕；獨立挑錯三輪。沒在真 iPhone 上跑、聲音沒聽過。
- 下一步：和站立五招一起等玩法定案。第 3 批（轉身後踢、轉身肘、飛膝等）等第 1、2 批都認可再提醒他。

## 2026-12-23 · Claude Opus 5.6（Makhachev 套進對打動作：使用者先接受）
- 站立五招換成 Makhachev 對 Topuria，兩人各出手一版；左架用鏡像，實測可行。試看頁 https://claude.ai/artifact/GtHiCYfNpiik6n6WPFfa62 ，遊戲本體沒動。
- 腳本、做法、教訓：`pipeline/stock_test/matchup/README.md`；備份：專案檔案 `gameplay/對打試作/`。
- 驗證：60fps 穿模與抽動、手臂累積扭轉、視線、脖子、貼地都量過；獨立挑錯三輪。殘留 2～5 公分的手腳擦過（一兩格）；沒在真 iPhone 上跑、聲音沒聽過。
- 使用者看過說脖子有問題：Makhachev 抬頭時喉嚨折出一圈皮，已用 `matchup/neckblend.js` 抹順。之後又說脖子還有銜接縫：頭和身體改成漸層融合（`matchup/neckfade.js`，兩人都套）。使用者 2026-12-23 看過說「有好一點 先這樣吧」：先接受，之後做近景時脖子要再加強。
- 下一步（Opus）：把纏鬥、地面動作也套到他身上，並把脖子融合套到站立、纏鬥、地面試看頁。
