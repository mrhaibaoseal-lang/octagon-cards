# 交接紀錄

> 格式見 `AGENTS.md` §1：最新在最上方，每筆約 5 行，只留 3 筆。舊方向的紀錄在 `docs/archive/HANDOFF_LEGACY.md` 與 `HANDOFF_ARCHIVE.md`。

## 2026-12-24 · Claude Opus 5.6（抱摔、地面、籠邊、降伏：關節拉回真人範圍）
- `romk.py` 抓到 17 段中 14 段腿抬太高、大腿或手肘折過頭，全部修好；防摔 `spr` 也換成兩膝跪地版。GPT 的騎乘砸拳沒動。
- 三頁已更新：抱摔降伏 https://claude.ai/artifact/RaGTboToW1sAXp8M9uiFbz 、地面 https://claude.ai/artifact/8PP7Lj59UfRoGXcJioxBr7 、籠邊 https://claude.ai/artifact/8UFC2bPo9ukueJK5gyM1e3 。
- 新工具 `pipeline/stock_test/keyed/rt.py`，用法和坑在同資料夾 README。舊動作備份在專案檔案 `gameplay/擺關鍵格/關節修正前/`。
- 驗證：`romk.py`、`check.cjs` 沒有 ✗，14 段每段 6 個時刻、兩個角度看過，又重擺了全防守和推開脫離開頭的鎖腿；圖在專案檔案 `gameplay/關節修正對照圖/`。沒有另外找人挑錯，沒在真 iPhone 上看過，使用者還沒看。
- 第二輪：雙腿抱摔、抱起摔、絆摔的收尾改成塌下來壓住（`settle.py`），靠籠起身改成後腳蹬直，全防守腿鎖低；圖在 `關節修正對照圖/第二輪/`。
- 下一步：等使用者看三頁；新身體定案後，接觸點要在新身體上重算（雙腿抱摔抱腿處先對）。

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
