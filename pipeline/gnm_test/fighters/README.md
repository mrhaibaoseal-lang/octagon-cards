# 每位選手的身體設定（2026-12-23）

一人一份 JSON，環境變數 `FIGHTER` 指過去；沒指定就是 Topuria 的原始數值。腳本共用 `../body/`，不要為了某個人改腳本裡的數字。

- `macro`／`targets`：MPFB 體型；`definition`：肌肉線條深淺；`scale`：寬、厚、高的倍率（高 1.83 × 倍率＝身高）；`head_scale`：頭的大小。
- `stance: southpaw`：左架。只把姿勢左右對調（`s3_pose.mirror`），模型與褲子上的字不會反。
- `shorts`：`style: loose` 是及膝寬鬆褲，會跑布料模擬；`pattern` 對應 `../body/paint_extra.py` 的圖案。內層 UV 縮到貼圖角落，畫成暗色。
- `ink: false` 沒刺青；`hair`：胸口、肚子、前臂、小腿的體毛濃度；`hair_lift`、`scalp_show`：全身光線下頭髮的亮度與透出頭皮的程度。
- 重建 `build.sh`；比身材 `standcmp.py`（站直灰模和官網照同框）；檢視頁 `viewer/`（要拆招試玩頁的 `app.js` 前 129 行，見 `sync.sh`）。
- 貼圖上的字、斜帶、線稿要等筆觸畫完再疊（`CRISP`、`LINE`），不然會糊；短褲減面太多字會歪，`tris` 要 2 萬。

## Makhachev
身高 1.78、左架、沒有刺青、胸口和四肢有體毛、白色及膝褲。褲子上不放贊助商和聯盟商標，只有名字。備份：project files `fighters/makhachev_work/body_stage.tar.gz`。
