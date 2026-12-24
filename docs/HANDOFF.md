# 交接紀錄

> 格式見 `AGENTS.md` §1：最新在最上方，每筆約 5 行，只留 3 筆。舊方向的紀錄在 `docs/archive/HANDOFF_LEGACY.md` 與 `HANDOFF_ARCHIVE.md`。

## 2026-12-24 · Claude Opus 5.6（站立動作的手重擺）
- 使用者說轉身後踢兩個人的手不知道在幹嘛。兩人的手全部重擺；前踢、飛膝、勾拳、上勾拳、後旋踢、假動作同樣問題一起修；高踢起腳抬頭。站立試看頁已更新：https://claude.ai/artifact/R5hpSp1txbriNvvFiit8d9 。遊戲本體沒動。
- 做法：`pipeline/stock_test/newbody_takes/README.md`「手要有目的」（`hands.py`、`guard.py`、`soft.py`）。
- 驗證：關節範圍、外皮穿模、手抽動都量過，連續畫面換角度看過。沒驗證：真 iPhone、聲音、`run.sh` 整套重跑。
- 下一步：寫實試看頁由「試做寫實精細版選手」換上同一份動作檔；等使用者看。

## 2026-12-24 · Claude Opus 5.6（纏抱十段、腳踝和髖關節修正）
- 新增進入纏抱、單邊抱轉雙邊抱、抱頭頂膝、纏抱短拳、纏抱肘擊、繞到背後抱住、搶手脫離、過肩摔、單腿抱摔、防摔接斷頭台：https://claude.ai/artifact/DZAm8dogFLJkZFJ5YaWUDA 。腳本和坑在 `pipeline/stock_test/keyed/README.md`「第七批」。遊戲本體沒動。
- 新增 `romk.py` 查關節活動範圍，`kf.py` 會自動拉回轉過頭的腳踝；地面打擊、地面轉換兩頁已換成修正版（打身體除外）。防摔 `spr` 的腳本也改了，但它那一頁還是舊動作。
- 驗證：`check.cjs`（含新的「手臂穿過腿」）、`romk.py` 全過，頁面從頭播到尾，自己兩個角度近看過。沒有另外找人挑錯，沒在真 iPhone 上看過，使用者還沒看。
- 打身體（`bod`）不要改：使用者要拿給 GPT 重做，檔案回來用 `grapple/ground/impglb.py` 接。
- 下一步：等使用者看纏抱；計畫裡還剩木村鎖、斷頭台收尾、肩固、腳跟勾、昏迷追擊、裁判。

## 2026-12-24 · Claude Opus 5.6（寫實試看頁：Topuria 換照片做的頭、脖子修乾淨）
- 寫實試看頁 https://claude.ai/artifact/RhHgzNBAEaJxLh85e3kwyZ 的 Topuria 換上照本人照片、真實比例的頭；兩人的脖子接縫、鋸齒、髒斑和眼睛一起修；換上修好拖腳的低中高踢、格擋。遊戲本體沒動。
- 做法：`pipeline/fighter/configs/topuria_real.json`、`real/newbody/README.md`「換上照片做的頭」。模型和貼圖備份在專案檔案 `fighters/topuria_work/photo_v3/`。
- 驗證：八招的脖子近拍抽看過、`check.cjs --fast` 過 low_t、high_t。沒在真 iPhone 上看，使用者還沒看。
- 已知：Topuria 脖子側面有一小塊接痕、喉嚨有點凸；高踢收腿時對手的腳還滑約 20 公分。
- 下一步：等使用者說兩顆頭夠不夠像、畫風選哪個、體型要不要調。
