# 新身體底模（Makhachev 完成，Topuria 進行中）

底模：Blender 官方 human base meshes v1.2.0 的 `GEO-body_male_realistic`（CC0，download.blender.org/demo/asset-bundles/）。模型、貼圖、照片不進這個公開 repo，備份在專案檔案 `fighters/makhachev_work/new_body/work.tar.gz`。

## 順序（需要 bpy；路徑目前寫死在 /tmp/bodies、/tmp/w）
1. `n1.py` 底模綁上 mixamorig 骨架 → `n2.py` 骨頭長度對到選手、擺成綁定姿勢。
2. `n3.py 1.3` 雕肌肉（數字是線條深淺）、接脖子手腕腰、切掉藏起來的面 → `n4.py` 烤貼圖用的資料。
3. `../body_real.py paint n` 畫皮膚 → `export_n.py` 輸出試看頁用的檔案 → `../build.py`。2、3 可用 `rebuild.sh 1.3` 一次跑完，約 30 秒。
4. `takes_n.py` 把轉身後踢、雙腿抱摔、騎乘砸拳併進動作檔。`glb_n.py 輸出.glb` 給 Unity 和動畫工作串用。

## 執行時每格做的事（`../hd.js`，搬 Unity 要重做）
- `shoulderBones`：每邊三根輔助骨。肩頭跟一半擺動、不跟自轉；上臂根部跟擺動、不跟自轉；肩胛跟三成。
- `neckStick`：新身體的脖子貼在原本脖子變形後的表面上。貼合範圍右邊窄、左邊寬，因為左架站姿兩肩高低不同；改了要看中段踢右肩和格擋左肩。
- `shoulderShape`：把肩膀表面彎曲程度拉回綁定姿勢，並限制離關節的最小厚度（`SMIN` 0.93）。

## 檢查
- `shm.cjs 動作@秒 …`：肩膀最扁處，要 ≥ 0.90。`../joints.cjs`：關節近拍。`ui_n.cjs`：手機大小六個畫面。`fps.cjs`：每格運算時間（容器內舊 21、新 30 毫秒，只能比相對）。

## 還沒好
- 肩頭上緣近看有小凸起；頭頂一個小白點、後頸和頭交界有小黑點（舊頭就有）。
