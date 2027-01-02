(function () {
  "use strict";

  var AGENT_RAW_URL = "https://raw.githubusercontent.com/eunofield/human-first-ai-library/main/AGENT_INDEX.md";
  var LIBRARY_INDEX = [{"type": "AI 通识 · 认识原理", "title": "词元、书桌与概率接龙：AI 为什么聪明又会编造？", "desc": "用三个直观比喻看懂大语言模型的脾气，知道什么时候必须核对事实。", "href": "guide/01-how-ai-works/01-tokens-and-prediction.html", "q": "词元、书桌与概率接龙：ai 为什么聪明又会编造？ 用三个直观比喻看懂大语言模型的脾气，知道什么时候必须核对事实。 主题一：认识 ai 的工作原理与边界 认识原理"}, {"type": "AI 通识 · 认识原理", "title": "为什么 AI 擅长写代码和做题，却不能替人做人生决定？", "desc": "凡是有“自动批改器”的任务 AI 进步飞快；开放生活取舍仍须由人拍板。", "href": "guide/01-how-ai-works/02-strengths-and-limits.html", "q": "为什么 ai 擅长写代码和做题，却不能替人做人生决定？ 凡是有“自动批改器”的任务 ai 进步飞快；开放生活取舍仍须由人拍板。 主题一：认识 ai 的工作原理与边界 认识原理"}, {"type": "AI 通识 · 认识原理", "title": "白话词汇卡（上）：模型、参数、推理模型、多模态与开源闭源", "desc": "2 分钟读懂新闻与软件设置里最常出现的 6 个基础词。", "href": "guide/01-how-ai-works/03-glossary-basics.html", "q": "白话词汇卡（上）：模型、参数、推理模型、多模态与开源闭源 2 分钟读懂新闻与软件设置里最常出现的 6 个基础词。 主题一：认识 ai 的工作原理与边界 认识原理"}, {"type": "AI 通识 · 认识原理", "title": "白话词汇卡（下）：RAG、记忆、微调、API、MCP 与数字水印", "desc": "看清 AI 怎么查资料、连软件，以及数字水印能防什么、防不了什么。", "href": "guide/01-how-ai-works/04-glossary-advanced.html", "q": "白话词汇卡（下）：rag、记忆、微调、api、mcp 与数字水印 看清 ai 怎么查资料、连软件，以及数字水印能防什么、防不了什么。 主题一：认识 ai 的工作原理与边界 认识原理"}, {"type": "AI 通识 · 认识原理", "title": "终端（Terminal）：用文字指挥电脑的窗口，也是 AI 借道动手的入口", "desc": "分清本机终端、云端沙箱与 SSH，看懂终端在电脑与 AI 协作中的位置，以及何时须由人亲手接管。", "href": "guide/01-how-ai-works/05-terminal-and-shell.html", "q": "终端（terminal）：用文字指挥电脑的窗口，也是 ai 借道动手的入口 分清本机终端、云端沙箱与 ssh，看懂终端在电脑与 ai 协作中的位置，以及何时须由人亲手接管。 主题一：认识 ai 的工作原理与边界 认识原理"}, {"type": "AI 通识 · 心智保护", "title": "心智增幅：AI 是副驾驶，人是掌舵者", "desc": "把机械重复交给工具，把思考方向、审美判断和最终责任留在自己手里。", "href": "guide/02-human-and-mind/01-intelligence-augmentation.html", "q": "心智增幅：ai 是副驾驶，人是掌舵者 把机械重复交给工具，把思考方向、审美判断和最终责任留在自己手里。 主题二：人与 ai 的关系与心智保护 心智保护"}, {"type": "AI 通识 · 心智保护", "title": "为什么 AI 说话那么像人？看懂“拟人错觉”与情感陪伴边界", "desc": "从 ELIZA 效应到大模型角色扮演，分清聊天解闷与真实可靠的人际承诺。", "href": "guide/02-human-and-mind/02-anthropomorphism-and-companionship.html", "q": "为什么 ai 说话那么像人？看懂“拟人错觉”与情感陪伴边界 从 eliza 效应到大模型角色扮演，分清聊天解闷与真实可靠的人际承诺。 主题二：人与 ai 的关系与心智保护 心智保护"}, {"type": "AI 通识 · 心智保护", "title": "警惕“过度依赖”：为什么平时全交给 AI，出错时反而接管不过来？", "desc": "了解自动化偏见与脱离回路，用“看过程、留判断”守住掌控力。", "href": "guide/02-human-and-mind/03-automation-bias.html", "q": "警惕“过度依赖”：为什么平时全交给 ai，出错时反而接管不过来？ 了解自动化偏见与脱离回路，用“看过程、留判断”守住掌控力。 主题二：人与 ai 的关系与心智保护 心智保护"}, {"type": "AI 通识 · 提问协作", "title": "四步提问法：把模糊念头变成清晰行动", "desc": "用背景、结果、约束、反问四句大白话，把想法说清，让普通 AI 也听得懂。", "href": "guide/03-inquiry-and-collaboration/01-four-step-asking.html", "q": "四步提问法：把模糊念头变成清晰行动 用背景、结果、约束、反问四句大白话，把想法说清，让普通 ai 也听得懂。 主题三：提问、思考与日常协作 提问协作"}, {"type": "AI 通识 · 提问协作", "title": "守住“思考卡壳期”与交叉核验三步法", "desc": "先自己想 5 分钟再请 AI 进场，并用追出处、找反例、跨源比对三步把关。", "href": "guide/03-inquiry-and-collaboration/02-thinking-space-and-verification.html", "q": "守住“思考卡壳期”与交叉核验三步法 先自己想 5 分钟再请 ai 进场，并用追出处、找反例、跨源比对三步把关。 主题三：提问、思考与日常协作 提问协作"}, {"type": "AI 通识 · 提问协作", "title": "和 AI 配合的通用格式：Markdown、HTML 与 GitHub", "desc": "告别复制乱码与改丢原稿，用轻量纯文本和版本书架顺畅配合任何 AI。", "href": "guide/03-inquiry-and-collaboration/03-common-formats.html", "q": "和 ai 配合的通用格式：markdown、html 与 github 告别复制乱码与改丢原稿，用轻量纯文本和版本书架顺畅配合任何 ai。 主题三：提问、思考与日常协作 提问协作"}, {"type": "AI 通识 · 提问协作", "title": "怎么选 AI 不花冤枉钱：免费档、付费档与本地离线三层搭配", "desc": "先判断什么时候根本不需要 AI，再按需三层搭配，不为营销焦虑买单。", "href": "guide/03-inquiry-and-collaboration/04-choosing-and-budgeting.html", "q": "怎么选 ai 不花冤枉钱：免费档、付费档与本地离线三层搭配 先判断什么时候根本不需要 ai，再按需三层搭配，不为营销焦虑买单。 主题三：提问、思考与日常协作 提问协作"}, {"type": "AI 通识 · 安全防骗", "title": "隐私红线：哪些信息绝不能发给云端 AI？", "desc": "把云端对话框当成没有信封的明信片，守住四类禁发信息与脱敏办法。", "href": "guide/04-safety-and-anti-scam/01-privacy-redlines.html", "q": "隐私红线：哪些信息绝不能发给云端 ai？ 把云端对话框当成没有信封的明信片，守住四类禁发信息与脱敏办法。 主题四：安全、隐私与家庭防骗 安全防骗"}, {"type": "AI 通识 · 安全防骗", "title": "识破内容投毒、提示词注入与山寨下载站", "desc": "避开高仿广告站、文档隐藏指令与来路不明的一键脚本。", "href": "guide/04-safety-and-anti-scam/02-poisoning-and-fakes.html", "q": "识破内容投毒、提示词注入与山寨下载站 避开高仿广告站、文档隐藏指令与来路不明的一键脚本。 主题四：安全、隐私与家庭防骗 安全防骗"}, {"type": "AI 通识 · 安全防骗", "title": "当 AI 开始“自己动手”：智能体（Agent）的四条权限底线", "desc": "最小权限、可撤销优先、把听话与安全分开、现实后果始终由人承担。", "href": "guide/04-safety-and-anti-scam/03-agent-permissions.html", "q": "当 ai 开始“自己动手”：智能体（agent）的四条权限底线 最小权限、可撤销优先、把听话与安全分开、现实后果始终由人承担。 主题四：安全、隐私与家庭防骗 安全防骗"}, {"type": "AI 通识 · 安全防骗", "title": "给家人的防骗三道防线：识破换脸、仿声与虚假科普（可打印口诀卡）", "desc": "挂断回拨、家庭暗语、核验官方来源，建议打印或直接转发给长辈。", "href": "guide/04-safety-and-anti-scam/04-family-anti-scam-card.html", "q": "给家人的防骗三道防线：识破换脸、仿声与虚假科普（可打印口诀卡） 挂断回拨、家庭暗语、核验官方来源，建议打印或直接转发给长辈。 主题四：安全、隐私与家庭防骗 安全防骗"}, {"type": "AI 通识 · 孩子与家庭", "title": "分龄陪伴指南：6–9 岁、10–15 岁、16 岁以上怎么用 AI？", "desc": "从家长陪同的百科放大镜，逐步过渡到独立探究与学术诚信。", "href": "guide/05-kids-and-family/01-age-tiered-guide.html", "q": "分龄陪伴指南：6–9 岁、10–15 岁、16 岁以上怎么用 ai？ 从家长陪同的百科放大镜，逐步过渡到独立探究与学术诚信。 主题五：孩子、学生与家庭共读 孩子与家庭"}, {"type": "AI 通识 · 孩子与家庭", "title": "4 个周末就能做的亲子探究小项目", "desc": "自然观察日记、找茬小侦探、长辈大字说明书与家庭辩论赛。", "href": "guide/05-kids-and-family/02-family-projects.html", "q": "4 个周末就能做的亲子探究小项目 自然观察日记、找茬小侦探、长辈大字说明书与家庭辩论赛。 主题五：孩子、学生与家庭共读 孩子与家庭"}, {"type": "AI 通识 · 孩子与家庭", "title": "《家庭 AI 使用小约定》（可打印行动卡）", "desc": "5 条大人和孩子平等遵守的小原则，可打印签字贴在书桌旁。", "href": "guide/05-kids-and-family/03-family-agreement-card.html", "q": "《家庭 ai 使用小约定》（可打印行动卡） 5 条大人和孩子平等遵守的小原则，可打印签字贴在书桌旁。 主题五：孩子、学生与家庭共读 孩子与家庭"}, {"type": "实用工作流", "title": "工作流总览与组装原则", "desc": "把干净的传统软件与轻量 AI 串成人主导的分步工作流，降低试错与隐私风险。", "href": "workflows/README.html", "q": "工作流总览与组装原则 把干净的传统软件与轻量 ai 串成人主导的分步工作流，降低试错与隐私风险。 工作流 协议"}, {"type": "实用工作流", "title": "工作流 01：口述灵感 → 离线转写 → 协作改稿 → 导出成品", "desc": "先口述保留真实想法，再用 Buzz/whisper.cpp 离线转写、Markdown 理顺结构并导出文档。", "href": "workflows/voice-to-finished-doc.html", "q": "工作流 01：口述灵感 → 离线转写 → 协作改稿 → 导出成品 先口述保留真实想法，再用 buzz/whisper.cpp 离线转写、markdown 理顺结构并导出文档。 工作流 协议"}, {"type": "实用工作流", "title": "工作流 02：主题探究与学术调研", "desc": "用 OpenAlex、Zotero、Docling/MinerU 与 Obsidian 先建可信材料库，再人主导核验写作。", "href": "workflows/deep-inquiry-and-research.html", "q": "工作流 02：主题探究与学术调研 用 openalex、zotero、docling/mineru 与 obsidian 先建可信材料库，再人主导核验写作。 工作流 协议"}, {"type": "实用工作流", "title": "工作流 03：家庭与个人私密文件全离线处理", "desc": "全程 100% 本地与局域网：LocalSend、BentoPDF、RAWGraphs 与 Buzz 守住家庭隐私。", "href": "workflows/private-local-files.html", "q": "工作流 03：家庭与个人私密文件全离线处理 全程 100% 本地与局域网：localsend、bentopdf、rawgraphs 与 buzz 守住家庭隐私。 工作流 协议"}, {"type": "实用工作流", "title": "工作流 04：三级写作与审阅（原文、主协作与侧边栏监督）", "desc": "把原文、主协作与侧边栏质询拆成三级并三级封顶，附纯浏览器双标签页零配置法与本地 Agent 模式。", "href": "workflows/three-tier-writing-and-review.html", "q": "工作流 04：三级写作与审阅（原文、主协作与侧边栏监督） 把原文、主协作与侧边栏质询拆成三级并三级封顶，附纯浏览器双标签页零配置法与本地 agent 模式。 工作流 协议"}, {"type": "实用工作流", "title": "工作流 05：多 Agent 交叉审校与终审（代码维护与论文书稿通用）", "desc": "面向重要发布与论文终审的只读盲审、门禁前置与非对称 2 轮验证协议，附网页多标签页平替法与可复制提示词。", "href": "workflows/multi-agent-review-and-audit.html", "q": "工作流 05：多 agent 交叉审校与终审（代码维护与论文书稿通用） 面向重要发布与论文终审的只读盲审、门禁前置与非对称 2 轮验证协议，附网页多标签页平替法与可复制提示词。 工作流 协议"}, {"type": "实用工作流", "title": "进阶参考：开放协议与 AI 安全框架", "desc": "面向开发者与 AI Agent 的 llms.txt、Agent Skills 安全扫描与 OWASP Agentic Top 10 参考。", "href": "workflows/open-protocols-and-refs.html", "q": "进阶参考：开放协议与 ai 安全框架 面向开发者与 ai agent 的 llms.txt、agent skills 安全扫描与 owasp agentic top 10 参考。 工作流 协议"}, {"type": "精选工具 · 写作与调研", "title": "Markdown（人机协作通用草稿格式）", "desc": "与 AI 反复修改长文、大纲、表格和知识库的首选纯文本格式 · 免费 · 100% 本地", "href": "toolbox/writing-and-research.html", "q": "人机协作通用草稿格式 markdown markdown 与 ai 反复修改长文、大纲、表格和知识库的首选纯文本格式 免费 · 100% 本地 已实测 (2026-12-25) 写作与调研 toolbox/writing-and-research.md"}, {"type": "精选工具 · 写作与调研", "title": "Zotero（学术文献与引文管理）", "desc": "权威文献库、PDF 批注与自动生成标准引文（非 AI 但极易串联） · 本地免费（云附件 300 MB 免费）", "href": "toolbox/writing-and-research.html", "q": "学术文献与引文管理 zotero zotero (https://www.zotero.org) 权威文献库、pdf 批注与自动生成标准引文（非 ai 但极易串联） 本地免费（云附件 300 mb 免费） 一手源核验 (2026-12-25) 写作与调研 toolbox/writing-and-research.md"}, {"type": "精选工具 · 写作与调研", "title": "OpenAlex（开放学术文献检索 API）", "desc": "无商业锁定的全球学术元数据与引文图谱（CC0 数据） · 免费 $1/天 API + 季度快照", "href": "toolbox/writing-and-research.html", "q": "开放学术文献检索 api openalex openalex (https://openalex.org) 无商业锁定的全球学术元数据与引文图谱（cc0 数据） 免费 $1/天 api + 季度快照 一手源核验 (2026-12-25) 写作与调研 toolbox/writing-and-research.md"}, {"type": "精选工具 · 写作与调研", "title": "Gemini Notebook（零门槛资料溯源问答）", "desc": "上传一批非涉密资料做溯源问答、摘要与音频概览 · 免费 100 笔记本 · 纯云端", "href": "toolbox/writing-and-research.html", "q": "零门槛资料溯源问答 gemini notebook gemini notebook (https://notebooklm.google.com) 上传一批非涉密资料做溯源问答、摘要与音频概览 免费 100 笔记本 · 纯云端 一手源核验 (2026-12-25) 写作与调研 toolbox/writing-and-research.md"}, {"type": "精选工具 · 写作与调研", "title": "Obsidian（本地优先知识库）", "desc": "本地 Markdown 长期笔记库，无平台锁定、方便本地 AI 直读 · 个人免费（同步 $4–5/月）· 本地优先", "href": "toolbox/writing-and-research.html", "q": "本地优先知识库 obsidian obsidian (https://obsidian.md) 本地 markdown 长期笔记库，无平台锁定、方便本地 ai 直读 个人免费（同步 $4–5/月）· 本地优先 一手源核验 (2026-12-25) 写作与调研 toolbox/writing-and-research.md"}, {"type": "精选工具 · 写作与调研", "title": "Quarto（可复现学术写作出版）", "desc": "一份 Markdown 同时导出论文、书籍、网页与幻灯片 · 开源免费 (MIT) · 本地", "href": "toolbox/writing-and-research.html", "q": "可复现学术写作出版 quarto quarto (https://quarto.org) 一份 markdown 同时导出论文、书籍、网页与幻灯片 开源免费 (mit) · 本地 一手源核验 (2026-12-25) 写作与调研 toolbox/writing-and-research.md"}, {"type": "精选工具 · 写作与调研", "title": "Docling / MinerU（复杂 PDF 转 AI 可读 MD）", "desc": "本地高精度解析双栏/公式/表格 PDF（中文论文优先 MinerU） · 开源免费 · 本地运行", "href": "toolbox/writing-and-research.html", "q": "复杂 pdf 转 ai 可读 md docling / mineru docling (https://github.com/docling-project/docling) / mineru (https://github.com/opendatalab/mineru) 本地高精度解析双栏/公式/表格 pdf（中文论文优先 mineru） 开源免费 · 本地运行 一手源核验 (2026-12-25) 写作与调研 toolbox/writing-and-research.md"}, {"type": "精选工具 · 文档与视觉", "title": "Mermaid（纯文本画流程图/架构图）", "desc": "让 AI 用纯文本生成流程图、时序图、甘特图与思维导图 · 开源免费 · 可本地渲染", "href": "toolbox/visual-and-docs.html", "q": "纯文本画流程图/架构图 mermaid mermaid (https://github.com/mermaid-js/mermaid) 让 ai 用纯文本生成流程图、时序图、甘特图与思维导图 开源免费 · 可本地渲染 一手源核验 (2026-12-25) 文档与视觉 toolbox/visual-and-docs.md"}, {"type": "精选工具 · 文档与视觉", "title": "Excalidraw（手绘风白板与草图）", "desc": "手绘风原理图、协作白板，支持 Mermaid 一键转手绘 · 免费本地优先（Plus $6/月）", "href": "toolbox/visual-and-docs.html", "q": "手绘风白板与草图 excalidraw excalidraw (https://excalidraw.com) 手绘风原理图、协作白板，支持 mermaid 一键转手绘 免费本地优先（plus $6/月） 一手源核验 (2026-12-25) 文档与视觉 toolbox/visual-and-docs.md"}, {"type": "精选工具 · 文档与视觉", "title": "Pandoc（文档格式万能互转）", "desc": "Markdown、Word、HTML、LaTeX、EPUB 本地无损批量转换 · 开源免费 (GPL v2) · 100% 本地", "href": "toolbox/visual-and-docs.html", "q": "文档格式万能互转 pandoc pandoc (https://pandoc.org) markdown、word、html、latex、epub 本地无损批量转换 开源免费 (gpl v2) · 100% 本地 已实测 (2026-12-25) 文档与视觉 toolbox/visual-and-docs.md"}, {"type": "精选工具 · 文档与视觉", "title": "Typst（现代轻量排版（替代 LaTeX））", "desc": "毫秒级预览排版论文、报告与简历（涉密文档用本地 CLI） · CLI 开源免费 / 网页免费 200 MB", "href": "toolbox/visual-and-docs.html", "q": "现代轻量排版（替代 latex） typst typst (https://typst.app) 毫秒级预览排版论文、报告与简历（涉密文档用本地 cli） cli 开源免费 / 网页免费 200 mb 一手源核验 (2026-12-25) 文档与视觉 toolbox/visual-and-docs.md"}, {"type": "精选工具 · 文档与视觉", "title": "Marp（Markdown 一键做幻灯片）", "desc": "纯文本快速导出 HTML / PDF / PPTX 演示文稿 · 开源免费 (MIT) · 100% 本地", "href": "toolbox/visual-and-docs.html", "q": "markdown 一键做幻灯片 marp marp (https://github.com/marp-team/marp) 纯文本快速导出 html / pdf / pptx 演示文稿 开源免费 (mit) · 100% 本地 一手源核验 (2026-12-25) 文档与视觉 toolbox/visual-and-docs.md"}, {"type": "精选工具 · 文档与视觉", "title": "BentoPDF（零安装隐私安全 PDF 处理）", "desc": "50+ 日常 PDF 合并/拆分/压缩/脱敏，文件绝不上传服务器 · 开源免费 · 100% 浏览器本地", "href": "toolbox/visual-and-docs.html", "q": "零安装隐私安全 pdf 处理 bentopdf bentopdf (https://github.com/alam00000/bentopdf) 50+ 日常 pdf 合并/拆分/压缩/脱敏，文件绝不上传服务器 开源免费 · 100% 浏览器本地 一手源核验 (2026-12-25) 文档与视觉 toolbox/visual-and-docs.md"}, {"type": "精选工具 · 文档与视觉", "title": "Stirling-PDF（重度 PDF 与 MCP 自动化）", "desc": "100+ PDF 工具、OCR、流水线与内置 MCP/API 编排 · 手动免费 · 支持本地自托管", "href": "toolbox/visual-and-docs.html", "q": "重度 pdf 与 mcp 自动化 stirling-pdf stirling-pdf (https://www.stirling.com/pricing) 100+ pdf 工具、ocr、流水线与内置 mcp/api 编排 手动免费 · 支持本地自托管 一手源核验 (2026-12-25) 文档与视觉 toolbox/visual-and-docs.md"}, {"type": "精选工具 · 文档与视觉", "title": "RAWGraphs（隐私安全矢量数据图表）", "desc": "零代码将 CSV/表格转为可编辑 SVG 矢量图表，数据不离浏览器 · 开源免费 · 100% 浏览器本地", "href": "toolbox/visual-and-docs.html", "q": "隐私安全矢量数据图表 rawgraphs rawgraphs (https://github.com/rawgraphs/rawgraphs-app) 零代码将 csv/表格转为可编辑 svg 矢量图表，数据不离浏览器 开源免费 · 100% 浏览器本地 一手源核验 (2026-12-25) 文档与视觉 toolbox/visual-and-docs.md"}, {"type": "精选工具 · 文档与视觉", "title": "Datawrapper（媒体级交互图表与地图）", "desc": "零代码交互网页图表与地理地图（勿传涉密/PII 数据） · 免费 PNG / Pro $21/月 · 纯云端", "href": "toolbox/visual-and-docs.html", "q": "媒体级交互图表与地图 datawrapper datawrapper (https://www.datawrapper.de/pricing) 零代码交互网页图表与地理地图（勿传涉密/pii 数据） 免费 png / pro $21/月 · 纯云端 一手源核验 (2026-12-25) 文档与视觉 toolbox/visual-and-docs.md"}, {"type": "精选工具 · 建站与开发", "title": "GitHub（版本控制与在线上下文）", "desc": "保存文档与代码历史版本、协作审阅、托管公开书库 · 个人免费", "href": "toolbox/web-and-coding.html", "q": "版本控制与在线上下文 github github (https://github.com) 保存文档与代码历史版本、协作审阅、托管公开书库 个人免费 已实测 (2026-12-25) 建站与开发 toolbox/web-and-coding.md"}, {"type": "精选工具 · 建站与开发", "title": "Cloudflare Pages（极简静态网页托管）", "desc": "将零构建 HTML/CSS/JS 或静态站点免费部署上线 · 免费额度充足", "href": "toolbox/web-and-coding.html", "q": "极简静态网页托管 cloudflare pages cloudflare pages (https://pages.cloudflare.com) 将零构建 html/css/js 或静态站点免费部署上线 免费额度充足 已实测 (2026-12-25) 建站与开发 toolbox/web-and-coding.md"}, {"type": "精选工具 · 建站与开发", "title": "@floating-ui/dom / TanStack Table（零构建前端交互基础件）", "desc": "静态网页防遮挡浮层定位、复杂排序筛选表格（避免手写脆弱代码） · 开源免费 · 前端库", "href": "toolbox/web-and-coding.html", "q": "零构建前端交互基础件 @floating-ui/dom / tanstack table @floating-ui/dom / tanstack table 静态网页防遮挡浮层定位、复杂排序筛选表格（避免手写脆弱代码） 开源免费 · 前端库 已实测 (2026-12-25) 建站与开发 toolbox/web-and-coding.md"}, {"type": "精选工具 · 建站与开发", "title": "shadcn/ui（React 界面默认组件套）", "desc": "搭建 React / Next.js 应用界面时的首选无头组件组合 · 开源免费 · 前端框架", "href": "toolbox/web-and-coding.html", "q": "react 界面默认组件套 shadcn/ui shadcn/ui (https://ui.shadcn.com) 搭建 react / next.js 应用界面时的首选无头组件组合 开源免费 · 前端框架 已实测 (2026-12-25) 建站与开发 toolbox/web-and-coding.md"}, {"type": "精选工具 · 日常与自动化", "title": "Buzz（零门槛离线音视频转文字）", "desc": "跨平台图形界面离线转写与说话人区分，录音不出电脑 · 开源免费 (MIT) · 100% 本地", "href": "toolbox/automation-and-daily.html", "q": "零门槛离线音视频转文字 buzz buzz (https://github.com/chidiwilliams/buzz) 跨平台图形界面离线转写与说话人区分，录音不出电脑 开源免费 (mit) · 100% 本地 一手源核验 (2026-12-25) 日常与自动化 toolbox/automation-and-daily.md"}, {"type": "精选工具 · 日常与自动化", "title": "whisper.cpp（极速命令行离线转写）", "desc": "供 AI Agent 或脚本批量高速离线转写音频 · 开源免费 (MIT) · 100% 本地", "href": "toolbox/automation-and-daily.html", "q": "极速命令行离线转写 whisper.cpp whisper.cpp (https://github.com/ggml-org/whisper.cpp) 供 ai agent 或脚本批量高速离线转写音频 开源免费 (mit) · 100% 本地 一手源核验 (2026-12-25) 日常与自动化 toolbox/automation-and-daily.md"}, {"type": "精选工具 · 日常与自动化", "title": "LocalSend（跨平台局域网传文件）", "desc": "手机与电脑局域网 HTTPS 加密互传，零云端、无需互联网 · 开源免费 (Apache-2.0) · 100% 局域网", "href": "toolbox/automation-and-daily.html", "q": "跨平台局域网传文件 localsend localsend (https://github.com/localsend/localsend) 手机与电脑局域网 https 加密互传，零云端、无需互联网 开源免费 (apache-2.0) · 100% 局域网 一手源核验 (2026-12-25) 日常与自动化 toolbox/automation-and-daily.md"}, {"type": "精选工具 · 日常与自动化", "title": "yt-dlp（本地公开音视频/字幕归档）", "desc": "本地保存公开课程视频与字幕，避开广告解析站 · 开源免费 · 本地 CLI", "href": "toolbox/automation-and-daily.html", "q": "本地公开音视频/字幕归档 yt-dlp yt-dlp (https://github.com/yt-dlp/yt-dlp) 本地保存公开课程视频与字幕，避开广告解析站 开源免费 · 本地 cli 一手源核验 (2026-12-25) 日常与自动化 toolbox/automation-and-daily.md"}, {"type": "精选工具 · 日常与自动化", "title": "Miniflux / FreshRSS（无算法噪音 RSS 阅读）", "desc": "剥离追踪器的极简 RSS 订阅，配合 AI 做干净信息巡检 · 开源自托管免费（Miniflux 托管 $15/年）", "href": "toolbox/automation-and-daily.html", "q": "无算法噪音 rss 阅读 miniflux / freshrss miniflux / freshrss 剥离追踪器的极简 rss 订阅，配合 ai 做干净信息巡检 开源自托管免费（miniflux 托管 $15/年） 公开文档核验 (2026-12-25) 日常与自动化 toolbox/automation-and-daily.md"}];

  function buildAgentPrompt() {
    return (
      "请先阅读这份以人为先的 AI 协作图书馆索引（" +
      AGENT_RAW_URL +
      "），按“人类主导、隐私优先、只用官方源头”的原则，按需查阅同仓库内的 workflows/ 与 toolbox/ 分册，再结合你自己的知识，帮我为下面的任务挑选干净、低门槛的工具并给出由我主导的执行步骤。我的任务是："
    );
  }

  function copyTextFallback(text) {
    var textarea = document.createElement("textarea");
    textarea.value = text;
    textarea.setAttribute("readonly", "");
    textarea.className = "sr-only-copy";
    document.body.appendChild(textarea);
    textarea.select();
    var ok = false;
    try {
      ok = document.execCommand("copy");
    } catch (_err) {
      ok = false;
    }
    document.body.removeChild(textarea);
    return ok;
  }

  function setupCopyPrompt() {
    var btn = document.getElementById("copy-agent-prompt");
    var feedback = document.getElementById("copy-feedback");
    var preview = document.getElementById("prompt-preview-text");
    if (preview) {
      preview.textContent = buildAgentPrompt();
    }
    if (!btn) return;

    btn.addEventListener("click", function () {
      var promptText = buildAgentPrompt();
      var onDone = function (success) {
        if (!feedback) return;
        if (success) {
          feedback.textContent = "已复制，可直接粘贴给 AI 助手。";
        } else {
          feedback.textContent = "当前环境限制自动复制，请手动复制下方提示词。";
        }
      };

      if (navigator.clipboard && typeof navigator.clipboard.writeText === "function") {
        navigator.clipboard.writeText(promptText).then(
          function () { onDone(true); },
          function () { onDone(copyTextFallback(promptText)); }
        );
      } else {
        onDone(copyTextFallback(promptText));
      }
    });
  }

  function setupLobbySearch() {
    var input = document.getElementById("lobby-search");
    var box = document.getElementById("lobby-search-results");
    if (!input || !box || !Array.isArray(LIBRARY_INDEX)) return;

    input.addEventListener("keydown", function (ev) {
      if (ev.key === "Escape") {
        input.value = "";
        box.hidden = true;
      }
    });

    input.addEventListener("input", function () {
      var query = input.value.trim().toLowerCase();
      while (box.firstChild) {
        box.removeChild(box.firstChild);
      }
      if (!query) {
        box.hidden = true;
        return;
      }

      var matches = LIBRARY_INDEX.filter(function (item) {
        return item.q && item.q.indexOf(query) !== -1;
      }).slice(0, 8);

      if (!matches.length) {
        var empty = document.createElement("p");
        empty.className = "lobby-result-empty";
        empty.textContent = "没有找到匹配内容，可以换个关键词试试，或直接浏览下方书架。";
        box.appendChild(empty);
        box.hidden = false;
        return;
      }

      matches.forEach(function (item) {
        var link = document.createElement("a");
        link.className = "lobby-result-item";
        link.href = item.href;

        var typeEl = document.createElement("span");
        typeEl.className = "lobby-result-type";
        typeEl.textContent = item.type;

        var titleEl = document.createElement("span");
        titleEl.className = "lobby-result-title";
        titleEl.textContent = item.title;

        var descEl = document.createElement("span");
        descEl.className = "lobby-result-desc";
        descEl.textContent = item.desc;

        link.appendChild(typeEl);
        link.appendChild(titleEl);
        link.appendChild(descEl);
        box.appendChild(link);
      });
      box.hidden = false;
    });
  }

  function setupTopicNavigation() {
    var tabs = Array.prototype.slice.call(document.querySelectorAll(".topic-tab"));
    var nodes = Array.prototype.slice.call(document.querySelectorAll(".kmap-node"));
    var shelves = Array.prototype.slice.call(document.querySelectorAll(".topic-shelf"));
    if (!tabs.length || !shelves.length) return;

    function selectTopic(topicId, scrollToShelf) {
      tabs.forEach(function (tab) {
        var isCurrent = tab.getAttribute("data-topic-filter") === topicId;
        tab.classList.toggle("is-active", isCurrent);
        tab.setAttribute("aria-pressed", isCurrent ? "true" : "false");
      });

      nodes.forEach(function (node) {
        var isCurrent = node.getAttribute("data-topic-jump") === topicId;
        node.classList.toggle("is-selected", isCurrent);
      });

      shelves.forEach(function (shelf) {
        var sid = shelf.getAttribute("data-topic-id");
        shelf.hidden = topicId !== "all" && sid !== topicId;
      });

      if (scrollToShelf && topicId !== "all") {
        var target = document.getElementById("topic-" + topicId);
        if (target && typeof target.scrollIntoView === "function") {
          target.scrollIntoView({ behavior: "smooth", block: "start" });
        }
      }
    }

    tabs.forEach(function (tab) {
      tab.addEventListener("click", function () {
        selectTopic(tab.getAttribute("data-topic-filter") || "all", false);
      });
    });

    nodes.forEach(function (node) {
      node.addEventListener("click", function () {
        var tid = node.getAttribute("data-topic-jump") || "all";
        var alreadySelected = node.classList.contains("is-selected");
        if (alreadySelected) {
          selectTopic("all", false);
        } else {
          selectTopic(tid, true);
        }
      });
    });

    if (window.location.hash && window.location.hash.indexOf("#topic-") === 0) {
      var hashTopic = window.location.hash.slice("#topic-".length);
      var exists = shelves.some(function (s) {
        return s.getAttribute("data-topic-id") === hashTopic;
      });
      if (exists) {
        selectTopic(hashTopic, false);
      }
    }
  }

  function setupToolFilter() {
    var searchInput = document.getElementById("tool-search");
    var filterButtons = Array.prototype.slice.call(document.querySelectorAll(".filter-btn"));
    var rows = Array.prototype.slice.call(document.querySelectorAll("#tool-table tbody tr"));
    var emptyState = document.getElementById("tool-empty");
    if (!rows.length) return;

    var activeCategory = "全部";

    function applyFilter() {
      var query = searchInput ? searchInput.value.trim().toLowerCase() : "";
      var visibleCount = 0;

      rows.forEach(function (row) {
        var cat = row.getAttribute("data-category") || "";
        var searchText = row.getAttribute("data-search") || "";
        var matchCat = activeCategory === "全部" || cat === activeCategory;
        var matchQuery = !query || searchText.indexOf(query) !== -1;
        var show = matchCat && matchQuery;
        row.hidden = !show;
        if (show) visibleCount += 1;
      });

      if (emptyState) {
        emptyState.hidden = visibleCount > 0;
      }
    }

    filterButtons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        activeCategory = btn.getAttribute("data-filter") || "全部";
        filterButtons.forEach(function (b) {
          var isCurrent = b === btn;
          b.classList.toggle("is-active", isCurrent);
          b.setAttribute("aria-pressed", isCurrent ? "true" : "false");
        });
        applyFilter();
      });
    });

    if (searchInput) {
      searchInput.addEventListener("input", applyFilter);
    }
  }

  function setupShareLibrary() {
    var btn = document.getElementById("share-library-btn");
    var feedback = document.getElementById("share-feedback");
    if (!btn) return;
    btn.addEventListener("click", function () {
      var text = "推荐《AI 协作图书馆 · Human-First AI Library》（Eunofield 晴旷之野）：面向普通读者、家庭与学生的 AI 通识卡片、实用工作流与精选工具箱，个人及非商业使用免费：https://ailibrary.eunofield.com";
      var onDone = function (success) {
        if (!feedback) return;
        feedback.textContent = success ? "已复制推荐语，欢迎分享。" : "当前环境限制自动复制，可直接转发本页链接。";
      };
      if (navigator.clipboard && typeof navigator.clipboard.writeText === "function") {
        navigator.clipboard.writeText(text).then(
          function () { onDone(true); },
          function () { onDone(copyTextFallback(text)); }
        );
      } else {
        onDone(copyTextFallback(text));
      }
    });
  }

  function setupCodeCopyButtons() {
    var buttons = Array.prototype.slice.call(document.querySelectorAll(".copy-code-btn"));
    if (!buttons.length) return;
    buttons.forEach(function (btn) {
      var timer = null;
      btn.addEventListener("click", function () {
        var wrap = btn.closest(".code-block-wrap");
        var codeEl = wrap ? wrap.querySelector("pre code") : null;
        var feedback = wrap ? wrap.querySelector(".copy-code-feedback") : null;
        if (!codeEl) return;
        var text = codeEl.textContent || "";
        var onDone = function (success) {
          if (feedback) {
            feedback.textContent = success ? "已复制" : "请手动复制";
          }
          if (success) {
            btn.textContent = "已复制";
            window.clearTimeout(timer);
            timer = window.setTimeout(function () {
              btn.textContent = "一键复制";
              if (feedback) {
                feedback.textContent = "";
              }
            }, 2000);
          }
        };
        if (navigator.clipboard && typeof navigator.clipboard.writeText === "function") {
          navigator.clipboard.writeText(text).then(
            function () { onDone(true); },
            function () { onDone(copyTextFallback(text)); }
          );
        } else {
          onDone(copyTextFallback(text));
        }
      });
    });
  }

  function setupMobileNav() {
    var header = document.getElementById("site-header");
    var toggle = document.getElementById("nav-toggle");
    var nav = document.getElementById("site-nav");
    if (!header || !toggle || !nav) return;

    function setOpen(open) {
      header.classList.toggle("is-nav-open", open);
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    }

    toggle.addEventListener("click", function (e) {
      e.stopPropagation();
      setOpen(!header.classList.contains("is-nav-open"));
    });
    nav.addEventListener("click", function (e) {
      if (e.target && e.target.closest && e.target.closest("a")) {
        setOpen(false);
      }
    });
    document.addEventListener("click", function (e) {
      if (header.classList.contains("is-nav-open") && !header.contains(e.target)) {
        setOpen(false);
      }
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && header.classList.contains("is-nav-open")) {
        setOpen(false);
        toggle.focus();
      }
    });
    window.addEventListener("resize", function () {
      if (window.innerWidth > 720 && header.classList.contains("is-nav-open")) {
        setOpen(false);
      }
    });
  }

  setupMobileNav();
  setupCopyPrompt();
  setupCodeCopyButtons();
  setupLobbySearch();
  setupTopicNavigation();
  setupToolFilter();
  setupShareLibrary();
})();
