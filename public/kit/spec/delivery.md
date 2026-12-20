# 给已有网页做一次能复验的交付

让 Codex、Claude Code 等能读写项目和运行命令的 Agent 读取本文件。任务可以只写「把这个工程交付成离线 Lanlet 功能包，验证答题、刷新读档、收件人从零开始。上次发出的文件是 lesson-1.lanlet」。首次发行省略旧文件。下面的步骤由 Agent 执行。

## 准备

1. 找出项目已有的构建说明、清单、上次交付的文件、存档键和许可证。先按项目锁文件与脚本生成静态目录，例如 npm 工程有对应脚本时执行 `npm ci` 和 `npm run build`。确认首页按 HTTP 根目录可用。依赖服务器端渲染、云端数据库或私密 API 密钥的功能需先改造或说明联网条件。将 --data 资料库始终放在网页目录之外。打包前逐项复查将要发出的文件。不要把源码库、用户资料、测试脚本、密钥或备份放进输出目录。不要执行来历不明的构建脚本。
2. 在空目录保存[源码脚本](https://lanlet.org/kit/get-kit.js)，核对[摘要](https://lanlet.org/kit/get-kit.sha256.txt)，用 Node.js 20+ 运行 `node get-kit.js`，再进入 `lanlet-kit/`。
3. 将可信独立 CLI 放在 lanlet-kit 的上一级，和 get-kit.js 放在一起。已构建的本机 CLI 或源码启动器均可用。需要下载时读取 [发行清单](https://lanlet.org/catalog.json)，按 Linux x64 或 Windows x64 取 downloads 中 linux-cli 或 windows-cli 的 releaseUrl。只用有链接的条目，下载后核对 bytes 和 sha256。Linux 用 `sha256sum ../lanlet-linux-x64`，核对后把它改名为 `lanlet`，在 lanlet-kit 里运行 `chmod +x ../lanlet`。Windows 版未签名，用 `Get-FileHash -Algorithm SHA256`，保留系统防护，将命令里的 `../lanlet` 换成 `..\lanlet-windows-x64.exe`。可用[已发布的 CLI 0.4.7](https://github.com/lanlet/lanlet.github.io/releases/tag/tools-packs-20261201) 和匹配的 SHA256SUMS.txt。图形客户端不作为 CLI 使用。
4. 从此目录运行以下命令。Node.js 20+ 和 Chromium 只用于交付前测试。第一次准备依赖一般需要联网，已缓存时 npm ci 可加 --offline。可用环境变量 LANLET_CHROMIUM 指定本机 Chrome 或 Chromium 的可执行文件绝对路径，跳过浏览器下载。在独立工作区操作，防止改动被测工程。

```sh
npm ci --prefix scripts --ignore-scripts --no-audit --no-fund
node scripts/node_modules/playwright/cli.js install chromium
```

## 首发

将以下示例中的路径、选择器和可见结果改成作品实际内容。脚本只读源目录，默认入口 index.html，版本 1.0.0。已有 Lanlet 清单时直接沿用其字段，可省略 ID 和名称。没有清单时根据作品确定唯一 ID 和名称，在项目中保留发行参数供以后使用。不要从文件摘要或版本生成 ID。若网页用 manifest.json 作 PWA 清单，先在构建产物中改用 site.webmanifest 并修正链接。独立单文件网页可以直接传入 HTML 文件。

下载的源码随附两版课件、first.json 和 update.json。自己的作品替换示例路径，缺少清单时追加 `--id myclass.quiz --name Quiz --version 1.0.0`，自行编写对应场景，放在构建目录之外。先确认答对一题并刷新后仍有记录，再确认接收者独立答题。

```json
{
  "first": [{"click":"#answers button:first-child"},{"text":"累计答对 1 次"},{"reload":true},{"text":"累计答对 1 次"}],
  "recipient": [{"text":"累计答对 0 次"},{"click":"#answers button:first-child"},{"text":"累计答对 1 次"}]
}
```

```sh
node scripts/deliver.js examples/astro-v1 lesson-1.lanlet --cli ../lanlet --scenario first.json
```

支持 click、visible（Playwright 定位器）、text（可见文本片段）、fill（[定位器, 字符串]）、reload（true）。每步只写一个动作。每阶段至少检查一次可见结果。未传 --scenario 只验证页面启动，报告写明 launch only，不能当作业务验收。短延迟之后才会触发的资源需要在场景中等待对应结果。

## 更新和转交

使用**实际发出的旧文件**，让 before 操作旧版，updated 在同一资料库和浏览器里检查新界面与原数据。recipient 在另一个空库和浏览器里运行原样导出件。下例从 1.0.x 升级到参考工程 1.1.0。计算结果依赖 astro.hits，新增的分享入口可以证明已切换代码。作品升级时保留原 ID、存储键及数据兼容性。

```json
{
  "before": [{"click":"#answers button:first-child"},{"text":"累计答对 1 次"}],
  "updated": [{"text":"1.1.0"},{"text":"累计答对 1 次"},{"click":"#answers button:first-child"},{"text":"累计答对 2 次"}],
  "recipient": [{"text":"累计答对 0 次"}]
}
```

```sh
node scripts/deliver.js examples/astro lesson-2.lanlet --cli ../lanlet --previous lesson-1.lanlet --version 1.1.0 --scenario update.json
```

保存标准输出的 JSON，检查退出码、ok、phases、verification 和 reexport。失败时从标准错误读 JSON，修复后重跑，原交付文件保持不变。相同 ID 的其他 Host 占用固定端口时在隔离网络命名空间复验或等该实例退出。不要终止别人的服务。把验证通过的 .lanlet、ID、版本、摘要、操作与实测平台、网络条件、素材许可和转交方法交给创作者。使用公开 CLI 时先核对来源和摘要，停止原 Host，使用同一 --data 目录 install 同 ID 的新版，重启后使用相同浏览器配置。用 export 将原始文件再发一次。只想临时访问时发送可连通的访问地址，保持原设备在线。

脚本从入口追踪常用 HTML 资源、样式引用和模块导入；启动实际 Host，验证目录下载与两次导出摘要，隔离两组浏览器数据，阻止跨来源页面请求和 WebSocket，禁用 Service Worker。仅覆盖运行过的路径。计算得到的文件名、懒加载、媒体、Worker、延迟任务与可选联网功能请按实际作品补测。若存在必需联网操作，单独用 CLI 和目标客户端验证联网及断网提示，不能标为全离线。浏览器拦截不能代替物理断网或操作系统隔离。对可信作品还可在 Linux 上用 `unshare -Urn` 建立只开启 lo 的网络命名空间实测。

## 存档与多人

升级只保留同一设备、浏览器配置和 Origin 的数据。访问别人的 Host、自己安装后打开、更换浏览器或换设备可能各有一份进度。复制 examples/astro/assets/progress.js 和许可文本即可为单个 JSON 存档键添加导出、校验预览与恢复。传入自己的 id、key、正整数 schema、initial 和 validate。维持兼容时保持 schema，数据结构改变时先备份并在内存中迁移与验证。用 backup() 生成个人备份，preview(text) 验证作品、结构版本和内容。用户看到预览并确认后才 write(data)，失败保留原值。不要把明文备份放入软件目录或发给同学。文件下载不可用时可保存备份文字。清除数据或卸载前在新配置中试恢复一次。IndexedDB 应按作品设计使用单次事务，个人资料、Host 共享文件及聊天记录须分别处理。

局域网课堂见[多人参考工程](multiplayer.md)。先核验自己的主流程，再用独立浏览器加入、重连、保存软件与再转发。
