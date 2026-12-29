# 安全策略

## 报告漏洞

请不要公开开 issue。请通过本仓库 **Security → Report a vulnerability** 提交私密报告（GitHub Security Advisory），
或直接联系仓库所有者（GitHub 主页）。收到后会尽快确认并在修复后公开说明。

## 范围

本仓库是Stanford AI / ML / Agent 课程地图：公开课程页抓取 + 静态站（含双语）。重点关注：

- `scripts/` 构建 / 抓取 / 翻译脚本与工作流（`build.yml`、`bilibili.yml`、`i18n.yml`）
- 前端页面脚本的注入 / XSS
- 提交进仓库的凭据、Token 或个人信息泄露
- 依赖供应链与 GitHub Actions 工作流权限问题

不包含：课程内容与视频链接失效、第三方站点可用性（欢迎开 issue）。

## 已知设计

- 仓库不含任何密钥；只抓取公开课程页面，不登录、不采集用户数据。
- 站点为纯静态文件，无后端。
