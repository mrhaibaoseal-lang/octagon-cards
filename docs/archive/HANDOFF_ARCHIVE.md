# 🗄️ 交接紀錄封存 (HANDOFF_ARCHIVE)

> 從 `docs/HANDOFF.md` 原文搬出的舊紀錄，內容未修改，由新到舊排列。最新紀錄見 [HANDOFF.md](HANDOFF.md)。

---

## 2026-12-26 · Claude Opus 5.6（Unity 用的選手模型檔）
- Holloway、Poirier、Pereira 的腿色照本人校正，試看頁已更新。
- 五位選手的 Unity 模型檔做好：輔助骨、修正形狀都在 GLB 裡，`FighterRig.cs` 帶動，跟試看頁平均差約 0.5 公釐。成品在專案檔案「fighters/Unity模型」。
- 九招動作也輸出成 `<名字>_anim.glb`，已含站姿修正和握拳。
- 下一步：在 Unity 裡匯入實測、做皮膚和頭髮材質。雲端跑 Unity 要先有 Secrets（`UNITY_EMAIL`、`UNITY_PASSWORD`）。

## 2026-12-26 · Claude Opus 5.6（十字固拍地重擺，改成拍腿）
- 使用者說「底下拍地的人 拍的不自然 其他沒問題」，之後又說動作「不能跟影片差太多」。看了九支影片，UFC 5、UFC 6 和真人比賽在這個姿勢都是拍對方壓在胸口的小腿，不拍墊子，所以改成拍腿。只動藍方左手。遊戲本體沒動。
- 做法：`pipeline/stock_test/keyed/tap.py` 的 `leg()`，`kf.py` 加了 `'cb'`（手貼在對方任一根骨頭上），說明在 README「拍地、拍腿」。備份在專案檔案 `gameplay/拍地重擺/`（拍墊子版也留著）。
- 驗證：關節範圍、交件檢查、連續播放、肩背貼地、兩種寫實組合的快速檢查都過，手掌離腿約 1 公分，三個角度近拍看過。沒驗證：真 iPhone、聲音；拍的快慢影片看不準，是自己抓的。
- 下一步：等使用者看；寫實試看頁由「試做寫實精細版選手」併入；其他動作的全面檢查由「自動檢查並修好所有動畫」負責。
## 2026-12-26 · Claude Opus 5.6（護臉的手重擺、下位的人補動作）
- 使用者說雙腿抱摔開頭的手怪、很多段都有。原因是共用的 `gd()` 兩拳舉到額頭；重擺後 14 段一起重算。另補八段下位者的動作（側壓轉騎乘、推開脫離、十字固、過腿、兩段翻身、龜式取背、跳進砸拳）。遊戲本體沒動。
- 做法：`pipeline/stock_test/keyed/` 的 `grips.py`、`under.py`，說明在 README 最後一節。地面、籠邊、纏抱、地面轉換四頁已更新；備份在專案檔案 `gameplay/護臉重擺/`、`gameplay/下位補動作/`。
- 複查退回過一次：頂髖時肩背浮起約 5 公分，已改成肩背貼地（`back.py` 量）。
- 驗證：關節範圍、交件檢查、連續播放、肩背貼地都過，逐格看過。沒驗證：真 iPhone、十字固另外三位選手。
- 已知：手腳交接處仍有約 3～8 公分小重疊；雙腿抱摔腳踝上勾 52～57 度，略超上限。
- 下一步：等使用者看；十字固新版由「試做寫實精細版選手」併入寫實試看頁；砸拳類的下位者由「用 GPT 砸拳的做法做動畫」修。

## 2026-12-26 · Claude Opus 5.6（十字固補上騎乘 → 轉身跨腿的前半段）
- 使用者試了 Rokoko 的騎乘轉十字固：檔案只有一個人、最後沒躺下，不能直接用，只參考節奏。前半段改用擺關鍵格補上，接到原本的十字固。遊戲本體沒動。
- 做法：`pipeline/stock_test/keyed/tap.py`（舊的後半段改名 `tapend.py`），說明在同資料夾 README「騎乘轉十字固」。地面試看頁已更新：https://claude.ai/artifact/8PP7Lj59UfRoGXcJioxBr7 。
- 驗證：地面頁完整交件檢查和連續播放都過；兩種寫實身體組合的關節範圍過、快速檢查過、近拍看過。沒驗證：寫實版的外皮穿模工具、真 iPhone、聲音。
- 已知：手腳交接處有約 4～7 公分的小重疊；Topuria 出手版 0.25 秒右手腕彎到 89 度。
- 下一步：等使用者看；寫實試看頁由「試做寫實精細版選手」併入專案檔案 `gameplay/騎乘轉十字固/` 的 tap_m、tap_t。

## 2026-12-25 · Claude Opus 5.6（Holloway、Poirier、Pereira 套上標準身體）
- 三位都套上鎖定的標準身體，只改每人可調的項目；底模、關節、權重、脖子沒動。姿勢重解、刺青重投、短褲重修。遊戲本體沒動，
- 做法、設定、沒修完的：`pipeline/stock_test/real/newbody/README.md`「三位套標準身體」。圖和備份在專案檔案 `fighters/batch1/standard_body/`。
- 複查退回後重修：鎖骨鎖回標準角度（垂肩的原因）、三人體型拉開、兩張官方照合併投影（刺青不再鏡射）、短褲花紋和褲腳重做。
- 驗證：四面站姿、胸口後頸近拍、跟照片同角度並排、高踢／轉身後踢／砸拳／站架、獨立評審。沒驗證：全部動作的穿模檢查、真 iPhone、共用程式改動後的 Makhachev、Topuria（沒重跑）。
- 已知：高踢時胸口、肩膀會擠，是共用身體的問題；臉型還是 v7。
- 下一步：選手選單和三位的檔案已打包（專案檔案 `fighters/batch1/page/`，做法 `newbody/page.py`），由「試做寫實精細版選手」併入寫實試看頁後發布；使用者看體型像不像；臉型來源等使用者決定。

## 2026-12-25 · Claude Opus 5.6（高踢：支撐腳膝蓋、上身、腳滑）
- 協調者看標準身體的圖，說高踢支撐膝折得不自然、上身歪。確認寫實試看頁用的就是最新版，所以改動作：支撐腿接近打直、腳踩定只轉、上身約 68→45 度、踢中後看對手。遊戲本體沒動。
- 做法：`pipeline/stock_test/newbody_takes/high2.py`、`high2.sh`，說明在同資料夾 README 最後一節。動作檔在專案檔案 `gameplay/站立新身體/`，對照圖 `高踢修正前後_*.jpg`。
- 驗證：關節範圍、打中距離、外皮穿模、拖腳、整段播放都過；標準身體四個方向、頭和腳近拍看過。`high2.sh` 從頭重跑，結果跟定案檔一樣。沒驗證：真 iPhone、聲音。
- 已知：踢中那一格腳陷進對方約 2 公分；對手的手指和手互碰約 2 公分，各 1～2 格。
- 下一步：寫實試看頁由「試做寫實精細版選手」換上新動作檔；等使用者看。

## 2026-12-25 · Claude Opus 5.6（標準身體鎖定，套到 Topuria）
- 使用者看過 Makhachev 的額頭、肩膀、四面圖後說「現在很棒」：這個身體鎖定，所有選手共用，之後只調比例、膚色、刺青、頭。Topuria 已套上，寫實試看頁已更新：https://claude.ai/artifact/RhHgzNBAEaJxLh85e3kwyZ 。遊戲本體沒動。
- 可調項目、範圍、哪些鎖住、怎麼重跑：`pipeline/stock_test/real/newbody/README.md`「標準身體」；成品和原始檔在專案檔案 `fighters/標準身體/`。`newhead.json` 併進 `body.json`。
- 驗證：兩人四面、近拍、八招動作看過，12 段站立檢查跑過；合併後的程式重跑兩人（Topuria 從頭、Makhachev 雕身體那步另外跑），輸出跟定案檔完全一樣。沒驗證：真 iPhone、三位新選手在合併後的程式上。
- 已知：格擋時前臂碰小腿、被擊倒時手臂碰小腿各重疊約 1～2 公分（動作造成）；Topuria 左臂背面刺青是正面照鏡射的；Makhachev 鬢角和鬍子邊緣偏黑偏硬。
- 下一步：Holloway、Poirier、Pereira 套標準身體；使用者選畫風（寫實或 2000 年風）；之後搬 Unity。

## 2026-12-24 · Claude Opus 5.6（站立動作定案版：手、打中位置、整套播放）
- 使用者說轉身後踢兩個人的手不知道在幹嘛：兩人的手重擺，其他招同樣問題一起修。放大檢查又修：九招沒真的碰到對手、低踢踢進兩腿中間、高踢沒把頭帶開、拖腳、結尾突然定住。站立試看頁：https://claude.ai/artifact/R5hpSp1txbriNvvFiit8d9 。遊戲本體沒動。
- 做法和檢查工具：`pipeline/stock_test/newbody_takes/README.md` 後半（`hit.cjs`、`touch.cjs`、`react.py`、`play.cjs`…）。動作檔在專案檔案 `gameplay/站立新身體/duo_takes_人體範圍版.json`。
- 驗證：關節範圍、外皮穿模、打中距離、整套每 1/60 秒走一遍都量過，連續畫面看過。沒驗證：真 iPhone、聲音、`contact.sh`／`lowhigh.sh` 從頭整支重跑。
- 已知：站不穩腳踝 61 度（GPT 做的，不改）；高踢出腳的人支撐腳轉滑約 15～18 公分。
- 下一步：等使用者看；寫實試看頁由「試做寫實精細版選手」換上同一份動作檔。

## 2026-12-24 · Claude Opus 5.6（抱摔、地面、籠邊、降伏：關節拉回真人範圍）
- `romk.py` 抓到 17 段中 14 段腿抬太高、大腿或手肘折過頭，全部修好；防摔 `spr` 也換成兩膝跪地版。GPT 的騎乘砸拳沒動。
- 三頁已更新：抱摔降伏 https://claude.ai/artifact/RaGTboToW1sAXp8M9uiFbz 、地面 https://claude.ai/artifact/8PP7Lj59UfRoGXcJioxBr7 、籠邊 https://claude.ai/artifact/8UFC2bPo9ukueJK5gyM1e3 。
- 新工具 `pipeline/stock_test/keyed/rt.py`，用法和坑在同資料夾 README。舊動作備份在專案檔案 `gameplay/擺關鍵格/關節修正前/`。
- 驗證：`romk.py`、`check.cjs` 沒有 ✗，14 段每段 6 個時刻、兩個角度看過，又重擺了全防守和推開脫離開頭的鎖腿；圖在專案檔案 `gameplay/關節修正對照圖/`。沒有另外找人挑錯，沒在真 iPhone 上看過，使用者還沒看。
- 第二輪：雙腿抱摔、抱起摔、絆摔的收尾改成塌下來壓住（`settle.py`），靠籠起身改成後腳蹬直，全防守腿鎖低；圖在 `關節修正對照圖/第二輪/`。
- 下一步：等使用者看三頁；新身體定案後，接觸點要在新身體上重算（雙腿抱摔抱腿處先對）。

## 2026-12-24 · Claude Opus 5.6（Holloway、Poirier、Pereira：查出身體扭曲的原因，先停在這裡）
- 使用者看 `fighters/batch1/body_vs_photos.jpg` 說三位很扭曲。模型本身左右對稱；是疊照片時胸口標記太寬，把胸多轉了約 20 度、脖子擰 28～50 度。另外底模的腰太粗，Holloway、Pereira 的肩也比本人寬。原因、量到的比例和新的 `posecheck.py` 都在 `pipeline/stock_test/real/newbody/README.md`。
- 臉：下巴補長、髮際線照照片描、眉毛直接取自本人全身照、眼睛改直視、頭髮改短直髮。圖在專案檔案 `fighters/batch1/faces_v6*.jpg`，使用者還沒看。獨立評審（白光）Holloway 6.5、Poirier 5.5、Pereira 7，還沒過關；作法和剩下的缺點在同一份 README「臉照全身照修」。下一步要換作法：睫毛和濕潤線、髮片、Poirier 的耳朵和下巴。
- 決定：先把 Makhachev 的共用身體做到使用者點頭並鎖住，其他人之後只調身高、粗細、膚色、刺青和頭。三位先不放進寫實試看頁。遊戲本體沒動。
- 臉 v7：Holloway 用髮片，三位都有睫毛和濕潤線、後腦照本人照片補好，Poirier 換耳形、加寬下巴。圖在 `fighters/batch1/faces_v7*.jpg`。獨立評審 5～6.5 分，沒有比 v6 高，結論是貼圖修不動了，要換臉型來源，等協調者和使用者決定。
- 沒做完：Holloway、Pereira 的照片姿勢仍過不了 `posecheck.py`，要等身體變窄再重解；刺青貼圖還是用擰歪的姿勢投影的，換身體後要重投。
- 下一步：共用身體鎖定後，照 README 的比例表套三位，重跑全身照片流程。

