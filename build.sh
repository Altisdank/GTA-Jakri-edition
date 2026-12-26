#!/usr/bin/env bash
# Bundle main.js + three into ONE offline HTML file.  usage: build.sh <src-dir> <out.html>
set -euo pipefail
src=$(cd "$1" && pwd); out=$(realpath -m "$2"); cd "$src"
[ -f package.json ] || npm init -y >/dev/null
[ -d node_modules/three ] && [ -d node_modules/esbuild ] || npm i three@0.170.0 esbuild@0.24.0 --silent
npx esbuild main.js --bundle --minify --format=iife --loader:.json=json --loader:.glb=dataurl --outfile=.bundle.js --log-level=warning
python3 - "$out" <<'P'
import sys
h=open('index.html',encoding='utf8').read(); j=open('.bundle.js',encoding='utf8').read().replace('</script','<\\/script')
assert '<!--BUNDLE-->' in h, 'index.html needs <!--BUNDLE-->'
open(sys.argv[1],'w',encoding='utf8').write(h.replace('<!--BUNDLE-->','<script>'+j+'</script>'))
P
echo "built $out ($(du -h "$out"|cut -f1))"
