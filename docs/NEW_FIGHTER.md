# 新選手模型：從照片到能對打（2026-12-23）

> 只有 Topuria 走完整套，還沒用第二個人驗證過。這份是順序和檢查點；每步的細節與踩過的坑在 `pipeline/gnm_test/README.md`、`pipeline/stock_test/README.md`。

> **2026-12-23 起**：頭的步驟 3～4 改用 `pipeline/fighter/`（每人一份設定檔、交圖前檢查、認人測試）。灰模不再送審，直接給上色版。

## 開工前：取回素材
照片、模型、貼圖、動作檔不在 repo（公開），只在使用者的私人備份：https://claude.ai/artifact/MsPYnyzeSrdXAwAGyuFHGk （slug `a8ffdb84-994f-4ff9-8e9c-d367c6d32a81`）。
- 用 claude-artifacts 的 `read_file`，`paths` 一次一個，取 `p00.bin`～`p17.bin`（各約 3.9 MB），依序 `cat` 成 `all.tar.xz`，SHA-256 開頭 `9981d896b290`。解開是 `topuria/` 與 `ih/`（1800、1822、1566、1782 四段動作）。
- 沒備份、要重跑產生的：`uv.npz`、`mask.npz`、`v2/alb.npz`、`v3/tex_*.npz`、`bw/out/hi_*.npz`（都由腳本產生）。
- 網頁用的成品檔（`bold.glb`、貼圖、`moves.json`、`snd.json`、three.js）用 `read_file` 從拆招試玩 artifact 取，slug `bbac512b-bbb4-4161-88b2-053757726238`。
- 腳本裡寫死的 `/tmp/claude-0/...` 是舊機器路徑，要改成自己的工作資料夾。

## 環境
- `pip install bpy scipy pillow scikit-image trimesh`（當時 bpy 5.3.1）；MPFB 原始碼 `makehumancommunity/mpfb2`；GNM 原始碼 `google/GNM` 另裝一個虛擬環境，模型約 3.5 GB。
- 網路要允許 `huggingface.co`、`us.aws.cdn.hf.co`、`www.ufc.com`、`ufc.com`、`commons.wikimedia.org`、`upload.wikimedia.org`。
- 動作資料：`duel/dl.py` 從 Hugging Face `Hang19/Interhuman` 只抓需要的片段；讀 pickle 只能用 `safe.py`。

## 步驟（★＝先給使用者看，同意才往下）
1. **照片**：6 張不同角度的臉（正面 2、微側、四分之三 2、全側），768×960、頭高約 57%；一張正面全身看身材；一張**真的在對打**的側面看站架。
2. **推臉型**：`fit.py --focal=6` → `mesh.py` → 灰模疊照片輪廓。★ 灰模像不像。
3. **臉部貼圖與毛髮**：`uvmap` → `a_mesh` → `b_mask` → `d1` → `d2` → `d3`。`b_mask`（髮線、鬢角）、`d1`（裁切座標）、`d3`（眼皮角度）有這個人專用的數值，換人要重調。
4. **誇張手繪頭**：`e0_cari` → `e1_bold`，只誇張五官 1.45 倍，頭骨和脖子照本人。★ 上色後的頭。
5. **身體**：`s1_base` → `s2_sculpt` → `s4_gear` → `s5_shorts` → `f2_join.py bold`（`shots/body.sh full`）。先 `stand.py` 站直比身材，再擺架式。★ 身體灰模。
6. **刺青與貼圖**：刺青在 `ink.py`，每人重畫；貼圖照 `shots/jobs_all.txt`、`jobs_c.txt` 全部重跑，左右各一套，漏一張就花掉。
7. **進動畫**：骨架名稱不變，直接套 `duel/` 的動作與 `neck.js`；跑 `pl.cjs`、`plx.cjs`。 現在的做法是套站立五招試看：`pipeline/stock_test/matchup/`（左架用鏡像，`run.sh` 重建加檢查約 30 秒）。

第二位（Makhachev）的頭做完了，毛髮與鬍子改成畫的、像不像用上色版給使用者看：`pipeline/gnm_test/makhachev/README.md`。身體、骨架、動畫共用，只改體型、膚色、刺青（使用者 2026-12-23），不做女選手。

步驟 5、6 改成每人一份設定檔：`pipeline/gnm_test/fighters/README.md`（體型、左架、褲型、體毛、刺青有無）。

## 每次都要檢查
背面和頭頂有沒有破洞；頭身比約 7.2；脖子不能太短也不能太長；後手拳頭貼下巴；二頭肌、臀部、手腕有沒有變形；後腳約 45 度、膝蓋對腳尖；脖子接縫近看。**截圖要跟照片並排看**，單看會誤判。

## 擴到 40～50 人之前要解決
- 上面標「專用數值」的地方要變成每人一份設定檔，不要改腳本。
- 體型目前只有一種（中量、結實）；高瘦、重量級、女選手都沒做過，動作套上去的拳頭落點也要重測。
- 髮型只驗證過推剪短髮；長髮、辮子、光頭、捲髮沒做過。
- 一位手繪版約 9.2 萬面，真 iPhone 效能沒測過。
- 頭上的光是畫死的，只適合 2.5D 側面鏡頭。