## 2026-12-24 · Claude Opus 5.6（纏抱十段、腳踝和髖關節修正）
- 新增進入纏抱、單邊抱轉雙邊抱、抱頭頂膝、纏抱短拳、纏抱肘擊、繞到背後抱住、搶手脫離、過肩摔、單腿抱摔、防摔接斷頭台：https://claude.ai/artifact/DZAm8dogFLJkZFJ5YaWUDA 。腳本和坑在 `pipeline/stock_test/keyed/README.md`「第七批」。遊戲本體沒動。
- 新增 `romk.py` 查關節活動範圍，`kf.py` 會自動拉回轉過頭的腳踝；地面打擊、地面轉換兩頁已換成修正版（打身體除外）。防摔 `spr` 的腳本也改了，但它那一頁還是舊動作。
- 驗證：`check.cjs`（含新的「手臂穿過腿」）、`romk.py` 全過，頁面從頭播到尾，自己兩個角度近看過。沒有另外找人挑錯，沒在真 iPhone 上看過，使用者還沒看。
- 打身體（`bod`）不要改：使用者要拿給 GPT 重做，檔案回來用 `grapple/ground/impglb.py` 接。
- 下一步：等使用者看纏抱；計畫裡還剩木村鎖、斷頭台收尾、肩固、腳跟勾、昏迷追擊、裁判。

## 2026-12-24 · Claude Opus 5.6（Holloway、Poirier、Pereira 接上新身體）
- 三位的身體、刺青、短褲都從本人官方全身照投影，接上照片做的頭。成品圖在專案檔案 `fighters/batch1/body_vs_photos.jpg`、`body_motion.jpg`；GLB、貼圖備份在 `fighters/<名字>_work/new_body/`。遊戲本體沒動。
- 做法和坑：`pipeline/stock_test/real/newbody/README.md`「全身照片流程」，新選手照這套做。
- 驗證：跟照片同角度並排；高踢、轉身後踢、騎乘砸拳、格擋正側背面近拍；三輪獨立挑錯（最後的 Pereira 補修只有自己看過）。沒驗證：真 iPhone、其他動作、`check.cjs`、2000 年風輸出。
- 下一步：等使用者看像不像。過了就把五位放進同一個試看頁；三位的圖是用舊的 `hd.js` 出的，main 後來改了頭的前推和脖子遮蔽，合進試看頁時脖子要重新近拍。

## 2026-12-24 · Claude Opus 5.6（寫實試看頁：Topuria 換照片做的頭、脖子修乾淨）
- 寫實試看頁 https://claude.ai/artifact/RhHgzNBAEaJxLh85e3kwyZ 的 Topuria 換上照本人照片、真實比例的頭；兩人的脖子接縫、鋸齒、髒斑和眼睛一起修；換上修好拖腳的低中高踢、格擋。遊戲本體沒動。
- 做法：`pipeline/fighter/configs/topuria_real.json`、`real/newbody/README.md`「換上照片做的頭」。模型和貼圖備份在專案檔案 `fighters/topuria_work/photo_v3/`。
- 驗證：八招的脖子近拍抽看過、`check.cjs --fast` 過 low_t、high_t。沒在真 iPhone 上看，使用者還沒看。
- 已知：Topuria 脖子側面有一小塊接痕、喉嚨有點凸；高踢收腿時對手的腳還滑約 20 公分。
- 下一步：等使用者說兩顆頭夠不夠像、畫風選哪個、體型要不要調。

## 2026-12-24 · Claude Opus 5.6（轉身後踢重做，加人體活動範圍檢查）
- 使用者說轉身後踢全身扭曲。整招改成自己擺關鍵格；其他招超過真人範圍的脖子、膝、踝、脊椎一起拉回，節奏沒動。站立試看頁已更新：https://claude.ai/artifact/R5hpSp1txbriNvvFiit8d9 。遊戲本體沒動。
- 低踢、高踢、格擋收腿時的拖腳改成踏一步（`step.py`，量測 `slide.py`）。
- 新檢查 `rom.py`、修正 `romfix.py` 在 `pipeline/stock_test/newbody_takes/`，說明見同資料夾 README；動畫交件前必跑。
- 驗證：44 段量關節角度，只剩站不穩（腳踝 61 度，GPT 做的，不改）；穿模、抽動、連續畫面看過。沒驗證：真 iPhone、聲音、`run.sh` 新順序整套重跑。
- 下一步：寫實試看頁由「試做寫實精細版選手」換上同一份動作檔；等使用者看。

## 2026-12-24 · Claude Opus 5.6（地面打擊九段）
- 新增全防守、打身體、半防守、側壓、膝壓腹、十字壓制、騎乘砸肘、背後、下位防守反擊，在新的試看頁：https://claude.ai/artifact/AwEknn6JAADMYBid7Quaum 。腳本 `pipeline/stock_test/keyed/`（共用出拳 `hit.py`），做法和坑在同資料夾 README。舊的騎乘砸拳和遊戲本體沒動。
- 驗證：`check.cjs` 九段全過、`live.cjs` 都從頭播到尾，自己換角度逐格看過。這次沒有另外找人挑錯，也沒在真 iPhone 上看過，使用者還沒看。
- 下一步：其餘地面轉換（半防守、龜式、一站一躺、過腿、翻身反轉），再做纏抱。

## 2026-12-24 · Claude Opus 5.6（寫實精細版：Makhachev 換上照片做的頭）
- 舊的頭醜，主因是臉型被放大，不是光影。Makhachev 已改成真實比例、五官取自照片，放進試看頁：https://claude.ai/artifact/RhHgzNBAEaJxLh85e3kwyZ 。背溝、後頸髒塊、臉頰黑痕也修了。遊戲本體沒動。
- 做法：`pipeline/stock_test/real/newbody/README.md`「換上照片做的頭」；設定 `pipeline/fighter/configs/makhachev_real.json`；備份在專案檔案 `fighters/makhachev_work/photo_v3/`。
- 驗證：同鏡頭跟照片並排、八招各抽三格近拍。沒驗證：真 iPhone、其他動作、`check.py` 沒重跑。
- 已知：鬍子比本人薄；脖子側面近看有一條淡細線；頭轉到極限時下巴下方一小段鋸齒。
- 同日再修：背溝改成約 0.6 公分並放寬（兩人），播放時每格修正脊椎過彎（`hd.js` 的 `posture`）。使用者還沒回覆這版。轉身後踢的動作由另一個工作串重做，做好要換進試看頁再檢查。
- 下一步：Topuria 用同一套做法重做頭（在等臉型資料重算），`hd.js` 的 `REAL` 加 `t`。畫風（寫實或 2000 年）、體型、要不要買 Tripo 等使用者決定。

## 2026-12-24 · Claude Opus 5.6（抱起摔、絆摔、裸絞、三角絞重做）
- 四段改成自己擺關鍵格，已放回試看頁：https://claude.ai/artifact/RaGTboToW1sAXp8M9uiFbz （也換成定案身體）。腳本在 `pipeline/stock_test/keyed/`，新增 `tune.py` 自動清重疊、`why.py` 找穿模，做法和坑在同資料夾 README。遊戲本體沒動。
- 驗證：`check.cjs` 四段全過、都從頭播到尾；兩輪獨立挑錯，指出的必修項目已改，最後一次的修改只有自己近拍看過。沒在真 iPhone 上看過，使用者還沒看。
- 已知小缺點：降伏技貼身處仍有幾公分小重疊；絆摔的勾腿從背面看不太明顯。
- 還沒驗證：17 段用的是定案的舊身體，寫實版新身體還沒套上。雙腿抱摔換 Makhachev 新身體時，抱腿那下大腿會陷約 12 公分，等使用者定了體型再對；其他段換身體後也要重跑 `check.cjs`。
- 下一步：地面打擊、其餘地面轉換、纏抱由新工作串接手，先讀 `pipeline/stock_test/keyed/README.md`。GPT 的騎乘砸拳已定案，不要動。使用者看完三頁 17 段的回饋由「製作纏鬥與地面動畫」工作串處理。

## 2026-12-24 · Claude Opus 5.6（全防守、推開脫離、十字固重做）
- 三段照 EA UFC 重擺，已放回試看頁：https://claude.ai/artifact/8PP7Lj59UfRoGXcJioxBr7 。腳本 `pipeline/stock_test/keyed/` 的 `grd.py`、`brk.py`、`tap.py`，做法和坑在同資料夾 README。遊戲本體沒動。
- 驗證：`check.cjs` 三段全過、八段都從頭播到尾；三輪獨立挑錯，必修項目已改，最後一次的修改只有自己近拍看過。沒在真 iPhone 上看過，使用者還沒看。
- 已知小缺點：全防守抱頭時手掌偏高、十字固挺髖幅度小。
- 下一步：同一套重做籠邊五段，再來抱起摔、絆摔、裸絞、三角絞。

## 2026-12-24 · Claude Opus 5.6（全部站立動作套到新身體）
- 22 招 × 兩人出手＝44 段一次套到 Makhachev、Topuria 新身體，體型改了可整套重跑。做法和重跑指令在 `pipeline/stock_test/newbody_takes/README.md`。遊戲本體沒動。
- 驗證：用外皮量穿模和踩地、44 段連續畫面看過、最難的幾段近拍多角度；手臂插入最深約 2 公分（格擋交叉處約 3）。沒在真 iPhone 上看過。
- 脖子已換成修好的版本，試看頁 https://claude.ai/artifact/R5hpSp1txbriNvvFiit8d9 已交給使用者，等他看身材和動作。
- 下一步：身材有調就整套重跑；轉身肘 0.46 秒下巴下方還有一小段鋸齒（屬身體）。

## 2026-12-24 · Claude Opus 5.6（抱摔與地面改成自己擺關鍵格）
- 雙腿抱摔、防摔、側壓轉騎乘、倒地起身照 EA UFC 重擺，不再套動捕：https://claude.ai/artifact/8PP7Lj59UfRoGXcJioxBr7 。做法和坑在 `pipeline/stock_test/keyed/README.md`。遊戲本體沒動。
- `check.cjs` 新增硬性規則「手腳插進身體」（骨頭中線在身體裡超過 6 公分就不過），對照組全部正確。
- 驗證：四段檢查全過、從頭播過、近拍多角度看過；兩輪獨立挑錯的必修項目已改。沒在真 iPhone 上看過，使用者還沒看。
- 下一步：同一套重做全防守、推開脫離、十字固（已從試看頁收起），再來籠邊五段、抱起摔、絆摔、裸絞、三角絞。Makhachev 新身體抱腿時大腿還會陷約 12 公分，體型定案後再對。

## 2026-12-24 · Claude Opus 5.6（Unity 打包流程）
- 新增 `unity/`（Unity 6000.7.1f1 測試專案）和 `.github/workflows/unity-ios.yml`（雲端輸出，另有 Windows 輸出的備用做法）。說明見 `unity/README.md`。舊 App 和舊打包流程沒動。
- 驗證：腳本對著 6000.7.1f1 的程式庫編譯過；映像檔下載、IPA 檢查、Windows 腳本用假資料自測過。**還沒用真的 Unity 輸出過，也還沒有 IPA**。
- 要使用者做：在 GitHub Secrets 設 `UNITY_EMAIL`、`UNITY_PASSWORD`，或選擇從他的電腦輸出。
- 下一步：設好後手動執行 workflow，IPA 裝到手機確認，再決定私人素材怎麼進雲端。

## 2026-12-24 · Claude Opus 5.6（站立動作用新標準重驗穿模，含手腳插進自己身體）
- 第 3 批修了轉身肘、勝利慶祝（改單人）、進場（抬頭）：https://claude.ai/artifact/Nj8LPktRu8kgAZ5RLoTe6M 。被擊倒修了倒地後浮空：https://claude.ai/artifact/PRwt3cBF6r7X3wcejjgNYe 。其他 13 段沒有看得出來的穿模，沒改。
- 新工具 `strike3/` 的 `skin.cjs`、`low.cjs`、`settle.cjs`，說明在同資料夾 README。遊戲本體沒動。
- 驗證：`check.cjs` 除 GPT 站不穩的低頭（屬動作本身）外全過，近拍多角度看過。沒在真 iPhone 上跑。
- 下一步：新身體定案後，站立動作一次重套；轉身後踢的肩膀凹陷等那時再看。

## 2026-12-24 · Claude Opus 5.6（接入 GPT 的「站不穩」）
- GPT 交回的 `站不穩.glb` 格式全對，已用 `strike/defense/addwob.py` 接進站立防守試看頁，姿勢和節奏沒改：https://claude.ai/artifact/FS4fgVwBYipmgpoCTrxc5k 。遊戲本體沒動。
- 驗證：手臂扭轉、抽動、穿模、腳滑、脖子都過；`check.cjs` 只剩踉蹌時低頭一項 ✗，屬於動作本身，保留。其他四段重跑全過。沒在真 iPhone 上跑、聲音沒聽過，沒做獨立審查。
- 使用者 2026-12-24 看過說「可以」。下一步：第 3 批（轉身後踢、轉身肘、飛膝、假動作、進場、勝利慶祝）已做好，見下一筆。

## 2026-12-23 · Claude Opus 5.6（站立第 3 批：轉身後踢、後旋踢、轉身肘、飛膝、假動作、進場、勝利慶祝）
- 七段都用真人動捕，試看頁做好等使用者看：https://claude.ai/artifact/Nj8LPktRu8kgAZ5RLoTe6M 。遊戲本體沒動。
- 腳本、片段編號、做法：`pipeline/stock_test/strike3/README.md`；備份與可進 Unity 的 GLB：專案檔案 `gameplay/站立第3批試作/`。
- 驗證：`check.cjs` 七段無 ✗、`regress.cjs` 對照組全對、正面側面和手機直式從頭播放看過。沒在真 iPhone 上跑、聲音沒聽過。
- 下一步：等新身體底模定案，從 `strike.json` 重套，再修穿模、手指、脖子。

