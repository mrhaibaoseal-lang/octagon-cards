# Unity 專案（正式遊戲引擎，2026-12-24 使用者同意）

目前只有打包測試用的畫面：會轉的八角籠和方塊、版本字樣、每秒幀數、點一下換顏色（`Assets/Scripts/BuildTest.cs`，正式場景做好後可刪）。

- **Unity 6000.7.1f1**（使用者電腦裝的就是這版，含 iOS 模組）。專案由官方 URP Blank 範本建立。換版本要三邊一起換：使用者電腦、`ProjectSettings/ProjectVersion.txt`、[unityci/editor](https://hub.docker.com/r/unityci/editor/tags) 有沒有對應的 `-ios-` 映像檔。
- App 名稱 Octagon Unity，Bundle ID `com.mrhaibaoseal.octagonunity`，和舊的 Octagon Cards（`com.mrhai.octagoncards`）可以並存。最低 iOS 16，只支援 iPhone 橫向。
- **repo 是公開的**：選手模型、貼圖、動作放 `Assets/Private/`（已 gitignore），不要 commit。雲端打包怎麼拿到這些素材還沒做，搬選手前要先決定（建議加密後放 Release，鑰匙放 Secrets）。打包出來的 IPA 和一天內的 Xcode 專案 artifact 也是公開可下載的。

## 選手模型

`FighterRig` 掛在選手最上層，填同名的 `_rig.json`，每格帶動肩膀輔助骨和修正形狀；算法在 `FighterRigCore`，不碰 Unity，可以用 `tools/rig_check` 在外面測。GLB 用 glTFast（`com.unity.cloud.gltfast`）匯入，還沒加進專案。模型怎麼產生看 `pipeline/stock_test/real/newbody/README.md`「Unity 模型檔」。

## 打包：`.github/workflows/unity-ios.yml`

兩條路，最後都在免費的 macOS runner 編譯成未簽名 IPA，再由 `tools/check_ipa.sh` 檢查結構。

| | 雲端輸出（預設） | Windows 輸出（備用） |
|---|---|---|
| Unity 在哪裡跑 | GitHub 的 Linux 機器（GameCI） | 使用者的電腦 |
| 授權 | Secrets：`UNITY_EMAIL`、`UNITY_PASSWORD` | 電腦上的 Unity Hub 已登入即可 |
| 要上傳的東西 | 無 | 整個 Xcode 專案壓縮檔 |
| 怎麼跑 | 推送 `unity/**`，或手動執行 | `powershell -ExecutionPolicy Bypass -File unity\tools\export_windows.ps1` |

- 個人版已經不能手動下載授權檔（.ulf），雲端只能用帳號密碼啟用；帳號不能開兩步驟驗證。密碼不要寫進 repo 或聊天。
- 沒設密鑰時，一般推送只會出現提醒、不打包；手動執行會報錯。
- 這個 workflow 刻意不套「新推送取消舊打包」：授權名額要跑完才歸還，中途取消可能卡住下一次。
- Windows 輸出會把壓縮檔放進草稿 Release（只有 repo 擁有者看得到），編譯成功後自動刪除。

## 安裝到手機

合併到 main 或在 main 手動執行，會產生預覽版 Release `unity-v<版本>-<編號>`，用 iPhone 開連結下載 IPA，再用 Feather 簽名。

**還沒進 Feather 來源**：來源的 Worker 每個 repo 只收一個 App（取最新的 Release），從這個 repo 用發佈 action 會把舊的 Octagon Cards 從來源擠掉。要進來源，得先改 `feather-source` 的 `worker/worker.js` 讓一個 repo 可以有多個 App（推播也要跟著分開算），或等 Unity 版正式取代舊 App。
