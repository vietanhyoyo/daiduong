#!/bin/bash
# Dựng lại rồi xuất các loài cá cho web, chạy song song. Ví dụ: tools/fish.sh Puffer Clown Tang Lantern Turtle
cd "$(dirname "$0")/.."; B=/Applications/Blender.app/Contents/MacOS/Blender
one() { z=1024; f=realfish; [ $1 = Anchovy ] && z=512; case $1 in Prawn|Seastar) z=768;; esac; case $1 in Turtle|Ray|Seahorse|Jelly|Octopus|Squid|Prawn|Crab|Seastar) f=creature;; esac; $B --background --factory-startup --python blender/scripts/$f.py -- $1 $z ${OUT:-web/data} </dev/null 2>&1 | grep -E "SAVED|BUILD|Error|line [0-9]"; [ $1 = Anchovy ] && $B --background blender/anchovy.blend --python blender/scripts/render_icons.py -- Anchovy web/data/icon_anchovy.png </dev/null >/dev/null 2>&1; }
for n in "$@"; do one $n & done; wait