## 2026-12-23 · Claude Opus 5.6（第一批三位的頭：Holloway、Poirier、Pereira）
- 使用者看過三輪：頭型不像、Pereira 眼皮腫、人中鬍子不像、「越改越不像」。最後換作法：臉型不再放大（`exaggerate` 1.0），五官用本人照片的細節（`photoface.py`），不再手畫加重。盲比三位都是新版比較像；還沒給使用者看。
- 驗證：頭型輪廓、眼皮、五官比例、上唇鬍都是硬性檢查，三位全過；Makhachev 重建完全相同。沒在真 iPhone 上跑。
- 畫風重新考慮中（使用者 2026-12-23 又想看寫實精細版），所以先只做兩種畫風都用得到的部分：高解析照片貼圖（`realtex.py`），三位都做完，獨立 Opus 第一輪 7～7.5 分、都認得出來，修完它挑的眼睛、臉側接縫、鬢角、唇色後還沒重評。對照圖 `fighters/batch1/heads_photo_v3.jpg`，等使用者看。
- 還差：Poirier 餃子耳不夠厚、Holloway 側面鬢角偏淺、Pereira 下巴鬍渣偏少。
- 下一步：使用者認可長相、畫風定案後，照 `pipeline/stock_test/y2k/`（PR 12）或寫實版流程接身體。

## 2026-12-23 · Claude Opus 5.6（接入 GPT 的騎乘砸拳、修好播放卡住）
- 使用者說 GPT 做的騎乘砸拳「非常好」，已用 `ground/impglb.py` 接進地面試看頁，節奏和姿勢沒改。動畫主要仍由我們做，方向在工作串「規劃 EA UFC 風格動畫方向」。
- 修好播放器的撞擊停頓：舊寫法會讓重擊停 2～3 秒，第三版砸拳更是永遠卡在最後一拳。交件前必跑 `ground/live.cjs`。地面、籠邊、前四段三個試看頁都已修（只換播放器，動作沒動；舊檔備份在專案檔案 `gameplay/舊版播放器備份/`）。站立頁用另一套播放器，停頓最長 0.155 秒，沒有這個錯。
- 抱摔、防摔、推開脫離、起身站著時的低頭和長脖子已修（`ground/stand.cjs`），地面八段全部通過 `check.cjs`。
- 還沒做：籠邊五段手臂慢慢轉圈、腳滑、側壓轉騎乘身體重疊。

## 2026-12-23 · Claude Opus 5.6（動畫改由使用者外包給 GPT）
- 砸拳第三版也不過（「比之前更糟糕」），使用者決定把動畫外包給 GPT，這邊停止修動畫。試看頁已拿掉砸拳，其他段維持原樣。
- 交接包在專案檔案 `gameplay/GPT動畫交接/`（規格、選手模型、16 段範例 GLB），不進 repo。範例由 `pipeline/stock_test/grapple/ground/exglb.py` 從 `takes.json` 轉出，60fps、雙人、Mixamo 骨頭名稱。
- 下一步：GPT 交回 GLB 後，寫反向匯入（GLB → `takes.json`），用交件檢查 `check.cjs` 跑過，再放試看頁。
- 沒做完：抱摔、防摔、推開脫離的低頭和脖子；籠邊手臂轉圈（新算法套了一半，會快速翻轉，沒放上線）。

## 2026-12-23 · Claude Opus 5.6（近身打擊：勾拳、上勾拳、肘擊、膝撞、前踢）
- 五招試看頁完成，使用者 2026-12-23 看過說「還不錯」，認可：https://claude.ai/artifact/PXoK1xnzC8W1X94AZWF2ny 。遊戲本體沒動。
- 腳本、做法、教訓：`pipeline/stock_test/strike2/README.md`；備份：專案檔案 `gameplay/近身打擊試作/`。
- 驗證：自動檢查五招全過、手臂累積扭轉、手機直橫式與按鈕；獨立挑錯三輪。沒在真 iPhone 上跑、聲音沒聽過。
- 下一步：和站立五招一起等玩法定案。第 3 批（轉身後踢、轉身肘、飛膝等）等第 1、2 批都認可再提醒他。

## 2026-12-23 · Claude Opus 5.6（Makhachev 套進對打動作：使用者先接受）
- 站立五招換成 Makhachev 對 Topuria，兩人各出手一版；左架用鏡像，實測可行。試看頁 https://claude.ai/artifact/GtHiCYfNpiik6n6WPFfa62 ，遊戲本體沒動。
- 腳本、做法、教訓：`pipeline/stock_test/matchup/README.md`；備份：專案檔案 `gameplay/對打試作/`。
- 驗證：60fps 穿模與抽動、手臂累積扭轉、視線、脖子、貼地都量過；獨立挑錯三輪。殘留 2～5 公分的手腳擦過（一兩格）；沒在真 iPhone 上跑、聲音沒聽過。
- 使用者看過說脖子有問題：Makhachev 抬頭時喉嚨折出一圈皮，已用 `matchup/neckblend.js` 抹順。之後又說脖子還有銜接縫：頭和身體改成漸層融合（`matchup/neckfade.js`，兩人都套）。使用者 2026-12-23 看過說「有好一點 先這樣吧」：先接受，之後做近景時脖子要再加強。
- 下一步（Opus）：把纏鬥、地面動作也套到他身上，並把脖子融合套到站立、纏鬥、地面試看頁。

## 2026-12-23 · Claude Opus 5.6（站立打擊：低踢、中踢、高踢、格擋、被擊倒）
- 做了五段站立動作的試看頁，全部是真人對打的連續片段；遊戲本體沒動。腳本與做法在 `pipeline/stock_test/strike/README.md`。
- 使用者 2026-12-23 看過並認可（換新身體、頭看對手、脖子收短之後的版本），站立五招定案。
- 驗證：外皮穿模 0、60fps 抽動、腳滑、手機直橫式與按鈕都檢查過；沒在真 iPhone 上跑、聲音沒聽過。
- 下一步：和纏鬥動作一起等玩法定案，再接進遊戲。

## 2026-12-23 · Claude Opus（Makhachev 全身：使用者已認可）
- 頭接上身體（已換成使用者認可的新頭髮鬍子）、1.78 公尺、左架、體毛、白色及膝褲；沒有刺青。每人一份設定檔：`pipeline/gnm_test/fighters/`。
- 使用者三次說腿不自然。第四版重做髖部的權重、膝窩、站姿和褲子，原因與工具見 `fighters/README.md`。
- 驗證：獨立挑錯四項全過、手機直式大小看過。改完腳本沒有重建 Topuria（新功能要填設定才作用）。
- 使用者 2026-12-23 看過第四版說「正常很多了 很好」，身體就定這版。
- Topuria 也換成同一套腿部做法（`fighters/topuria.json`），成品在專案檔案 `fighters/topuria_work/`；骨頭名稱與長度不變，綁定姿勢變了。使用者 2026-12-23 看過說「好多了」，定案。
- 套對打動作：見最上面一筆。備份：專案檔案 `fighters/makhachev_work/body_stage.tar.gz`。

## 2026-12-23 · Claude Opus 5.6（抱摔與地面第一批五段）

- 使用者嫌動畫太慢，改成整批做。先做「能打完一場」的 15 項：站立 5 項在另一個工作串；纏鬥地面 10 項在這裡。
- 第一批做好，等使用者看：雙腿抱摔、防摔、全防守、側壓轉騎乘、十字固。試看頁 https://claude.ai/artifact/8PP7Lj59UfRoGXcJioxBr7
- 流程與腳本：`pipeline/stock_test/grapple/ground/README.md`。整批重做約 30 秒、檢查約 50 秒。
- 已知：騎乘時兩人下半身重疊約 9 公分（多半被擋住）；雙腿抱摔與防摔的衝刺中腳會滑；沒在真 iPhone 上看過。
- 第二批四段也做好了：推開脫離、砸拳、起身、拍地，在同一個試看頁，等使用者看。纏鬥地面 10 項到此都有試作。
- 使用者指出砸拳像小孩打架、手腕轉一圈、十字固沒扣到、站架手張開；都已重做，換成 8 段（原本從下方的十字固淘汰），等使用者再看。交件前必跑 `tw.sh` 和 `lock.cjs`。
- 使用者再指出：砸拳仍像小孩、另一手像叉腰、側壓轉騎乘手臂又轉一圈。砸拳上半身換成真人動作，手臂轉圈從 `calm1.cjs` 根治，`tw.sh` 改量整條手臂和累積角度；八段重跑後都過，等使用者看。
- 下一步：使用者認可後，把新的手臂算法套回籠邊五段和前四段；腳滑的共用解法還沒做。
- 未解決：衝刺與起身踏步腳滑；騎乘時身體重疊約 9 公分；沒在真 iPhone 播過。下一步等使用者看完再定。

## 2026-12-23 · Claude Opus 5.6（籠邊纏鬥試作五段）
- 做了壓上籠邊、籠邊頂膝、籠邊抱摔、換位脫離、靠籠起身的試看頁，籠子固定、鐵網會被壓凹和晃動。
- 前四段用 Harmony4D 真人雙人動作，靠籠起身用 GrappleMap；扣人的手和撞擊反應是自己加的。做法與已知問題見 `pipeline/stock_test/grapple/cage/README.md`。
- 驗證：逐格截圖、近拍多角度、腳沒穿出籠外、直橫向按鈕可按；沒在真 iPhone 上跑，聲音沒聽過。
- 遊戲本體沒動。**使用者說「太強太猛了，我很喜歡」**，並指出抓籠子違反 UFC 規則；靠籠起身已改成撐墊子、壓對方手腕，等使用者看新版。之後的動作都不能抓鐵網。
- 使用者抓到靠籠起身轉身時穿模、腰破掉，已修；五段的手臂都改成貼在皮膚外，檢查用 `cage/mpen.cjs`。
- 使用者說手像莫名位移，已改成抓住就固定、換手才動（`cage/README.md` 的「手的走位」），等使用者看。
- **使用者說「太多問題了，修太多次了」**：靠籠起身的轉身後半段已剪掉，停在站起來拆開手。不要再修握拳的手，先做能張開的手。
- 已做出會張開、貼著皮膚彎的手，五段都套上，兩顆頭也錯開（`cage/README.md` 的「會張開的手」）。
- 使用者說開頭手還在抽動，已逐格量出五段所有抽動並撫平（`cage/README.md` 的「手的抽動」，交件前必跑 `jerk.cjs`），等使用者看。
- 下一步：使用者看過後，把這雙手套回抱起摔、絆摔、裸絞、三角絞，再照動作清單補地面位置。

## 2026-12-23 · Claude Opus 5.6（纏鬥動畫試作四段通過）
- 做了抱起摔、絆摔、裸絞、三角絞的雙人試看頁，**使用者說「好很多了，可以接受」，之後的纏鬥、地面、籠邊動作照這個標準**（慢慢蓄力、突然爆發、撞擊停頓、身體餘震）。
- 使用者要內容儘量完整、不商用，優先用現成素材：站立纏抱與抱摔用 Harmony4D，地面與降伏用 GrappleMap。做法、腳本、已知問題見 `pipeline/stock_test/grapple/README.md`。
- 驗證：四段逐格截圖、裸絞與三角絞近拍多角度、直橫向按鈕可按；沒在真 iPhone 上跑，聲音沒聽過。
- 遊戲本體沒動；玩法還沒定，使用者說晚點再談。
- 下一步：試做籠邊（沒有現成素材，用纏抱動作貼籠），再做可以張開抓人的手，之後照動作清單補地面位置。

## 2026-12-23 · Claude Opus 5.6（動畫交件檢查合成一個指令）
- 使用者要求「記住所有遇到過的問題，不要再發生」。站立、籠邊、地面的檢查合成 `node pipeline/stock_test/check/check.cjs <試看頁資料夾>`，每段列出過或不過，有 ✗ 就不交；說明見同資料夾 README。
- 驗證：使用者挑過的手臂轉圈、低頭、脖子長、髖部絞住、手抽動，在當時的版本上都抓得到；他認可的站立五招全過。力量感、手型抓不到，還是要用眼睛看。
- 額外發現：籠邊五段有四段手腕或前臂轉圈；地面的抱摔、防摔、推開脫離站著時低頭或脖子太長。都還沒修。
- 下一步（Sonnet）：各動畫工作串改用這個指令，先修上面兩項。改門檻後跑 `regress.cjs`。

## 2026-12-23 · Claude Opus 5.6（量產選手工具：頭）
- 使用者同意加速計畫：Opus 5.6 製作、出圖前先檢查與認人、一批 3 位一起看；像本人優先於速度。做法見 `pipeline/fighter/README.md`。
- 驗證：設定檔重建的 Makhachev 跟認可版逐位元相同；故意做壞的 5 種都抓得到；認人測試大圖與小圖都選中本人。
- Makhachev 的頭髮和鬍子改過，使用者說「超好看」，定案為 `configs/makhachev.json`，也是新選手的預設畫法；成品在 project files `fighters/makhachev_work/v2_hair/`（多一個 `Tufts` 網格＝鬍子邊緣短毛）。
- 下一步：接上身體（另一工作串在做）的設定，再試做 Holloway、Poirier、Pereira；先確認五官換算在第二張臉上正確。

## 2026-12-23 · Claude（主風格定《奧術》手繪、脖子、拆招試玩）
- 使用者決定：主風格用《奧術》手繪版；遊戲玩法風格之後再討論。
- 脖子接縫兩版都修好；對打網頁與影片已更新。
- 拆招試玩頁：從真人對打切出刺拳、直拳、打腹部、一二連、三連打、下潛、前後步，按鈕即時出招，打中後可直接接下一招。只做手繪版。
- 驗證：自動連打 60 秒約 140 招沒有異常、直橫向按鈕可按；沒在真 iPhone 上跑。
- 等使用者玩：接招順不順、哪一招怪。下一步是討論玩法，再決定要補哪些招（踢、摔、擊倒）。做法見 `pipeline/stock_test/README.md`。

