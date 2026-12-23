# 現成素材對照（2026-12-23）
- 模型：Microsoft Rocketbox `Sports_Male_01`（MIT，GitHub `microsoft/microsoft-rocketbox`，約 7,400 面、2048 貼圖）。泳褲側邊文字條紋改成素黑。
- 動作：CMU mocap 的 BVH 版（GitHub `una-dinosauria/cmu-mocap`，研究與商用都可，建議註明 mocap.cs.cmu.edu）。用到 14_01 待機、143_23 刺拳／直拳／連打、135_04 前踢、13_17 影子拳。
- `c_motion.py` 抽 30fps 旋轉差成 `motion.json`；`retarget.js` 在網頁載入時套到任何骨架（`mixamorig:` 與 `Bip01` 都行）：以第 0 格 T 姿勢當基準，前臂分 60% 手腕扭轉，最低的腳貼地。`dumpq.py` 輸出我們的架式姿勢，因為我們的模型是以架式當綁定姿勢匯出。
- 已知問題：我們的模型以彎手臂的架式綁定，手臂打直時手肘內側有裂痕；要改成以直手臂綁定、彎曲時才補肌肉。手繪版光影畫死，選手轉身露出背時會整片藍灰。
- 模型、貼圖、動作檔都沒放進 repo。Mixamo 的檔案不能轉散布，沒有使用。
