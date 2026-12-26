# 交接紀錄

> 格式見 `AGENTS.md` §1：最新在最上方，每筆約 5 行，只留 3 筆。舊方向的紀錄在 `docs/archive/HANDOFF_LEGACY.md` 與 `HANDOFF_ARCHIVE.md`。

## 2026-12-26 · Claude Opus 5.6（準備用 Tripo 做頭和身體）
- 使用者打算買 Tripo，想先做各量級的身體。做法：Tripo 只當外形和皮膚的來源，讓我們的網格去貼；骨架、UV、手套、短褲、脖子接口沿用我們的。標準身體和試看頁沒動，遊戲本體沒動。
- 工具：`pipeline/fighter/fitmesh.py`、`fithead.py`（頭），`pipeline/stock_test/real/newbody/fitbody.py`、`trybody.sh`、`rigtest.py`（身體、並排比較、外來骨架檢查）。用法在兩份 README「外來模型」。步驟文件：https://claude.ai/artifact/NDsMk7u46bHnWPwHURvryY ，照片在專案檔案 `fighters/tripo/`。
- 驗證：用 Blender 的免費頭和身體試通。頭貼完接回身體也試通（`swaphead.py` → PR 60 的 `neckfix.py`），轉頭、低頭沒有裂；貼圖會跟著臉型走，不用重貼。沒驗證：真的 Tripo 檔、它的骨頭名稱。
- 下一步：等使用者買好、傳回 GLB（先 Poirier 的頭、中量級身體各一個）。

## 2026-12-26 · Claude Opus 5.6（Unity 用的選手模型檔）
- Holloway、Poirier、Pereira 的腿色照本人校正，試看頁已更新。
- 五位選手的 Unity 模型檔做好：輔助骨、修正形狀都在 GLB 裡，`FighterRig.cs` 帶動，跟試看頁平均差約 0.5 公釐。成品在專案檔案「fighters/Unity模型」。
- 下一步：動作輸出成 Unity 用的檔（要含站姿修正）、在 Unity 裡匯入實測、做皮膚和頭髮材質。

## 2026-12-26 · Claude Opus 5.6（十字固拍地重擺，改成拍腿）
- 使用者說「底下拍地的人 拍的不自然 其他沒問題」，之後又說動作「不能跟影片差太多」。看了九支影片，UFC 5、UFC 6 和真人比賽在這個姿勢都是拍對方壓在胸口的小腿，不拍墊子，所以改成拍腿。只動藍方左手。遊戲本體沒動。
- 做法：`pipeline/stock_test/keyed/tap.py` 的 `leg()`，`kf.py` 加了 `'cb'`（手貼在對方任一根骨頭上），說明在 README「拍地、拍腿」。備份在專案檔案 `gameplay/拍地重擺/`（拍墊子版也留著）。
- 驗證：關節範圍、交件檢查、連續播放、肩背貼地、兩種寫實組合的快速檢查都過，手掌離腿約 1 公分，三個角度近拍看過。沒驗證：真 iPhone、聲音；拍的快慢影片看不準，是自己抓的。
- 下一步：等使用者看；寫實試看頁由「試做寫實精細版選手」併入；其他動作的全面檢查由「自動檢查並修好所有動畫」負責。