## 2026-12-23 · Claude Sonnet（第二位選手 Makhachev：頭定案）
- 使用者看過上色版說「很像了」，頭就定這版；做法與備份位置見 `pipeline/gnm_test/makhachev/README.md`。
- 使用者決定：骨架、身體、動畫全部共用；每人只改體型（輕／中／重範本）、膚色、刺青，加上頭和短褲；不做女選手；專屬動作第一版不做。
- 驗證：同鏡頭疊照片比過、多角度放大看過；還沒接身體、沒在真 iPhone 上跑。Makhachev 左架，打算用鏡像動作（未實測）。
- 下一步：做身體（`docs/NEW_FIGHTER.md` 步驟 5～7），以 Topuria 的身體為共用基底調體型；★身體灰模或上色先給使用者看。

---

## 2026-12-23 · Claude（打擊感第二版、交接到 Claude Code 專案）
- 拆招試玩改了打擊感：四種真人受擊動作、輕中重三級停格、鏡頭推近、打擊光與汗水、拳頭拖影、重拳背景壓暗、新音效。**使用者說「太猛了、我超愛」，已通過，之後的招式照這個標準。**
- 驗證：隨機連打 60 秒約 280 招沒有異常格、直橫向按鈕可按；聲音只看過頻率沒聽過，沒在真 iPhone 上跑。
- 使用者要把工作搬到 Claude Code 專案，接下來兩件事：做其他選手的模型（看 `docs/NEW_FIGHTER.md`）、重新討論玩法（看 `docs/GAMEPLAY_RESET.md`）。
- 照片、模型、動作檔不在 repo，在使用者的私人備份 artifact，取回方法見 `docs/NEW_FIGHTER.md`。
- 下一步：先定玩法再決定要補哪些動作；選手模型可以同時做，先請使用者選第二位。

---

## 2026-11-06 · [規劃] Claude Opus 5.5 (橫版與戰鬥人物定案)
- **使用者決定**：只做橫版；風格為像素賽事轉播風，盡量貼近 UFC；戰鬥人物用「共用骨架＋官方照貼圖」，頭身比約 35%；選角頁維持官方照像素圖；實作開新 session。
- **實測發現**：官方「全身照」只拍到腰部或大腿，腿和腳必須共用素材；照片手臂直接彎曲會斷開；自動抽刺青在深色皮膚上不可靠，所以改用照片當貼圖。詳見 `docs/VISUAL_DIRECTION.md`。
- **修改檔案**：`docs/VISUAL_DIRECTION.md`（新）、`RULES.md` §2、`docs/ANIMATION_ART.md`（加註）、`docs/TASKS.md`（新增 P6，ART-1 擴充）、`pipeline/prototypes/`（新，原型腳本，不含照片）。沒有改產品程式，未跑 CI 或打包。
- **未驗證**：原型只測 3 位選手，切割框為手動量測，Vision 自動切割還沒跑過，這是 P6-2 要回答的問題。
- **下一棒**：`[實作]` 開新 session 做 P6-1；P6-2 可並行，兩者都不要動 `OctagonCore`。

---

## 2026-11-06 · [實作] Claude Sonnet 5.5 (P5-4 局勢顯示 v0.5.5)
- **`OctagonCore`（新 `RoundTrend.swift`，純 Swift）**：`RoundTrend.estimate(exchanges:state:)` 直接呼叫 `FightMatchEngine.scoreRound`（**沒有改動、也沒抽出內部函式**，計分結果不可能變），取 `damageByA/B`、`rockedByA/B`、`judgeCards`：`edge = 0.6 × 傷害差 + 0.5 × 裁判差`，再乘信心係數 `min(交手數, 4)/4`（避免第一拳就顯示壓制）。傷害差 = `(壓力A − 壓力B)/(壓力A + 壓力B + 24)`，壓力 = 傷害 + 12×Rocked；裁判差 = 三張卡 `(A−B)` 平均 ÷ 2。輸出 `value`（0–1，0.5 勢均力敵，越大越偏玩家 A）、`leader: Side?`、`level`（`even / slight / clear` → 勢均力敵／小幅領先／明顯領先，門檻 |edge| 0.12、0.40）、`exchangeCount`。空回合 = `RoundTrend.even`。另有 `RoundTrend.exchangeWinner(_:)`（單次交手誰佔上風，用於進度格；權重同 `scoreRound`）。不碰 `SeededRNG`、不輸出精確分數。
- **測試 `RoundTrendTests.swift`（12 個）**：空回合、完全對稱互換仍 0.5、第一拳不算壓制、A／B 單方壓制（>0.85／<0.15 且 clear）、鏡像相加為 1、純摔技控制、領先隨優勢單調上升、40 個 seed 實戰每個回合前綴都在 0–1 且 leader／level 一致、重複呼叫相同且 `scoreRound` 前後相同、單次交手勝者、中文等級名稱。
- **App 層**：新增 `BattleTrendViews.swift`。(1) `RoundStatusStrip`：頂列下方一條，左 8 格回合進度（綠＝玩家佔上風、紅＝AI、灰＝平，黃框＝目前這手）＋右 `TrendBar`（綠紅拔河條，中線＝均勢，下方文字「🟢 玩家 小幅領先」之類，**不顯示分數**）。(2) `HealthBarRow` 取代 `FighterStatusCard` 的 `statRow`：頭／身／腿損血時留下白色殘影再縮短、顯示紅色 `-N`、短暫白框，血量 ≤25 轉紅；體力與勢能沿用一般條。(3) `BattleAlertOverlay`：蓋在整個對戰區（手牌收起時也看得到，不攔截點擊），Rocked（橘）與深鎖（紅）有脈動邊框＋橫幅，流血只有橫幅（Lv 不為 0 時一直在）；文字依 `displayState`，所以與動畫同步。`BattleSession` 新增 `shownTrend`、`shownExchangeWinners`，只在 `syncDisplayToEngine`（播完／跳過／開新局）更新，所以播放中不會提早洩漏本手結果；`startPlayback` 與 `rng` 順序未動。版本 `0.5.5 (10)`。
- **測試結果**：CI run `42213207910` ✅（push `51be1b1`，103 tests / 13 suites，先前 91）；IPA run `42213230336` ✅，App 層無新編譯警告；IPA 已下載至 `dist/OctagonCards-unsigned-ipa/OctagonCards-unsigned.ipa`。本機無 Swift 工具鏈，**尚未實機看過畫面**。
- **設計取捨（請規劃確認）**：(1) 局勢條只在每手播完後更新，不隨 beat 動（避免洩漏）；回合最後一手播完後局勢直接歸零（新回合），回合結果留給 P5-5 結算。(2) 流血是持續狀態，所以橫幅會一直在到 `cutSeverity` 歸零；若太吵可改成只顯示 Lv≥2。(3) 局勢門檻與權重集中在 `RoundTrend` 的 static 常數，實機覺得「太容易明顯領先／太難」直接調。
- **請使用者實機檢查**：① 局勢條與進度格在每手結束後是否看得懂、方向（綠左＝玩家）是否直覺；② 頭／身／腿損血的殘影與 `-N` 在狀態卡上是否清楚、數字有沒有被擠到；③ Rocked／深鎖的脈動邊框與橫幅是否夠明顯又不遮擋八角籠與牌（直式、橫式、矮螢幕）；④ 流血橫幅常駐是否太吵；⑤ 「勢均力敵／小幅領先／明顯領先」的出現頻率是否合理（打 1–2 手不應該就明顯領先）；⑥ 開新局、換回合、KO／降伏結束後進度格與警示是否正確清除。
- **下一棒**：`[實作]` 開新 session 做 P5-5（回合結算與賽後畫面）。

---

## 2026-11-06 · [實作] Claude Sonnet 5.5 (P5-3b 翻牌對決 v0.5.4)
- **回饋與決定**：P5-3 實機節奏不錯，但旁白太快、看字就看不到上方動畫。使用者選了方案 C「翻牌對決」：播放時不再讀句子，改看牌。
- **`LungeDemoScene.swift`**：新增 `ExchangeCardNode`（牌背＋淺色牌面＋結果章）。`reveal` beat 才建牌（八角籠已放大）並翻開（`scaleX` ＋ `hide/unhide`，不用 `SKAction.run`）；`action` 彈出該方的牌（x 0.33w／0.67w、1.25 倍、z 13）、另一張縮回並 alpha 0.6；`hit/blocked/dodged/missed/feint/interrupted` 蓋章（`dodged` 蓋在揮空方；結果 beat 若該牌非焦點會先 focus；`interrupted` 牌面 alpha 0.4）。子節點 z 明確設定（框 0、字 0.2、章框 0.6、章字 0.8；根 12／13；飄字 20，字 0.1 高於陰影）因為 SpriteView 用 `.ignoresSiblingOrder`。`stageScale = clamp(h/260, 1…1.6)` 套用在站位高度（地板線 0.16h 起算）、地面位置、`resetPositions/settle/snapToRest/layoutFighters`、`pulse`、飄字偏移與貼圖 `size` 設定（先 `setScale(1)`）。牌尺寸：`cardHeight = min(0.3h, 130)`、`cardWidth = min(0.8 * cardHeight, 0.34w)`，數值集中在 `cardHeight/cardWidth/cardPosition`。`clearEffects` 併清牌。
- **`BattlePlayback.swift`**：`reveal` 0.90、`action` 0.65；`standardRange` 4.0…5.5；新增 `stageTransition` 0.3、`endHold` 0.35。
- **`BattleSession.swift`**：`startPlayback` 首 beat 前等 `stageTransition`、末 beat 後等 `endHold`；新增 `ExchangeRecap`／`battleLog`（`playTurn` 取得 beats 時、回合與手數遞增前寫入，跳過也看得到；`startNewMatch` 清空）與 `visibleRecaps`（播放中不含最新一筆，防洩漏）；移除 `narrationLines`。`rng` 消耗順序與 `OctagonCore` 未動。
- **`BattleView.swift`／新增 `BattleRecapView.swift`**：直式播放時收起資訊區與手牌區（0.28 秒動畫），八角籠吃滿；橫式右欄只顯示「交手進行中・點畫面跳過」；站立資訊區改顯示「上一手」（可捲動）並有 📜 按鈕，地面橫幅標題列也有 📜；戰報 sheet 由新到舊列出，不開背景互動。
- **測試結果**：CI run `42211740501` ✅（push `01002c3`，91 tests / 12 suites）；IPA run `42211753660` ✅，App 層無編譯警告；IPA 已下載至 `dist/OctagonCards-unsigned-ipa/OctagonCards-unsigned.ipa`（v0.5.4）。本機無 Swift 工具鏈，**尚未實機看過**。
- **請使用者實機檢查**：① 不看下方，只看八角籠就知道雙方出什麼、結果如何；② 每手長度與快／標準／慢是否合適；③ 八角籠放大／收回過渡會不會暈或突兀（SpriteView 可能直接跳尺寸）；④ 牌的大小與位置（矮畫面、橫式）；⑤ 打完後「上一手」與戰報 sheet 是否好讀；⑥ 地面戰、鎖技、KO 慢動作、跳過、第 8 手換回合、橫式都正常，牌不殘留。
- **退路**：若放大縮小太躁，改成八角籠固定大尺寸，手牌從底部滑出蓋在籠子上（只動 `BattleView`）。
- **下一棒**：等使用者實機確認後，`[實作]` 開新 session 做 P5-4。

---

