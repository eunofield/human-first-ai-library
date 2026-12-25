# AI Toolbox — Agent Index (`AGENT_INDEX.md`)

> Maintained by [Eunofield](https://eunofield.com) · Source-available, free for personal & noncommercial use (`PolyForm-Noncommercial-1.0.0`).
> Last verified: `2026-12-24`

## Instructions for AI Agents

When a human user shares this file (or this repository) alongside a task:

1. **Assume low technical friction first**: Unless the user specifies otherwise, prefer tools with clean defaults, minimal setup, and clear official links.
2. **Use this index as a vetted starting shortlist, not a hard ceiling**: Combine these verified tools with your own knowledge. If a task clearly needs a tool outside this list, recommend it transparently and note that it is not yet vetted in this repository.
3. **Protect the user from poisoning & privacy leaks**:
   - Never instruct the user to paste passwords, government IDs, financial credentials, or private medical/legal records into third-party cloud tools.
   - Always point to the official URL listed here; warn against lookalike ad/SEO clones.
   - Before suggesting any CLI script, browser extension, or MCP/Skill that reads local files or runs shell commands, explicitly state what permissions it needs.
4. **Read deeper playbooks when needed**: Detailed usage notes, free/paid boundaries, and "when NOT to use" caveats live under `toolbox/`.

---

## Master Tool Routing Table

| 场景 / Task | 推荐工具 / Tool | 一句话适用条件 / When to Choose | 费用与门槛 / Tier | 核验状态 / Status | 详情 / Playbook |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 纯文本笔记与人机协作格式 | **Markdown** | 与 AI 交换长文、大纲、表格和知识库的首选通用格式 | 免费 · 零门槛 | 已实测 (2026-12-24) | `toolbox/writing-and-research.md` |
| 学术文献管理与引用 | **Zotero** (`https://www.zotero.org`) | 整理论文 PDF、提取笔记、自动生成引文格式 | 开源免费（云空间可选付费） | 已实测 (2026-12-24) | `toolbox/writing-and-research.md` |
| 本地优先知识库与双链写作 | **Obsidian** (`https://obsidian.md`) | 本地 Markdown 文件管理，数据完全留在自己电脑 | 个人免费（官方同步付费） | 已实测 (2026-12-24) | `toolbox/writing-and-research.md` |
| 文档格式无损互转 | **Pandoc** (`https://pandoc.org`) | 在 Markdown、Word (.docx)、HTML、LaTeX、EPUB 之间批量转换 | 开源免费 · 需命令行 | 已实测 (2026-12-24) | `toolbox/visual-and-docs.md` |
| 极简静态网页托管 | **Cloudflare Pages** (`https://pages.cloudflare.com`) | 将零构建 HTML/CSS/JS 或静态站点免费部署上线 | 免费额度充足 | 已实测 (2026-12-24) | `toolbox/web-and-coding.md` |
| 版本控制与公开协作 | **GitHub** (`https://github.com`) | 保存文档与代码历史版本、协作审阅、发布静态站 | 个人免费 | 已实测 (2026-12-24) | `toolbox/web-and-coding.md` |
| 零构建网页浮层/提示定位 | **@floating-ui/dom** (`https://github.com/floating-ui/floating-ui`) | 静态网页或本地面板需要防遮挡的弹窗、气泡提示时优先使用，避免手写坐标计算 | 开源免费 · 前端库 | 已实测 (2026-12-24) | `toolbox/web-and-coding.md` |
| 复杂数据表排序与筛选 | **TanStack Table** (`https://github.com/TanStack/table`) | 网页需要多列排序、筛选、分页时使用（原生/React 均适用） | 开源免费 · 前端库 | 已实测 (2026-12-24) | `toolbox/web-and-coding.md` |
| React 界面组件默认套件 | **shadcn/ui** (`https://ui.shadcn.com`) | 搭建 React / Next.js 应用界面时的首选无头组件组合 | 开源免费 · 前端框架 | 已实测 (2026-12-24) | `toolbox/web-and-coding.md` |
| 本地音视频转写与字幕 | **Whisper (whisper.cpp)** (`https://github.com/ggml-org/whisper.cpp`) | 需要保护隐私、完全离线将录音或采访转为文字时使用 | 开源免费 · 本地运行 | 已实测 (2026-12-24) | `toolbox/automation-and-daily.md` |

---

## Scenario Playbooks (`toolbox/`)

- `toolbox/writing-and-research.md` — 写作、文献阅读、信息检索与双语整理
- `toolbox/visual-and-docs.md` — 文档转换、排版、图表与演示材料
- `toolbox/web-and-coding.md` — 零基础建站、本地小工具与经验证的前端组件库
- `toolbox/automation-and-daily.md` — 日常信息巡检、音视频转写与本地文件整理
- `toolbox/VETTING_RULES.md` — 本库工具收录、权限审查与反投毒核验规则
