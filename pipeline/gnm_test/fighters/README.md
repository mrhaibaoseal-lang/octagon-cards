# 每位選手的身體設定（2026-12-23）

一人一份 JSON，環境變數 `FIGHTER` 指過去；沒指定就是 Topuria 的原始數值。腳本共用 `../body/`，不要為了某個人改腳本裡的數字。

- `macro`／`targets`：MPFB 體型；`definition`：肌肉線條深淺；`scale`：寬、厚、高的倍率（高 1.83 × 倍率＝身高）；`head_scale`：頭的大小。
- `stance: southpaw`：左架。只把姿勢左右對調（`s3_pose.mirror`），模型與褲子上的字不會反。
- `guard`：站姿（髖部位移、前傾、腳踝位置）。**蹲太低時大腿會像腫起來**（使用者 2026-12-23 指出），不是大腿太粗：前膝彎約 35～40 度、後膝約 50 度就好。用 `legs.py` 拿掉褲子量粗細和膝蓋角度。
- `guard.yaw`、`knees`、`rear_toe`：骨盆側轉角度、兩膝朝向、後腳尖。**骨盆側轉太多（原本 48 度），兩腳前後站會變成兩腿往旁邊劈開，大腿和胯部銜接處就不自然**（使用者 2026-12-23 指出）；30 度左右，差的角度由脊椎補。用 `hip.py` 看穿褲與不穿褲的髖部。
- **腿看起來怪，先跑 `iso.py`（站直／架式、不穿褲、印出髖關節角度），再調數值。** Makhachev 的腿前三輪只調站姿和褲子都沒過，真正原因是擺架式時大腿在髖部折出台階（骨盆到大腿的權重只在鼠蹊一條線上切換，加上 `flex.py` 又把大腿根撐粗），以及前膝比骨盆外轉 41 度。
- `hip_blend: [髖部次數, 膝蓋次數]`：把權重抹開；`knee_smooth`：磨平膝窩，不然後腳小腿頂端會凸成一塊；`guard.crunch`：脊椎各節多前彎幾度；`shorts.hip_ease`：腰帶下外側放鬆，布直接垂到大腿。`hip_fill: [前腳, 後腳]`：腰帶下外側補幾公尺的肉（貼身褲才需要）。都是有填才作用；Topuria 用 `topuria.json`，不填 `FIGHTER` 會重建出原本的舊版（已驗證座標相同）。
- `bigpose.py a.glb b.glb out.jpg`：用遊戲同樣的線性蒙皮試踢腿抬 90 度和縮身，改完髖部一定要跑。
- Topuria 貼圖用 `paint_tp.sh`（約 1 分鐘）；`v2/alb.npz` 只需要 `rm`（膚色中位數）。頭的貼圖沿用舊的。
- 給使用者看之前，請一個沒看過前幾輪的 Opus 拿圖和真人照（stance_refs）逐項判過／不過，全過才交。
- 寬褲的 `crotch`（褲襠放低幾公尺）、`flare`（褲管外擴）、`stiff`（布的硬度，越硬褶越少）：褲襠要低、褲管要跟臀部差不多寬，不然大腿會像腫起來。
- **站姿照真人比賽照調**（專案檔案 fighters/stance_refs/，來自 ufc.com 圖庫，不進 repo）：兩腳前後約 0.6 公尺、前腳伸在膝蓋前面、小腿往外斜、後腳跟抬起；兩腳太近、小腿直直往下會像柱子。先用 `pose_try.py` 快速試，再跑布料。
- `leg_definition`：腿的肌肉線條（不填就跟 `definition` 一樣）。寬褲的 `hem` 停在膝蓋上緣，膝蓋要露出來。
- `shorts`：`style: loose` 是及膝寬鬆褲，會跑布料模擬；`pattern` 對應 `../body/paint_extra.py` 的圖案。內層 UV 縮到貼圖角落，畫成暗色。
- `ink: false` 沒刺青；`hair`：胸口、肚子、前臂、小腿的體毛濃度；`hair_lift`、`scalp_show`：全身光線下頭髮的亮度與透出頭皮的程度。
- 頭：`HEAD_SRC` 指到 `pipeline/fighter`（PR 5），`FIGHTER_CFG` 是頭的設定檔；身體這份 JSON 還沒跟它合併。
- 重建 `build.sh`；比身材 `standcmp.py`（站直灰模和官網照同框）；檢視頁 `viewer/`（要拆招試玩頁的 `app.js` 前 129 行，見 `sync.sh`）。
- 貼圖上的字、斜帶、線稿要等筆觸畫完再疊（`CRISP`、`LINE`），不然會糊；短褲減面太多字會歪，`tris` 要 2 萬。

## Makhachev
身高 1.78、左架、沒有刺青、胸口和四肢有體毛、白色及膝褲。褲子上不放贊助商和聯盟商標，只有名字。備份：project files `fighters/makhachev_work/body_stage.tar.gz`。

## Topuria
2026-12-23 使用者指出他跟 Makhachev 有一樣的腿部問題，改用同一套髖部、膝窩和站姿；身材、刺青、臉不變。舊版縮身時大腿會破皮，新版不會。踢腿抬到 90 度時大腿根會鼓過腰帶約 3～4 公分。成品與備份：project files `fighters/topuria_work/`。
