# Lanlet 邻站

![Lanlet 邻站](public/brand/share-zh.png)

Lanlet 让网页作品成为一份可以运行、保存和转交的文件。这里维护中英文官网与开放的功能包规范。官方软件通过 GitHub Releases 或客户端预装交付，第三方创作者自行选择分享渠道。

Lanlet lets people run and pass on self-contained web apps. This repository builds the bilingual website and carries the pack, host and discovery specifications. The site runs independently of the clients.

## 从这里开始 / Start here

- **体验官方作品 / Play Pig Wash** — [《冲洗小猪》玩家页](https://lanlet.github.io/works/pig-wash/) · [Pig Wash in English](https://lanlet.github.io/en/works/pig-wash/)。查看玩法、实录和获取说明。公开下载状态以[发行清单](public/catalog.json)为准。
- **创作自己的作品** — [中文快速指南](public/kit/start.zh.md) · [English quick start](public/kit/start.md) · [可复制的源码示例](public/kit/example.md)。
- **开发兼容客户端或节点** — [Function Package 1.0](public/kit/spec/pack.md) · [Host Service 1.0](public/kit/spec/host.md) · [Host Discovery 1.0](public/kit/spec/discovery.md)。[Agent 入口索引](public/llms.txt)列出规范和验证方法。形如 /en/agent/ 的页面路径在构建后可浏览。
- **交流或参与开发** — 在本仓库的 Discussions 交流用法，在 Issues 报告可公开复现的问题。请先阅读[贡献指南](CONTRIBUTING.md)和[社区规则](community/PARTICIPATION.md)。安全问题使用[私密报告方式](SECURITY.md)。

## 本地运行 / Run locally

Python 3.12+，构建只使用标准库。无需账号、产品源码或发行物。

```sh
python3 tools/import-distribution.py --verify-metadata
python3 -m unittest discover -s tests -v
python3 tools/build_site.py
python3 -m http.server 19442 --bind 127.0.0.1 --directory dist
```

打开 http://127.0.0.1:19442/ 或 http://127.0.0.1:19442/en/ 。推送到公开仓库的默认分支后，Pages 工作流构建静态站点。发行仓库和标签由维护者在有正式可用文件时配置。

Original website code, specifications and official developer examples are available under the [MIT License](LICENSE). Product-source availability still follows the corresponding, separately authorized product release. See the [licensing scope](LICENSING.md), [component notices](public/notices/) and [wordmark licenses](brand/licenses/) for exclusions and materials with their own terms.

网站原创代码、规范和官方开发示例采用 [MIT License](LICENSE)。产品源码仍须由产品团队单独确定并授权公开清单；品牌、独立游戏与第三方内容的边界见[许可范围](LICENSING.md)。
