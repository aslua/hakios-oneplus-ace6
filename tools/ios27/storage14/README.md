# Ace 6 · 24B156 钥匙串目录修复

本地临时启动包使用 27.3 SDK 和 24B156 系统镜像。仅适用于实测 securityd 以 UID 64 运行的环境。目录所有者和权限会保留在持久化 Data 卷上。旧包若重新应用 UID 501 的启动清单，可能导致问题复现。

## 复测

手机已连接并保存其他工作后运行本目录的 test.command。该脚本会重启手机，约 75 秒后请求返回 Android。它沿用已有系统、Data、NVRAM 和 Metal 诊断环境。没有替换项目根目录的其他启动包。不要在该环境保存真实秘密。

## 修复与验证

- storage12 的 securityd 日志显示打开数据库时被拒绝。服务 UID 为 64，目录是 501:20、0755。
- storage13 将目录清单收紧为 64:64、0700。系统自行创建了 64:64、0600 的 keychain-2.db。随机证书与通用密码标签查询从 -25291 变为 -25300。未读取或写入真实钥匙串条目。
- storage14 去掉了 mobileactivationd 探针和 securityd 调试开关。启动时只检查进程和目录元数据。启动脚本汇总 SpringBoard、Metal、数据库和挂载日志。构建检查见 verified.txt，回归测试运行 python3 -B test_storage.py。
- package_storage.py 对清单中已知的一条记录执行幂等更新，其他所有者或重复记录会停止构建。build.sh 依赖本机 /tmp/ace273 和 /tmp/ace273out 的挂载及工具链。已打包的测试入口不需要重新编译。

## 保护边界

项目驱动 common/fs/apfs/apfs_lib.c 的卷打开检查和 apfs_fsw.c 的写入检查都拒绝加密卷。当前 Data 卷未加密，系统报告没有内容保护，未加载系统钥匙包。文件权限和查询结果不能验证设备绑定密钥、锁屏保护、加密读写或端到端钥匙串持久化。
