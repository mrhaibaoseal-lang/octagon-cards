# 抱摔與地面：整批製作流程

第一批：雙腿抱摔、防摔、全防守、側壓轉騎乘、十字固。素材是 GrappleMap（公共領域）的整串關鍵姿勢，不硬接不同來源。
動作資料備份在專案資料夾 `gameplay/地面試作/`；模型、貼圖不進公開 repo（從試看頁 artifact 取回，放 `site/`）。

工作資料夾固定 `/tmp/m`，還需要 `gm/GrappleMap.txt`（github Eelis/GrappleMap）和 `site/`。

1. `gm/graph.py` 建連接圖，`gm/chain.py` 查哪些轉換能無縫接（誤差 0 才用）。
2. `mcfg.py`：每段的轉換編號、每格秒數、停頓、朝向（yaw）、鏡頭角度（orb、ot）。
3. `stick.py` 先看火柴人，挑好再往下。
4. `mfx.js`：`autoHands` 自動讓靠近的手貼住對方或墊子；`wrist`、`thigh`、`SK().waist` 是指定抓點；力量感寫在 `FX`。
5. `mpunch.py`：快慢、撞擊、聲音（時間用原本秒數）。
6. `bash go.sh` 整批重做（每段平行，約 30 秒）；`bash chkall.sh` 全部檢查（約 50 秒）；`bash film.sh 4` 出連續截圖。

檢查看什麼：jerk（手抽動，應該幾乎全「無」）、mpen（手臂穿模，5cm 內）、`sink.cjs`（陷進墊子）、pen（腳滑）。

踩過的坑：
- 身體高度不要看手臂，否則手一低整個人會浮起來（`lowY` 已排除手臂）。
- `calm1.cjs` 抬手肘要先逐格算、再平滑套用，直接逐格抬會抖。
- 鏡頭寬度用兩人的實際範圍（`wd`、`mx`、`mz`），直式才不會切到頭腳。
