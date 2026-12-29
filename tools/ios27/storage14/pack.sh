set -eo pipefail
export DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer
export PATH="/Applications/Xcode.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/bin:/opt/homebrew/opt/bison/bin:/opt/homebrew/opt/gnu-sed/libexec/gnubin:/opt/homebrew/opt/coreutils/libexec/gnubin:/opt/homebrew/bin:$PATH"
export DARWIN_SDK="$(xcrun --sdk iphoneos --show-sdk-path)"
export XNU_CLANG_DIR="$(dirname "$(xcrun --find clang)")"
export ROOT_LD="$(xcrun --find ld)"
export DARWIN_DYLIB_LD="$(xcrun --find ld)"
export CC_IOS="$(xcrun --find clang)"
export ACE6_DEVICE_INFO=/private/tmp/ace273/repo/device-info
export APFS_WORKERS=4
mkdir -p /private/tmp/ace273out/tmp
export TMPDIR=/private/tmp/ace273out/tmp
python3 -B package_storage.py /private/tmp/ace273/repo/hackios-xnu-kernel/devices/ace6/gpu/direct-metal/package27.py \
  /private/tmp/ace273out/ramboot-storage14 \
  --ufs-root --ufs-data /private/tmp/ace273out/deploy --ufs-nvram --ufs-queue-mutex --return-after 180 \
  --base /private/tmp/ace273out/base \
  --stage1 /private/tmp/ace273out/stage1b \
  --build /private/tmp/ace273/metal24stack \
  --original /private/tmp/ace273out/ios/rootfs \
  --kernel /private/tmp/ace273/performance-usb3/mach.development.bcm2837
echo PACK-OK
