# 参与 Lanlet 社区 / Contributing

感谢你帮助改进 Lanlet 的官网、规范、创作方法和官方案例。仓库只维护社区站点与经核验的官方资料；产品实现和产品看板由产品团队维护。

## 可以贡献什么 / What belongs here

- 修正中英文官网、规范或创作指南，并保持两种语言的访客路径一致。
- 提交可复现的使用问题、创作方法改进或已获授权的官方案例证据。
- 根据 [community/README.md](community/README.md) 整理最小化、去标识的产品反馈，供维护者转交产品团队。
- 改进静态构建、可访问性和本地复验。

This repository does **not** accept third-party software publishing, package submissions, listings, showcases, hosting, file/link distribution, reviews, rankings, or recommendations. Please do not use Issues, Discussions, or pull requests to promote or distribute third-party work. Official examples and documented creation methods are welcome when their origin and permission are clear.

## 开始前 / Before you start

1. 用 GitHub Discussions 提问或讨论方法；用 GitHub Issues 提交可复现缺陷与具体改进。
2. 不要公开安全漏洞、凭证、邀请信息、精确设备标识、私有路径或含个人信息的日志。安全问题请按 [`SECURITY.md`](SECURITY.md) 私下报告。
3. 对产品行为的陈述要附版本、SHA-256（如涉及制品）、测试设备/系统、网络条件和最小复现步骤。不要把一个版本的结果外推到另一个版本。
4. 若提交案例、截图、日志或引用，确认你有权公开，并在提交前去除身份信息和秘密。

## 本地验证 / Local verification

需要 Python 3.12 或更高版本，不需要联网或产品仓库：

```sh
python3 tools/import-distribution.py --verify-metadata
python3 tools/build_site.py
python3 -m unittest discover -s tests -v
```

如果改动公开页面，请从干净构建完整走一遍中文和英文路径。涉及 Android、桌面端或 pack 的主张，须同时记录版本、制品摘要和测试环境。

## Pull request 要求 / Pull request checklist

- 保持改动聚焦，并说明访客会看到什么变化。
- 链接相关 Issue 或 Discussion；没有也可以提交小型、明确的修正。
- 列出实际运行的验证命令和结果，不要勾选未执行的检查。
- 标明新媒体、文本和样例的来源及公开许可。
- 不提交二进制发行物；官方软件只通过所有者授权的 GitHub Releases 或客户端预装交付。

## 许可 / Licensing

本仓库的原创代码、规范、Agent Skill 和官方开发示例按 [MIT License](LICENSE) 授权。提交前说明原创内容的权利人和来源，并保留第三方声明。品牌、宣传媒体、独立游戏、字体、SDK 和依赖不因此变为 MIT；完整边界见 [LICENSING.md](LICENSING.md)。产品源码须由产品团队另行确定并授权公开文件清单。

参与协作请遵守[社区规则](community/PARTICIPATION.md)。
