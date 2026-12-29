# 一加 Ace 6 · iOS 27.2.1

PLQ110 / 24B156 · SDK 27.3 · 实验开发分支

基于 [iidamie/hakios-oneplus-ace6](https://github.com/iidamie/hakios-oneplus-ace6/tree/98dccb959e3f31c36c54b3e37fb1fb88e692e7d6)，保留三个子模块及许可证。[原版说明](README-ios26.md) 适用于 iOS 26。

[47 项功能清单](docs/progress/ACE6-24B156.md) · [CSV](docs/progress/ACE6-24B156.csv) · [存储修复记录](tools/ios27/storage14/README.md)

不同测试包已有桌面、手势和存储记录。尚未完成单包日用验收。测试 Data 卷未加密，请勿存入真实凭据。

## 准备源码

在新目录中执行。补丁对应内核 c6bf1756f2bf500db28ac6fdd9683e43deb02aa1，仅需应用一次。

```sh
git clone --branch ios27-dev --recursive https://github.com/aslua/hakios-oneplus-ace6.git
cd hakios-oneplus-ace6
git -C hackios-xnu-kernel apply --check ../patches/ace6-24b156.patch
git -C hackios-xnu-kernel apply ../patches/ace6-24b156.patch
python3 -B tools/ios27/storage14/test_storage.py
```

最后一条命令仅验证目录清单转换，无需手机。

## 构建与测试

| 目录 | 用途 |
| --- | --- |
| [usb3-24B156](tools/ios27/usb3-24B156) | 生成 USB 配置和构建内核 |
| [metal24stack-24B156](tools/ios27/metal24stack-24B156) | SpringBoard Metal 诊断与编译 |
| [storage14](tools/ios27/storage14) | 更新钥匙串目录权限并检查打包结果 |
| [touch19](tools/ios27/touch19) | 基于 storage14 载荷生成手势测试包，分析事件时序 |

构建需自行准备 Xcode、SDK、XNU 源码和依赖、系统镜像、设备资料与中间产物。脚本保留 /tmp/ace273（repo 指向本仓库）与 /tmp/ace273out 的构建布局。请先核对各脚本的路径，再从对应目录执行。仅克隆无法生成启动包。

test.command 需要 adb、fastboot、显式设置的 ANDROID_SERIAL、base 下的 APFS 镜像与对应 ramboot 目录。执行会重启手机，系统可写入持久化卷。请先备份并确认 Android 恢复路径。仓库不分发镜像、身份数据或原始日志。
