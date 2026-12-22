# 從零做的手繪風選手（2026-12-22 第一版完成，等使用者看）

不用任何人體素材、不用 Gemini。虛構角色，不是真人。`core.py` 是骨架＋曲面場：形狀寫在對稱的靜止姿勢，每個控制點掛在骨頭上，先擺架式再融合，最後取網格。

- 造型：`head.py` 頭頸、`body.py` 肌肉、`gear.py` 拳頭／手套／短褲／辮子／鬍子／眉毛、`build.py` 各部位取網格。
- Blender（MCP）：`mcp_view.py` 載入與出圖、`lowpoly.py` 減面＋UV＋AO、`toon.py` 看三階光成品。都只動名為 `PF` 的場景。
- 上色：`paint.py`，在 3D 座標上一筆一筆蓋（大到小、每筆單色）；皮膚四塊共用同一批筆觸，接縫才接得上。
- 網頁：`export.py` 打包 GLB＋`viewer/`（三階光、輪廓光寫在 `viewer/app.js`）。
- 舊的雲端做法（`clay.py`、`look.py`，要 pip 的 bpy）保留沒動。

## 重跑（Windows，每步約 20～25 秒）
1. `uv venv --python 3.12 .venv`，再 `uv pip install --python .venv/Scripts/python.exe numpy scipy pillow scikit-image numba`。
2. `bash run.sh`（可只給部位，例如 `run.sh face skin`）→ 高模在 `.work/p/`。
3. 開著的 Blender 用 MCP 執行：exec `mcp_view.py`、設 `PF.OUT='<本資料夾>/.work/p'`、exec `lowpoly.py`，然後 `PF.load()`、每個部位 `low(p)`、`ao(list(BUDGET))`、每個部位 `save(p)`。
4. `bash paint.sh`（可只給 `flesh` 等）→ `OPUS_WORK=<本資料夾>/.work .venv/Scripts/python.exe export.py` → `.work/site/`。

## 換選手
- 指令前加 `FIGHTER=<名字>`（不加就是原創選手），輸出在 `.work/<名字>/`；Blender 那步把 `PF.OUT` 指到 `.work/<名字>/p`。`export.py` 每位匯出一次，頁面用「換選手」切換。
- 第一位是 `topuria.py`（2026-12-22）：頭型、毛髮厚度遮罩、體型縮放 `fit`、配色、刺青、短褲花紋都在這一檔；身體肌肉和架式共用。比例是從官方正面照量的。
- **使用者說第一版臉太不像（2026-12-22）**：只看正面照猜不到深度，眼球凸出約 1 cm、鼻子太長、嘴往前翹。改用他認可過的頭（TRELLIS 那顆 `gemini_real_fix.glb`，只在本機）當臉型：`ref_head.py` 把 `.work/ref/ref_head.npz`（在 Blender 匯入 GLB 後存 V、F、C）轉成曲面場，眼睛、嘴線、毛髮自己刻。
- `REST=1 FIGHTER=topuria bash run.sh face` 出擺正的頭（`.work/topuria/rest/`），和照片用同一比例並排、畫 1 公分格線量差距。新選手先給使用者看灰模。
- **臉不像先量下顎寬度**：底頭的下顎比照片寬約兩成、下巴長 0.8 公分，`topuria.warp` 依格線量到的差把曲面拉回來；髮際高 1 公分、眉毛太彎也很傷。
- **底頭先量有沒有擺正**：那顆頭整顆偏 4～6 mm、左右臉寬差 8 mm，只看正面照會漏掉。`base_sdf` 先移正再對稱。
- **側臉要另外看**（使用者 2026-12-22 指出側臉沒處理好）：遮罩只照正面照寫，側面鬢角會和鬍子斷開；左右 90°、60°、後斜都要出圖。耳朵用「比頭皮凸出多少」從曲面量（`h_ear`），不要用橢圓猜。
- 軀幹厚度、短褲貼身在 `plump`；短褲花紋在 `overlay_shorts`（沒有商標）。
- **毛髮不做殼**（像貼片）：`h_hair／h_beard／h_brow` 給 0～1 濃度，曲面微微隆起、顏色畫在臉上、最後疊毛絲，所以沒有 hair／beard／brows 三塊（`paint.sh flesh shorts gloves eyes`）。
- 唇線、睫毛、刺青這些細線要在筆觸畫完後逐像素疊（`fine`、`overlay`）；用筆觸畫會糊掉，嘴會像咧著。

- **比例與銜接（2026-12-22 使用者指出頭、脖子、斜方肌、身體接得怪）**：先用 `REST=1` 出擺正的灰模，和全身照同比例並排，再改。頭往下坐 3.8 公分（`core.DROP`）、腿縮短；`topuria.neck` 把脖子、斜方肌、鎖骨、肩頭用大半徑融合成一整塊，不要一條條管子插上去。
- 胸口刺青在 `chest_ink.py`，全用程式畫，位置綁胸口座標，胸形改了要重看。

## 踩過的坑
- **頸部接縫只用 `core.neckh`**：抬肩時肩膀會高過切面，臉那片會多包一塊肩膀，兩層重疊就出現裂縫和髒斑；所以過了脖子要陡降，但只限脖子高度，太高會在頭側挖洞。改完要列出網格的開口，只該剩脖子和手腕。`seam.py` 再把身體上緣貼到臉的表面。
- 網格原本全部面朝內：Blender 看不出來，但曲率和 AO 會整個反過來（肌肉暗、溝槽亮）。`paint.py` 現在會檢查體積正負。
- 裁切不能用無限大的平面：抬高的肩膀和前臂會一起被切掉。`build.ring` 只切軸線附近一圈，再依連通塊保留。
- 臉和手要分開算，不然拳頭靠近臉時會融在一起。
- 兩塊網格重疊的地方 AO 會變 0，畫出黑斑，所以皮膚的 AO 有墊底。

## 還沒做
- 沒有骨架權重，現在是固定架式，不能動；沒有待機動作。
- 約 18.4 萬三角形，進遊戲要再減。沒在真的 iPhone 上跑過。
- 造型可再修：短褲骨盆偏貼身、背部塊面偏平、前額髮束像水滴。
