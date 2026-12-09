#!/bin/bash
# Builds "AI Use Case Triage.app" into macapp/build/
set -euo pipefail
cd "$(dirname "$0")"
NAME="AI Use Case Triage"
APP="build/$NAME.app"
rm -rf build && mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources/app"
swiftc -O main.swift -o "$APP/Contents/MacOS/$NAME" -framework Cocoa -framework WebKit
cp ../app.py "$APP/Contents/Resources/app/"
cp -R ../triage ../examples "$APP/Contents/Resources/app/"
find "$APP" -name __pycache__ -prune -exec rm -rf {} +
# Icon from a shield emoji
if [ -f icon.png ]; then
  mkdir -p build/icon.iconset
  for s in 16 32 128 256 512; do
    sips -z $s $s icon.png --out build/icon.iconset/icon_${s}x${s}.png >/dev/null
    sips -z $((s*2)) $((s*2)) icon.png --out build/icon.iconset/icon_${s}x${s}@2x.png >/dev/null
  done
  iconutil -c icns build/icon.iconset -o "$APP/Contents/Resources/AppIcon.icns"
fi
cat > "$APP/Contents/Info.plist" <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>CFBundleName</key><string>$NAME</string>
<key>CFBundleDisplayName</key><string>$NAME</string>
<key>CFBundleExecutable</key><string>$NAME</string>
<key>CFBundleIdentifier</key><string>com.local.ai-use-case-triage</string>
<key>CFBundleIconFile</key><string>AppIcon</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleVersion</key><string>1.0</string>
<key>CFBundleShortVersionString</key><string>1.0</string>
<key>LSMinimumSystemVersion</key><string>12.0</string>
<key>NSHighResolutionCapable</key><true/>
<key>NSAppTransportSecurity</key><dict><key>NSAllowsLocalNetworking</key><true/></dict>
</dict></plist>
PL
codesign --force --deep --sign - "$APP"
echo "Built: $PWD/$APP"