## 2026-11-06 · [實作] Claude Sonnet 5.5 (P5-3 App 播放時間軸 v0.5.3)
- **疑似問題確認（讀碼，已修）**：舊流程是 `playTurn` 先呼叫 `scene.playExchange(log:)`、同一個 tick 內又呼叫 `scene.resetPositions`（內含 `removeAllActions` 與 `layoutFighters(animated: false)`）→ 回合第 8 次交手（R1、R2）的動畫確實會被立刻取消，連 Rocked 顏色與橫幅都被重設。新流程：`playTurn` 只設 `pendingSceneReset`，**播完（或跳過）後**才 `resetPositions`。
- **新增 `App/Sources/BattlePlayback.swift`**：`PlaybackSpeed`（快 ×0.55／標準 ×1.0／慢 ×1.5）、每種 beat 的基準秒數、`timeline(for:log:speed:)`、`ExchangeBeatKind.changesPosition`。標準速度下非終結 beat 的總長被夾在 3.0–4.2 秒；重擊 +0.08 秒頓幀；致命一擊以 0.4 倍慢動作播放（秒數 ÷0.4），終結 beat 固定 1.6 秒。
- **`BattleSession.swift`**：引擎 `state` 與顯示 `displayState` 分開。`playTurn` 照舊立刻結算（`rng` 消耗順序完全沒動，只在結算後多呼叫純函式 `ExchangePresentation.build`）；再由 `startPlayback` 的 Task 逐 beat 更新 `displayState`（血量／Rocked／割傷隨每個 beat，距離／地面在第一個「位置變化」beat 才切到交手後狀態，體力與勢能播完才更新）。新增 `isPlaying`、`narrationLines`、`shownRound/shownExchange/shownCompletedRounds`（讓回合數與計分格不提前洩漏）、`skipPlayback()`、`setPlaybackSpeed`（速度存 UserDefaults `playbackSpeed`）。播放中 `playTurn` 直接 return（鎖手牌）；`startNewMatch` 會取消播放（用 generation 值避免舊 Task 影響新局）。
- **`LungeDemoScene.swift`（重寫動畫部分）**：舊 `playExchange/attack` 移除，改成 `beginExchange / play(beat:log:duration:) / settle(to:finish:)`。每個 beat 的動畫長度都是 beat 秒數的比例，且每個 beat 開頭先 `snapToRest`，所以不會殘留上一拍的位移。**雙方都命中時各自的 `hit` beat 各播一次**（先手、後手）。有的動作：命中（衝拳＋受擊閃白＋退後＋傷害飄字，重擊再加全畫面閃光與 0.08 秒頓幀）、格擋（青色閃＋「格擋 -N」）、閃避（淡出側閃＋「閃避!」，攻方揮空）、落空、佯攻（雙假動作＋「佯攻!」）、Rocked 晃動、割傷、被打斷、抱摔／翻身／起身／鎖技脈動／裁判分開／纏鬥／貼籠的飄字與重排；地面命中沿用 GnP 抬身下砸；KO/TKO 在致命一擊起進入慢動作，輸家倒地並在 `settle` 後仍倒著，降伏顯示 TAP!。**沒有使用 `SKAction.run` 閉包**（避免 Swift 6 並行檢查在無法本機編譯時出錯）。
- **`BattleView.swift`**：HUD／地面橫幅改讀 `displayState`；血條寬度加 0.3 秒動畫；播放中手牌區換成「交手進行中」解說面板（最近 4 行旁白，新行較亮；同高度 206pt，版面不動）；播放中點戰鬥區任何位置＝跳過（頂列按鈕仍可用）；計分格旁加 `⏱ 標準` 選單切換快／標準／慢。
- **測試結果**：本機無 Swift 工具鏈。IPA run `42208467693` ✅（App 層編譯無警告）；CI run `42208454571` ✅（OctagonCore 未改動，91 tests）。IPA 已下載至 `dist/OctagonCards-unsigned-ipa/OctagonCards-unsigned.ipa`（v0.5.3）。**尚未實機看過動畫。**
- **設計取捨（請規劃確認）**：(1) 播放中不顯示手牌（改顯示旁白），避免「地面牌／Rocked 限制」提前洩漏交手結果；若想保留可見的暗色手牌再改。(2) 回合最後一個交手播完後，回合結算（體力恢復、站回遠距離）仍是瞬間切換，P5-5 的結算卡再處理。(3) `ExchangePresentation` 沒缺欄位，無「待規劃確認」新項目。
- **請使用者實機檢查**：① 標準速度每次交手 3–4 秒是否合適（快／慢是否好用）；② 雙方都命中時兩邊動作與飄字是否看得清；③ 頓幀與 KO 慢動作的感覺；④ 回合第 8 次交手（R1、R2 結尾）動畫現在是否完整播出；⑤ 點畫面跳過、播放中換「🔄 重開」「← 選角」是否正常；⑥ 手牌區換成旁白面板是否可接受；⑦ 地面（抱摔、GnP、鎖技）與 Rocked 的呈現。
- **下一棒**：等使用者確認節奏（可能調 `BattlePlayback.baseDuration` 與 `standardRange`）後，`[實作]` 開新 session 做 P5-4（局勢顯示）。

---

## 2026-11-06 · [實作] Claude Sonnet 5.5 (P5-2 交手演出時間軸)
- **新增 `Packages/OctagonCore/Sources/FightEngine/ExchangePresentation.swift`**（純 Swift，無 UI import）：`ExchangePresentation.build(log: ExchangeLog, nameA: String = "A 方", nameB: String = "B 方") -> [ExchangeBeat]`。只讀 log，不碰 `SeededRNG`、不改任何引擎檔。
  - `ExchangeBeat`（`Sendable, Equatable, Hashable`）：`kind`、`actor`、`target`、`cardName`、`amount`（傷害）、`hitTarget`、`isHeavy`（傷害 ≥ 12 或 Rocked，給 P5-3 頓幀／大字用）、`narration`（繁中）、`display`（`ExchangeDisplayState`：雙方三部位血量、`isRocked`、`cutSeverity`）。
  - `ExchangeBeatKind`：`reveal / action / hit / blocked / dodged / missed / feint / move / takedown / positionAdvance / sweep / standUp / submissionStart / submissionLock / submissionEscape / rocked / cut / interrupted / refereeStandUp / clinch / cagePressure / recover / finish`。
  - 順序：`reveal` →（先手：`action`、結果、`rocked`／`cut`、位置變化）→（後手同上，或 `interrupted`）→ 純狀態變化（裁判叫起、Rocked 恢復、進入纏鬥、被逼到鐵網）→ `finish`。有終結時最後一個一定是 `finish`，且不再補狀態變化。
  - 血量快照：從 `stateBefore` 起算，每個 `hit`／`blocked` 扣血；**最後一個 beat 的 `display` 一律直接取自 `stateAfter`**（也修正「軀幹／腿部 TKO 直接歸零」這類引擎不照傷害扣的情況）。
- **設計決定（請規劃確認）**：(1) 被打斷的一方會有一個短的 `interrupted` beat（旁白寫原因），不是完全沒有；若該次交手已終結則不補，避免與 `finish` 重複。(2) 地面掃技時 log 的 `firstSide` 只是速度比較，故被打斷者在前時，時間軸改成「打斷者先講」（先 sweep，再 interrupted）。(3) 抱摔／掃技／推進／起身／移動屬於「該方出牌的結果」，緊跟在該方 `action` 後，不留到最後；最後的狀態變化只放 log 沒有逐項記錄的（裁判、Rocked 恢復、纏鬥、鐵網）。(4) 降伏鏈進行中不插入 `missed`，由 start／lock／escape beat 交代。(5) 新增 `nameA/nameB` 參數（預設「A 方／B 方」），P5-3 可傳選手名；log 本身沒有選手名。(6) 不輸出秒數，時序由 App 決定。
- **測試**：新增 `Tests/FightEngineTests/ExchangePresentationTests.swift`（27 個測試）：手工 log 涵蓋雙方命中、單方命中、反擊、被打斷（Rocked）、割傷、閃避、格擋、假動作＋移動、抱摔、防摔失敗、掃技、位置推進／回復、起身、降伏開始／加深／脫困／撐住／認輸、裁判叫起、Rocked 恢復／纏鬥／鐵網、KO、TKO 歸零校正、後手終結、醫生叫停、選手名、同 log 輸出一致；另用真實引擎跑全部站立牌組合、抱摔牌 × 站立牌、地面 5 位置 × 3 種降伏狀態 × 全部上下位牌，檢查不變量（第一個是 reveal、最後血量 = `stateAfter`、血量不回升、被打斷者無 action、有終結則最後是 finish）；並驗證「建立 beat 前後同 seed 的 log 序列相同」。
- **CI**：run `42206706049` ✅（push `0865363`，91 tests / 12 suites 全過）。沒動 App 層，未打包 IPA。
- 修改檔案：`ExchangePresentation.swift`（新）、`ExchangePresentationTests.swift`（新）、`docs/TASKS.md`、`docs/HANDOFF.md`。
- **下一棒**：`[實作]` 開新 session 做 P5-3（App 播放時間軸；完成後要等使用者實機確認節奏才做 P5-4）。

---

## 2026-11-06 · [實作] Claude Sonnet 5.5 (P5-1 拆分 ContentView 並整理版面 v0.5.2)
- **拆分（行為不變，只搬移與版面整理）**：`ContentView.swift` 1040 行 → 約 60 行，只留導覽（賽前頁 ⇄ 對戰頁）與首次下載選手圖的覆蓋層。
  - 新增 `BattleSession.swift`（`@MainActor @Observable`）：選手、引擎狀態、手牌、回合記錄、`SeededRNG`、`LungeDemoScene`；承接 `startNewMatch` / `playTurn` / `refreshPixelSprites` / `copyReplayBundle`，邏輯逐行照搬。
  - 新增 `PreFightView.swift`（選角：5 組熱門對戰＋兩個自選選手選單＋選手預覽卡＋「開始對戰」）、`BattleView.swift`（對戰＋`FighterStatusCard`）、`DebugDrawerView.swift`、`BattleText.swift`（格式化文字）、`SandboxMatchup.swift`、`RosterPrefetchModel.swift`（首次下載進度，仍用同一個 UserDefaults key `rosterPrefetchCompletedOnce`）。
  - `LungeDemoScene.swift`：`didMove(to:)` 加 `isSetUp` 保護——離開再進對戰頁會重新呈現同一個 scene，否則節點會重複 `addChild` 而崩潰。
  - `project.yml`：`sources` 為整個 `App/Sources` 目錄，新檔自動收進；版本 `0.5.2 (7)`。
- **版面**：對戰頁不捲動（直式：頂列→八角籠（吃剩餘高度，最小 150pt）→雙方狀態卡→固定高 96pt 的地面／站立資訊區→固定高 206pt 手牌區）；地面橫幅出現時手牌位置不動；Rocked／流血標籤列保留固定高度；橫式改為左右兩欄。Debug 預設收起，按「🔍 算式」以 sheet 開啟（`.medium` 時背景仍可點牌）；「📋 重現碼」仍在頂列，Debug sheet 內也有一顆。
- **有意的小改動（請確認）**：(1) 對戰 HUD 不再顯示 `lastFightPatchNote`，改放賽前預覽卡；(2) 狀態卡的特質列在沒有 Rocked／流血時才顯示；(3) 點「← 選角」會放棄目前對局並換新 Seed，下次一定從新局開始；(4) 賽前頁換選手仍會即時換新 Seed（同舊行為）。
- **測試結果**：CI run `42204613192` ✅（push `efda3dc`，OctagonCore 未改動）；IPA run `42204614229` ✅，App 層無編譯警告；已下載至 `dist/OctagonCards-unsigned-ipa/OctagonCards-unsigned.ipa`（v0.5.2）。本機無 Swift 工具鏈，未做畫面實測。
- **待使用者／實機確認**：八角籠實際高度（iPhone 15 直式估計約 200–225pt，小螢幕機型會接近 150pt 下限）、橫式版面是否擠、Debug sheet 與複製重現碼是否正常。
- **下一棒**：`[實作]` 開新 session 做 P5-2（`OctagonCore` 交手演出時間軸）。

---

## 2026-11-06 · [實作] Claude Sonnet 5.5 (P5-0 精簡交接文件)
- 把 2026-11-03 及更早的 17 筆紀錄原文搬到新檔 `docs/HANDOFF_ARCHIVE.md`（行 80 起逐字搬移，未改一字）；`HANDOFF.md` 保留「待規劃確認」與 2026-11-04 起的 5 筆，檔尾加封存連結。
- 驗證：搬移前 22 筆 `## 2026…`，搬移後 5 + 17 = 22；用 `diff` 確認封存內容與原檔對應行完全相同、保留部分加封存內容可還原原檔。
- 修改檔案：`docs/HANDOFF.md`、`docs/HANDOFF_ARCHIVE.md`（新）、`docs/TASKS.md`（P5-0 打勾）。只改文件，未動程式與 CI。
- **下一棒**：`[實作]` 開新 session 做 P5-1（拆分 `ContentView.swift`）。

---

## 2026-11-06 · [規劃] Claude Opus 5.5 (拆 P5 對戰體驗任務卡)
- 在 `docs/TASKS.md` 新增 P5-0 ～ P5-6；只改文件，未改產品程式碼。
- **下一棒**：`[實作]` Sonnet 5.5 開新 session，從 P5-0 開始，一次做一張卡。P5-3 完成後要先等使用者實機確認節奏。
- **待使用者確認**：預設值（每次交手 3–4 秒、回合中只顯示局勢條）。P5-6 角落指示的規則待規劃。

---

## 2026-11-06 · [規劃] Claude Opus 5.5 (v0.5.1 實機回報與介面落差診斷)
- **使用者實機結果**：目前測試都正常，沒有 bug。
- **使用者回饋（最高優先）**：介面非常陽春，無法良好判斷比賽局勢，完全感受不到遊戲節奏。
- **讀碼診斷（`ContentView.swift`、`LungeDemoScene.swift`；未改程式）**：
  - 節奏：站立攻擊動畫約 0.44 秒，`ANIMATION_ART.md` §5 的設計是每次交手 2–4 秒；出牌後狀態立即更新，沒有分段揭示。
  - 局勢：回合進行中看不到點數；AI 出牌與命中結果主要只在 Debug 抽屜；傷害沒有飄字，血條變化沒有強調。
  - 演出：雙方都造成傷害時只播一方攻擊；格擋、閃避、佯攻沒有專屬動畫；沒有賽前、回合結算、角落時間、賽後畫面。
  - 版面：對戰畫面只有 165pt 高，選角與 Debug 都放在同一頁（Debug 預設開啟）；進地面時橫幅插入，手牌會被往下推。
  - **疑似問題（僅讀碼，未實機確認）**：回合第 8 次交手後，`playExchange` 緊接著呼叫 `resetPositions`（`removeAllActions`），該次動畫可能被取消。
- **修改檔案**：只有本檔。尚未拆任務卡，等使用者確認介面方向後再寫入 `docs/TASKS.md`。

---

## 2026-11-04 · [實作] Claude Opus 5.5 (首次啟動一次下載全名單像素圖 v0.5.1)
- **需求（使用者）**：第一次進遊戲就把所有選手圖一次抓好，之後每場不用重載。
- **修改 `App/Sources/FighterPixelSpriteService.swift`**：
  - 新增 `prefetchAll(_:maxConcurrent:onProgress:)`：最多同時 4 個下載，已存在的圖直接略過；回傳 `PrefetchProgress`（完成數/總數/失敗數）。
  - 新增 `missingSpriteCount(in:)` / `hasCachedSprite(for:kind:)`；沒有官方照網址的選手不算「缺圖」（避免每次都重試）。
  - 快取改存 `Application Support/PixelSprites_v1/`（原本 `Caches` 會被 iOS 在空間不足時清掉→要重新下載），排除 iCloud 備份；啟動時自動把 v0.5.0 舊的 Caches 資料夾搬過去。
  - 同一張圖同時被要求時共用同一個下載（`inFlight` 去重）；下載＋像素化改在 `Task.detached` 跑，不卡住 actor。
  - 剪影 fallback 改存獨立的 `fallbackCache`，之後連上網仍會換成真圖。
