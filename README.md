# Lanlet 邻站

![Lanlet 邻站](public/brand/share-zh.png)

**数字生活，不止于互联网。** 身边的设备可以主持一局五子棋，自己做的软件可以像文件一样交给朋友。Lanlet Community 用真实作品帮助人们开始使用、动手创作，并通过自己选择的渠道分享。

**Digital life beyond the Internet.** A nearby device can host a game of Gomoku. An app you made can go to a friend as a file. Lanlet Community helps people try real apps, create their own and share them wherever they choose.

[愿景与使命 / Vision and mission](community/MISSION.md) · [中文官网](https://lanlet.org/) · [English](https://lanlet.org/en/)

## 从这里开始 / Start here

| 想做什么 / What would you like to do? | 从这里开始 / Start here |
| --- | --- |
| 和朋友试一个作品 / Try an app with a friend | [官方作品](https://lanlet.org/packages/) · [Official apps](https://lanlet.org/en/packages/) |
| 打开收到的文件 / Open a file someone sent you | [使用帮助](https://lanlet.org/docs/#open) · [Opening instructions](https://lanlet.org/en/docs/#open) |
| 备份或卸载 / Back up or uninstall | [按版本和设备查看清理步骤](https://lanlet.org/docs/#uninstall) · [Removal by version and device](https://lanlet.org/en/docs/#uninstall) |
| 交付已有网页 / Deliver a web app | [我的首次交付](https://lanlet.org/create/) · [My first delivery](https://lanlet.org/en/create/) · [Agent guide](public/kit/SKILL.md) · [Source and tests](https://lanlet.org/kit/get-kit.js) |
| 创作并分享 / Make and share your own app | [中文快速指南](public/kit/start.zh.md) · [English quick start](public/kit/start.md) · [计分器示例 / Score counter example](public/kit/example.md) |
| 下载官方软件 / Get official software | [下载](https://lanlet.org/download/) · [Downloads](https://lanlet.org/en/download/) · [GitHub Releases](https://github.com/lanlet/lanlet.github.io/releases) |
| 开发兼容实现 / Build a compatible implementation | [Product source](https://github.com/lanlet/lanlet) · [Package format](public/kit/spec/pack.md) · [Host service](public/kit/spec/host.md) · [Discovery](public/kit/spec/discovery.md) · [Agent guide index](public/llms.txt) |
| 分享经历或参与开发 / Share an experience or contribute | [中文社区](https://lanlet.org/community/) · [Community in English](https://lanlet.org/en/community/) · [参与约定 / Participation](community/PARTICIPATION.md) · [贡献指南 / Contributing](CONTRIBUTING.md) · [安全报告 / Private reports](SECURITY.md) |

## 本地运行 / Run locally

使用 Python 3.12+ 即可从本仓库构建官网。Build the site from this repository with Python 3.12+ and its standard library.

```sh
python3 tools/import-distribution.py --verify-metadata
python3 -m unittest discover -s tests -v
python3 tools/build_site.py
python3 -m http.server 19442 --bind 127.0.0.1 --directory dist
```

预览 / Preview — [中文](http://127.0.0.1:19442/) · [English](http://127.0.0.1:19442/en/)

Original website code, specifications and official developer examples are available under the [MIT License](LICENSE). The separately reviewed [product source](https://github.com/lanlet/lanlet) is also public under MIT. See the [licensing scope](LICENSING.md), [component notices](public/notices/) and [wordmark licenses](brand/licenses/) for exclusions and materials with their own terms.

网站原创代码、规范和官方开发示例采用 [MIT License](LICENSE)；经单独审阅的[产品源码](https://github.com/lanlet/lanlet)也已按 MIT 公开。品牌、独立游戏与第三方内容的边界见[许可范围](LICENSING.md)。

[创作验收 / Creator checks](public/kit/SKILL.md) · 在 Linux x64 从官网构建输出取得 get-kit.js，核验摘要后运行 `node get-kit.js`。进入 lanlet-kit，按指南准备依赖和浏览器，用 `bash /path/to/tests/creator-smoke.sh /path/to/verified-cli` 检查两版源码、存档、独立导入、原包导出、误夹带的运行资料和缺失文件。Use the verified 0.4.7 CLI. These extra browser checks run separately from the Python-only site build.
