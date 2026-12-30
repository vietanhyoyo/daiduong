#!/bin/zsh
# Tạo lại font cá bơi. Chạy: tools/make_swim_fonts.sh <thư mục khung Swim:20 và Turn:20>
set -e
cd "$(dirname "$0")/.."; T=$(mktemp -d)
cp ios/Shared/Clips.swift ios/Shared/FishScript.swift "$T/"; cp tools/roam_path.swift "$T/main.swift"
swiftc -swift-version 5 "$T"/*.swift -o "$T/path"; "$T/path" > "$T/path.txt"
uv run --no-project --with fonttools --with pillow python tools/make_swim_fonts.py "$T/path.txt" "$1" ios/Widget/Fonts
