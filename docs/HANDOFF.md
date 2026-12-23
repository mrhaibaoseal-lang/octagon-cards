# 交接紀錄

> 格式見 `AGENTS.md` §1：最新在最上方，每筆約 5 行，只留 3 筆。舊方向的紀錄在 `docs/archive/HANDOFF_LEGACY.md` 與 `HANDOFF_ARCHIVE.md`。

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

## 2026-12-23 · Claude Opus 5.6（站立打擊：低踢、中踢、高踢、格擋、被擊倒）
- 做了五段站立動作的試看頁，全部是真人對打的連續片段；遊戲本體沒動。腳本與做法在 `pipeline/stock_test/strike/README.md`。
- 使用者 2026-12-23 看過並認可（換新身體、頭看對手、脖子收短之後的版本），站立五招定案。
- 驗證：外皮穿模 0、60fps 抽動、腳滑、手機直橫式與按鈕都檢查過；沒在真 iPhone 上跑、聲音沒聽過。
- 下一步：和纏鬥動作一起等玩法定案，再接進遊戲。

