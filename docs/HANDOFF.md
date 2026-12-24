# 交接紀錄

> 格式見 `AGENTS.md` §1：最新在最上方，每筆約 5 行，只留 3 筆。舊方向的紀錄在 `docs/archive/HANDOFF_LEGACY.md` 與 `HANDOFF_ARCHIVE.md`。

## 2026-12-24 · Claude Opus 5.6（轉身後踢重做，加人體活動範圍檢查）
- 使用者說轉身後踢全身扭曲。整招改成自己擺關鍵格；其他招超過真人範圍的脖子、膝、踝、脊椎一起拉回，節奏沒動。站立試看頁已更新：https://claude.ai/artifact/R5hpSp1txbriNvvFiit8d9 。遊戲本體沒動。
- 低踢、高踢、格擋收腿時的拖腳改成踏一步（`step.py`，量測 `slide.py`）。
- 新檢查 `rom.py`、修正 `romfix.py` 在 `pipeline/stock_test/newbody_takes/`，說明見同資料夾 README；動畫交件前必跑。
- 驗證：44 段量關節角度，只剩站不穩（腳踝 61 度，GPT 做的，不改）；穿模、抽動、連續畫面看過。沒驗證：真 iPhone、聲音、`run.sh` 新順序整套重跑。
- 下一步：寫實試看頁由「試做寫實精細版選手」換上同一份動作檔；等使用者看。

## 2026-12-24 · Claude Opus 5.6（寫實試看頁：換新動作與雙腿抱摔）
- 寫實試看頁 https://claude.ai/artifact/RhHgzNBAEaJxLh85e3kwyZ 換上重做的站立動作（轉身後踢等六招）和 `keyed/dbl.py` 的雙腿抱摔；騎乘砸拳動作不變，只修手指讀錯資料。遊戲本體沒動。
- `keyed/` 支援兩個不同身體（`BODY=m.glb@縮放,t.glb`）；`EXACT=1 tune.py` 才量得到手臂穿過大腿（短褲兩層會抵銷）。重產用 `real/dbl_merge.py`。
- 驗證：兩個方向從兩側近拍；`check.cjs --fast` 過 dbl_m、ko_m、ko_t。dbl_t 報「低頭 84 度」，看畫面是正常看前方，判斷是量錯、原因沒查。沒在真 iPhone 上看，使用者還沒看。
- 已知：抱摔時頭貼腰會陷 2～4 公分；low_t 收腿時左腳滑 33 公分，站立工作串已修好，等換進這頁。
- 下一步：Topuria 換照片做的頭（臉型資料在專案檔案 `fighters/topuria_work/head_stage.tar.gz`），`hd.js` 的 `REAL` 加 `t`。畫風、體型、Tripo 等使用者決定。

## 2026-12-24 · Claude Opus 5.6（地面打擊九段）
- 新增全防守、打身體、半防守、側壓、膝壓腹、十字壓制、騎乘砸肘、背後、下位防守反擊，在新的試看頁：https://claude.ai/artifact/AwEknn6JAADMYBid7Quaum 。腳本 `pipeline/stock_test/keyed/`（共用出拳 `hit.py`），做法和坑在同資料夾 README。舊的騎乘砸拳和遊戲本體沒動。
- 驗證：`check.cjs` 九段全過、`live.cjs` 都從頭播到尾，自己換角度逐格看過。這次沒有另外找人挑錯，也沒在真 iPhone 上看過，使用者還沒看。
- 下一步：其餘地面轉換（半防守、龜式、一站一躺、過腿、翻身反轉），再做纏抱。
