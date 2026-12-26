# 影片轉關鍵格（vid2key）

用免費的 AI 影片動捕（SAM 3D Body，CPU 就能跑）算出兩人的身體角度和節奏，再照著擺 `../keyed/` 的關鍵格。做過一段：`../keyed/kim.py`（下位木村鎖）。

**AI 給的**：骨盆、胸、頭的前傾／側倒／轉，重心，每個階段的時間點。
**自己擺的**：手扣住哪裡、腿、兩人貼住的地方。不要把算出來的手腳直接套上去。

## 步驟（工作資料夾固定用 /tmp/vid，影片和算出的資料不進 repo）
1. 影片要有授權可下載，**最好同一招有兩個角度**。只有一個角度時，被擋住的人會算錯（木村鎖角度一從 1.5 秒起，下面那位的動作被抄成上面那位）。
2. `box.py`：手動框兩個人（每隔幾格框一次，中間內插）。自動找人在身體重疊時會漏。
3. `go.sh`：跑 AmmarkoV/SAM3DBody-cpp，兩人每格約 8 秒。CPU 要先跑它的 `bash tools/fetch_model.sh cpu --onnx-dir ./onnx --yes`，預設模型在 CPU 載不起來；還要套 BOXFILE 修改檔（`/mnt/project-files/gameplay/影片轉3D試驗/cpp-4threads-boxfile.patch`）。
4. `ov.py 名稱`：骨架疊回影片，先看哪幾段能信。
5. `ex.py`：把第二個角度轉到第一個角度的座標，印出每 0.2 秒的角度表。裡面的時間差、比對用的時間是木村鎖影片的，換影片要改。
6. 照角度表寫 `../keyed/` 的段，再用 `tune.py`、`rt.py`、`romk.py`、`ck.sh` 修到過。

## 木村鎖學到的
- 坐起來時骨盆少轉、胸口多轉，左腿才不會外轉過頭（`romk.py` 會抓）。
- 鎖腿直接抄 `grd.py` 量過的位置，不要從零擺。
- 被鎖的手肘要早一點往下收，留到倒下後才收，上臂會一口氣轉 200 度。
- 腳尖接近垂直時，朝向和俯仰會互相跳；整段用同一種角度寫法就不會抽動。
- `tune.py` 新增 `w` 種類：移動用世界座標寫的手（例 `0:HL.w:1.0:2.0:0,1,2:.05`）。

參考影片：Wikimedia Commons「Kimura from guard」，Ddanielcruzz，CC BY-SA 4.0，示範 Ángel Gómez。同作者還有 Armbar from guard、Triangle、Omoplata、Scissor sweep、Americana、Rear naked choke。雲端機器下載會被限速擋下，要請使用者下載。
