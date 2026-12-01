# 完整交付组合与平台边界

功能包、Lanlet 运行时和预装功能包的完整客户端是三种不同交付物。普通作者只需制作功能包。完整客户端由产品所有者使用已审阅的运行时和功能包组合；这不会让功能包作者自动取得 Lanlet 发布者身份。

## 输入与首次启动

记录每个输入包的 ID、版本和 SHA-256。首次启动可以进入正常应用库，也可以指定一个已预装包 ID。重复 `--pack` 定义完整的初始包集合；`--first-launch` 必须等于其中一个包的 ID。Android 只在全新安装且本机 Host 就绪后打开目标；Linux 只在全新资料库首次使用时打开。Windows 单 EXE 是显式启动器：每次运行小猪版都会要求当前用户的 Lanlet 实例打开目标，标准版每次进入应用库。预装不能降级已有新版、恢复用户已删除的包，也不能让 Android／Linux 在覆盖更新后反复强制打开游戏。

Android 第三方组合必须使用发布者自己的 application ID 和已有独立签名。下面四项从受保护的秘密存储读取，不得把真实密码提交到仓库或直接写入命令历史：

```sh
export LANLET_RELEASE_KEYSTORE=/secure/publisher-release.jks
export LANLET_RELEASE_KEY_ALIAS=publisher-release
read -rsp 'Keystore password: ' LANLET_RELEASE_STORE_PASSWORD; export LANLET_RELEASE_STORE_PASSWORD
read -rsp 'Key password: ' LANLET_RELEASE_KEY_PASSWORD; export LANLET_RELEASE_KEY_PASSWORD
./mobile/tool/build-apk.sh --application-id org.example.publisher.score \
  --pack /verified/friends.score.lanlet --first-launch friends.score \
  --build-number 1 --output build/apk/Publisher-Score.apk
```

本次 Android 流程没有“只换功能包、不重新编译”的模式：需要 Flutter、JDK 21、Android SDK 36 和已审阅的产品检出。不得复用 `dev.lanlet.app`、官方测试证书或自动生成生产密钥。后续更新保持 application ID 和签名证书，并提高 build number。

产品维护者可以用已核验的本机运行时组合桌面件，避免重新编译 Dart Host：

```sh
python3 tools/build-portable.py --platform windows --version 0.4.7 \
  --runtime /verified/windows-0.4.7-runtime \
  --pack /verified/friends.score.lanlet --first-launch friends.score \
  --output build/portable/Lanlet-Score-Windows-x64.exe

python3 tools/build-portable.py --platform linux --version 0.4.7 \
  --runtime /verified/linux-0.4.7-runtime \
  --pack /verified/friends.score.lanlet --first-launch friends.score \
  --output build/portable/Lanlet-Score-Linux-x64.tar.gz
```

`--runtime` 只表示复用本机运行时。Windows 仍需 Windows，或启用 Windows 互操作的 WSL，并使用系统 .NET Framework x64 C# 编译器组装外层 EXE；Linux 需要匹配的 Linux x64 运行时。桌面构建器保留 Lanlet 产品身份，只能用于所有者授权的 Lanlet 交付，不是第三方改名工具。[公开产品仓库](https://github.com/lanlet/lanlet)提供已审阅实现源码和 Android、Windows、Linux 构建/测试说明；运行时目录仍是构建输入，不是官网下载件。普通创作使用公开 Creator CLI。

## 安全、签名与验收

- Windows 0.4.7 交付件当前未做 Authenticode 签名。保持 SmartScreen、Smart App Control、杀毒软件和管理员策略开启；若策略阻止运行，记录并报告，不指导绕过。
- Linux x64 包先解压再运行 `./Launch-Lanlet`。登录自启动依赖用户级服务管理器和桌面环境，是用户显式设置。
- Android、Windows、Linux 分别复验接收、散列、安装／解压、首次启动、返回应用库、重复启动、导出、同 ID 更新、存档保留和删除。模拟器、WSL 和软件渲染只按对应环境陈述。
- SHA-256 只证明字节相同，不证明发布者。记录运行时版本、应用 ID、功能包身份、签名状态、构建环境、许可和素材来源。

## Phase 2 派生与兼容实现

Phase 2 整体客户端派生先运行 `git clone https://github.com/lanlet/lanlet.git`，再运行仓库测试和 README 中的目标平台构建，然后替换应用/包 ID、桌面集成标识、品牌和签名配置。也可只依据 [Function Package 1.0](spec/pack.md)、[Host Service 1.0](spec/host.md) 和 [Host Discovery 1.0](spec/discovery.md) 独立实现兼容客户端。两条路径的最低验收都包括原字节导入／导出、每个 ID 的稳定 Origin、同 ID 高版本更新保留存档、全新接收者、恶意路径／归档拒绝及真实能力声明。MIT 源码授权不授予商标、官方包名、签名身份、独立游戏或宣传媒体。

[English](distribution.md)
