# Makhachev 頭（2026-12-23，使用者說「很像了」）

照片、模型、貼圖不進 repo。腳本路徑寫死：工作資料夾 `/home/user/assets/mk`、腳本 `/home/user/assets/scripts`（解開備份就是這個位置）。
備份在 project files `fighters/makhachev_work/`：`head_stage.tar.gz`（`raw set v2 *.npz v3/bold.glb site2 view scripts`）、`alb_raw.npz`（放回 `v2/`）。

## 只改毛髮／顏色
`bash build.sh`（hair.py → e1_bold.py → 截圖）。成品 `v3/bold.glb`、`site2/Bold_col.webp`、`site2/EyeBold.webp`。

## 從照片重跑
`set.py`、`set2.py` → `../fit.py` → `mesh.py` → `unfold.py`（先把 mesh.npz 複製成 mesh_raw.npz）→ `uvmap.py` → `a_mesh.py` → `post.py base` → `b_mask.py` → `d1.py` → `d2.py` → `e0_cari.py` → `post.py cari` → `skull.py` → `eyes.py` → 複製 `mask.npz`、`v2/alb.npz`、`v2/disp.npz` 成 `*_raw.npz` → `build.sh`。
畫風腳本要在工作資料夾放一份 `../color/d3.py`（e1 只讀它前半段，不用整支跑）。

## 學到的
- 灰模使用者看不出像不像，要給上色版。
- 照片推出來的頭髮體積和顏色會凹凸、有缺口 → 髮際線用畫的（`hair.py` 的 `TH`/`YL`），厚度平滑。
- 鬍子不能塗成整塊（使用者：非常不自然）→ 只存密度，`e1_bold.py` 一根根畫；人中只留很淡的鬍渣；頭頂要透一點頭皮。
- 像不像：用照片同一個鏡頭疊圖（`pose.py`、`cam.js`、`over.py`）。太陽穴髮寬、臉頰鬍子、眼珠顏色比骨架比例影響大。
- 誇張倍率 1.45 太多，本人用 1.15；兩眼要接近對稱（`eyes.py`）。
- 這位的脖子會自己摺出黑縫（`unfold.py`）。
