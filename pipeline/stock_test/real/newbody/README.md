# 新身體底模（Makhachev、Topuria、Holloway、Poirier、Pereira 完成）

底模：Blender 官方 human base meshes v1.2.0 的 `GEO-body_male_realistic`（CC0，download.blender.org/demo/asset-bundles/）。模型、貼圖、照片不進這個公開 repo，備份在專案檔案 `fighters/makhachev_work/new_body/work.tar.gz`（解到 /tmp）。

## 標準身體（2026-12-25 使用者看過 Makhachev 後點頭，已鎖定）
所有選手共用這個身體，**只調 `body.json` 的項目，不改底模、關節位置、權重、脖子接法**；共用問題改一次，不要各修各的。完整清單：專案檔案 `fighters/標準身體/可調與鎖住.md`。
- 每人可調：`width`（shoulder、waist、belly、rib、hip，公分）、`size`、`lines`、`absoft`（腹肌抹平 0～1）、`spine`、`short_hem`（褲腳高度）、`rim`（褲頭壓平，值是高度）、`thigh`、`hairline`（照片頭的髮際線往下、往內）、頭、膚色、刺青。
- 試過的範圍：shoulder -2～+2、waist -2～+3、hip ±1.5、belly -1～+3、rib -1.5～+2、arm -0.6～+0.8、thigh ±0.8。
- 順序：`tt.sh`（Topuria 從頭重做的範例，照身體骨架 → 頭 → 短褲 → 睫毛 → 試看頁，後半在 `chain.sh`）。`shorts.py` 讓短褲照身體改版；刺青照 `ink_t.py`。
- 站直圖一律 `DR=-4 node stand.cjs 輸出 代號 34`（鎖骨上抬 4 度）。頭要跟照片比時加 `FOV=8`，近鏡頭會變形。`clav.cjs` 量鎖骨角度，`chk.sh` 跑全部站立動作的檢查。
- `hd.js` 的 `SHR`（打架站姿肩膀抬高）、`HP`／`HPU`、`stdHead`、`PO`（陰影成對取樣）搬 Unity 時要一起搬。
- 照片流程的三位（h、p、a）2026-12-25 已套上，做法看「三位套標準身體」。

## 換選手
1. 準備他原本的 `K.glb`、`K_rest.json`（K＝代號，放 `/tmp/w/site/`）。骨架要跟現在兩位相同。
2. `body.json` 加一位：`lines` 肌肉線條深淺、`stance` 站姿、`size` 各部位加粗或縮小幾公分（shoulder、arm、forearm、chest、back、waist、thigh、calf）。`body_real.py` 的 `SKIN` 加膚色和體毛。
3. `bash rebuild.sh 代號 [刺青照片]`，一位約 3 分鐘，兩位可同時跑。有刺青要先寫 `ink_代號.py`（照 `ink_t.py`，照片對應點每人不同，要手動標）。
4. `hd.js` 的 `RB` 加代號 → `build.py` → 檢查。`FT=代號 python3 glb_n.py 輸出.glb` 給 Unity 和動畫用。

`rebuild.sh` 的順序：`g3.py` 讀原本 GLB → `n2.py` 骨頭長度對齊 → `n3.py` 雕肌肉、接脖子手腕腰（要 bpy）→ `n4.py` 法線圖 → 刺青 → `body_real.py` 皮膚 → `export_n.py`。`n1.py`（底模綁骨架）全部選手共用，只跑過一次。

## 體型：量級範本和小腿（2026-12-26）
- `body.json` 的「量級」：輕、中（＝標準身體）、重三種底。選手寫 `"class":"重"`，自己的 `size`、`width`、`leg` 再往上加減。已做好的五位沒有用 `class`。
- `leg`（公分）：`calf` 小腿肚粗細、`calf_up` 位置往上、`low` 小腿下段、`bow` 外側弧度收直、`knee` 膝蓋兩側、`patella` 膝蓋骨往前、`ankle` 腳踝。只動膝蓋到腳踝的皮膚，關節、權重、貼圖都不變。
- 三位之前共用同一副小腿，都太粗、太往外彎、最粗的位置偏低；現在照本人兩張官方全身照調。
- 只改小腿不用整個重做：`legs.py 代號 沒套過leg的nb.bin nb.json 輸出.bin` → `corr.py 代號` → `girth.py 代號`。**一定要從沒套過 `leg` 的檔開始**，重複套會加倍（原檔備份在 /mnt/project-files/fighters/標準身體/三位_沒套小腿形狀/）。整個重做時 `export_n.py` 會自己套。
- 腿毛：`skin2` 的 `leg_hair` 數量、`leg_alpha` 深淺。教訓：毛在展開圖邊緣斷掉會連成一條亮線，毛根要能從邊緣外長進來。
- 腿的膚色：`skin2` 的 `leg_lab`（Lab 加減，短褲底下漸變、腳背留三成）。官方照的腿在暗處，不能照數字全補；要在場館燈光下跟上身比，紅色加太多會變橘。

