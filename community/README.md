# GitHub 社区运营 / Community operations

Lanlet 社区只使用 GitHub Discussions、Issues 和 pull requests，不运行外部论坛，也不增加现金服务。Discussions 承载问答、方法交流和产品反馈；Issues 承载可复现、可完成的工作；pull requests 承载经验证的仓库改动。

## 入口选择 / Choose the right channel

| 目标 | 使用位置 | 最少信息 |
| --- | --- | --- |
| 使用问答 | Discussions · Q&A | 目标、版本/页面、环境、已经尝试的步骤 |
| 创作方法交流 | Discussions · General（创作方法） | 想实现的结果、使用的官方规范/工具、可复现步骤 |
| 产品体验反馈 | Discussions · Ideas（反馈和建议） | 版本、环境、观察与期望；不要附敏感信息 |
| 可复现站点或资料缺陷 | Issues · Reproducible issue | 位置、步骤、实际/预期结果、环境 |
| 方法或证据需要修正 | Issues · Method/evidence | 来源、复验步骤、适用边界 |
| 安全问题 | GitHub Private Vulnerability Reporting | 按 [`SECURITY.md`](../SECURITY.md) 私下提交 |

这里不是软件目录、发布平台或推广频道。不接受第三方软件投稿、上架、展示、托管、文件或下载链接分发、测评、榜单、背书或推荐请求。第三方创作者自行选择自己的外部发布渠道；社区可以讨论不带推广和分发的创作方法。官方作品、官方例子和有权限的真实案例可以用于解释方法与验证主张。

## 初始化 GitHub Discussions

官方仓库使用 Q&A 回答使用问题，General 交流创作方法，Ideas 收集体验反馈和建议，Announcements 发布官方动态。相应类别的实际 slug 为 `q-a`、`general`、`ideas`、`announcements`；前三类使用仓库内同名表单。反馈可以先讨论，再转为可复现的 Issue。社区规则适用于所有类别。[GitHub 类别表单说明](https://docs.github.com/en/discussions/managing-discussions-for-your-community/creating-discussion-category-forms)

## 反馈到产品团队 / Product handoff

社区维护者与产品团队按以下步骤处理产品反馈：

1. 请报告者确认可共享范围；移除姓名、账号、精确设备标识、私有路径、局域网地址、令牌和无关日志。
2. 保留最小复现、受影响版本、制品 SHA-256、测试系统/设备和网络条件。
3. 社区维护者在社区侧跟踪接收、产品方确认、修复版本、复验和回告，不直接修改产品看板。
4. 未经证据支持，不把单一版本、设备或网络的结果推广为普遍结论。

模板位于 [`.github/`](../.github/)。协作和管理规则见 [`PARTICIPATION.md`](PARTICIPATION.md)。
