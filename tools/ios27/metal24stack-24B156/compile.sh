set -e
cd /tmp/ace273/metal24stack/src
xcrun --sdk iphoneos clang -target arm64e-apple-ios27.2 -isysroot "$(xcrun --sdk iphoneos --show-sdk-path)" -fno-objc-arc -fblocks -Os -Wl,-adhoc_codesign -framework Foundation -framework IOKit -framework Metal -framework UIKit -lobjc sb_metal_experiment.m -dynamiclib -install_name /hakios/lib/libannibale-sbmetal-experiment.dylib -o ../lib/libannibale-sbmetal-experiment.dylib
