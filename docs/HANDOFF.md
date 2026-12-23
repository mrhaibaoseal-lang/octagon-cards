# 交接紀錄

> 格式見 `AGENTS.md` §1：最新在最上方，每筆約 5 行，只留 3 筆。舊方向的紀錄在 `docs/archive/HANDOFF_LEGACY.md` 與 `HANDOFF_ARCHIVE.md`。

## 2026-12-24 · Claude Opus 5.6（接入 GPT 的「站不穩」）
- GPT 交回的 `站不穩.glb` 格式全對，已用 `strike/defense/addwob.py` 接進站立防守試看頁，姿勢和節奏沒改：https://claude.ai/artifact/FS4fgVwBYipmgpoCTrxc5k 。遊戲本體沒動。
- 驗證：手臂扭轉、抽動、穿模、腳滑、脖子都過；`check.cjs` 只剩踉蹌時低頭一項 ✗，屬於動作本身，保留。其他四段重跑全過。沒在真 iPhone 上跑、聲音沒聽過，沒做獨立審查。
- 使用者 2026-12-24 看過說「可以」。下一步：第 3 批（轉身後踢、轉身肘、飛膝、假動作、進場、勝利慶祝）已做好，見下一筆。

## 2026-12-23 · Claude Opus 5.6（站立第 3 批：轉身後踢、後旋踢、轉身肘、飛膝、假動作、進場、勝利慶祝）
- 七段都用真人動捕，試看頁做好等使用者看：https://claude.ai/artifact/Nj8LPktRu8kgAZ5RLoTe6M 。遊戲本體沒動。
- 腳本、片段編號、做法：`pipeline/stock_test/strike3/README.md`；備份與可進 Unity 的 GLB：專案檔案 `gameplay/站立第3批試作/`。
- 驗證：`check.cjs` 七段無 ✗、`regress.cjs` 對照組全對、正面側面和手機直式從頭播放看過。沒在真 iPhone 上跑、聲音沒聽過。
- 下一步：等新身體底模定案，從 `strike.json` 重套，再修穿模、手指、脖子。

## 2026-12-23 · Claude Opus 5.6（第一批三位的頭：Holloway、Poirier、Pereira）
- 使用者看過三輪：頭型不像、Pereira 眼皮腫、人中鬍子不像、「越改越不像」。最後換作法：臉型不再放大（`exaggerate` 1.0），五官用本人照片的細節（`photoface.py`），不再手畫加重。盲比三位都是新版比較像；還沒給使用者看。
- 驗證：頭型輪廓、眼皮、五官比例、上唇鬍都是硬性檢查，三位全過；Makhachev 重建完全相同。沒在真 iPhone 上跑。
- 畫風重新考慮中（使用者 2026-12-23 又想看寫實精細版），所以先只做兩種畫風都用得到的部分：高解析照片貼圖（`realtex.py`），三位都做完，獨立 Opus 第一輪 7～7.5 分、都認得出來，修完它挑的眼睛、臉側接縫、鬢角、唇色後還沒重評。對照圖 `fighters/batch1/heads_photo_v3.jpg`，等使用者看。
- 還差：Poirier 餃子耳不夠厚、Holloway 側面鬢角偏淺、Pereira 下巴鬍渣偏少。
- 下一步：使用者認可長相、畫風定案後，照 `pipeline/stock_test/y2k/`（PR 12）或寫實版流程接身體。

## 2026-12-23 · Claude Opus 5.6（接入 GPT 的騎乘砸拳、修好播放卡住）
- 使用者說 GPT 做的騎乘砸拳「非常好」，已用 `ground/impglb.py` 接進地面試看頁，節奏和姿勢沒改。動畫主要仍由我們做，方向在工作串「規劃 EA UFC 風格動畫方向」。
- 修好播放器的撞擊停頓：舊寫法會讓重擊停 2～3 秒，第三版砸拳更是永遠卡在最後一拳。交件前必跑 `ground/live.cjs`。地面、籠邊、前四段三個試看頁都已修（只換播放器，動作沒動；舊檔備份在專案檔案 `gameplay/舊版播放器備份/`）。站立頁用另一套播放器，停頓最長 0.155 秒，沒有這個錯。
- 抱摔、防摔、推開脫離、起身站著時的低頭和長脖子已修（`ground/stand.cjs`），地面八段全部通過 `check.cjs`。
- 還沒做：籠邊五段手臂慢慢轉圈、腳滑、側壓轉騎乘身體重疊。
