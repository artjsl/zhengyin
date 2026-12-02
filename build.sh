#!/bin/sh
# 由 ../zhengyin/index.html 產生網站版 index.html（加上完整 HTML 外框、改用本站的 pinyin-pro）
cd "$(dirname "$0")"
{ printf '<!doctype html>\n<html lang="zh-Hant">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n<script>if(location.hostname==="artjsl.github.io")location.replace("https://zhengyin.artjsl.workers.dev/"+location.hash)</script>\n<style>[hidden]{display:none!important}body{margin:0}img{max-width:100%%}</style>\n</head>\n<body>\n'
  sed -e "s#https://cdn.jsdelivr.net/npm/pinyin-pro@3.26.0/dist/index.js#vendor/pinyin-pro.js#" -e "s#https://cdn.jsdelivr.net/npm/opencc-js@1.0.5/dist/umd/full.js#vendor/opencc-full.js#" ../zhengyin/index.html
  printf '\n</body>\n</html>\n'; } > index.html
# 語法檢查：抽出最後一段 <script> 用 node 檢查
python3 -c "
import re,sys;s=open('index.html',encoding='utf8').read()
open('/tmp/zy-check.js','w').write(re.findall(r'<script>(.*?)</script>',s,re.S)[-1])" && node --check /tmp/zy-check.js && echo "語法檢查通過"
