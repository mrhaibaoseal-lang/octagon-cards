# 寫實精細版選手（Makhachev 試作）

使用者 2026-12-24：最終要成果、完成度、質量最高，畫風重新評估中，還沒定案。引擎改用 Unity，模型先在這裡做好再搬。試看頁：https://claude.ai/artifact/RhHgzNBAEaJxLh85e3kwyZ （寫實精細／2000 年風切換）。遊戲本體沒動。

## 做法
骨架、動作、頂點都不動，只重做貼圖。`hd.js`、`build.py` 是 `y2k/` 那兩支的寫實版本。
- **身體**：高面數模型裡的 `cav`（肌肉線條高度）以前幾乎沒用到，現在放大後烤成法線圖，腹肌、背肌、胸肌才出來。膚色用 3D 雜訊畫，不受展開圖拉扯。
- **臉**：從 `m_head_photo.png` 拿掉照片的大範圍明暗，只留五官、皺紋和毛孔。照片只信正面，其餘用程式畫。
- **頭髮、鬍子**：沿用已認可的髮際線和鬍子形狀（`gnm_test` 的 `hair.py` 數字），用 `fitx.py` 換算回原本的頭部座標，約 30 萬根一根根畫。

## 重跑
1. 照 `y2k/README.md` 準備 `/tmp/w`，再把專案檔案 `gameplay/寫實精細試作/work.tar.gz` 解壓進去（貼圖、中間檔不進公開 repo）。
2. `python3 body_real.py paint m`、`python3 head_real.py`（約 30 秒）→ `python3 build.py`。
3. 看圖：`look.cjs`、`strip.cjs`（在 `y2k/`），仰角看下巴用 `low_look.cjs`。

中間檔要重算才跑：`raster.py`、`fitx.py`、`bbake.py`、`body_real.py bake`。這幾支還要選手備份裡的 `hi_Body.npz`、`bold.glb`。

## 還沒做
- 手肘內側折起來的小暗痕、鬍子底下靠脖子的碎邊、頭頂頭髮偏平。
- Topuria 還是舊貼圖：他的身體展開圖和 Makhachev 不同，不能直接共用，要用他自己的高面數模型。
- 一格約 52 萬個三角形，真 iPhone 沒測；Unity 的 URP 沒有內建皮膚透光和頭髮材質，著色器要重寫。

## 2026-12-24 補充
- `hd.js` 的 `jointFix`：每格照變形後的表面重算關節附近的法線、填平摺縫。原因是舊身體建模時就彎著手肘，伸直後法線方向錯，看起來像破洞。
- `nrm.cjs`：掃所有動作，列出法線和表面差太多的面積（修前手臂最大 156 平方公分，修後 4 以下）。`joints.cjs`：關節近拍拼圖。改身體後兩個都要跑。
- `xfer.py t`：把 Makhachev 的高面數資料搬到 Topuria（同一個身體的鏡像），再跑 `ink_t.py 照片`（刺青）和 `body_real.py paint t`。照片和 `ink_*.npz` 不進 repo。
- `body_compare.py`：新舊身體底模同鏡頭比較（要 bpy；底模從 download.blender.org 抓）。
