set -eo pipefail
export DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer
export DARWIN_SDK=$(xcrun --sdk iphoneos --show-sdk-path)
export XNU_SRC=/private/tmp/ace273/source XNUDEPS=/private/tmp/ace273/deps
export XNU_SDK_VERSION=27.3
export XNU_CLANG_DIR=$(dirname "$(xcrun --find clang)")
export PATH="$XNUDEPS/host/bin:$PATH"
cd /private/tmp/ace273/repo/hackios-xnu-kernel
python3 devices/ace6/usb/GenerateRuntime26.py common/drivers/board/ace6/usb_runtime_generated.inc
python3 devices/ace6/gpu/direct-metal/build-kernel.py /private/tmp/ace273/performance-usb3 --full-performance --user-va-43
ls -la /private/tmp/ace273/performance-usb3/mach.development.bcm2837
