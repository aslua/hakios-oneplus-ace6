#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
xcrun --sdk iphoneos clang -target arm64e-apple-ios27.2 -Os -Wl,-adhoc_codesign storage_status.c -o /tmp/ace273out/storage-status
bash pack.sh >build.log 2>&1
cp -R /tmp/ace273out/ramboot-storage14 .
python3 -B audit.py >verified.txt