## 執行時每格做的事（`../hd.js`，搬 Unity 要重做或烤成修正形狀，GLB 裡沒有）
- `shoulderBones`：每邊三根輔助骨。肩頭跟一半擺動、不跟自轉；上臂根部跟擺動、不跟自轉；肩胛跟三成。
- `hands.py`（`n3.py` 之後、`export_n.py` 之前跑）：手套蓋住的皮膚縮到手套下、權重跟手套走，完全藏住的面拿掉，拇指開口和手腕口才不會露出鋸齒狀皮膚。直接改寫 `lo_<人>.npz`；改參數要先重跑 `n3.py` 再跑。還剩開口邊約 3 公釐的細縫，攤開手掌貼很近才看得到。
- 胸肌正面跟著胸骨走（`export_n.py` 的 `CHEST=.8,.8`：鎖骨、Spine1 的權重各搬八成到 Spine2）。以前高踢時胸肌會滑過胸骨，擠出一條直稜、乳頭變尖；關掉用 `CHEST=0,0`。改完重跑 `export_n.py`、`newhead.py`、`shorts.py`，貼圖不用重做。
- `neckStick`＋`neckRelax`＋`neckBase`：後頸和兩側只有新皮膚一層，往上鑽進頭的淡出區；原本的脖子只留喉嚨前面一小塊。交界的位移用事先算好的權重往下分散。
- `HeadBack`：頭的淡出區背後再墊一層不透明的頭，轉頭時才不會透出背景。
- 教訓：脖子裂片的根源在**綁定姿勢**（`n3.py` 一次把皮膚往內推 2～3 公分，斜方肌就折起來），每格修正怎麼調都蓋不掉。先看靜止的表面有沒有折，再調動態。
- `posture`：動捕讓脊椎中段（Spine1→Spine2）往後折 27～37 度，靜止只有約 8 度，側面看起來很駝（使用者圈過兩個人）。每格拉回，肩和頭朝向不變，手用 IK 留在原位；躺著時不動，有門檻，動作本身改好後就幾乎不作用。`prof.cjs` 量脊椎角度，`pst.cjs 起 迄` 量手偏移和抖動（要 `DEV=1` build）。
- `shoulderShape`：把肩膀彎曲程度拉回綁定姿勢、限制最小厚度（`SMIN`）；手抬高時把斜方肌和三角肌之間的溝填平（`VF`），不填肩頭會變尖凸。
- 新舊皮膚的交界只在 `fighter.py` 定義（`neck`、`front`、`top`），`n3.py`、`n4.py`、`export_n.py` 都讀它。

## 全身照片流程（Holloway、Poirier、Pereira；之後的新選手用這套）
身體、刺青、短褲都從一張 UFC 官方全身照（www.ufc.com 的 `*_L_*.png`，透明底，不進 repo）投影，不手畫。
1. 頭先做好（`pipeline/fighter/README.md`「高解析照片貼圖」）。`body.json` 加一位：`base` 底稿（右架 t、左架 m）、`sc` 身高比例、`skin` 膚色 Lab、`waist`／`hem` 褲頭褲腳高度。
2. `marks_代號.json` 標關節、五官、短褲外框、手套、要拿掉的商標（全圖像素）。
3. `one.sh 代號`（約 3 分鐘；兩位同時跑約吃 12 GB，改過 `size` 時先單獨跑一次 `n3.py` 再跑它，褲子才會照新體型）：`newhead.py` 裝頭和改短褲 → `n3.py` → `fitpose.py` 推照片的姿勢和鏡頭 → `photoskin.py` 投影 → `fillskin.py` 補照不到的地方、腰牌 → 上色 → `export_n.py`。
4. `pg.sh` 用 `pair.py 紅方 藍方` 組成試看頁；`photo_all.sh`＋`compare.py` 出「照片｜模型」同角度並排圖。
- `size` 的單位是公分不是百分比；填 6 肚子就胖一圈。
- 脖子不能跟身體一起解：會推出「脖子轉 80 度、頭再反轉回來」，接縫裂、頭縮進肩膀。身體解完再單獨解脖子和頭，各分一半。
- 褲子表面有起伏，直線（腰牌、字、斜線）要畫在抹平過的座標上，不然是鋸齒。素色褲照片明暗對不起來會變髒塊，用 `cloth` 整條重畫底色和花紋。
- 沒刺青的地方有照片陰影變成的黑斑：`clean` 框掉，框的高度是中性姿勢公尺，先小框試，別擦到刺青。
- 腰頭底下的皮膚彎腰時會擠出來蓋過褲頭：`tuck` 多收幾公尺（0.009）。交件前看後腰。
- 沒修完的看「三位套標準身體」。

