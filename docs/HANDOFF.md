# 交接紀錄

> 格式見 `AGENTS.md` §1：最新在最上方，每筆約 5 行，只留 3 筆。舊方向的紀錄在 `docs/archive/HANDOFF_LEGACY.md` 與 `HANDOFF_ARCHIVE.md`。

## 2026-12-24 · Claude Opus 5.6（寫實試看頁：Topuria 換照片做的頭、脖子修乾淨）
- 寫實試看頁 https://claude.ai/artifact/RhHgzNBAEaJxLh85e3kwyZ 的 Topuria 換上照本人照片、真實比例的頭；兩人的脖子接縫、鋸齒、髒斑和眼睛一起修；換上修好拖腳的低中高踢、格擋。遊戲本體沒動。
- 做法：`pipeline/fighter/configs/topuria_real.json`、`real/newbody/README.md`「換上照片做的頭」。模型和貼圖備份在專案檔案 `fighters/topuria_work/photo_v3/`。
- 驗證：八招的脖子近拍抽看過、`check.cjs --fast` 過 low_t、high_t。沒在真 iPhone 上看，使用者還沒看。
- 已知：Topuria 脖子側面有一小塊接痕、喉嚨有點凸；高踢收腿時對手的腳還滑約 20 公分。
- 下一步：等使用者說兩顆頭夠不夠像、畫風選哪個、體型要不要調。

## 2026-12-24 · Claude Opus 5.6（轉身後踢重做，加人體活動範圍檢查）
- 使用者說轉身後踢全身扭曲。整招改成自己擺關鍵格；其他招超過真人範圍的脖子、膝、踝、脊椎一起拉回，節奏沒動。站立試看頁已更新：https://claude.ai/artifact/R5hpSp1txbriNvvFiit8d9 。遊戲本體沒動。
- 低踢、高踢、格擋收腿時的拖腳改成踏一步（`step.py`，量測 `slide.py`）。
- 新檢查 `rom.py`、修正 `romfix.py` 在 `pipeline/stock_test/newbody_takes/`，說明見同資料夾 README；動畫交件前必跑。
- 驗證：44 段量關節角度，只剩站不穩（腳踝 61 度，GPT 做的，不改）；穿模、抽動、連續畫面看過。沒驗證：真 iPhone、聲音、`run.sh` 新順序整套重跑。
- 下一步：寫實試看頁由「試做寫實精細版選手」換上同一份動作檔；等使用者看。

