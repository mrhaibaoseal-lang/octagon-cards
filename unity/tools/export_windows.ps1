# 備用做法：在 Windows 用已登入的 Unity 輸出 Xcode 專案，再交給雲端 Mac 編譯。
# 不需要把 Unity 密碼放上 GitHub。執行前請先關掉開著這個專案的 Unity。
#   powershell -ExecutionPolicy Bypass -File unity\tools\export_windows.ps1
# 需要：GitHub CLI（gh auth login 過）、Unity Hub 已登入並啟用個人版。
$ErrorActionPreference = 'Stop'
$repo = 'mrhaibaoseal-lang/octagon-cards'
$project = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$version = (Select-String -Path "$project\ProjectSettings\ProjectVersion.txt" -Pattern '^m_EditorVersion: (.+)$').Matches[0].Groups[1].Value.Trim()
$unity = "$env:ProgramFiles\Unity\Hub\Editor\$version\Editor\Unity.exe"
if (-not (Test-Path $unity)) { throw "Unity $version not found: $unity" }

$out = Join-Path $project 'ios-build'
$xcode = Join-Path $out 'xcode'
$log = Join-Path $out 'unity.log'
$archive = Join-Path $out 'xcode.tar.gz'
if (Test-Path $out) { Remove-Item $out -Recurse -Force }
New-Item -ItemType Directory $out | Out-Null

Write-Host "Unity $version export..."
$unityArgs = "-batchmode -quit -projectPath `"$project`" -buildTarget iOS -executeMethod CiBuild.Ios -customBuildPath `"$xcode`" -logFile `"$log`""
$p = Start-Process $unity -ArgumentList $unityArgs -PassThru -Wait
if ($p.ExitCode -ne 0 -or -not (Test-Path "$xcode\Unity-iPhone.xcodeproj")) {
    Get-Content $log -Tail 40
    throw "Unity export failed ($($p.ExitCode)). Log: $log"
}

& "$env:SystemRoot\System32\tar.exe" -czf $archive -C $xcode .
if ($LASTEXITCODE -ne 0) { throw 'tar failed' }
Write-Host ('Archive {0:N0} MB' -f ((Get-Item $archive).Length / 1MB))

# 草稿 Release 只有 repo 擁有者看得到
$tag = 'xcode-' + (Get-Date -Format 'yyyyMMdd-HHmmss')
gh release create $tag $archive --repo $repo --draft --title $tag --notes 'Unity Xcode project (temporary)'
if ($LASTEXITCODE -ne 0) { throw 'upload failed' }
gh workflow run unity-ios.yml --repo $repo -f "xcode_tag=$tag"
if ($LASTEXITCODE -ne 0) { throw 'workflow start failed' }
Write-Host "OK: https://github.com/$repo/actions/workflows/unity-ios.yml"
