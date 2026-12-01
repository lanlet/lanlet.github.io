# 安全报告 / Security reporting

## 支持范围 / Scope

请报告本社区站点、构建工具、已发布官方制品或已记录交付路径中可能影响机密性、完整性或可用性的安全问题。普通缺陷、功能建议和文档修正请使用 GitHub Issues。

## 私下报告 / Report privately

不要在 Issue、Discussion、pull request、日志附件或截图中公开未修复漏洞、利用细节、凭证、邀请信息或个人数据。

当仓库启用 GitHub Private Vulnerability Reporting 时：

1. 打开仓库的 **Security** 页面。
2. 选择 **Report a vulnerability**。
3. 提供受影响版本或提交、环境、影响、最小复现、已做的去标识处理，以及可行的缓解建议。

如果该按钮不可见，表示当前没有可确认的公开私密报告入口。请不要改用公开 Issue 或 Discussion，也不要猜测邮箱；等待仓库所有者启用 Private Vulnerability Reporting 后再提交。紧急情况下，只使用你与所有者已经建立并验证过的私密联系渠道。

## 处理原则 / What to expect

维护者会先确认报告是否可读取，再评估范围并与产品团队进行最小必要的信息交接。时间表取决于严重度和产品团队确认；在修复和披露方案明确前，请保持报告私密。我们不会要求你上传与复现无关的个人数据或秘密。

Security claims about Android, desktop clients, or packs must identify the exact version, artifact SHA-256, and test environment. Community maintainers follow the evidence boundary and handoff process in [community/README.md](community/README.md); they do not directly change the product tracker.
