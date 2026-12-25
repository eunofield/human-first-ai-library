# AI百宝箱 · AI Toolbox

制作：[Eunofield（晴旷之野）](https://eunofield.com) · 源码公开，个人与非商业免费（严禁有偿倒卖） · 商业授权联系：`hello@eunofield.com`

**AI百宝箱（AI Toolbox）** 是一份面向零技术背景普通人、儿童启蒙，同时可供 AI Agent 直接读取的通识读本与干净工具箱。

它分成两层，互不干扰：

1. **给人看：`guide/`（AI 启蒙与协作通识）**
   用平实易懂的语言讲清 AI 的基本原理、人机协作常用工具与文件格式、人与 AI 的边界，以及隐私安全与防投毒常识。每篇都配有“讲给孩子听”的直观类比，适合自学，也适合亲子共读。
2. **给 AI Agent 用：`AGENT_INDEX.md` 与 `toolbox/`（场景化干净工具箱）**
   当你开始一项新任务（写作、调研、做文档、建网页、整理资料）时，不必自己记住每款工具的用法。直接把本仓库的 `AGENT_INDEX.md` 链接和你的任务需求一起发给你的 AI 助手，AI 助手就会结合这份经过核验的工具清单与自身知识，为你挑选更靠谱的工具并编排步骤。

## 快速开始

### 如果你是普通读者或家长
按顺序阅读 `guide/` 目录下的四篇基础读本：
- [01. AI 是怎么工作的](guide/01-how-ai-works.md)
- [02. 和 AI 协作的常用工具与文件格式](guide/02-collaboration-basics.md)
- [03. 人与 AI 的关系与价值取向](guide/03-human-and-ai.md)
- [04. AI 安全、防投毒与隐私底线](guide/04-safety-and-privacy.md)

### 如果你想让 AI Agent 调用这个工具箱
把 `AGENT_INDEX.md` 的链接复制给任意 AI 助手，附上一句类似下面的话即可：

> 请先阅读这个工具箱索引（贴上 `AGENT_INDEX.md` 链接），再结合你自己的知识，帮我为下面的任务选择合适的工具并给出执行步骤。我的任务是：……

## 安全核验与更新节奏

- **定期增量更新**：每 1–2 周扫描一次主流技术社区与官方更新，检查已有工具是否失效、涨价或出现安全风险。
- **人工终审防投毒**：自动巡检只生成候选清单，所有新增或改动均经人工核验官方来源与权限边界后才合入主库。详见 [收录与反投毒核验标准](toolbox/VETTING_RULES.md)。

## 目录结构

```text
ai-toolbox/
├── README.md                 # 项目说明与快速入口
├── AGENT_INDEX.md            # 给 AI Agent 直接读取的高密度工具总表（同步为网站 /llms.txt）
├── LICENSE                   # PolyForm Noncommercial 1.0.0
├── guide/                    # 第一层：面向人类与儿童的 AI 通识读本
│   ├── 01-how-ai-works.md
│   ├── 02-collaboration-basics.md
│   ├── 03-human-and-ai.md
│   └── 04-safety-and-privacy.md
└── toolbox/                  # 第二层：面向 AI Agent 的场景化工具详解
    ├── VETTING_RULES.md
    ├── writing-and-research.md
    ├── visual-and-docs.md
    ├── web-and-coding.md
    └── automation-and-daily.md
```

## 许可协议

本项目采用 **PolyForm Noncommercial License 1.0.0**（源码公开 · 个人与非商业免费）。个人学习、学术研究、教育及公益使用均免费；未经书面授权禁止任何商业用途与有偿倒卖。详见 [LICENSE](LICENSE)。
