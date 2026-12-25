# AI 协作图书馆 · Human-First AI Library

制作：[Eunofield（晴旷之野）](https://eunofield.com) · 源码公开，个人与非商业免费（严禁有偿倒卖） · 商业授权联系：`hello@eunofield.com`

> **工具为人而生，书库为智识而建。** 这里不提供“用 AI 替代你”的捷径，只收录帮每个人把 AI 用成称手工具、更好地探究世界与创作表达的通识读本、干净工具与工作流参考。
>
> *Built to make humans more capable, not replaceable. A curated library of plain-language guides, clean tools, and human-led workflows for inquiry, creation, and intellectual growth.*

## 这座图书馆的三层结构

1. **给普通人、孩子与长辈的通识书架（`guide/`）**
   不教转瞬即逝的提示词套路，重点讲清 AI 的工作原理、人机协作格式、判断力与提问力、人与 AI 的边界，以及隐私安全与防换脸仿声诈骗。每篇标注修订日期，过时认知及时移入 `guide/archive/` 归档。
2. **给 AI Agent 的精选工具库（`AGENT_INDEX.md` 与 `toolbox/`）**
   不仅收录 AI 工具，也收录 Zotero、Pandoc、LocalSend、BentoPDF 这类本身不带 AI、但可被 AI 串联进工作流的干净软件。帮普通人把手边轻量、免费的 AI 变得可靠、干净、听使喚。
3. **工具组装与参考框架层（`workflows/`）**
   按真实创作与探究目标，把多个工具串联成人类主导的端到端工作流配方，并收录 `llms.txt`、Agent Skills 等开放协议参考，让能力有限的 AI Agent 也能按图索骥。

## 快速开始

### 给人类读者（零技术背景 / 亲子共读 / 家庭防骗）
请直接访问面向人类阅读排版的主页：**https://ailibrary.eunofield.com**（也可以在本仓库 `guide/` 书架按需阅读）：
- [01. AI 是怎么工作的](guide/01-how-ai-works.md)
- [02. 和 AI 协作的常用工具与文件格式](guide/02-collaboration-basics.md)
- [03. 人与 AI 的关系与价值取向](guide/03-human-and-ai.md)
- [04. AI 安全、防投毒与隐私底线](guide/04-safety-and-privacy.md)
- [05. 给家人的 AI 防骗手册：识别换脸、仿声与虚假信息](guide/05-elders-and-anti-scam.md)
- [06. 提问力与判断力：把模糊念头变成清晰行动](guide/06-how-to-ask-and-think.md)

### 给 AI Agent（AI 侧门：直连 GitHub 原始 Markdown）
为保持主站安全防护零妥协、同时让 AI 顺畅沿着相对路径二跳读取 `workflows/*.md` 与 `toolbox/*.md`，请直接把本库的 GitHub Raw 索引链接发给任意 AI 助手（网站 `/llms.txt` 仍同步保留作为镜像）：

- **索引直链**：`https://raw.githubusercontent.com/eunofield/human-first-ai-library/main/AGENT_INDEX.md`

附上一句：

> 请先阅读这份以人为先的 AI 协作图书馆索引（https://raw.githubusercontent.com/eunofield/human-first-ai-library/main/AGENT_INDEX.md），按“人类主导、隐私优先、只用官方源头”的原则，按需查阅同仓库内的 `workflows/` 与 `toolbox/` 分册，再结合你自己的知识，帮我为下面的任务挑选干净、低门槛的工具并给出由我主导的执行步骤。我的任务是：……

## 安全防御与防投毒承诺

- **只录官方源头，绝不二次分发可执行程序或一键远程脚本**。
- **构建期防投毒门禁**：每次更新运行 `scripts/security_gate.py`，自动拦截隐藏零宽字符、混淆命令、非 HTTPS 链接与可疑载荷。
- **读写分离的双周巡检**：每 2 周自动只读巡检官网失效、域名易主与高危漏洞，经人工核验后再合入主库。详见 [收录与反投毒核验标准](toolbox/VETTING_RULES.md) 与 [安全策略](SECURITY.md)。

## 许可协议

本项目采用 **PolyForm Noncommercial License 1.0.0**（源码公开 · 个人与非商业免费）。个人学习、学术研究、教育及公益使用均免费；未经书面授权禁止任何商业用途与有偿倒卖。详见 [LICENSE](LICENSE)。