### 三位套標準身體（2026-12-25）
標準身體整個往下 2.2 公分（`fighter.DY`）。`body.json` 的 `hem`、`waist`、`rim` 用新座標；`marks_*.json` 的高度和 `fillskin.py` 裡面用舊座標，程式自己換。`shorts.py` 在 `newhead.py` 之後、`lmi.py`／`fitpose.py` 之前跑。
- 姿勢：骨盆朝向 `yaw` 由肚臍位置量，胸口多轉幾度 `twist` 由胸骨線量（10 度內），脊椎扭轉鎖住；兩邊乳頭的高低差只用來判斷胸口有沒有歪，左右位置不拿去解。胸口歪 4～10 度，刺青就會跟著斜。
- 刺青：`warp` 三點（兩乳頭、肚臍）定一個整塊的仿射對應，不要局部拉扯，字會變形。`ink` 框出真的有刺青的範圍（照片像素），框外的黑塊一律當陰影；框內的白色邊光會自動去掉。`skip` 是照片上不要用的地方。
- 沒刺青卻變黑的地方：`elbow_plain`、`left_fore_plain`、`left_leg_plain`、`clean`。
- 照片只拍到一半的：`chest_mirror` 用近側胸口鏡射；`belly_text` 用花體字補完整（字型 npm `@fontsource/unifrakturmaguntia`，轉成 ttf 放 `/tmp/font/uf.ttf`，不進 repo）；`belly_shift` 把腰側的字往前挪。
- 短褲：`short_gap` 鬆緊（可收緊）、`short_smooth` 抹平素色褲的舊皺褶（內裡另外收進去，不然會戳出碎塊）、`rim` 褲頭壓平；照不到的地方用 `quilt` 拼 `swatch` 框的真布料，框錯會拼進手套。素色褲也用真布料，`cloth` 重畫的兩次都被嫌像黏土。
- **放進試看頁**：`pair.py` 做好 `site_hp`、`site_ap` → `page.py 試看頁資料夾 輸出資料夾` 加上選手選單，每位的檔案放自己的子資料夾，只載入選到的兩位。右架頂替 t、左架頂替 m。手套開口：`n3.py` 之後跑 `hands.py`，再跑 `export_n.py`、`newhead.py`、`shorts.py`。
- `clean_back`：肩膀後面照片只帶到一小角的刺青清掉。
- **近拍腳本先刪舊圖再拍**：動作檔少一段（站立檔沒有 `gnp`）程式會中途出錯，留下前一天的圖，看起來像拍成功。
- **兩張全身照**：官方照有左、右兩側（`marks_代號.json`、`marks_代號R.json`）。兩張都推姿勢（`VIEW2=R fitpose.py`）、都投影（`VIEW2=R photoskin.py`），`fillskin.py` 的 `merge` 照拍得正不正合併；軀幹正面照 `seam2`（高度→接縫位置）一塊刺青只用一張，不然會疊影。
- **垂肩、粗脖子**多半是疊照片時鎖骨被壓低 5～20 度：`fitpose.py` 已改成鎖骨抬 4 度、上下限硬擋。先查這個，不要改身體。
- 短褲貼圖的內裡跟外層共用 UV、方向相反，投影要排除，不然花紋和名牌字會糊（`photoskin.py`）。
- 新的每人可調項目 `width.lat`（上背寬，預設 0，不影響其他人）。
- `quilt`：滿手刺青的手臂背面用同一段圖案拼貼，不鏡射；`nofill` 不補；`no_text` 補背面時避開有字的那半邊。
- `decals`＋`decal.py`：別張照片抽出墨線再貼（Holloway 的翅膀和腹部字）；斜著拍的字用 `cyl` 照圓柱展開。
- 短褲背面：`swatch` 真布料拼貼；大花布用 `stamps` 把完整的花一朵朵蓋上去。`band_tex` 褲頭帶子前後一致。`shorts.py` 讓褲管下段走平滑弧度，褲腳權重跟大腿皮膚走，抬腿不會像硬殼張開。
- `even`：素色短褲的陰影髒塊抹勻，細紋留著。`keep_top`：肩膀上緣的刺青直接用第一張照片，不被手臂補圖蓋掉。`leg_max`：褲管外側照片被手套、商標擋住時改鋪完整的花。`fore_src`：前臂背面借上臂清楚的圖案。`clean` 的框別壓到手臂（會把上臂刺青切出一條直線）。
- 還沒修：Pereira 左上臂背面沒有照片、留空，高踢時褲口後側張開；Holloway 翅膀的線條比本人偏淡偏紅；臉型是 v7。高踢時胸口、肩膀會擠，屬共用身體。

