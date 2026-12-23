# 雙人抱摔試作

素材 Harmony4D（只抓 SMPL）→ 接段、轉直 → 套到我們的骨架 → 修腳滑與穿模 → 烤成每幀旋轉。
模型、貼圖、動作資料都不進公開 repo；完整備份在專案檔案夾 `gameplay/抱摔試作/`。

1. 把 `../duel/rz.py`、`../duel/safe.py` 複製到工作資料夾，`python3 dens.py train/15_mma4 017_mma4 …` 抓整段。
2. `python3 trans.py` 找兩段最接近的接點；`python3 gexp.py -60 0` 輸出 `site/grap.json`。
3. `site/` 放「拆招試玩」的模型、貼圖與 three.js，`python3 gbuild.py` 建修正用頁面，`node bake.cjs` 烤出 `site/takes.json`。
4. `python3 gbuild.py --rel` 建試看頁；`chk.cjs` 查抖動，`shot.cjs` 截圖。

5. 烤完後跑 `python3 punch.py`：重排快慢（蓄力慢、發力快）、標撞擊點與聲音，再建試看頁。

力量感與扣人：`fix_dev.js` 的 `FX`，每招一段。防穿模會把手臂推離脖子，所以扣人的手要在防穿模之後，再用 `grab` 拉回指定位置。`gm/cu.cjs` 可近拍多角度檢查。

已知問題：手套是握拳，手指不會抓；手腳仍有部分重疊；絆摔轉身時腳會滑。

## 地面與降伏（GrappleMap）

資料：github.com/Eelis/GrappleMap（公共領域，601 個位置、1,485 段轉換，兩人關節座標，是手擺的關鍵姿勢，不是動作捕捉）。
1. `gm/graph.py` 找出每段轉換接哪兩個位置；`gm/gmexp.py <裸絞轉角> <三角絞轉角>` 接段、補間、算成骨架旋轉（目前用 `0 60`），蓋掉 `site/grap.json`。
2. 照上面的步驟建頁面、烤動作，建頁面前先把抱摔與這兩段的 `grap.json` 的 `takes` 合併（骨頭順序相同）。
3. 節奏是自己設的（每個關鍵姿勢約 0.24～0.30 秒），資料本身沒有時間。