- **修改 `App/Sources/ContentView.swift`**：
  - `.task` 啟動時檢查缺圖 → **只在第一次**跳出全螢幕進度（`@AppStorage("rosterPrefetchCompletedOnce")`），可按「背景下載，先開始玩」；之後若有新選手/先前失敗的圖，只在頂部顯示小膠囊進度。
  - 完成後自動 `refreshPixelSprites()` 把畫面上的剪影換成真圖；有失敗時提供「重試失敗的 N 張」。
- `project.yml` → `0.5.1 (6)`。
- **測試結果**：CI run `41687877472` ✅；IPA run `41687877543` ✅，App 層無編譯警告；已下載至 `dist/OctagonCards-unsigned-ipa/OctagonCards-unsigned.ipa`。
  - （run `41687167297` 顯示 failure：macOS runner 排隊容量不足，job 沒有實際執行；同一修正已包含在 `41687877472` 並通過。）
- **待使用者實測**：首次啟動進度畫面、背景下載膠囊、斷網時的重試按鈕、第二次啟動是否完全不再下載。

---

## 2026-11-04 · [實作] Claude Sonnet 5.5 (穩定化檢查：驗證 v0.5.0 CI／IPA／資料管線)
- **驗證結果（皆為實測）**：
  - CI run `41681778781`（commit `9b33c70`）✅ 通過：**64 tests / 11 suites** 全過，`Simulate --games 10000` 通過。
  - IPA 打包 run `41681781720`（同為 `9b33c70`）✅ 成功；`dist/OctagonCards-unsigned-ipa/OctagonCards-unsigned.ipa` 為此版本（v0.5.0）。
  - `pipeline/`：`ruff check --select UP,E,F,I` 與 `ruff format --check` 全過、`pytest` 4 passed。
  - repo 衛生：無 `.ipa`/照片/`.xcodeproj` 被追蹤；`data/fighters.json` 32 人，與 `RealUFCRoster.swift` 一致。
- **修正**：`RealismFeaturesTests.swift:8` 的 `var cond` 改 `let`（CI 唯一的編譯警告）。
- **已知但不處理**：`pipeline/.venv` 內舊的 `octagon_pipeline.pth` 指向不存在的 `src`（只在本機 .venv，已 gitignore，無影響）。
- **待使用者**：用 FlareStore 安裝 v0.5.0 實機試玩（尤其是首次選角時的官方照下載＋像素化、離線 fallback），把問題回報到這裡。

---

## 2026-11-04 · [實作] Gemini 4 Argon (P1-1 ~ P1-3 真實 UFC 選手資料管線、Elo 動態能力值換算與 iPhone 本機官方照自動像素化 v0.5.0)
- **完成 P1-1 真實 UFC 爬蟲管線（`pipeline/models.py`、`pipeline/scrape_ufcstats.py` → `data/raw_ufcstats.json`）**：
  - 使用現代 Python 工具鏈（`uv` + `httpx` + `beautifulsoup4` + `Pydantic v2` + `ruff`），從 `ufc.com/rankings` 與 `ufc.com/athlete/<slug>`（含分頁歷史戰績 `?page=0..2`）自動抓取 **32 位跨量級真實 UFC 頂尖選手**：
    - 生涯統計：`SLpM`、`Str.Acc%`、`SApM`、`Str.Def%`、`TD Avg`、`TD Acc%`、`TD Def%`、`Sub Avg`、`KD Avg`、平均比賽時間、站立/纏抱/地面佔比、KO/SUB/DEC 勝率。
    - 官方透明去背 PNG 網址：`fullBodyImageUrl`（`athlete_bio_full_body`）與 `headshotImageUrl`（`event_results_athlete_headshot`），遵守 `RULES.md` §2 絕不將照片進公開 repo。
    - 歷史對戰紀錄（`bouts`）：對手 slug ID、對手姓名、日期、勝負（自動辨識紅/藍角）、終結方式（`KO/TKO`、`SUB`、`U-DEC`、`S-DEC`、`M-DEC`）與回合時間。
- **完成 P1-2 三階段能力值與動態升降引擎（`pipeline/rating_calculator.py` + Swift `RatingEngine.swift` / `RealUFCRoster.swift` → `data/fighters.json`）**：
  - **階段 1（經驗貝氏收縮 Empirical Bayes Shrinkage）**：以 `w = n / (n + 8)` 將小樣本新秀數據往 UFC 母體均值收縮，換算 10 項 L1 基礎屬性（`0...100`）。
  - **階段 2（歷史賽事時間序 MMA Elo 與單場勝負方式動態加砍 `POWER_SYSTEM.md` §1.2）**：
    - 依時間順序重播每場比賽，計算期望勝率 `E = 1 / (1 + 10^((R_opp - R_my)/400))` 與含金量加權（近 3 場佔最高動態權重）：
    - 以 `KO/TKO` 獲勝自動加 `power`、`accuracy`（擊倒鐵下巴強敵額外加成）；被 `KO/TKO` 則直接砍 `chin` 與 `strikingDefense`（近 3 場內多次被 KO 自動拔除 `.ironChin` 並貼上 `.glassChin`）。
    - 以 `SUB` 獲勝自動加 `submission`、`clinch`；被降伏則砍 `submission`、`takedownDefense`。
    - 自動產出每位選手最新一場真實 UFC 比賽的異動戰報 `lastFightPatchNote`（例如：`Islam Makhachev: W vs Machado Garry (U-DEC R5): Elo 1743→1754 (+11) · takedown +2, clinch +2, cardio +3`）。
  - **階段 3（自動貼標 2–4 個 L2 `Trait` 特性）**，並同步匯出 `data/fighters.json` 與純 Swift `RealUFCRoster.swift`（新增 `RatingEngineTests.swift` 單元測試套件）。
- **完成 P1-3 iPhone 本機官方去背照 5 步像素化與快取（`App/Sources/FighterPixelSpriteService.swift` + `pipeline/pixelate_sprites.py`）**：
  - 手機端首次選中選手時，自動下載官方透明去背 PNG → 1. Alpha 邊界自動裁邊 → 2. `1.18x` 對比強化保留刺青與五官 → 3. BOX 面積平均縮圖（全身 `116px` 高、頭像 `64x64px`）→ 4. 32 色自適應調色盤無抖色量化 → 5. `1px` 深色描邊（`#12141F`）→ 寫入 `Caches/PixelSprites_v1/` 磁碟與記憶體快取（離線或無照新秀自動生成量級像素剪影）。
  - 更新 `App/Sources/LungeDemoScene.swift` 與 `App/Sources/ContentView.swift`（`v0.5.0 (5)`）：支援 5 組 UFC 夢幻對決快速切換、32 人全名單雙向自由選角下拉選單、64px 像素頭像、116px 八角籠像素小人、OVR/Elo 積分與最新真實賽事動態加砍戰報顯示。

---

## 2026-11-03 · [實作] Gemini 4 Argon (P4 後全面機制審查修正 + 三大 UFC 擬真系統擴充 v0.4.0)
- **第一階段：嚴格代碼與遊戲機制審查（抓出並修復 4 個隱藏機制錯位，commit `1be3e0b`）**：
  1. **修復「下位發動三角絞/十字固時，上位防守方意圖判定錯位」**：原本 `GroundOdds.submissionChainBreakdown` 一律用 `effectiveBottomIntent` 判斷防守方，導致上位選手出 `.block`（如 `dagestaniHandcuff` 重壓）被誤判為抱頭龜縮 `.shell` 反而更容易被絞。已改為依 `defenderRole`（`.top` vs `.bottom`）分開判定強防禦（上位疊壓過腿 `.advance` / 下位防禦撐架 `.frame` 與蝦行逃脫 `.escape`）與破綻意圖（上位撐高砸拳 `.gnp` / 下位抱頭龜縮 `.shell`）。
  2. **補齊「出拳/抱摔者自身腿部重傷 (`health.legs < 50`) 時抱摔推進 `-10%` 懲罰」**：讓低掃/卡夫踢砍腿戰術真正能削弱摔角手的抱摔推進力。
  3. **修正「接踢反摔 (`catchKickTakedown`) 對非踢擊卡基礎機率過高」**：對手出 `.kick` 時基礎成功率 `68%`、出拳 `50%`、不出招僅 `18%`。
  4. **實裝「靈巧搶背 (`backTake`) 跳階直接搶入 `backControl`」與「蹬踏踢開起身 (`upkickStandup`) 脫身附帶下位蹬擊傷害」**。
- **第二階段：實裝三大進階 UFC 擬真系統（commit `4e9b597` + 醫務暫停門檻校準）**：
  1. **🩸 肘擊割傷與流血系統 (`cutSeverity 0...3` + Cutman 止血 + 醫務暫停 `.tkoDoctor`)**：
     - 站立貼身橫肘（`closeElbow`）、迎擊短肘與地面剃刀砸肘（`groundElbows`）命中頭部具備 `25%` 高割傷率（一般重擊 `>= 16` 傷具備 `6%` 割傷率）。
     - 每級 `cutSeverity` 因鮮血遮蔽視線對站立 `.strike` / `.counter` / `.evade` 造成 `-3%` 命中/閃避懲罰；回合間角落 Cutman 自動止血降 `1` 級；當割傷擴大至 `Lv.2` / `Lv.3` 或 `Lv.3` 再遭頭部重擊時，有機率觸發場邊醫務官叫停（`FinishReason.tkoDoctor`）。
  2. **⚡ 籠邊纏抱與泰拳箍頸獨立子狀態 (`FightState.isClinch`)**：
     - 近距離（`.close`）下由箍頸膝撞、貼身肘擊、內圍髒拳或高纏抱/壓籠特質推進進入 `isClinch = true`（若帶 `.cagePinner` 特質同步將對手往籠邊推退一格）。
     - 纏抱狀態下：膝撞（`.knee`）、肘擊（`.elbow`）、內圍髒拳、籠邊推開（`pushOff`）享 `+8% + 纏抱屬性差` 加成；近身絆摔/抱摔享 `+6% + 纏抱差` 加成；長距離踢擊（`.kick`）受空間狹窄 `-8%` 懲罰。
     - 脫離途徑完整且嚴格守恆：`pushOff`、`stepBack`、成功閃避（`.evade`）、進入地面、防摔 Sprawl 成功、被打暈 `isRocked` 或回合結束皆自動解除 `isClinch = false`（`validateInvariants()` 全程嚴格檢查）。
  3. **⚖️ 三位偏好不同的裁判與分歧/多數判定 (`JudgeBias` / `DecisionType` / `JudgeScorecard`)**：
     - 每場比賽由三位偏好不同的場邊裁判獨立以 `10-Point Must` 評分：`Judge 1 (.striking)` 偏重有效打擊傷害/擊暈/割傷（`1.30x` 打擊、`0.60x` 摔柔）、`Judge 2 (.grappling)` 偏重抱摔/過腿/降伏威脅與上位控制（`0.75x` 打擊、`1.45x` 摔柔）、`Judge 3 (.balanced)` 均衡評分（`1.00x`）。
     - 打滿三回合自動結算三張計分卡，真實呈現 **一致判定 (`Unanimous Decision 3-0`)**、**分歧判定 (`Split Decision 2-1`)** 與 **多數判定 (`Majority Decision 2-0-1`)**！
  4. 新增專屬測試套件 `RealismFeaturesTests.swift`（總測試數達 **59 項測試 / 10 大測試套件**），並更新 iPhone 沙盒 UI（`v0.4.0 (4)`）顯示 `🩸 流血 Lv.X`、`🤼 籠邊纏抱 Clinch` 與三裁判計分卡。

---

## 2026-11-03 · [實作] Gemini 4 Argon (P4-3 20 張牌組、5 張手牌自動翻面與 v0.3.0 完整 MMA 實機沙盒打包)
- 完成 **P4-3 20 張牌組、5 張手牌抽補與進地面自動翻面切換 + iPhone 實機沙盒更新**：
  - 新增 `Packages/OctagonCore/Sources/FightEngine/DeckHand.swift` 與 `DeckHandTests.swift`（共 55 項測試 / 9 大測試套件全過，run `41634265166`）：
    - `DeckBuilder`：依選手流派（打擊手 / 摔角手 / 柔術家）自動生成 20 張出廠預設站立＋抱摔牌組，並驗證同名卡上限 `<= 3`、進攻卡 `>= 6`、格擋閃避卡 `>= 4`、移動卡 `>= 3` 與牌組點數預算。
    - `HandManager`：站立時維持 5 張手牌（出完自動從抽牌堆補滿，抽牌堆用盡自動洗回棄牌堆；處於 `isRocked` 時保底含防守/移動卡）；一旦進入地面或發生位置轉移/掃技翻轉，**自動翻面為 5 張上位或下位地面專屬手牌**（保證涵蓋上/下位全部 4 種戰術意圖），起身後自動翻回站立手牌！
  - 更新 `App/Sources/ContentView.swift` 與 `App/Sources/LungeDemoScene.swift`（版本提升至 `0.3.0 (3)`）：
    - 頂部新增三種跨流派對戰秒切鈕（`🥊打擊 vs 🤼摔角`、`🥋柔術 vs 🤼摔角`、`🤼摔角 vs 🥊打擊`）。
    - 新增 **地面 5 階位置進度條（1.全防守 ～ 5.背控）**、上下位身分標籤、消極計數（`X/3`）與 **2 階段鎖技對決緊迫進度條（Setup → Locked In!）**。
    - 支援「`🃏 5張手牌抽補模式`」與「`📚 全部合法卡牌沙盒模式`」一鍵切換。
    - SpriteKit 畫面支援進地面上下位纏鬥躺姿、地面砸拳（Posture Up & Slam）、掃技翻轉與鎖技脈動演出。
  - 觸發 `build-unsigned-ipa.yml` 雲端打包成功（run `41634266609`），已下載最新未簽名 IPA 至 `dist/OctagonCards-unsigned-ipa/OctagonCards-unsigned.ipa`。
