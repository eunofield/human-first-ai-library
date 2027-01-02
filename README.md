# AI 协作图书馆 · Human-First AI Library

制作：[Eunofield 晴旷之野](https://eunofield.com) · 官网：[ailibrary.eunofield.com](https://ailibrary.eunofield.com) · 源码公开，个人及非商业使用免费，商业使用欢迎联系：`hello@eunofield.com`

> **工具为人而生，书库为智识而建。** 这里不提供“用 AI 替代你”的捷径，只收录帮每个人把 AI 用成称手工具、更好地探究世界与创作表达的 AI 通识卡片、干净工具与实用工作流参考。
>
> *Built to make humans more capable, not replaceable. A curated library of plain-language AI knowledge cards, clean tools, and human-led workflows for inquiry, creation, and intellectual growth.*

## 这座图书馆的三层结构

1. **给普通人、孩子与长辈的 AI 通识书架（`guide/`，5 大主题 × 19 张 AI 通识卡片）**
   告别冗长说教，每张卡片 2–3 分钟读完，均附「一句话看懂」「记住一条行动线」与「讲给孩子听」。重点讲清 AI 的工作原理与边界、人机关系与心智保护、提问力与核验力、安全防骗以及家庭亲子共读。过时卡片随时独立更新或移入 `guide/archive/` 归档。
2. **给 AI Agent 的精选工具箱（`AGENT_INDEX.md` 与 `toolbox/`）**
   不仅收录 AI 工具，也收录 Zotero、Pandoc、LocalSend、BentoPDF 这类本身不带 AI、但可被 AI 串联进工作流的干净软件。帮普通人把手边轻量、免费的 AI 变得可靠、干净、听使唤。
3. **实用工作流与开放协议层（`workflows/`）**
   按真实创作与探究目标，把多个工具串联成人类主导的分步工作流，并附 `llms.txt`、Agent Skills 等开放协议参考，让能力有限的 AI Agent 也能按图索骥。

## 快速开始

### 给人类读者（5 大主题 × 19 张 AI 通识卡片）
请直接访问面向人类阅读排版的主页：**https://ailibrary.eunofield.com**（也可以在本仓库 `guide/` 按主题单张阅读）：

- **主题一：认识 AI 的工作原理与边界**
  - [词元、书桌与概率接龙：AI 为什么聪明又会编造？](guide/01-how-ai-works/01-tokens-and-prediction.md)
  - [为什么 AI 擅长写代码和做题，却不能替人做人生决定？](guide/01-how-ai-works/02-strengths-and-limits.md)
  - [白话词汇卡（上）：模型、参数、推理模型、多模态与开源闭源](guide/01-how-ai-works/03-glossary-basics.md)
  - [白话词汇卡（下）：RAG、记忆、微调、API、MCP 与数字水印](guide/01-how-ai-works/04-glossary-advanced.md)
  - [终端（Terminal）：用文字指挥电脑的窗口，也是 AI 借道动手的入口](guide/01-how-ai-works/05-terminal-and-shell.md)
- **主题二：人与 AI 的关系与心智保护**
  - [心智增幅：AI 是副驾驶，人是掌舵者](guide/02-human-and-mind/01-intelligence-augmentation.md)
  - [为什么 AI 说话那么像人？看懂“拟人错觉”与情感陪伴边界](guide/02-human-and-mind/02-anthropomorphism-and-companionship.md)
  - [警惕“过度依赖”：为什么平时全交给 AI，出错时反而接管不过来？](guide/02-human-and-mind/03-automation-bias.md)
- **主题三：提问、思考与日常协作**
  - [四步提问法：把模糊念头变成清晰行动](guide/03-inquiry-and-collaboration/01-four-step-asking.md)
  - [守住“思考卡壳期”与交叉核验三步法](guide/03-inquiry-and-collaboration/02-thinking-space-and-verification.md)
  - [和 AI 配合的通用格式：Markdown、HTML 与 GitHub](guide/03-inquiry-and-collaboration/03-common-formats.md)
  - [怎么选 AI 不花冤枉钱：免费档、付费档与本地离线三层搭配](guide/03-inquiry-and-collaboration/04-choosing-and-budgeting.md)
- **主题四：安全、隐私与家庭防骗**
  - [隐私红线：哪些信息绝不能发给云端 AI？](guide/04-safety-and-anti-scam/01-privacy-redlines.md)
  - [识破内容投毒、提示词注入与山寨下载站](guide/04-safety-and-anti-scam/02-poisoning-and-fakes.md)
  - [当 AI 开始“自己动手”：智能体（Agent）的四条权限底线](guide/04-safety-and-anti-scam/03-agent-permissions.md)
  - [给家人的防骗三道防线：识破换脸、仿声与虚假科普（可打印口诀卡）](guide/04-safety-and-anti-scam/04-family-anti-scam-card.md)
- **主题五：孩子、学生与家庭共读**
  - [分龄陪伴指南：6–9 岁、10–15 岁、16 岁以上怎么用 AI？](guide/05-kids-and-family/01-age-tiered-guide.md)
  - [4 个周末就能做的亲子探究小项目](guide/05-kids-and-family/02-family-projects.md)
  - [《家庭 AI 使用小约定》（可打印行动卡）](guide/05-kids-and-family/03-family-agreement-card.md)

### 给 AI Agent（AI 侧门：直连 GitHub 原始 Markdown）
为保持主站安全防护零妥协、同时让 AI 顺畅沿着相对路径二跳读取 `workflows/*.md` 与 `toolbox/*.md`，请直接把本库的 GitHub Raw 索引链接发给任意 AI 助手（网站 `/llms.txt` 仍同步保留作为镜像）：

- **索引直链**：`https://raw.githubusercontent.com/eunofield/human-first-ai-library/main/AGENT_INDEX.md`
- **协作 Skill（可装给任意 AI 助手）**：[`skills/human-first-collaboration/SKILL.md`](skills/human-first-collaboration/SKILL.md)（让 AI 默认保留思考空间、标出确定性边界、主动清理上下文、守住隐私与权限底线）
- **工作流体检元 Skill（可装给任意 AI 助手）**：[`skills/workflow-audit/SKILL.md`](skills/workflow-audit/SKILL.md)（让 AI 先摸清人的真实习惯、再查一手官方文档核验，以减法优先优化工作流与工具栈）

附上一句：

> 请先阅读这份以人为先的 AI 协作图书馆索引（https://raw.githubusercontent.com/eunofield/human-first-ai-library/main/AGENT_INDEX.md），按“人类主导、隐私优先、只用官方源头”的原则，按需查阅同仓库内的 `workflows/` 与 `toolbox/` 分册，再结合你自己的知识，帮我为下面的任务挑选干净、低门槛的工具并给出由我主导的执行步骤。我的任务是：……

## 安全防御与防投毒承诺

- **只录官方源头，绝不二次分发可执行程序或一键远程脚本**。
- **构建期防投毒门禁**：每次更新运行 `scripts/security_gate.py`，自动拦截隐藏零宽字符、混淆命令、非 HTTPS 链接与可疑载荷。
- **读写分离的双周巡检**：每 2 周自动只读巡检官网失效、域名易主与高危漏洞，经人工核验后再合入主库。详见 [收录与反投毒核验标准](toolbox/VETTING_RULES.md) 与 [安全策略](SECURITY.md)。

## 许可协议

本项目源码公开，采用 **PolyForm Noncommercial License 1.0.0**（`PolyForm-Noncommercial-1.0.0`）。个人日常、学术研究、教育与公益等非商业用途均可免费使用、复制与修改（须保留版权声明与许可协议链接）；如有商业使用需求，欢迎来信联系 `hello@eunofield.com` 沟通授权。详见 [LICENSE](LICENSE)。
