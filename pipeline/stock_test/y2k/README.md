# 2000 年主機風對打試看（Makhachev 對 Topuria）

使用者 2026-12-23 要求看的風格試作，還沒決定採用；遊戲本體與《奧術》手繪版沒動。試看頁網址見專案記憶。

同一副骨架、同一套站立五招，換掉的只有：
- **面數**：`low.cjs` 只換三角形索引、不動頂點，權重、脖子修正、動作完全照舊。每人約 6,500 面（手繪版約 10 萬）。
- **貼圖**：`tex.py`。臉用照片合成貼圖（512），身體把手繪筆觸抹掉、換自然膚色、烤進肌肉凹凸，手套 256，都壓成 256 色。
- **打光、場館、特效、血條、低解析度畫面**：`y2k.js`。逐頂點打光；整個畫面用 512×448 的像素量算圖，抖色後放大。

## 重跑
1. 解壓專案檔案 `gameplay/對打試作/work.tar.gz` 到 `/tmp/w`，再解壓 `gameplay/主機風試作/work.tar.gz`：`site/` 的三個檔蓋進 `/tmp/w/site`（是目前線上版），其餘放這個資料夾。模型與照片貼圖不進 repo。
2. 模型有改才要跑：`PG=dr node dump.cjs` → `node low.cjs`（要 `npm i meshoptimizer`，位置用 `MESHOPT` 指定）→ `python3 tex.py`（要 scipy，約 25 秒）。
3. `python3 build.py` 產生 `site/y2.html`、`site/y2app.js`。正式版改到對不上時會直接報錯。
4. 看圖：`node look.cjs 輸出.jpg 寬 高 段落@秒@角度@人/骨頭/大小`；連續播放：`node strip.cjs 輸出.jpg 段落 起 迄 每幾格 寬 高 欄`。

## 還沒做
真 iPhone 效能沒測；近拍時下巴貼到肩膀處有一小塊鬍子色殘影；Makhachev 後頸髮線偏硬。
