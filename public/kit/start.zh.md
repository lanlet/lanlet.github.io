# 把做好的小工具交给下一位朋友

两位球友可以共用一台手机记分。把记分器发给另一组朋友，他们就能从零开始记自己的比赛。你可以用 HTML 和 JavaScript 自己写，也可以把需求告诉 AI。先从这个[两文件示例](example.md)取到页面和清单。

## 已有网页，交给 Agent 验收

把工程、以前发出的文件（首次发行可省略）和希望验证的一项操作交给 Codex 或 Claude Code。可以直接说「阅读 https://lanlet.org/kit/SKILL.md ，把现有课件做成可离线交付的 Lanlet 包。答题后关掉再开，升级后还能看到原答案。另一位用户可以自己答题并转发。给我文件、摘要和测试结果。」

Agent 可按[源文件索引](https://lanlet.org/kit/creator-files.json)相对索引地址取 path，校验 SHA-256 后在独立目录按 file 保存。另保留[许可](LICENSE.txt)。[自动交付步骤](spec/delivery.md)含场景示例和恢复方法，[多人课堂](spec/multiplayer.md)演示同一热点下加入、重连和保存完整软件。首次准备 CLI、Node 依赖与浏览器一般需要联网。接收者只需兼容客户端。下载页若没有合适的图形版，可用已发布的桌面 CLI 运行。不要把内部测试版当作公开下载。

可直接[下载包含源码的脚本](https://lanlet.org/kit/get-kit.js)，核对[摘要](https://lanlet.org/kit/get-kit.sha256.txt)，在空目录用 Node.js 20+ 运行 `node get-kit.js`。进入 `lanlet-kit/`，`examples/score` 是静态计分器，`examples/astro-v1` 和 `examples/astro` 是两版课件。用下方命令把 app 替换成对应目录，按清单替换 ID 和版本。改编时请另选 ID 并保留许可。

## 准备工具

打开[线上发行清单](https://lanlet.org/catalog.json)，按系统选 `linux-cli`（Linux x64）或 `windows-cli`（Windows x64）。已发布文件的 releaseUrl 指向获授权的下载地址。也可以按[源文件清单](https://github.com/lanlet/lanlet.github.io/blob/main/public/catalog.json)中的文件名到[官方 GitHub Releases](https://github.com/lanlet/lanlet.github.io/releases)获取。

运行前核对完整的 SHA-256。Linux 使用 `sha256sum lanlet-linux-x64`，在新的工作目录中把核验后的程序保存为 `lanlet`，运行 `chmod +x ./lanlet`。Windows 在 PowerShell 中使用 `Get-FileHash .\lanlet-windows-x64.exe -Algorithm SHA256`。以下命令以 Linux 为例，Windows 可将 `./lanlet` 换成 `.\lanlet-windows-x64.exe`，比较文件时用 `Get-FileHash` 比对摘要。

没有 CLI 时也能用 Python 打包两文件示例。在 `app/` 目录运行 `python3 -m zipfile -c ../example.score-button-1.0.0.lanlet manifest.json index.html`，再运行 `python3 -m zipfile -t ../example.score-button-1.0.0.lanlet` 检查 ZIP 可读性。如有其他素材，保留原相对路径一并加入。导入和使用效果请用目标版本的 Lanlet 实测。

## 从网页到可转交的文件

1. 把构建好的 HTML、脚本、样式、断网所需的全部资源及许可放入 `app/`。在根目录放入 `manifest.json`。自己的作品使用独立 ID。直接使用两文件示例时，下文命令中的 ID 请换成示例的 `example.score-button`。以下演示使用 `{"id":"friends.score","name":"球友记分器","version":"1.0.0","entry":"index.html"}`。
2. 打包、检查并安装，在独立数据目录启动 Host。参数 `--port 0` 会选一个空闲的目录端口。

   ```sh
   ./lanlet pack app friends.score-1.0.0.lanlet
   ./lanlet check friends.score-1.0.0.lanlet
   ./lanlet --data library-a install friends.score-1.0.0.lanlet
   ./lanlet --data library-a serve --port 0
   ```

3. 打开终端中的目录地址，再进入作品。完成一次实际操作，记录状态。保留本机连接、在浏览器阻断外部请求，再刷新检查结果。个人进度用 localStorage 或 IndexedDB。多人使用时，一台设备可以主持，另一台通过能互通的本地网络加入。共享文件或使用 WebSocket 前请查阅 [Host 接口](spec/host.md)，用两个浏览器会话验证加入、同步与重连。
4. 用 Ctrl+C 停止原 Host。保持 ID 和存档键不变，提高版本到 `1.0.1`，做一处可见改动，用新文件名重新打包、检查并安装到 `library-a`，重新运行 serve。回到原作品地址确认旧存档仍在。同一台电脑启动第二个同 ID 的 Host 前，先停止第一个。
5. 停止原 Host，导出新版，核对原文件与导出件字节一致，再用新的数据目录和浏览器配置模拟下一位接收者。

   ```sh
   ./lanlet --data library-a export friends.score to-friend.lanlet
   ./lanlet check to-friend.lanlet
   cmp friends.score-1.0.1.lanlet to-friend.lanlet
   ./lanlet --data library-b install to-friend.lanlet
   ./lanlet --data library-b serve --port 0
   ```

6. 可以把导出的文件直接交给朋友，也可以通过自己的网站、GitHub 或其他渠道发行。你为自己的作品决定使用条款及是否收费。随文件附上 ID、版本、SHA-256、素材及转发许可、网络条件和实测平台。已有兼容 Android 客户端的接收者打开文件，确认导入即可。如果文件管理器没有显示 Lanlet，保存到手机，再从已安装客户端的导入入口选取文件。个人进度留在各自设备上。传输渠道需要普通 ZIP 时，可把同一文件的扩展名改为 `.zip`。

## 给开发者与 Agent

Agent 可以按[功能包交付工作流](SKILL.md)操作。独立开发兼容实现可从[完整交付说明](distribution.zh.md)找到包、Host 与发现协议。若要修改客户端本身，运行 `git clone https://github.com/lanlet/lanlet.git` 克隆[产品源码](https://github.com/lanlet/lanlet)，按仓库 README 构建 Android、Windows 或 Linux 版本。发行派生版本时请使用自己的应用身份、品牌与签名配置。

[规范许可](LICENSE.txt) · [完整包规范](spec/pack.md) · [机器可读字段](manifest.schema.json) · [English](start.md)
