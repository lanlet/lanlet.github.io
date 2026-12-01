# 把做好的小工具交给下一位朋友

给 Agent 一个具体用途。例如，两位球友共用一台手机记分，希望下次打开还能接着记，而转交给朋友的是一份可以从零开始的记分器。请它交付可运行的文件、校验值和试用记录。

## 准备工具

Agent 还应读取[可安装工作流源码](SKILL.md)。完整 Android、Windows 或 Linux 客户端的组合交付涉及独立的身份、签名和首次启动边界，见[中文整包组合说明](distribution.zh.md)；普通创作者通常只需交付 Function Package。

如果要修改 Lanlet 本身，运行 `git clone https://github.com/lanlet/lanlet.git` 克隆[公开产品源码](https://github.com/lanlet/lanlet)。该仓库 README 是恢复依赖、运行 Core 和 UI 测试，以及从中性源码树构建 Android、Windows、Linux 的准确入口。其中计数器是源码构建输入，不是官方游戏。派生版本对外发布前须替换官方应用身份、品牌和签名配置。

在[源文件清单](../catalog.json)按系统选 `linux-cli` 或 `windows-cli`，核对文件名和 SHA-256。从仓库开始时，请从[官方 GitHub Releases](https://github.com/lanlet/lanlet.github.io/releases)取得已发布文件；[线上发行清单](https://lanlet.org/catalog.json)还提供逐项核验的 releaseUrl。如果手里暂时没有 CLI，也能用标准 ZIP 打包[两文件示例](example.md)。在 `app` 目录运行 `python3 -m zipfile -c ../example.score-button-1.0.0.lanlet manifest.json index.html`，再用 `python3 -m zipfile -t ../example.score-button-1.0.0.lanlet` 检查 ZIP 可读性。较大作品要按原相对路径加入全部素材。Host 导入和设备行为仍需用所选 Lanlet 版本另行实测。内部演练的单独本机发行入口会明确标注。Linux x64 用 `sha256sum lanlet-linux-x64`，Windows x64 用 `Get-FileHash .\lanlet-windows-x64.exe -Algorithm SHA256`，与清单完整的 SHA-256 比对。先看清清单中的发行状态。

下面以 Linux 为例，在空目录将核对过的程序保存为 `lanlet`，运行 `chmod +x ./lanlet`。Windows PowerShell 使用本地磁盘目录，并将 `./lanlet` 换成 `.\lanlet-windows-x64.exe`。可以先复制[计分按钮示例](example.md)，它包含完整的 HTML 和清单。产品规范附有[快照许可文本](LICENSE.txt)。

## 从网页到可转交的文件

1. 把构建好的 HTML、脚本、样式、断网所需的全部资源及许可放入 `app/`。在根目录放入 `manifest.json`。自己的作品使用独立 ID，例如 `{"id":"friends.score","name":"球友记分器","version":"1.0.0","entry":"index.html"}`。
2. 打包、检查并安装，在独立数据目录启动 Host。参数 `--port 0` 会选一个空闲的目录端口。

   ```sh
   ./lanlet pack app friends.score-1.0.0.lanlet
   ./lanlet check friends.score-1.0.0.lanlet
   ./lanlet --data library-a install friends.score-1.0.0.lanlet
   ./lanlet --data library-a serve --port 0
   ```

3. 打开终端中的目录地址，再进入作品。完成一次实际操作，记录状态。保留本机连接、在浏览器阻断外部请求，再刷新检查结果。个人进度用 localStorage 或 IndexedDB。多人作品另外参考 [Host 接口](spec/host.md)，用两个浏览器会话验证加入、同步与重连。
4. 保持 ID 和存档键不变，提高版本到 `1.0.1`，做一处可见改动，重新打包、检查并安装到 `library-a`。回到原地址确认旧存档仍在。同一台电脑启动第二个同 ID 的 Host 前，先停止第一个。
5. 导出新版，核对原文件与导出件字节一致，再用新的数据目录和浏览器配置模拟下一位接收者。

   ```sh
   ./lanlet --data library-a export friends.score to-friend.lanlet
   ./lanlet check to-friend.lanlet
   cmp friends.score-1.0.1.lanlet to-friend.lanlet
   ./lanlet --data library-b install to-friend.lanlet
   ./lanlet --data library-b serve --port 0
   ```

6. 交付导出文件、ID、版本、SHA-256、素材及转发许可、网络条件和实测平台。Android 接收者安装好 Lanlet 后打开文件，确认导入即可。如果文件管理器没有显示 Lanlet，保存到手机，再从「我的应用」选取文件。个人进度留在各自设备上。传输渠道需要普通 ZIP 时，可把同一文件的扩展名改为 `.zip`。

[完整包规范](spec/pack.md) · [机器可读字段](manifest.schema.json) · [English](start.md)
