# 交接紀錄

> 格式見 `AGENTS.md` §1：最新在最上方，每筆約 5 行，只留 3 筆。舊方向的紀錄在 `docs/archive/HANDOFF_LEGACY.md` 與 `HANDOFF_ARCHIVE.md`。

## 2026-12-22 · Claude Opus 5.6（手繪風托普利亞第一版）
- 使用者覺得手繪風有趣，要試一位真實選手：做了 `pipeline/painted_fighter/topuria.py`，程式改成用 `FIGHTER=<名字>` 切換，原創選手不受影響。
- 頭型照官方照量的比例寫，加上寸頭漸層、短鬍、平眉、胸口與左臂刺青、黑手套、紅短褲；沒用 Gemini。
- 驗證：內建瀏覽器 430×932 看過全身、臉、拳套，換選手正常、主控台無錯；沒在真的 iPhone 上跑過。
- 使用者兩次說臉不像：先換成他認可過的頭當臉型，再用格線和照片量差距，收窄下顎兩成、縮短下巴、降髮際與眉毛；鬍子頭髮改成畫在臉上，已上色並更新 3D 頁。
- 要使用者確認：新臉像不像，https://claude.ai/artifact/SBbkRQrWedaLPLg58mPNSE 。還沒修：軀幹偏瘦、短褲胯部太寬、火焰紋不清楚。沒在真的 iPhone 上跑過。
- 下一步：像了就修身體，再綁骨架、減面。

## 2026-12-22 · Claude Opus 5.6（從零做的手繪風選手，第一版完成）
- 用電腦上的 Blender MCP 接手：灰模補好破洞（肩膀、前臂、指節），肋間、腰頭、辮子、顴骨、眼皮都修過；再減面、展 UV、一筆一筆上色、三階卡通光、手機 3D 頁。
- 頁面（私人）：https://claude.ai/artifact/SBbkRQrWedaLPLg58mPNSE ；做法、重跑步驟、踩過的坑在 `pipeline/painted_fighter/README.md`。
- 驗證：內建瀏覽器 430×932 與 844×390 看過、主控台無錯；沒在真的 iPhone 上跑過。
- 要使用者確認：這個手繪風和寫實版選哪個、臉和體型要改哪裡。
- 下一步：使用者同意方向後才加骨架權重（現在是固定架式）和減面。

## 2026-12-22 · Claude（從零做的手繪風選手，暫停中）
- 使用者喊暫停，想改試他電腦上的 Blender MCP；雲端工作串看不到那個 MCP，也連不到他的電腦。
- 已做：完全不用素體的全身灰模（骨架、肌肉、頭、手套、短褲、辮子、鬍子），程式在 `pipeline/painted_fighter/`，分支 `claude/painted-fighter`。
- 驗證：只看過 Cycles 灰模圖，還有破洞和比例問題；沒上色、沒有手機頁面。
- 要使用者決定：在電腦上開工作串用 Blender MCP 接手，或回雲端繼續。
- 下一步：照 `pipeline/painted_fighter/README.md` 的待修清單修灰模，再上手繪貼圖。
