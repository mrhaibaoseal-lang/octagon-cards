# 籠邊纏鬥試作

五段：壓上籠邊、籠邊頂膝、籠邊抱摔、換位脫離、靠籠起身。沒有現成的籠邊素材，做法是拿真人雙人動作轉到「一個人背貼籠」的方向。

- 素材：前四段全是 Harmony4D（片段與格數寫在 `cexp.py` 的 `TAKES`）；靠籠起身是 GrappleMap 1930＋1774，最後接 Harmony4D 纏抱。撐墊子的手、扣人的手、撞擊反應是自己加的（`cfx.js`）。
- **動作要符合 UFC 規則：手指、腳趾不能抓鐵網。** 靠籠起身改成先撐墊子，再壓住對方環腰的手腕。
- 找片段的方法：`scan.py` 列出纏抱中的旋轉、推進、頂膝、起身；`strip3.py` 截圖；`face.py` 看兩人朝向。
- 模型、貼圖、動作資料不進 repo，備份在專案檔案夾 `gameplay/籠邊試作/`。

步驟（工作資料夾 `/tmp/w`，先把 `gameplay/抱摔試作/` 和本資料夾的檔案複製進去；`site/` 放「纏鬥試看」頁的所有檔案，`gm/gm.py` 的資料路徑改成 `/tmp/w/gm/GrappleMap.txt`）：
1. `python3 dens.py <zip> <片段…>` 抓需要的片段，`python3 cexp.py` 輸出 `site/grap.json`。
2. `python3 cpatch.py && python3 cbuild.py` 建修正用頁面，`node bake.cjs` 烤動作。
3. `python3 cpunch.py` 重排快慢、標撞擊、加鐵網聲；**每次都要先重烤**，不能對同一份跑兩次。
4. `python3 cbuild.py --rel` 建試看頁 `r.html`＋`rapp.js`，發佈時改名 `index.html`＋`app.js`。
5. 檢查：`chk.cjs` 抖動、`pen.cjs` 穿籠與腳滑、`CU=1,Spine1,1.3 node cshot.cjs …` 近拍多角度。

籠面固定在 `x = D.wall`；鐵網會照身體位置凹進去並在撞擊後晃動（`cpatch.py` 的 `wallShow`）。扣人的手用固定的左右邊，不要每格重算，否則手會跳到另一側。

已知問題：手套是握拳；轉身與踏步時腳會滑；沒在真 iPhone 上跑過，聲音沒人聽過。

## 穿模檢查（給使用者看之前必跑）
- `mpen.cjs`：用真正的外皮量手臂、身體插進對方多深，以及腰有沒有扭壞。`PG=r DEVJS=./devr.cjs END=4 STEP=.2 node mpen.cjs rise`。
- 兩段動作接起來又要轉身時用 `cexp.py` 的 `join_turn`：先讓整個人一起轉。逐骨頭內插會有骨頭往反方向轉，腰會破掉（使用者抓到過）。
- `cfx.js` 的 `clearArms` 照外皮形狀把手臂推到皮膚外；`wrap` 繞不到背後時改扣側腰。
- 現況：手套和前臂貼著身體時仍會陷入約 4～6 公分，少數瞬間更深（只有約 1% 的點）。
