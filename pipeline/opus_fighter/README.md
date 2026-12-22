# 原創選手造型測試（2026-12-22）

使用者要求「打掉之前的經驗，重新試做一個人物模型」。虛構角色，不是真人。只用 Blender（pip 的 `bpy`）＋Python，不用 Gemini、不用付費服務。3D 頁面：https://claude.ai/artifact/QnS441Dc6hrUfStnansxnE （私人）

- **素體版（全身）**：MPFB（CC0 素材）給人體網格、骨架、權重；肌肉、臉部細節、架式、手套、短褲（布料模擬）、辮子、鬍子、貼圖都由腳本產生。
- **從零版（只有頭）**：`h1_sdf.py`，全部由數學曲面融合，沒有用人體素材；毛髮和貼圖沿用同一套腳本。

## 重跑
1. `pip install bpy scipy pillow scikit-image`；clone `makehumancommunity/mpfb2`。
2. `export OPUS_WORK=<工作資料夾>`，把 `mpfb2/src/mpfb` 連結到 `$OPUS_WORK/ext/user_default/mpfb`。
3. `./run.sh`（4 核約 4 分鐘，`FROM=4` 可從第 4 步開始）→ `h1_sdf.py` → `h2_dress.py` → `s7_paint.py Head0` → `s9_export.py`、`h3_export.py` → `pack.sh`（要 three 套件和 gltf-transform，變數見檔頭）。
4. `s8_look.py body face back hands` 可以用 Cycles 出圖。

## 踩過的坑
- 貼圖是把每個像素的「靜止姿勢 3D 座標」烘成浮點圖，再用 numpy 直接在 3D 座標上畫，所以肌肉、鬍子、刺青的位置共用同一組函式。
- 眼球等小零件面朝內時 Cycles 看不出來，網頁會整顆消失：匯出前跑 `boot.outward()`。
- 條狀雕刻（`rod`）取樣點太疏會變成一串珠子。短褲內外層共用 UV，內層法線會蓋掉外層，判斷前後要用座標。
- 綁定姿勢就是格鬥架式，不是 T／A 姿勢；大動作（出拳、踢腿）還沒測。面數約 51 萬三角形，進遊戲要再減。
