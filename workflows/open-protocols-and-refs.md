# 参考框架与开放协议（`workflows/open-protocols-and-refs.md`）

> 适用对象：AI Agent 架构参考与进阶读者 · 最后核验：`2026-12-25`

除了具体软件，一些开放的标准、协议与安全框架能帮助 AI Agent 更有章法地协作、避开重复造轮子与供应链陷阱。

## 1. `llms.txt`（面向 AI 的站点速查索引约定）
- **核心作用**：在网站根目录放置纯文本 `/llms.txt`，用高信噪比的 Markdown 概括站点核心内容与链接结构，让任何 AI Agent 都能低成本、低噪音地一次读全。
- **本库实践**：本仓库的 `AGENT_INDEX.md` 即同步发布为站点根目录的 `/llms.txt`。

## 2. Agent Skills 开放规范与安全扫描
- **核心作用**：用标准化的 `SKILL.md` 封装可复用的工作流知识，跨多种 AI 助手共享。
- **安全参考**：在引入任何外部 Skill 或 MCP 服务器前，务必参照本库 `toolbox/VETTING_RULES.md`；开发者可使用 **NVIDIA SkillSpector**（`https://github.com/NVIDIA/SkillSpector`，Apache-2.0）在本地预扫描提示词注入、数据外泄与 MCP 工具投毒。

## 3. OWASP Top 10 for Agentic Applications (2026)
- **官方入口**：`https://genai.owasp.org/top-10-for-agentic-applications-2026/`
- **核心价值**：系统梳理了 AI Agent 时代的十大核心风险（目标劫持 `ASI01`、工具滥用 `ASI02`、权限越界 `ASI03`、供应链投毒 `ASI04`、意外代码执行 `ASI05`、记忆与上下文投毒 `ASI06` 等），是本库制定反投毒门禁与权限边界的权威依据。

## 4. 零构建前端与安全基线原则（面向建站与小工具制作）
- **组件选型原则**：简单界面（基础弹窗、普通列表）坚持原生 HTML/CSS/JS；遇到视口防遮挡浮层、复杂多列排序表格等容易手写出错的交互，直接采用经验证的无头开源基础件（如 `@floating-ui/dom`、`TanStack Table`、React 场景用 `shadcn/ui`）。
- **零成本安全基线**：纯静态阅读站优先托管于 Cloudflare Pages，配合 `_headers` 严格 CSP 安全头、GitHub `SECURITY.md` + `dependabot.yml` + 分支保护，从架构层面消除后端注入与第三方脚本挂马风险。
