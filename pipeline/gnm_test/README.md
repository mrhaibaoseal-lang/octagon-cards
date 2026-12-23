# GNM 試用（2026-12-23）

https://github.com/google/gnm ，Google 的統計人體模型，程式與模型標示 Apache 2.0。模型檔從 Hugging Face 下載（雲端環境要允許 `huggingface.co`、`us.aws.cdn.hf.co`），照片推臉型另需約 3.5 GB 模型。

- `fit_photos.py`：改自 GNM 的 `fit_gnm_to_image.py`（Apache 2.0），加上「同一人多張照片」與存參數。`--input=<樣本名或路徑> --output=x.png`。4 張照片在 4 核 CPU 連下載約 7 分鐘。只用 GNM 附的 AI 生成示範臉測過。
- `head.py`：把推出來的臉型去掉表情存成網格；`pose.py`：架式、直拳、高踢；`ren.py`：灰模出圖。
- 結果：正面輪廓、五官位置和表情貼得準；去掉表情後側臉和嘴唇偏平（示範照片都是正面）。部分臉型係數到 8（一般 ±3），可能擬合過頭。身體動作變形乾淨，但沒有肌肉線條，身材參數也只有一般人體型。
- 沒有：頭髮、鬍子、衣服、皮膚貼圖。訓練資料以北美、歐洲成人為主。
