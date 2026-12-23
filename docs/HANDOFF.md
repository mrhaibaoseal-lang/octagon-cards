# 交接紀錄

> 格式見 `AGENTS.md` §1：最新在最上方，每筆約 5 行，只留 3 筆。舊方向的紀錄在 `docs/archive/HANDOFF_LEGACY.md` 與 `HANDOFF_ARCHIVE.md`。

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

## 2026-12-23 · Claude Opus（Makhachev 全身：使用者已認可）
- 頭接上身體（已換成使用者認可的新頭髮鬍子）、1.78 公尺、左架、體毛、白色及膝褲；沒有刺青。每人一份設定檔：`pipeline/gnm_test/fighters/`。
- 使用者三次說腿不自然。第四版重做髖部的權重、膝窩、站姿和褲子，原因與工具見 `fighters/README.md`。
- 驗證：獨立挑錯四項全過、手機直式大小看過。改完腳本沒有重建 Topuria（新功能要填設定才作用）。
- 使用者 2026-12-23 看過第四版說「正常很多了 很好」，身體就定這版。
- Topuria 也換成同一套腿部做法（`fighters/topuria.json`），成品在專案檔案 `fighters/topuria_work/`；骨頭名稱與長度不變，綁定姿勢變了。使用者 2026-12-23 看過說「好多了」，定案。
- 套對打動作：見最上面一筆。備份：專案檔案 `fighters/makhachev_work/body_stage.tar.gz`。
