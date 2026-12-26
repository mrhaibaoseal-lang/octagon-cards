# 交接紀錄

> 格式見 `AGENTS.md` §1：最新在最上方，每筆約 5 行，只留 3 筆。舊方向的紀錄在 `docs/archive/HANDOFF_LEGACY.md` 與 `HANDOFF_ARCHIVE.md`。

## 2026-12-26 · Claude Opus 5.6（Unity 的皮膚、頭髮、眼睛材質）
- `unity/Assets/Shaders/` 三支、`Assets/Editor/FighterImport.cs`（自動組裝選手、拍檢查照）做好；五位模型檔重做，多了短毛外殼和分開的貼圖。成品在專案檔案 `fighters/Unity模型/`。
- 驗證：shader 114 組、C# 都編譯過；同一份 shader 轉成瀏覽器版實際畫五位，跟試看頁同角度比幾乎一樣。用法在 `unity/README.md`「檢查 shader」。
- 沒驗證：真的在 Unity 裡匯入、影子、iPhone 上的速度。
- 下一步：要 Secrets（`UNITY_EMAIL`、`UNITY_PASSWORD`）或使用者的電腦才能匯入實測；模型素材怎麼進雲端打包還沒做。

## 2026-12-26 · Claude Opus 5.6（五位選手的頭身比例和脖子）
- 使用者說頭的比例和脖子銜接很糟。五位都照官方全身照重量，頭縮小、後頸和斜方肌重做、轉頭不再裂邊；試看頁已更新，等使用者看。
- 做法：`pipeline/stock_test/real/newbody/README.md`「最後一步」。肩膀以下沒動。
- Unity 的五個模型檔和動作檔已用新的頭、脖子和動作重做。
## 2026-12-26 · Claude Opus 5.6（準備用 Tripo 做頭和身體）
- 使用者打算買 Tripo，想先做各量級的身體。做法：Tripo 只當外形和皮膚的來源，讓我們的網格去貼；骨架、UV、手套、短褲、脖子接口沿用我們的。標準身體和試看頁沒動，遊戲本體沒動。
- 工具：`pipeline/fighter/fitmesh.py`、`fithead.py`（頭），`pipeline/stock_test/real/newbody/fitbody.py`、`trybody.sh`、`rigtest.py`（身體、並排比較、外來骨架檢查）。用法在兩份 README「外來模型」。步驟文件：https://claude.ai/artifact/NDsMk7u46bHnWPwHURvryY ，照片在專案檔案 `fighters/tripo/`。
- 驗證：用 Blender 的免費頭和身體試通。頭貼完接回身體也試通（`swaphead.py` → `neckfix.py`），轉頭、低頭沒有裂；貼圖會跟著臉型走，不用重貼。沒驗證：真的 Tripo 檔、它的骨頭名稱。
- 下一步：等使用者買好、傳回 GLB（先 Poirier 的頭、中量級身體各一個）。