### 三位看起來扭曲的原因（2026-12-24 查出）
使用者看並排圖說「這三個人多扭曲」。中性站姿三位都左右對稱、沒有扭；扭曲來自 `fitpose.py` 疊照片時擰出來的姿勢：
- 胸口兩個標記點在模型上距離 28～30 公分（真人乳頭約 21），解算只好把胸多轉到 47～54 度才塞得進照片，頭又要轉回正面，脖子就被擰 28～50 度。拿掉這兩點、把脊椎和鎖骨鎖緊後，Poirier 0 度（過）；Pereira 剩前彎 17 度、Holloway 剩扭轉 26 度，因為模型的肩和腰比本人寬（下表），窄身體改好才會消。
- **疊完照片一定跑 `posecheck.py 代號`**，胸對骨盆超過 10 度、頭對胸超過 35 度就不要交。
- `refit_head.py` 用照片上的 9～10 個五官點（標記檔 `lm68`）單獨解頭的角度，先跑 `lmi.py 代號 臉的工作資料夾`。原本用眼睛、鼻尖、下巴四點會解成低頭，臉看起來變瘦長。
- `facephoto.py`＋`mouth_photo`：嘴邊和鬍子直接取自全身照，不要再用 `beard_dark` 加深。

照片量到的比例（公分，假設站姿轉約 30 度，誤差約 1；模型＝目前 body.json）：

| | 身高（模型） | 肩關節距離 照片／模型 | 腰寬（轉 30 度）照片／模型 | 整體縮放 sc | 膚色 Lab | 褲長 hem |
|---|---|---|---|---|---|---|
| Holloway | 180 | 36／40 | 26／29 | .955 .985 .955 | 65 18 20.5 | .71 |
| Poirier | 176 | 38／38 | 29／29 | .93 .958 .94 | 61.5 19.5 22 | .672 |
| Pereira | 192 | 39／42 | 27／33 | 1.0 1.055 1.0 | 57.5 17.5 21 | .729 |

共用底模的側面腰太深（深／寬約 0.66）、肚子往前凸，三位都一樣，要在底模修。之後每位只調身高、粗細、膚色、刺青和頭，不再個別重雕。

## 臉照全身照修（Holloway、Poirier、Pereira）
順序：`newhead.py`（`jaw`、`chin` 先設 0）→ `lmi.py` → `refit_head.py` → `jawfit.py 代號 資料夾 apply`（**只能套一次**，重做前先刪 `jaw_代號.npy`）→ 看 `refit_head.py` 印的「眼到下巴」，不到 1 就調 `chin` → `facephoto.py` → `head_photo.py` → `pair.py`。標記檔要有 `lm68`、`jaw`、`hairline`。
- 看圖用 `headshot.py 輸出.jpg`（跟照片同鏡頭放大）。**先用 `LIGHT=soft` 看**，再看遊戲光：第一次看遊戲光以為膚色又暗又橘，其實是打光。正側面用 `headlit.cjs`。
- `body.json` 的臉部設定：`brow_photo` 眉毛直接用照片（`brow_low` 眉下留多少、`brow_end` 眉尾外側抹掉舊眉毛）、`fade` 鬢角漸淡的高度、`hair_flat`／`hair_soft` 髮際線拉平和柔邊、`hair_lab`／`hair_str` 髮色和毛流、`cheek_flat`／`jaw_flat` 臉頰去斑、`lip` 唇色和唇下、人中的鬍子、`beard_fade`、`lid` 上眼皮（負的是抬高）、`gaze` 眼珠上下、`ear_lump` 餃子耳。
- 照片的髮際線左右平均時要在轉角分兩段，不然轉角會磨圓，看起來像戴帽子。
- 獨立評審給白光 6.5／5.5／7，再小修分數不會動：剩下的是沒有睫毛和眼瞼濕潤線、頭髮沒有真的髮束、耳朵輪廓太尖，要換作法。

