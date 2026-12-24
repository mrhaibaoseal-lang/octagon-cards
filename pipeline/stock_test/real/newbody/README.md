# 新身體底模（Makhachev、Topuria 完成）

底模：Blender 官方 human base meshes v1.2.0 的 `GEO-body_male_realistic`（CC0，download.blender.org/demo/asset-bundles/）。模型、貼圖、照片不進這個公開 repo，備份在專案檔案 `fighters/makhachev_work/new_body/work.tar.gz`（解到 /tmp）。

## 換選手
1. 準備他原本的 `K.glb`、`K_rest.json`（K＝代號，放 `/tmp/w/site/`）。骨架要跟現在兩位相同。
2. `body.json` 加一位：`lines` 肌肉線條深淺、`stance` 站姿、`size` 各部位加粗或縮小幾公分（shoulder、arm、forearm、chest、back、waist、thigh、calf）。`body_real.py` 的 `SKIN` 加膚色和體毛。
3. `bash rebuild.sh 代號 [刺青照片]`，一位約 40 秒，兩位可同時跑。有刺青要先寫 `ink_代號.py`（照 `ink_t.py`，照片對應點每人不同，要手動標）。
4. `hd.js` 的 `RB` 加代號 → `build.py` → 檢查。`FT=代號 python3 glb_n.py 輸出.glb` 給 Unity 和動畫用。

`rebuild.sh` 的順序：`g3.py` 讀原本 GLB → `n2.py` 骨頭長度對齊 → `n3.py` 雕肌肉、接脖子手腕腰（要 bpy）→ `n4.py` 法線圖 → 刺青 → `body_real.py` 皮膚 → `export_n.py`。`n1.py`（底模綁骨架）全部選手共用，只跑過一次。

## 執行時每格做的事（`../hd.js`，搬 Unity 要重做或烤成修正形狀，GLB 裡沒有）
- `shoulderBones`：每邊三根輔助骨。肩頭跟一半擺動、不跟自轉；上臂根部跟擺動、不跟自轉；肩胛跟三成。
- `neckStick`＋`neckRelax`：頸根以上貼住原本脖子，往下的位移由鄰居平均。不要整片照抄，原本表面自己會折到，會長出裂片。
- `shoulderShape`：把肩膀彎曲程度拉回綁定姿勢、限制最小厚度（`SMIN`）；手抬高時把斜方肌和三角肌之間的溝填平（`VF`），不填肩頭會變尖凸。
- 新舊皮膚的交界是一條斜線（斜率 2.6），`n3.py` 切口、`export_n.py` 淡出和 `hd.js` 三處要一致。

## 檢查
- `shm.cjs 動作@秒 …` 肩膀最扁處，要 ≥ 0.90（兩人八招 256 個取樣最低 0.92）。`eight.sh`、`../joints.cjs` 近拍；脖子要用 0.3 公尺的大小看，0.6 看不到裂片。
- `tune.cjs` 同鏡頭比多組參數（要 `DEV=1` build）。`flt.cjs` 躺地時背部離地。`ui_n.cjs` 手機畫面。`fps.cjs` 每格運算（容器內舊 21、新 35 毫秒，只能比相對）。

## 還沒好
- 後頸和頭交界有小黑點（舊頭就有）；沒在真 iPhone 上測，運算比舊身體重。
