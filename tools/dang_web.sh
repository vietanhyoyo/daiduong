#!/bin/sh
# Đăng web/index.html lên GitHub Pages (nhánh gh-pages). Chạy sau khi đóng gói bằng tools/build_web.py: sh tools/dang_web.sh
set -e; cd "$(dirname "$0")/.."
git fetch -q origin gh-pages 2>/dev/null && old="-p $(git rev-parse FETCH_HEAD)" || old=""
page=$(git hash-object -w web/index.html); none=$(git hash-object -w /dev/null)
tree=$(printf '100644 blob %s\t.nojekyll\n100644 blob %s\tindex.html\n' "$none" "$page" | git mktree)
git push origin "$(git commit-tree "$tree" $old -m "Đăng game lên web"):refs/heads/gh-pages"