### 睫毛、濕潤線、眉毛毛流、髮片（`cards.py`）
- `cards.py 代號 臉的工作資料夾` → `代號_cards.json`（綁在頭骨上的小片）＋ `代號r_Cards.webp`（512×512）。`body.json` 有 `cards` 的選手，`pair.py` 才會開 `hd.js` 的 `CARDS`；沒開的選手完全不變。
- `cards` 寫 `{}` 只有眼睛（1,404 面、JSON 58 KB，極短髮的 Poirier、Pereira 用）；加 `brow`、`hair` 才有眉毛和髮片（Holloway 9,844 面、JSON 656 KB、貼圖 18 KB）。有髮片時底下的髮層從 12 層減到 4 層，Holloway 對 Poirier 全場景 67.7 萬 → 67.8 萬面，繪製次數 130 → 138。沒在真 iPhone 上量過。
- 坑：眉毛小片的根部要從透明開始，不然一片片邊緣看起來像魚鱗；毛髮不要用會反射環境的材質，側面會變藍灰；後腦的髮片要壓低，不然會炸開。
- `head_photo.py` 的 `fade` 現在也管後腦和後頸。以前只看正面和側面，三位後腦的頭髮斷成兩段，Holloway 後頸還有一塊倒三角形黑髮。**交件前一定要拍 130 和 180 度**：`headlit.cjs 輸出 660 t 90,130,180 soft`。
- 遊戲實際距離用 `gamedist.cjs 輸出 動作@秒`（手機直式 390×844），會一起印面數。那個距離看得到髮型輪廓和髮色，看不到睫毛和濕潤線。
- `fade_back` 後腦髮線的高度（跟兩側的 `fade` 從耳後慢慢換過去）、`brow_w` 眉毛寬度倍率、`socket` 眼窩提亮、`ear_from` [借誰的耳形, 大小, 外張, 腫塊高度公尺]（`bold.glb` 頂點排列每位一樣，一對一換；用最近點配對會把耳洞扯成圓片）、`ear_lumps` 餃子耳腫塊 [高, 前後, 大小, 比例]、`chin_w` 下巴前端加寬（公尺）。髮片雙面都看得到，背面的法線不能翻，不然會一黑一灰像樹皮。
- **像不像已經卡住**：五輪獨立評審都在 5～7 分，這版（v7）Holloway 5／5.5、Poirier 4.5／5.5、Pereira 6／6.5（白光／遊戲光），沒有比 v6 高。頭髮、眼睛、眼窩改了分數不動，剩下的是臉型（下顎角、臉寬）和照片貼圖外圍的素色皮膚，不要再調貼圖，要換臉型來源。

## 換上照片做的頭（Makhachev、Topuria 都換了）
1. 頭先照 `pipeline/fighter/README.md`「高解析照片貼圖」做好（設定 `configs/makhachev_real.json`、`topuria_real.json`，臉型倍率 1.0）。
2. `newhead.py 代號` 把 `bold.glb` 裝到共用骨架，`head_photo.py 代號` 把照片貼圖轉成 `代號r_Head／HeadN／Hair`，眼珠另存 `代號r_Eye`。設定都在 `body.json`（`base`、`bold`、`sc`、`work`、`tex`…；`newhead.py` 讀自己旁邊的那份）。
3. `hd.js` 的 `REAL` 加代號。原始檔備份在專案檔案 `fighters/makhachev_work/photo_v3/`。
- 頭和身體的脖子重疊處（`lay.cjs` 分層上色，一眼看出哪一層戳出來）：頭往鏡頭推 14 公釐、一定蓋在身體上；新身體的上緣不往前推；頭的下緣在後頸要很快變不透明，因為新身體只蓋到頭底下約 1 公分；`HeadBack` 要跟新身體上緣差不多深，太深後頸會出現黑點。換頭後這幾項都要重看。
- 兩層皮膚的落差會讓環境遮蔽畫出髒斑，所以脖子周圍的遮蔽幾乎關掉（`hd.js` 的 `nk`）。
- 後頸髒塊的根源是環境遮蔽把頭的淡出層和身體兩層皮膚的落差當成凹凸：淡出的三角形不寫深度就好，貼圖和法線都沒壞。查這類問題用逐項關掉的方式最快（關遮蔽、關某一層、關某盞燈）。

