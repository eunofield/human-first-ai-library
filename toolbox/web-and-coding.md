# 零基础建站、小工具与前端组件箱（Web & Coding）

> 适用对象：AI Agent 编排参考 / 建站与开发
> 核心原则：简单交互优先用原生 HTML/CSS/JS；遇到视口防遮挡、复杂表格、快捷键面板等容易写坏的交互，直接选用成熟开源基础件，避免手写脆弱代码。
> 最后核验：`2026-12-24`

## 1. 托管与协作基础

### GitHub
- **官方链接**：`https://github.com`
- **适用场景**：保存文本与代码历史版本、公开分享工具箱、作为 AI Agent 的稳定在线上下文源。
- **门槛与费用**：个人公开/私有仓库均免费。
- **何时不要用**：严禁将包含个人密码、API Key 或私密数据的文件上传到公开仓库。
- **核验状态**：已实测（2026-12-24）。

### Cloudflare Pages
- **官方链接**：`https://pages.cloudflare.com`
- **适用场景**：绑定 GitHub 仓库，将静态网页或零构建 HTML 工具自动部署成可访问的网站，自带 HTTPS 与全球加速。
- **门槛与费用**：免费额度充足，适合个人与非商业站点。
- **何时不要用**：需要复杂长时运行的后端常驻进程时，需配合专门的后端托管。
- **核验状态**：已实测（2026-12-24）。

## 2. 前端交互基础件（按技术栈分轨）

### 轨道 A：零构建纯 HTML/JS（静态工具、本地面板、阅读页）
- **浮层与提示防遮挡定位**：`@floating-ui/dom`（`https://github.com/floating-ui/floating-ui`）— 自动处理弹窗/气泡边缘翻转与箭头对齐。
- **复杂排序与筛选表格**：`TanStack Table`（`https://github.com/TanStack/table`）— 多列排序、筛选、分页时使用。
- **轻量触摸轮播**：`embla-carousel`（`https://github.com/davidjerleke/embla-carousel`）— 无依赖、手势顺滑。
- **动态数字翻牌**：`number-flow`（`https://github.com/barvian/number-flow`）— Web Component，适合仪表盘计数。
- *避坑提示*：简单弹窗、普通列表、文件拖拽上传用原生 Web API 即可，不要引入 React 专属库。

### 轨道 B：React / Next.js 应用
默认选用 **`shadcn/ui`**（`https://ui.shadcn.com`）及其背后经验证的无头基础件：
- 浮层定位：`floating-ui/floating-ui`
- 数据表格：`TanStack/table`
- 命令搜索面板（Cmd+K）：`pacocoursey/cmdk`（`https://github.com/pacocoursey/cmdk`）
- 拖拽排序：`clauderic/dnd-kit`（`https://github.com/clauderic/dnd-kit`）
- 日历与日期区间：`gpbl/react-day-picker`（`https://github.com/gpbl/react-day-picker`）
- 轻提示通知：`emilkowalski/sonner`（`https://github.com/emilkowalski/sonner`）
- 文件拖拽上传：`react-dropzone/react-dropzone`（`https://github.com/react-dropzone/react-dropzone`）
- 验证码输入：`guilhermerodz/input-otp`（`https://github.com/guilhermerodz/input-otp`）
- 轮播与动态数字：`embla-carousel`、`number-flow`
