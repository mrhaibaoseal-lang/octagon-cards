# 交接紀錄

> 格式見 `AGENTS.md` §1：最新在最上方，每筆約 5 行，只留 3 筆。舊方向的紀錄在 `docs/archive/HANDOFF_LEGACY.md` 與 `HANDOFF_ARCHIVE.md`。

## 2026-12-24 · Claude Opus 5.6（抱摔、地面、籠邊、降伏：關節拉回真人範圍）
- `romk.py` 抓到 17 段中 14 段腿抬太高、大腿或手肘折過頭，全部修好；防摔 `spr` 也換成兩膝跪地版。GPT 的騎乘砸拳沒動。
- 三頁已更新：抱摔降伏 https://claude.ai/artifact/RaGTboToW1sAXp8M9uiFbz 、地面 https://claude.ai/artifact/8PP7Lj59UfRoGXcJioxBr7 、籠邊 https://claude.ai/artifact/8UFC2bPo9ukueJK5gyM1e3 。
- 新工具 `pipeline/stock_test/keyed/rt.py`，用法和坑在同資料夾 README。舊動作備份在專案檔案 `gameplay/擺關鍵格/關節修正前/`。
- 驗證：`romk.py`、`check.cjs` 沒有 ✗，14 段每段 6 個時刻、兩個角度看過，又重擺了全防守和推開脫離開頭的鎖腿；圖在專案檔案 `gameplay/關節修正對照圖/`。沒有另外找人挑錯，沒在真 iPhone 上看過，使用者還沒看。
- 第二輪：雙腿抱摔、抱起摔、絆摔的收尾改成塌下來壓住（`settle.py`），靠籠起身改成後腳蹬直，全防守腿鎖低；圖在 `關節修正對照圖/第二輪/`。
- 下一步：等使用者看三頁；新身體定案後，接觸點要在新身體上重算（雙腿抱摔抱腿處先對）。

## 2026-12-24 · Claude Opus 5.6（Holloway、Poirier、Pereira：查出身體扭曲的原因，先停在這裡）
- 使用者看 `fighters/batch1/body_vs_photos.jpg` 說三位很扭曲。模型本身左右對稱；是疊照片時胸口標記太寬，把胸多轉了約 20 度、脖子擰 28～50 度。另外底模的腰太粗，Holloway、Pereira 的肩也比本人寬。原因、量到的比例和新的 `posecheck.py` 都在 `pipeline/stock_test/real/newbody/README.md`。
- 臉：下巴補長、髮際線照照片描、眉毛直接取自本人全身照、眼睛改直視、頭髮改短直髮。圖在專案檔案 `fighters/batch1/faces_v6*.jpg`，使用者還沒看。獨立評審（白光）Holloway 6.5、Poirier 5.5、Pereira 7，還沒過關；作法和剩下的缺點在同一份 README「臉照全身照修」。下一步要換作法：睫毛和濕潤線、髮片、Poirier 的耳朵和下巴。
- 決定：先把 Makhachev 的共用身體做到使用者點頭並鎖住，其他人之後只調身高、粗細、膚色、刺青和頭。三位先不放進寫實試看頁。遊戲本體沒動。
- 臉的新作法先用 Holloway 試：睫毛、濕潤線、眉毛毛流、髮片（`cards.py`），並修好三位後腦和後頸的頭髮。圖在 `fighters/batch1/holloway_cards_*.jpg`，等複查；過了再套 Poirier、Pereira，Poirier 還要重做耳朵和下巴。
- 沒做完：Holloway、Pereira 的照片姿勢仍過不了 `posecheck.py`，要等身體變窄再重解；刺青貼圖還是用擰歪的姿勢投影的，換身體後要重投。
- 下一步：共用身體鎖定後，照 README 的比例表套三位，重跑全身照片流程。

## 2026-12-24 · Claude Opus 5.6（纏抱十段、腳踝和髖關節修正）
- 新增進入纏抱、單邊抱轉雙邊抱、抱頭頂膝、纏抱短拳、纏抱肘擊、繞到背後抱住、搶手脫離、過肩摔、單腿抱摔、防摔接斷頭台：https://claude.ai/artifact/DZAm8dogFLJkZFJ5YaWUDA 。腳本和坑在 `pipeline/stock_test/keyed/README.md`「第七批」。遊戲本體沒動。
- 新增 `romk.py` 查關節活動範圍，`kf.py` 會自動拉回轉過頭的腳踝；地面打擊、地面轉換兩頁已換成修正版（打身體除外）。防摔 `spr` 的腳本也改了，但它那一頁還是舊動作。
- 驗證：`check.cjs`（含新的「手臂穿過腿」）、`romk.py` 全過，頁面從頭播到尾，自己兩個角度近看過。沒有另外找人挑錯，沒在真 iPhone 上看過，使用者還沒看。
- 打身體（`bod`）不要改：使用者要拿給 GPT 重做，檔案回來用 `grapple/ground/impglb.py` 接。
- 下一步：等使用者看纏抱；計畫裡還剩木村鎖、斷頭台收尾、肩固、腳跟勾、昏迷追擊、裁判。