## 檢查
- `shm.cjs 動作@秒 …` 肩膀最扁處，要 ≥ 0.90（兩人八招 256 個取樣最低 0.92）。`eight.sh`、`../joints.cjs` 近拍；脖子要用 0.3 公尺的大小看，0.6 看不到裂片：`neck44.cjs`（一次多格）、`sep.cjs`（拆開看頭、新皮膚、舊脖子哪一片壞）。改過脖子要把所有動作都拍一輪。
- `tune.cjs` 同鏡頭比多組參數（要 `DEV=1` build）。`flt.cjs` 躺地時背部離地。`ui_n.cjs` 手機畫面。`fps.cjs` 每格運算（容器內舊 21、新 35 毫秒，只能比相對）。
- `python rest.py 輸出.jpg hi_代號.npz …` 靜止灰模四面圖：雕過頭的背溝、橫線、肩頭尖角，動作畫面看不出來，這張一眼就看到，**交件前必看**。`headlit.cjs` 同一顆頭換打光和灰模（要 `DEV=1` build）。
- 背溝約 0.6 公分、要寬：底模 2.3、雕完 3.4、改成 1.3 但收窄，使用者兩次都說是「縫」。窄比深更像裂縫。`body.json` 的 `spine` 是倍率。`thigh` 是大腿皮膚切掉的高度和內縮，短褲比較短或貼身時調它。

## 換動作
- 雙腿抱摔：`../dbl_merge.py` 用 `keyed/dbl.py` 把兩個方向各烘一次，併進 `duo_takes.json`。其他站立動作直接用專案檔案 `gameplay/站立新身體/`。
- 檢查：`check.cjs <資料夾> dbl_m --fast --page y2.html`（一次最多兩段，不然會逾時）。

## 品質升級（2026-12-26，使用者認可 Makhachev 後五位都套上，試看頁已更新）
順序：`export_n.py K` → `corr.py K`；`body_real.py paint K` → `skin2.py K`；`head_photo.py` → `hair2.py K`；最後 `build.py`（貼圖一律寫到 out_real，直接寫 site 會被蓋掉）。hd.js 的 `SK2` 列出已升級的人。
- `skin2.py`：4K 底色＋法線＋遮罩（R 粗糙度、G 凹處、B 透光）。每人可調 body.json 的 `skin2`：tone、hair、vein、cut、mole。全身照流程的三位設 `photo`（原本貼圖的路徑開頭，原檔在專案檔案 升級試作/三位原貼圖_20261226.tgz，解到 /tmp/orig3），膚色、刺青照原圖，只補毛孔、體毛、油光；幾何從 `site/nb_K` 讀，`rough` 調油光。背中間（脊椎兩側）不放大凹凸，不然強光下會出現又直又長的亮線。
- `corr.py`：手肘 50／105 度、膝蓋 65／130 度的修正形狀（morph），由彎曲角度驅動，可直接搬成 Unity 的 blendshape。
- `hair2.py`：頭髮、鬢角、鬍子一根根畫；原圖要先放在 hold/。只有 Makhachev 需要；Topuria 是漸層推剪，跑了會在髮際多一圈白線，不要用。
- `hd.js` 的 `elbowRelax`：每格把手肘內側夾出來的小凹洞抹平（形狀修正算的是單純彎曲，前臂一自轉就會夾出洞，改 corr.py 沒用）。搬 Unity 要照做。
- `hd.js` 的 `armTwist`：上臂自轉沿著長度慢慢轉過去，靠肩那段才不會被擰細；搬 Unity 用扭轉骨。`FKM`／`FK0`／`FK1`：肩頭「不可以比原本凹」的下限關掉（0），原本 1.0 會把肩峰頂出尖角，0.6 還剩一點；關掉後五位抬手的動作都近拍過，沒有凹下去（砸拳下拳到一半、站架都有）。
- 檢查：`film.cjs` 把一招整段排成連續畫面看；`armroot.cjs` 量上臂根部粗細和自轉（第一個數字含腋下折疊，低不一定是壞，要配近拍看）。
- 組試看頁：`build.py` → `KEEP=上一版資料夾 page.py 進 出`，三位沿用舊檔，只換 `out_real/nKr_*`、`site/nc_K.*`。手機上 4K 貼圖自動縮成 2K。
- **粗細必查**（使用者抓過「腿是不是變細了」：撫平折痕時把整條腿磨細 10～30%）：改 corr.py 後跑 `girth.py K`，離關節遠一點要在 0.95 以上；改權重或動作後跑 `limbthin.cjs`，看每段手腳在動作中的粗細。關節角度跑 newbody_takes 的 rom.py。
- 上臂自己扭轉會被擰細到 76%，`hd.js` 的 `armFloor` 每格把它撐回來；搬 Unity 改用扭轉骨或雙四元數蒙皮。
- 還撐不起寫實的：臉的表情和眼神、鬍子邊緣、短褲和手套材質、肩胸大動作的皺褶、輪廓的稜角。
- 沒測：真 iPhone 的速度和記憶體。備份在專案檔案 fighters/標準身體/升級試作/。

