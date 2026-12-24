#!/usr/bin/env bash
# 檢查未簽名 IPA 的結構。用法（macOS）：check_ipa.sh <ipa> <bundle id> <版本> <build>
set -euo pipefail
IPA=$1; BID=$2; VER=$3; BUILD=$4
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
unzip -q "$IPA" -d "$T"
fail() { echo "::error::IPA 檢查失敗：$1"; exit 1; }

[ "$(ls "$T")" = "Payload" ] || fail "最上層應該只有 Payload"
[ "$(find "$T/Payload" -mindepth 1 -maxdepth 1 | wc -l | tr -d ' ')" = 1 ] || fail "Payload 裡應該只有一個 .app"
APP=$(find "$T/Payload" -maxdepth 1 -name "*.app")
get() { /usr/libexec/PlistBuddy -c "Print :$1" "$APP/Info.plist"; }

[ "$(get CFBundleIdentifier)" = "$BID" ] || fail "Bundle ID 是 $(get CFBundleIdentifier)"
[ "$(get CFBundleShortVersionString)" = "$VER" ] || fail "版本是 $(get CFBundleShortVersionString)"
[ "$(get CFBundleVersion)" = "$BUILD" ] || fail "build 是 $(get CFBundleVersion)"

FW="$APP/Frameworks/UnityFramework.framework"
for bin in "$APP/$(get CFBundleExecutable)" "$FW/UnityFramework"; do
  [ -f "$bin" ] || fail "少了 $bin"
  [ "$(lipo -archs "$bin")" = arm64 ] || fail "$bin 架構是 $(lipo -archs "$bin")"
done
[ -n "$(find "$APP" -name global-metadata.dat)" ] || fail "少了 il2cpp 的 global-metadata.dat"
[ -f "$APP/Data/globalgamemanagers" ] || [ -f "$APP/Data/data.unity3d" ] || fail "少了 Unity 場景資料"
[ ! -e "$APP/embedded.mobileprovision" ] || fail "不該有描述檔"
[ ! -e "$APP/_CodeSignature" ] || fail "不該已經簽名"

echo "✓ $(get CFBundleDisplayName) $BID $VER ($BUILD)，最低 iOS $(get MinimumOSVersion)"
echo "✓ IPA $(du -h "$IPA" | cut -f1)，解開 $(du -sh "$APP" | cut -f1)"
