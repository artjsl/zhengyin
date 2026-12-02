#!/bin/sh
# Cloudflare Pages 建置：輸出到 dist/，不含 models/（單檔上限 25 MiB，模型改從 Hugging Face 載入）
set -e
cd "$(dirname "$0")"
rm -rf dist && mkdir -p dist/vendor
cp index.html asr.js whisper-worker.js qr.png dist/
cp vendor/*.js vendor/*.mjs vendor/*.wasm dist/vendor/
# Hugging Face 會拒絕 Referer 是 *.workers.dev 的請求，所以整個網站都不送 Referer
cat > dist/_headers <<'H'
/*
  Referrer-Policy: no-referrer
H
# 安全檢查：任何檔案超過 25 MiB 就中止
big=$(find dist -type f -size +25M)
if [ -n "$big" ]; then echo "檔案超過 25 MiB：$big"; exit 1; fi
echo "dist 準備完成：$(du -sh dist | cut -f1)"
