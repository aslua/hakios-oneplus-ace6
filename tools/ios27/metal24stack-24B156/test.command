#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export PATH="/opt/homebrew/bin:$PATH"
(cd ramboot-metal24stack && shasum -a 256 -c SHA256SUMS)
t=$(mktemp -d)
trap 'rm -f "$t/adb.exe" "$t/fastboot.exe"; rmdir "$t"' EXIT
ln -s "$(command -v adb)" "$t/adb.exe"
ln -s "$(command -v fastboot)" "$t/fastboot.exe"
s="${ANDROID_SERIAL:?Set ANDROID_SERIAL first}"
out="run-$(date +%Y%m%d-%H%M%S)"
run_test() {
mode=()
if fastboot devices | awk -v s="$s" '$1==s{found=1} END{exit !found}'; then
  echo "已检测到 Fastboot，将检查机型、解锁状态和当前槽位"
  mode=(--from-fastboot)
else
  echo "Fastboot 未找到目标，检查 Android ADB"
  adb devices
  [[ "$(adb -s "$s" get-state)" == device ]] || { echo "未连接或未授权"; exit 1; }
fi
python3 -u test-resident-ramboot.py ${mode[@]+"${mode[@]}"} --tools "$t" --serial "$s" --stage1 ramboot-metal24stack/ace6-stage1-ramboot.img --payload ramboot-metal24stack/ace6-24b156.xnup --root base/boot-24b156.apfs --output "$out" --runtime-usb --runtime-logs --runtime-frames --active-return-after 90 --return-timeout 240

}
run_test 2>&1 | tee "$out.log"
python3 summary.py "$out" | tee -a "$out.log"