- **P0、P2、P3、P4 全數完成！** 下一棒可進入 **P1 資料管線（ufcstats 爬蟲 + 真實賽事表現動態升降 + 本機像素化）** 或 **ART-1 美術規範與第一批特效生圖**。

---

## 2026-11-03 · [實作] Gemini 4 Argon (P3-1 ~ P3-4 完整地面戰引擎與 P4-2 30 張抱摔/地面卡牌庫)
- 完成 **P3-1 地面位置階層與站立抱摔橋樑**（`GroundPosition.swift`、`GroundPositionTests.swift`）：
  - 定義 5 大地面位置階層（`fullGuard` 全防守 → `halfGuard` 半防守 → `sideControl` 側控 → `fullMount` 騎乘 → `backControl` 背控）、上下位角色（`GroundRole`）與 `TakedownEngine.breakdown`（支援 `takedown` vs `takedownDefense`、近距離/籠邊/對手腿傷加成、下壓防摔 `Sprawl`、迎擊飛膝 `interceptKnee` 與順勢拉斷頭台 `jumpGuillotine`）。
- 完成 **P3-2 上下位 4×4 讀心矩陣與掃技翻轉** & **P3-3 2 階段降伏鎖技對決**（`GroundExchange.swift`、`GroundExchangeTests.swift`）：
  - 資料驅動 4×4 上下位機率表（`GroundOdds.topBaseTable` / `bottomBaseTable`）：上位 `Advance` / `GnP` / `Submission` / `Smother` vs 下位 `Frame` / `Escape` / `SweepOrSub` / `Shell`，所有機率嚴格經過 `Odds.resolve`（`5%–95%`）。
  - 實作 **Khabib 式重壓完封起身**（`.smother` vs `.escape` 抽乾下位 11 點體力並回體）、**Oliveira 式抓砸拳大逆轉**（下位 `.sweepOrSub` 抓上位 `.gnp` 撐高瞬間，觸發蝴蝶掃翻轉上下位或直接鎖入下位三角絞/十字固），以及 **連續 3 次消極裁判強制分開（Referee Stand Up）**。
  - 實作 **2 階段降伏鎖技系統**（`SubmissionHold`：`Setup` 抓把位 → `LockedIn` 深鎖 → `.submission` 拍墊投降），納入第 1 回合乾澀加成、第 3 回合流汗滑脫（關節技 `-6%`）與低體力絞技加成（對手體力 `<35` 時絞技 `+10%`）。
- 完成 **P4-2 抱摔與地面卡牌庫（30 張，`SampleData.grapplingAndGroundCards`）**：
  - 8 張站立抱摔/防摔反制卡 + 10 張上位推進/重壓/砸拳卡 + 6 張核心降伏卡（RNC、斷頭台、肩固/達斯絞、木村鎖、三角絞、十字固）+ 6 張下位防禦/蝦行/扶籠起身/蝴蝶掃卡；全庫合計 **58 張 MMA 卡牌（`SampleData.allCards`）**。
- 完成 **P3-4 綜合 MMA 模擬器（26,666 場 / 559,305 次交手 `0 違規`）**（CI run `41632824319`，53 tests in 8 suites 全過）：
  - **打擊手 vs 摔角手（10,000 場 StyleAI）**：勝率從純站立時的 `84% vs 16%` 逆轉為 **46.3% 打擊手 vs 46.2% 摔角手（五五開！）**，場均抱摔 `1.49` 次、地面佔比 `26.4%`、KO/TKO `31.5%`、降伏 `7.4%`、判定 `61.1%`。
  - **摔角手 vs 柔術家（3,333 場 StyleAI）**：**柔術家 52.2% vs 摔角手 40.7%**（地面佔比 `30.3%`、降伏率 `19.8%`、掃技翻轉 `946` 次），完美呈現柔術家在下位反制摔角手。
  - **柔術家 vs 打擊手（3,333 場 StyleAI）**：**打擊手 51.5% vs 柔術家 44.0%**（地面佔比降至 `16.3%`、KO/TKO 率 `36.5%`），打擊手靠防摔將比賽留在站立擊敗柔術家，形成完整 **「摔角手 ⇄ 打擊手 ⇄ 柔術家」三角相剋**！
- 下一棒：P4-3（20 張牌組、5 張手牌抽補與進地面自動翻面切換 + iPhone 實機沙盒更新與打包 IPA）

---

## 2026-11-03 · [實作] Gemini 4 Argon (P4-1 站立核心卡牌庫擴充 28 張)
- 完成 **P4-1 站立核心卡牌庫擴充（共 28 張，`SampleData.standingCards`）**：
  - 進攻 `strike`（16 張）：刺拳、前踢、小腿卡夫踢、低掃、側踹、超人拳、高踢、直拳、左鉤拳、上鉤拳、過肩重拳、肝臟鉤拳、中段掃踢、貼身橫肘、箍頸膝撞、內圍髒拳
  - 格擋 `block`（2 張）：抱頭格擋（中/近）、提脛擋踢（遠/中）
  - 閃避 `evade`（2 張）：側閃（遠/中）、搖閃潛避（中/近）
  - 反擊 `counter`（3 張）：接踢反擊直拳（遠/中）、反擊鉤拳（中）、迎擊短肘（近）
  - 佯攻 `feint`（2 張）：假動作（遠/中）、虛晃換位（中/近）
  - 移動 `move`（3 張）：前進逼近（`preferredDistance: .close`）、滑步後撤（`preferredDistance: .long`）、推開脫離（`preferredDistance: .mid`）
- 修改 `Card.swift` 與 `Exchange.swift`：新增 `preferredDistance` 讓前進卡與後撤卡能精準往目標距離推進/拉開
- 修改 `Simulation.swift` 與 `App/Sources/ContentView.swift`：預設使用完整 28 張站立牌庫，並在 iPhone UI 加入「只看適用距離 / 顯示全部 (28)」快速篩選鈕
- 測試結果：CI 單元測試（34 tests）與 28 張卡 20,000 場模擬器 **全數通過**（run `41629406277`，430,810 次交手 `0 違規`）：
  - `StyleAI vs StyleAI`：總終結率 `46.8%`（**頭部 KO `42.3%`、身體肝擊/膝撞 TKO `2.8%`、低掃/卡夫踢腿部 TKO `1.7%`**）、判定率 `53.2%`、場均 Rocked `1.89` 次、打擊命中率 `46.7%`！擴充前踢/中段踢/箍頸膝撞與卡夫踢後，身體與腿部 TKO 自然落入真實 UFC 的 ~2%–3% 黃金區間！
- 下一棒：P3-1 地面位置階層與站立抱摔橋樑（或 P4-2 抱摔與地面卡牌庫）

---

## 2026-11-03 · [規劃] Gemini 4 Argon (補齊 P3 地面戰引擎與 P4 完整 56 張卡牌庫任務看板)
- 原本 `docs/TASKS.md` 僅先拆了第一階段「P2 站立引擎 v0」，而地面戰的完整企劃放在 `docs/GROUND_GAME_DESIGN.md` 尚未拆成任務卡。
- 現已將 **P3 抱摔、纏抱與地面戰引擎（P3-1 ～ P3-4）** 與 **P4 完整 56 張卡牌庫與手牌抽牌系統（P4-1 ～ P4-3）** 完整拆解寫入 `docs/TASKS.md`。
- 下一步：可由使用者選擇先做 **P3-1（地面位置階層與抱摔橋樑）** 或 **P4-1（擴充站立卡牌庫）**。

---

## 2026-11-03 · [實作] Gemini 4 Argon (P2-7 iPhone 站立實機沙盒與 Debug 抽屜)
- 完成 **P2-7 iPhone 站立實機沙盒與 Debug 戰報抽屜（含打包 IPA）**
- 修改 `Packages/OctagonCore/Sources/FightEngine/FightMatch.swift`：新增 `FightReplayExchange` 與 `FightReplayBundle`（供手機端一鍵複製 JSON 重現碼）
- 修改 `App/Sources/LungeDemoScene.swift`：依 `Distance`（遠/中/近）動態調整雙方站位間距、Rocked 狀態變色警示、KO 擊倒旋轉動畫，並移除閉包確保 Swift 6 嚴格並行相容
- 修改 `App/Sources/ContentView.swift`：
  - 完整 3 回合 × 8 次交手站立對戰沙盒（玩家 `Sample Striker` vs `StyleAI` `Sample Wrestler`）
  - 雙人三部位血量（頭/身/腿）、體力、氣勢即時進度條與各回合 `10-9` / `10-8` 計分板
  - 10 張卡牌選牌面板（標示適用距離、消耗體力，並在 `isRocked` 時自動鎖定進攻卡）
  - 內建 `🔍 即時算式戰報` 抽屜（顯示先手、雙方 `OddsBreakdown` 完整加減成算式、RNG 擲骰值、傷害與 `validateInvariants()` 自檢結果）與 `📋 重現碼` 一鍵複製按鈕
- 提升 `project.yml` 版本號至 `0.2.0 (2)`，觸發 `build-unsigned-ipa.yml` 雲端打包成功（run `41627668313`，1m28s），已下載至 `dist/OctagonCards-unsigned-ipa/OctagonCards-unsigned.ipa`
- **P2 戰鬥引擎 v0（P2-1 ～ P2-7）全數完成！** 下一步可進入 **P1 資料管線（ufcstats 爬蟲＋真實賽事動態升降系統＋本機像素化）** 或 **地面戰引擎 / 美術素材**。

---

## 2026-11-03 · [實作] Gemini 4 Argon (擬真參數校準 — 經 20,000 場模擬器 A/B 驗證)
- 在不改變任何核心規則與單元測試的前提下，透過 `Simulate --games 10000` 進行兩輪參數校準（CI run `41626624573`，438,356 次交手 `Invariant Violations: 0`）：
  - **基礎傷害係數**：`0.28 -> 0.265`
  - **抗打檢定（Chin Check）基準值**：`0.35 -> 0.22`（中度打擊門檻 `head < 55`），場均 `Rocked` 從 `2.47` 降至更擬真的 `1.56–1.83` 次/場
  - **新增身體肝擊痙攣（Liver Shot Fold）與支撐腿踢垮（Leg Kick Buckle）檢定**：讓身體/腿部 TKO 提升至合計 `1.7%–3.0%`，同時總終結率維持在擬真的 `36.2%–40.7%`（頭部 KO `34.6%–37.7%`、判定 `59.3%–63.8%`）
  - **收緊 10-8 壓倒性回合門檻**：需單回合 `分差 >= 68` 或 `>= 2 次 Rocked 且分差 >= 46`

---

## 2026-11-03 · [規劃] Gemini 4 Argon (真實賽事對手強度動態升降系統)
- 依使用者構想，設計並寫入 **「真實賽事動態升降系統（Opponent-Quality Elo & Live Buff/Nerf）」**（`docs/POWER_SYSTEM.md` §1.2，並更新 `docs/TASKS.md` P1-1 / P1-2）：
  1. **對手強度加權（MMA Elo）**：打贏高積分強敵大幅加強，虐菜只微幅加分；輸給強敵微扣，被弱敵爆冷大幅砍弱。
  2. **依勝負方式精準加砍對應屬性（Targeted Attribute Delta，近 3 場權重最高）**：
     - 現實 KO 強敵 → 贏家 `power`/`accuracy` ↑↑，被 KO 方 `chin`/`strikingDefense` 直接砍弱（甚至拔除 `.ironChin` 或貼上 `.glassChin`）
     - 現實降伏獲勝 → 贏家 `submission` ↑↑，被鎖方 `submission` 砍弱
     - 現實抱摔壓制 → 贏家 `takedown`/`clinch` ↑，被摔方 `takedownDefense` 砍弱
  3. **每週日自動同步產出 Live Patch Notes**：每週六真實 UFC 打完，週日爬蟲自動更新角色強弱。
- 檢視 P2-6 模擬數據並與真實 UFC 數據比對：終結/判定比（44%/56%）與打擊命中率（44%–48%）已高度吻合真實 UFC；後續可在進入 P2-7 前或同時微調 3 項擬真參數（收緊 `10-8` 將平手率從 ~5% 壓至 <1%、加入低體力肝擊 TKO、將 Chin Check 基準從 `0.35` 微調至 `0.24` 讓場均 Rocked 落在 1.2–1.5 次）。

---

## 2026-11-03 · [實作] Gemini 4 Argon (P2-6)
- 完成 **P2-6 平衡模擬器（命令列）＋ 40 萬次交手不變量壓力測試**
- 修改 `Packages/OctagonCore/Package.swift` 與 `.github/workflows/ci.yml`：新增 `Simulate` 可執行目標，並在 CI 自動執行 `swift run Simulate --games 10000`
- 新增 `Packages/OctagonCore/Sources/FightEngine/Simulation.swift`、`Sources/Simulate/main.swift`、`Tests/FightEngineTests/SimulationTests.swift`
- **CI 實測輸出（run `41624691714`，共 20,000 場、432,401 次交手，`Invariant Violations: 0`）**：