## 還沒好
- 雙腿抱摔時頭貼著對方的腰，會陷 2～4 公分。
- 腋下後緣還有一點小摺角。
- 頭轉到極限時（轉身肘），下巴下方 0.3 公尺近拍還有一小段鋸齒邊；Topuria 脖子側面貼近看還有一小塊接痕、喉嚨有點凸；沒在真 iPhone 上測，運算比舊身體重。

## Unity 模型檔（2026-12-26）

試看頁每格逐點算的肩膀、上臂、手肘修正和短褲的保體積蒙皮，Unity 手機版不能照搬，所以濃縮成修正形狀，權重看骨頭角度決定。

1. 取樣：`HASH=t-h node unity_dump.cjs t /tmp/un/h 5 400`（SITE＝用 `DEV=1` 建的頁面；Makhachev、Topuria 用 `HASH=clean`）。九招每 5 格一張，加 400 張隨機轉過手腳的姿勢，每人約 50 秒。
2. 產生：`python3 unity_glb.py h 頁面資料夾 /tmp/un/h 輸出資料夾` → `<名字>.glb`（骨架＋6 根肩膀輔助骨、身體 40 個形狀、短褲 16 個、貼圖）和 `<名字>_rig.json`。
3. 驗收：`dotnet build -c Release -o /tmp/rigbin unity/tools/rig_check`，再 `python3 unity_check.py 輸出資料夾 Holloway`。它跑真正的 C# 程式，跟試看頁逐點比；平均超過 1 公釐就 ✗。要看圖用 `unity_look.cjs`。

- 五位的平均誤差：身體 0.5～0.6 公釐、短褲 0.3～0.4 公釐，99% 在 3.2 公釐內；最大 2 公分左右，出現在隨機轉手腳的極端姿勢。
- 沒取樣過的動作平均約 1.2 公釐（留三招測的）。加了新動作就重跑三步。
- 每個點最多 4 根骨頭（glTFast 和手機的上限）。扭轉骨試過，跟只用形狀差不多，所以不加。
- 成品在 /mnt/project-files/fighters/Unity模型/，不進公開 repo。
- 動作：`HASH=t-h node unity_anim_dump.cjs t an_h.json`（SITE 同上），再 `python3 unity_anim.py an_h.json 輸出資料夾 Holloway` → `<名字>_anim.glb`（九招 × 出手 `_attack`／對手 `_defend`，60 格，已含站姿修正和握拳）、`<名字>_anim.json`（擊中時間）。產生 GLB 後一定要接著跑，身高體型的縮放是這一步寫進 `<名字>.glb` 的。
- 試看頁的骨頭四元數長度差 1～2%，手會被拉長到 2 公分；Unity 會自動校正，所以輸出時用 IK 把手腳拉回原位（手差 8 公釐內、腳幾乎不差），並抹順，不然手臂打直時會抖一格。
- 網格叫 HeadSkin，不要叫 Head，會跟頭的骨頭撞名。
- 還沒做：在 Unity 裡實際匯入；頭髮、皮膚、脖子淡出要 Unity 自己的材質（目前頭髮只有貼圖顏色，頭的下緣用頂點顏色的透明度淡出）。