```text
=== OctagonCore Balance Simulator — RandomAI vs RandomAI (10000 games) ===
Games: 10000 | Total Exchanges: 217192 (avg 21.7/game) | Invariant Violations: 0
Fighter Win Rate: Side A (Sample Striker)  69.1% (6912) | Side B (Sample Wrestler)  25.4% (2540) | Draw   5.5% (548)
Outcomes: Total Finish  40.1% [Head KO  39.8% (3984), Body TKO   0.2% (20), Legs TKO   0.0% (3)] | Decision  59.9% (5993)
Drama: Total Rocked 22270 (avg 2.23/game)

| CardType | Played | Usage % | Effect Success % | Match Win % (when played) | Avg Dmg/Play |
|---|---:|---:|---:|---:|---:|
| strike  | 211283 |  48.6% |  44.1% |  48.9% |   7.24 |
| block   |  47172 |  10.9% |  41.9% |  42.7% |   0.00 |
| evade   |  49002 |  11.3% |  51.9% |  45.1% |   0.00 |
| counter |  39112 |   9.0% |  26.5% |  51.1% |   7.50 |
| feint   |  41204 |   9.5% |  39.2% |  46.2% |   0.00 |
| move    |  46611 |  10.7% |  48.2% |  41.7% |   0.00 |

=== OctagonCore Balance Simulator — StyleAI vs StyleAI (10000 games) ===
Games: 10000 | Total Exchanges: 215209 (avg 21.5/game) | Invariant Violations: 0
Fighter Win Rate: Side A (Sample Striker)  69.5% (6955) | Side B (Sample Wrestler)  25.8% (2578) | Draw   4.7% (467)
Outcomes: Total Finish  44.0% [Head KO  43.5% (4355), Body TKO   0.0% (0), Legs TKO   0.4% (45)] | Decision  56.0% (5600)
Drama: Total Rocked 24731 (avg 2.47/game)

| CardType | Played | Usage % | Effect Success % | Match Win % (when played) | Avg Dmg/Play |
|---|---:|---:|---:|---:|---:|
| strike  | 203078 |  47.2% |  48.4% |  49.5% |   7.81 |
| block   |  22094 |   5.1% |  47.2% |  43.2% |   0.00 |
| evade   |  62008 |  14.4% |  48.8% |  43.7% |   0.00 |
| counter |  27561 |   6.4% |  34.5% |  58.4% |   9.83 |
| feint   |  51666 |  12.0% |  37.4% |  45.9% |   0.00 |
| move    |  64011 |  14.9% |  49.3% |  42.3% |   0.00 |
```
- 下一棒：P2-7 iPhone 站立實機沙盒與 Debug 戰報抽屜（含打包 IPA）

---

## 2026-11-03 · [實作] Gemini 4 Argon (P2-5)
- 完成 **P2-5 一回合 & 一場比賽**
- 新增 `Packages/OctagonCore/Sources/FightEngine/FightMatch.swift`：
  - 定義 `RoundScore`、`RoundLog`、`MatchOutcome`（`.finish` / `.decision` / `.draw`）、`FightMatchConfig` 與 `MatchResult`（全結構 `Sendable` + `Codable`，整場對戰可直接序列化為 JSON 重播包）
  - 實作 `FighterAI` 協定與兩種內建 AI：`RandomAI`（均勻隨機）與 `StyleAI`（依距離適性、體力狀況、選手特性加權），皆遵守 `isRocked` 狀態下僅能選防守/閃避/移動卡的限制
  - 實作 `FightMatchEngine`：單回合 8 次交手迴圈（`runRound`）、3 回合完整比賽迴圈（`runMatch`）、回合間角落體力恢復（受 `cardio`、`.gasTank` 與身體血量 `health.body` 影響）、讀心加成累計（`computeReadModifier`）與簡化版 10-Point Must 裁判計分（`scoreRound`，支援 10-9、10-8、10-10）
- 新增 `Packages/OctagonCore/Tests/FightEngineTests/FightMatchTests.swift`：
  - 測試同 `seed` 跑兩場 `MatchResult` 100% 一致與 JSON `Codable` 往返
  - 測試單回合 8 次交手與角落恢復
  - 測試 150 場隨機/風格 AI 對戰同時涵蓋 KO/TKO 終結與三回合判定，且每手 `stateAfter.isValid` 不變量全過
  - 測試 `isRocked` 選牌限制與 `computeReadModifier` 連續重複出牌加成
- 測試結果：CI `swift test` **通過**（run `41623897541`，48s）
- 下一棒：P2-6 平衡模擬器（命令列）＋ 20 萬次不變量壓力測試

---

## 2026-11-03 · [實作] Gemini 4 Argon (P2-4)
- 完成 **P2-4 單次交手結算**
- 修改 `Packages/OctagonCore/Sources/FightEngine/FightState.swift`：
  - 新增 `validateInvariants() -> [String]` 與 `isValid: Bool`，強制檢查雙方三部位血量、體力、氣勢皆在 `0...100` 且無 `NaN`/`Infinite`
- 修改 `Packages/OctagonCore/Sources/FightEngine/Probability.swift`：
  - 新增 `OddsBreakdown` 與 `Odds.breakdown(my:opp:state:readModifier:)`，保留基準機率與 6 項修正明細
- 新增 `Packages/OctagonCore/Sources/FightEngine/Exchange.swift`：
  - 實作 `FinishReason`（`.ko`, `.tkoBody`, `.tkoLegs`）、`ExchangeFinish`、`ExchangeSideLog`、`ExchangeLog`、`ExchangeResult`
  - 實作 `ExchangeEngine.resolve` 與頂層 `resolveExchange`：包含先後手有效速度判定、基礎傷害公式、6 大卡牌類型完整互動、先手 KO/Rocked 中斷後手機制、抗打檢定（Chin Check）觸發 `isRocked` 與下一手存活恢復機制
- 新增 `Packages/OctagonCore/Tests/FightEngineTests/ExchangeTests.swift`：
  - 涵蓋全部 6 種卡牌類型結算測試、Rocked 觸發與恢復測試、頭/身/腿三部位 KO/TKO 與中斷測試、連續 500 次隨機交手不變量自檢測試
- 測試結果：CI `swift test` **通過**（run `41622958026`，32 tests in 4 suites 全過）
- 下一棒：P2-5 一回合 & 一場比賽

---

## 2026-11-03 · [規劃] Gemini 4 Argon (P2-4 規格與四道防錯驗收機制)
- 針對「如何確保實際遊戲沒出錯、無隱藏 Bug」制定 **4 道防線**，並寫入 `docs/STRIKING_AND_DECK.md` §12 與 `docs/TASKS.md`：
  1. **透明算式戰報 `ExchangeLog`（P2-4）**：每次交手回傳完整的 `OddsBreakdown`（基準與各項加減成拆解）、RNG 原始骰值、傷害與狀態變化。
  2. **不變量自檢 `FightState.validateInvariants()`（P2-4 / P2-6）**：強制驗證血量/體力/氣勢在 `0...100` 且無 `NaN`，在 P2-6 跑 10,000 場（約 20 萬次交手）時全程檢查。
  3. **可重現重播包（P2-5 / P2-7）**：保存 `seed` 與出牌序列，遇到問題可一鍵複製 JSON 100% 還原現場。
  4. **新增任務 P2-7 iPhone 站立實機沙盒與 Debug 抽屜**：P2 邏輯完成後立即接上 iOS 畫面並打包未簽名 IPA，內建 `[Debug]` 算式抽屜與一鍵複製重現碼。
- 完成 **P2-4 單次交手結算** 詳細數值規格（`docs/STRIKING_AND_DECK.md` §12.1–12.3）：定義先後手順序、基礎傷害公式、6 大卡牌類型互動效果、Rocked 抗打檢定公式與 KO/TKO 終結條件。
- 下一步：`[實作]` 執行 **P2-4 單次交手結算**

---

## 2026-11-03 · [實作] Gemini 4 Argon (P2-3)
- 完成 **P2-3 可重現的亂數**
- 新增 `Packages/OctagonCore/Sources/FightEngine/SeededRNG.swift`：
  - 實作 `SeededRNG`（採用 SplitMix64 演算法，符合 `RandomNumberGenerator`、`Sendable`、`Codable`、`Hashable`）
  - 提供 `nextUnit() -> Double`（`0.0 ..< 1.0`）與 `roll(probability: Double) -> Bool`（自動經 `Odds.clamp` 夾限至 `5%...95%`）
- 新增 `Packages/OctagonCore/Tests/FightEngineTests/RandomTests.swift`：
  - 驗證同 seed 連續 1,000 次 `next()` / `nextUnit()` 與 500 次 `roll(probability:)` 完全一致
  - 驗證不同 seed 序列不同、`0.0..<1.0` 範圍、`0%`/`100%` 輸入受 `Odds.clamp` 保護不會必中或必敗、中途 `Codable` 序列化後還原狀態一致
- 測試結果：CI `swift test` **通過**（run `41621269686`，49s）
- 下一棒：P2-4 單次交手結算

---

## 2026-11-03 · [實作] Gemini 4 Argon
- 完成 **P2-2 機率優勢表**
- 修改 `Packages/OctagonCore/Sources/FightEngine/Probability.swift`：
  - 新增 `FighterPlay`（封裝選手、出牌與角落 `Side`）
  - 新增純資料表 `Odds.baseTable: [CardType: [CardType: Double]]`（完整對應 `STRIKING_AND_DECK.md` §2.1 的 6×6 矩陣，非 if/else 寫死）
  - 實作 `attributeModifier`、`distanceModifier`（適用距離內 `0`、差 1 格 `-0.20`、差 2 格 `-0.35`）、`conditionModifier`（低體力與腿傷懲罰）、`momentumModifier`、`traitModifier`
  - 實作 `resolveOdds(my:opp:state:readModifier:)`（同時提供 `FighterPlay` 版與直接傳 `Card` 的便利多載），最終必經過 `Odds.clamp` 限制在 `5%–95%`
- 修改 `Packages/OctagonCore/Tests/FightEngineTests/ProbabilityTests.swift`：
  - 新增 6×6 基準表完整性測試、極端屬性與狀態下所有卡牌組合皆在 `5%–95%` 測試、距離不符時機率下降（差 1 格 `-20%`、差 2 格 `-35%`）測試、屬性/特性/體力腿傷修正測試
- 測試結果：CI `swift test` **通過**（run `41620796923`，22s）
- 下一棒：P2-3 可重現的亂數

---

## 2026-11-03 · [規劃] Gemini 4 Argon
- 審查 **P2-1 資料模型** 實作並回覆 3 項待確認設計：
  1. **10 項核心屬性定案**：正式採納 `FighterAttributes` 的 10 個欄位（`power`, `speed`, `accuracy`, `strikingDefense`, `chin`, `cardio`, `takedown`, `takedownDefense`, `submission`, `clinch`，皆 `0...100`），已補入 `docs/POWER_SYSTEM.md` §1.1。
  2. **Card 數值與欄位定案**：確認 `speed`/`power`/`accuracy` 為 `0...100` `Int`，體力/血量/氣勢為 `0...100` `Double`。P2（站立 v0）維持目前精簡欄位，暫不加 `Risk` 與特殊效果閉包/枚舉，等 P2-4 若需要簡單枚舉再擴充。
  3. **FightState 籠邊與角度定案**：確認 `cage` 由兩位選手各自持有（`FighterCondition.cage`），因為真實對局中常有一方背靠籠、另一方在中央壓迫；站姿角度 `Angle` 在 v0 改由雙方 `Fighter.stance`（正架 vs 反架）在公式中直接判定，不在 `FightState` 另存動態軸。
- 補齊 **P2-2 機率優勢表** 的具體數值公式（寫入 `docs/STRIKING_AND_DECK.md` §2.1.1）：
  - 定義 6×6 基準表中 `—` 格子的預設基準值為 `0.50`
  - 明確定義屬性差、距離不符（差 1 格 `-0.20`、差 2 格 `-0.35`）、低體力/腿傷、氣勢差與特性修正的計算方式
- 下一步：`[實作]` 執行 **P2-2 機率優勢表**

---

## 2026-11-03 · [實作] Claude Sonnet
- 完成 **P2-1 資料模型**
- 新增（`Packages/OctagonCore/Sources/FightEngine/`）：`Fighter.swift`（`FighterAttributes`、`Trait`、`Stance`、`Fighter`）、`Card.swift`（`CardType`、`Distance`、`HitTarget`、`CardTag`、`Card`）、`FightState.swift`（`Side`、`CagePosition`、`BodyHealth`、`FighterCondition`、`FightState`）、`SampleData.swift`（2 位範例選手、10 張範例卡，涵蓋 6 種類型）
- 測試：`Tests/FightEngineTests/ModelTests.swift`（Sendable、Codable 往返、屬性夾限、10 張卡覆蓋全類型、狀態預設值）
- 全部型別 `Sendable` + `Codable`；數值在 init 內夾限，Distance 可比較（遠 < 中 < 近）
- 測試結果：CI `swift test` **通過**（run `41619680491`，42s）
- 下一棒：P2-2 機率優勢表

---

## 2026-11-03 · [規劃] Claude Opus
- 建立協作機制：`AGENTS.md`（角色與交接規則）、`docs/TASKS.md`（任務看板）、本檔
- P0 完成：CI 與未簽名 IPA 打包成功（run 41615338078），使用者已在 iPhone 安裝成功
- 下一步：`[實作]` 從 `docs/TASKS.md` 的 P2-1 開始
