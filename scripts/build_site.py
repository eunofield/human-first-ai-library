#!/usr/bin/env python3
"""Zero-dependency static site generator for AI 协作图书馆 · Human-First AI Library.

Runs scripts/security_gate.py first, reads AGENT_INDEX.md, guide/<topic>/*.md,
workflows/*.md, and toolbox/*.md, and writes a zero-build static reading site
plus llms.txt to docs/ while preserving docs/_headers.

Usage (from repository root):
    python3 scripts/build_site.py
"""

from __future__ import annotations

import datetime
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
GUIDE_DIR = ROOT / "guide"
WORKFLOWS_DIR = ROOT / "workflows"
TOOLBOX_DIR = ROOT / "toolbox"
AGENT_INDEX_PATH = ROOT / "AGENT_INDEX.md"
SECURITY_GATE_PATH = ROOT / "scripts" / "security_gate.py"

FALLBACK_ORIGIN = "https://ailibrary.eunofield.com"
GITHUB_REPO_URL = "https://github.com/eunofield/human-first-ai-library"
AGENT_RAW_URL = "https://raw.githubusercontent.com/eunofield/human-first-ai-library/main/AGENT_INDEX.md"
AGENT_PROMPT_PREFIX = "请先阅读这份以人为先的 AI 协作图书馆索引（"
AGENT_PROMPT_SUFFIX = (
    "），按“人类主导、隐私优先、只用官方源头”的原则，按需查阅同仓库内的 "
    "workflows/ 与 toolbox/ 分册，再结合你自己的知识，"
    "帮我为下面的任务挑选干净、低门槛的工具并给出由我主导的执行步骤。我的任务是："
)

GUIDE_TOPICS = [
    {
        "id": "01-how-ai-works",
        "short": "认识原理",
        "map_note": "看懂词元、术语与终端入口",
        "title": "主题一：认识 AI 的工作原理与边界",
        "intro": "不讲公式，只用日常例子讲清 AI 为什么聪明、为什么会编造、擅长哪些任务，以及新闻里常见的 AI 词汇和终端入口到底怎么回事。",
        "cards": [
            {
                "slug": "01-tokens-and-prediction",
                "title": "词元、书桌与概率接龙：AI 为什么聪明又会编造？",
                "summary": "用三个直观比喻看懂大语言模型的脾气，知道什么时候必须核对事实。",
            },
            {
                "slug": "02-strengths-and-limits",
                "title": "为什么 AI 擅长写代码和做题，却不能替人做人生决定？",
                "summary": "凡是有“自动批改器”的任务 AI 进步飞快；开放生活取舍仍须由人拍板。",
            },
            {
                "slug": "03-glossary-basics",
                "title": "白话词汇卡（上）：模型、参数、推理模型、多模态与开源闭源",
                "summary": "2 分钟读懂新闻与软件设置里最常出现的 6 个基础词。",
            },
            {
                "slug": "04-glossary-advanced",
                "title": "白话词汇卡（下）：RAG、记忆、微调、API、MCP 与数字水印",
                "summary": "看清 AI 怎么查资料、连软件，以及数字水印能防什么、防不了什么。",
            },
            {
                "slug": "05-terminal-and-shell",
                "title": "终端（Terminal）：用文字指挥电脑的窗口，也是 AI 借道动手的入口",
                "summary": "分清本机终端、云端沙箱与 SSH，看懂终端在电脑与 AI 协作中的位置，以及何时须由人亲手接管。",
            },
        ],
    },
    {
        "id": "02-human-and-mind",
        "short": "心智保护",
        "map_note": "守住独立判断与真实关系",
        "title": "主题二：人与 AI 的关系与心智保护",
        "intro": "工具是为了让人更强，而不是替代人。看懂拟人错觉与过度依赖陷阱，守住自己的独立判断与真实人际关系。",
        "cards": [
            {
                "slug": "01-intelligence-augmentation",
                "title": "心智增幅：AI 是副驾驶，人是掌舵者",
                "summary": "把机械重复交给工具，把思考方向、审美判断和最终责任留在自己手里。",
            },
            {
                "slug": "02-anthropomorphism-and-companionship",
                "title": "为什么 AI 说话那么像人？看懂“拟人错觉”与情感陪伴边界",
                "summary": "从 ELIZA 效应到大模型角色扮演，分清聊天解闷与真实可靠的人际承诺。",
            },
            {
                "slug": "03-automation-bias",
                "title": "警惕“过度依赖”：为什么平时全交给 AI，出错时反而接管不过来？",
                "summary": "了解自动化偏见与脱离回路，用“看过程、留判断”守住掌控力。",
            },
        ],
    },
    {
        "id": "03-inquiry-and-collaboration",
        "short": "提问协作",
        "map_note": "提问法、核验习惯与省钱搭配",
        "title": "主题三：提问、思考与日常协作",
        "intro": "不背会过时的提示词模板，掌握真正长期管用的提问法、核验习惯、通用文件格式与省钱搭配方案。",
        "cards": [
            {
                "slug": "01-four-step-asking",
                "title": "四步提问法：把模糊念头变成清晰行动",
                "summary": "用背景、结果、约束、反问四句大白话，把想法说清，让普通 AI 也听得懂。",
            },
            {
                "slug": "02-thinking-space-and-verification",
                "title": "守住“思考卡壳期”与交叉核验三步法",
                "summary": "先自己想 5 分钟再请 AI 进场，并用追出处、找反例、跨源比对三步把关。",
            },
            {
                "slug": "03-common-formats",
                "title": "和 AI 配合的通用格式：Markdown、HTML 与 GitHub",
                "summary": "告别复制乱码与改丢原稿，用轻量纯文本和版本书架顺畅配合任何 AI。",
            },
            {
                "slug": "04-choosing-and-budgeting",
                "title": "怎么选 AI 不花冤枉钱：免费档、付费档与本地离线三层搭配",
                "summary": "先判断什么时候根本不需要 AI，再按需三层搭配，不为营销焦虑买单。",
            },
        ],
    },
    {
        "id": "04-safety-and-anti-scam",
        "short": "安全防骗",
        "map_note": "隐私红线与长辈防骗口诀",
        "title": "主题四：安全、隐私与家庭防骗",
        "intro": "不恐慌也不轻信：守住云端隐私红线、识别内容投毒与智能体权限风险，把可打印的防骗口诀交给家中长辈。",
        "cards": [
            {
                "slug": "01-privacy-redlines",
                "title": "隐私红线：哪些信息绝不能发给云端 AI？",
                "summary": "把云端对话框当成没有信封的明信片，守住四类禁发信息与脱敏办法。",
            },
            {
                "slug": "02-poisoning-and-fakes",
                "title": "识破内容投毒、提示词注入与山寨下载站",
                "summary": "避开高仿广告站、文档隐藏指令与来路不明的一键脚本。",
            },
            {
                "slug": "03-agent-permissions",
                "title": "当 AI 开始“自己动手”：智能体（Agent）的四条权限底线",
                "summary": "最小权限、可撤销优先、把听话与安全分开、现实后果始终由人承担。",
            },
            {
                "slug": "04-family-anti-scam-card",
                "title": "给家人的防骗三道防线：识破换脸、仿声与虚假科普（可打印口诀卡）",
                "summary": "挂断回拨、家庭暗语、核验官方来源，建议打印或直接转发给长辈。",
            },
        ],
    },
    {
        "id": "05-kids-and-family",
        "short": "孩子与家庭",
        "map_note": "分龄陪伴、亲子项目与家庭公约",
        "title": "主题五：孩子、学生与家庭共读",
        "intro": "把 AI 用成孩子成长的脚手架而不是代写枪手，提供分龄陪伴建议、周末亲子小项目与可打印家庭公约。",
        "cards": [
            {
                "slug": "01-age-tiered-guide",
                "title": "分龄陪伴指南：6–9 岁、10–15 岁、16 岁以上怎么用 AI？",
                "summary": "从家长陪同的百科放大镜，逐步过渡到独立探究与学术诚信。",
            },
            {
                "slug": "02-family-projects",
                "title": "4 个周末就能做的亲子探究小项目",
                "summary": "自然观察日记、找茬小侦探、长辈大字说明书与家庭辩论赛。",
            },
            {
                "slug": "03-family-agreement-card",
                "title": "《家庭 AI 使用小约定》（可打印行动卡）",
                "summary": "5 条大人和孩子平等遵守的小原则，可打印签字贴在书桌旁。",
            },
        ],
    },
]

LOBBY_PATHS = [
    {
        "title": "初次接触 AI，想先弄懂怎么回事",
        "desc": "不看公式、不背术语，从“词元、书桌与概率接龙”开始，10 分钟建立清醒认知。",
        "href": "guide/01-how-ai-works/01-tokens-and-prediction.html",
        "action": "从第一张卡读起 →",
    },
    {
        "title": "想把 AI 用成称手工具，更高效地探究与创作",
        "desc": "先看“四步提问法”和“怎么选 AI 不花冤枉钱”，再直接套用实用工作流。",
        "href": "guide/03-inquiry-and-collaboration/01-four-step-asking.html",
        "action": "查看提问与协作 →",
    },
    {
        "title": "担心隐私泄露、换脸诈骗，或给长辈看",
        "desc": "直达可打印的家庭防骗三道防线，以及绝不能发给云端 AI 的隐私红线。",
        "href": "guide/04-safety-and-anti-scam/04-family-anti-scam-card.html",
        "action": "打开防骗口诀卡 →",
    },
    {
        "title": "带孩子一起学，或给自己的 AI 接工具箱",
        "desc": "查看分龄陪伴指南与家庭小约定，或走 AI 侧门一键把精选工具箱交给 AI 助手。",
        "href": "#ai-side-door",
        "action": "前往 AI 侧门与工具箱 →",
    },
]

ALL_GUIDE_CARDS: list[dict[str, str]] = []
for _topic in GUIDE_TOPICS:
    for _card in _topic["cards"]:
        ALL_GUIDE_CARDS.append(
            {
                "topic_id": _topic["id"],
                "topic_short": _topic["short"],
                "topic_title": _topic["title"],
                "slug": _card["slug"],
                "rel": f"{_topic['id']}/{_card['slug']}",
                "title": _card["title"],
                "summary": _card["summary"],
            }
        )

WORKFLOW_DOCS = [
    {
        "slug": "README",
        "title": "工作流总览与组装原则",
        "summary": "把干净的传统软件与轻量 AI 串成人主导的分步工作流，降低试错与隐私风险。",
    },
    {
        "slug": "voice-to-finished-doc",
        "title": "工作流 01：口述灵感 → 离线转写 → 协作改稿 → 导出成品",
        "summary": "先口述保留真实想法，再用 Buzz/whisper.cpp 离线转写、Markdown 理顺结构并导出文档。",
    },
    {
        "slug": "deep-inquiry-and-research",
        "title": "工作流 02：主题探究与学术调研",
        "summary": "用 OpenAlex、Zotero、Docling/MinerU 与 Obsidian 先建可信材料库，再人主导核验写作。",
    },
    {
        "slug": "private-local-files",
        "title": "工作流 03：家庭与个人私密文件全离线处理",
        "summary": "全程 100% 本地与局域网：LocalSend、BentoPDF、RAWGraphs 与 Buzz 守住家庭隐私。",
    },
    {
        "slug": "three-tier-writing-and-review",
        "title": "工作流 04：三级写作与审阅（原文、主协作与侧边栏监督）",
        "summary": "把原文、主协作与侧边栏质询拆成三级并三级封顶，附纯浏览器双标签页零配置法与本地 Agent 模式。",
    },
    {
        "slug": "multi-agent-review-and-audit",
        "title": "工作流 05：多 Agent 交叉审校与终审（代码维护与论文书稿通用）",
        "summary": "面向重要发布与论文终审的只读盲审、门禁前置与非对称 2 轮验证协议，附网页多标签页平替法与可复制提示词。",
    },
    {
        "slug": "open-protocols-and-refs",
        "title": "进阶参考：开放协议与 AI 安全框架",
        "summary": "面向开发者与 AI Agent 的 llms.txt、Agent Skills 安全扫描与 OWASP Agentic Top 10 参考。",
    },
]

TOOLBOX_DOCS = [
    {
        "slug": "writing-and-research",
        "title": "写作与学术调研",
        "category": "写作与调研",
        "summary": "Markdown、Zotero、Obsidian、OpenAlex、Docling 与 MinerU 等写作与文献工具。",
    },
    {
        "slug": "visual-and-docs",
        "title": "文档转换与视觉",
        "category": "文档与视觉",
        "summary": "Pandoc、BentoPDF、Mermaid、Excalidraw、RAWGraphs 与 Typst 等文档与图表工具。",
    },
    {
        "slug": "web-and-coding",
        "title": "建站与前端基础件",
        "category": "建站与开发",
        "summary": "GitHub、Cloudflare Pages 及零构建/React 双轨前端交互基础件。",
    },
    {
        "slug": "automation-and-daily",
        "title": "日常整理与离线转写",
        "category": "日常与自动化",
        "summary": "whisper.cpp、Buzz、LocalSend、yt-dlp、Miniflux / FreshRSS 等离线隐私与日常整理工具。",
    },
    {
        "slug": "VETTING_RULES",
        "title": "收录与反投毒核验标准",
        "category": "核验标准",
        "summary": "五条硬性收录底线、防投毒审查红线与双周人工维护节奏。",
    },
]

PLAYBOOK_CATEGORY = {
    "toolbox/writing-and-research.md": ("写作与调研", "toolbox/writing-and-research.html"),
    "toolbox/visual-and-docs.md": ("文档与视觉", "toolbox/visual-and-docs.html"),
    "toolbox/web-and-coding.md": ("建站与开发", "toolbox/web-and-coding.html"),
    "toolbox/automation-and-daily.md": ("日常与自动化", "toolbox/automation-and-daily.html"),
    "toolbox/VETTING_RULES.md": ("核验标准", "toolbox/VETTING_RULES.html"),
}

FILTER_CATEGORIES = ["全部", "写作与调研", "文档与视觉", "建站与开发", "日常与自动化"]


def slugify(text: str) -> str:
    """Create a stable anchor id from heading text."""
    cleaned = re.sub(r"[`*_~]", "", text).strip().lower()
    cleaned = re.sub(r"[^\w\u4e00-\u9fff\s-]", "", cleaned)
    cleaned = re.sub(r"[\s_]+", "-", cleaned).strip("-")
    return cleaned or "section"


def render_inline(text: str, rel_prefix: str = "") -> str:
    """Render inline Markdown syntax safely to HTML."""
    tokens: list[str] = []

    def stash(fragment: str) -> str:
        idx = len(tokens)
        tokens.append(fragment)
        return f"\x00T{idx}\x00"

    def repl_code(match: re.Match[str]) -> str:
        content = match.group(1)
        if re.fullmatch(r"https?://\S+", content.strip()):
            url = content.strip()
            esc_url = html.escape(url, quote=True)
            return stash(
                f'<a class="inline-url" href="{esc_url}" target="_blank" rel="noopener noreferrer">{esc_url}</a>'
            )
        return stash(f"<code>{html.escape(content)}</code>")

    work = re.sub(r"`([^`]+)`", repl_code, text)

    def repl_link(match: re.Match[str]) -> str:
        label = match.group(1)
        url = match.group(2).strip()
        rendered_label = html.escape(label)
        rendered_label = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", rendered_label)
        if url.startswith(("http://", "https://")):
            esc_url = html.escape(url, quote=True)
            return stash(
                f'<a href="{esc_url}" target="_blank" rel="noopener noreferrer">{rendered_label}</a>'
            )
        if url.startswith("mailto:"):
            esc_url = html.escape(url, quote=True)
            return stash(f'<a href="{esc_url}">{rendered_label}</a>')
        if url.endswith(".md"):
            url = url[:-3] + ".html"
        elif ".md#" in url:
            url = url.replace(".md#", ".html#", 1)
        if not url.startswith(("#", "/")):
            url = rel_prefix + url
        esc_url = html.escape(url, quote=True)
        return stash(f'<a href="{esc_url}">{rendered_label}</a>')

    work = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, work)
    work = html.escape(work)
    work = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", work)
    work = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", work)

    for idx, fragment in enumerate(tokens):
        work = work.replace(f"\x00T{idx}\x00", fragment)
    return work


def render_tool_cell(tool_raw: str) -> tuple[str, str]:
    """Turn '**Name** (`https://...`)' into clean clickable official tool names without raw URL clutter."""
    pat = re.compile(r"\*\*([^*]+)\*\*\s*\(`(https?://[^`]+)`\)")
    if not pat.search(tool_raw):
        return render_inline(tool_raw), re.sub(r"[`*]", "", tool_raw).strip()

    parts: list[str] = []
    plain_names: list[str] = []
    pos = 0
    for m in pat.finditer(tool_raw):
        between = tool_raw[pos : m.start()]
        if between:
            parts.append(render_inline(between))
        name = m.group(1).strip()
        url = m.group(2).strip()
        plain_names.append(name)
        esc_url = html.escape(url, quote=True)
        esc_name = html.escape(name)
        esc_title = html.escape(f"官方地址：{url}", quote=True)
        parts.append(
            f'<a class="tool-name-link" href="{esc_url}" target="_blank" rel="noopener noreferrer" title="{esc_title}">'
            f'{esc_name}<span class="ext-arrow" aria-hidden="true"> ↗</span></a>'
        )
        pos = m.end()
    tail = tool_raw[pos:]
    if tail:
        parts.append(render_inline(tail))
    return "".join(parts), " / ".join(plain_names)


def render_image_figure(line: str, rel_prefix: str = "") -> str | None:
    """Render a standalone Markdown image line into a semantic figure block."""
    m = re.match(r'^\s*!\[([^\]]*)\]\(([^)\s]+)(?:\s+"([^"]*)")?\)\s*$', line)
    if not m:
        return None
    alt_text = m.group(1).strip()
    src_url = m.group(2).strip()
    caption_text = (m.group(3) or "").strip()
    if not src_url.startswith(("http://", "https://", "/", "data:")):
        src_url = rel_prefix + src_url
    esc_src = html.escape(src_url, quote=True)
    esc_alt = html.escape(alt_text, quote=True)
    cap_html = (
        f"\n<figcaption>{render_inline(caption_text, rel_prefix)}</figcaption>"
        if caption_text
        else ""
    )
    return (
        '<figure class="diagram-figure card-figure">\n'
        f'<img src="{esc_src}" alt="{esc_alt}" loading="lazy">{cap_html}\n'
        '</figure>'
    )


def _parse_list_items(lines: list[str], start: int, ordered: bool, rel_prefix: str) -> tuple[str, int]:
    """Parse an ordered or unordered list, supporting indented continuation lines and nested sublists."""
    item_pat = re.compile(r"^(\s*)(\d+)\.\s+(.*)$") if ordered else re.compile(r"^(\s*)[-*]\s+(.*)$")
    base_match = item_pat.match(lines[start])
    assert base_match is not None
    base_indent = len(base_match.group(1))
    tag = "ol" if ordered else "ul"
    items_html: list[str] = []
    i = start

    while i < len(lines):
        line = lines[i]
        if not line.strip():
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines):
                next_m = item_pat.match(lines[j])
                if next_m and len(next_m.group(1)) == base_indent:
                    i = j
                    continue
                if lines[j].startswith(" " * (base_indent + 2)):
                    i = j
                    continue
            break

        m = item_pat.match(line)
        if m and len(m.group(1)) == base_indent:
            first_text = m.group(3) if ordered else m.group(2)
            parts: list[str] = [render_inline(first_text.strip(), rel_prefix)]
            sub_lines: list[str] = []
            i += 1
            while i < len(lines):
                nxt = lines[i]
                if not nxt.strip():
                    k = i + 1
                    while k < len(lines) and not lines[k].strip():
                        k += 1
                    if k < len(lines) and len(lines[k]) - len(lines[k].lstrip(" ")) > base_indent:
                        sub_lines.append("")
                        i += 1
                        continue
                    break
                nxt_indent = len(nxt) - len(nxt.lstrip(" "))
                if nxt_indent > base_indent:
                    sub_lines.append(nxt)
                    i += 1
                    continue
                break

            if sub_lines:
                sub_chunks: list[str] = []
                k = 0
                while k < len(sub_lines):
                    if not sub_lines[k].strip():
                        k += 1
                        continue
                    sl = sub_lines[k]
                    img_html = render_image_figure(sl, rel_prefix)
                    if img_html is not None:
                        sub_chunks.append(img_html)
                        k += 1
                    elif re.match(r"^\s*[-*]\s+", sl):
                        sub_html, k = _parse_list_items(sub_lines, k, False, rel_prefix)
                        sub_chunks.append(sub_html)
                    elif re.match(r"^\s*\d+\.\s+", sl):
                        sub_html, k = _parse_list_items(sub_lines, k, True, rel_prefix)
                        sub_chunks.append(sub_html)
                    else:
                        para_lines = [sl.strip()]
                        k += 1
                        while (
                            k < len(sub_lines)
                            and sub_lines[k].strip()
                            and not sub_lines[k].strip().startswith("![")
                            and not re.match(r"^\s*([-*]|\d+\.)\s+", sub_lines[k])
                        ):
                            para_lines.append(sub_lines[k].strip())
                            k += 1
                        sub_chunks.append(
                            f"<p>{render_inline(' '.join(para_lines), rel_prefix)}</p>"
                        )
                if len(sub_chunks) == 1 and sub_chunks[0].startswith("<p>"):
                    parts.append(sub_chunks[0])
                else:
                    parts.extend(sub_chunks)

            if len(parts) == 1:
                items_html.append(f"<li>{parts[0]}</li>")
            else:
                head = parts[0]
                rest = "\n".join(parts[1:])
                if head and not rest.startswith(("<p>", "<ul>", "<ol>")):
                    items_html.append(f"<li><p>{head}</p>\n{rest}</li>")
                elif rest.startswith("<p>"):
                    items_html.append(f"<li><p>{head}</p>\n{rest}</li>")
                else:
                    items_html.append(f"<li>{head}\n{rest}</li>")
        else:
            break

    return f"<{tag}>\n" + "\n".join(items_html) + f"\n</{tag}>", i


def render_blocks(lines: list[str], rel_prefix: str = "") -> str:
    """Render Markdown lines into HTML blocks."""
    out: list[str] = []
    i = 0
    n = len(lines)
    seen_ids: dict[str, int] = {}

    def unique_id(text: str) -> str:
        base = slugify(text)
        count = seen_ids.get(base, 0)
        seen_ids[base] = count + 1
        return base if count == 0 else f"{base}-{count}"

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        if stripped.startswith("```"):
            fence_lang = stripped[3:].strip().lower()
            code_lines: list[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            if i < n:
                i += 1
            raw_code = "\n".join(code_lines)
            if fence_lang == "mermaid" and ("本机终端窗口" in raw_code or "云端沙箱终端" in raw_code):
                out.append(TERMINAL_POSITION_DIAGRAM_HTML)
                continue
            code_text = html.escape(raw_code)
            out.append(
                '<div class="code-block-wrap">'
                '<div class="code-block-bar">'
                '<span class="code-block-label">可复制提示词 / 模板</span>'
                '<div class="code-block-actions">'
                '<span class="copy-code-feedback" role="status" aria-live="polite"></span>'
                '<button type="button" class="copy-code-btn">一键复制</button>'
                '</div>'
                '</div>'
                f'<pre><code>{code_text}</code></pre>'
                '</div>'
            )
            continue

        if re.match(r"^-{3,}$", stripped):
            out.append("<hr>")
            i += 1
            continue

        hm = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if hm:
            level = len(hm.group(1))
            content = hm.group(2).strip()
            hid = unique_id(content)
            out.append(f'<h{level} id="{hid}">{render_inline(content, rel_prefix)}</h{level}>')
            i += 1
            continue

        if stripped.startswith(">"):
            bq_lines: list[str] = []
            while i < n and (lines[i].strip().startswith(">")):
                bq_lines.append(re.sub(r"^>\s?", "", lines[i].lstrip()))
                i += 1
            inner = render_blocks(bq_lines, rel_prefix)
            out.append(f"<blockquote>\n{inner}\n</blockquote>")
            continue

        if re.match(r"^\d+\.\s+", line):
            list_html, i = _parse_list_items(lines, i, True, rel_prefix)
            out.append(list_html)
            continue

        if re.match(r"^[-*]\s+", line):
            list_html, i = _parse_list_items(lines, i, False, rel_prefix)
            out.append(list_html)
            continue

        img_html = render_image_figure(line, rel_prefix)
        if img_html is not None:
            out.append(img_html)
            i += 1
            continue

        para: list[str] = [stripped]
        i += 1
        while i < n:
            nxt = lines[i]
            ns = nxt.strip()
            if (
                not ns
                or ns.startswith("```")
                or ns.startswith("![")
                or re.match(r"^#{1,4}\s+", ns)
                or ns.startswith(">")
                or re.match(r"^-{3,}$", ns)
                or re.match(r"^\d+\.\s+", nxt)
                or re.match(r"^[-*]\s+", nxt)
            ):
                break
            para.append(ns)
            i += 1
        out.append(f"<p>{render_inline(' '.join(para), rel_prefix)}</p>")

    return "\n".join(out)


def render_guide_markdown(md_text: str) -> tuple[str, str]:
    """Render a guide card markdown file, wrapping '## 讲给孩子听' in a callout section."""
    lines = md_text.splitlines()
    title = ""
    if lines and lines[0].startswith("# "):
        title = lines[0][2:].strip()

    sections: list[tuple[str, list[str]]] = []
    current_kind = "normal"
    current_lines: list[str] = []

    for line in lines:
        if re.match(r"^##\s+(?:[一二三四五六七八九十]+、\s*)?讲给孩子听\s*$", line.strip()):
            if current_lines:
                sections.append((current_kind, current_lines))
            current_kind = "kids"
            current_lines = [line]
        elif current_kind == "kids" and re.match(r"^##\s+", line.strip()):
            sections.append((current_kind, current_lines))
            current_kind = "normal"
            current_lines = [line]
        else:
            current_lines.append(line)

    if current_lines:
        sections.append((current_kind, current_lines))

    html_parts: list[str] = []
    for kind, sec_lines in sections:
        if kind == "kids":
            heading_line = sec_lines[0]
            body_lines = sec_lines[1:]
            unwrapped: list[str] = []
            for bl in body_lines:
                if bl.lstrip().startswith(">"):
                    unwrapped.append(re.sub(r"^>\s?", "", bl.lstrip()))
                else:
                    unwrapped.append(bl)
            heading_text = re.sub(r"^##\s+", "", heading_line.strip())
            body_html = render_blocks(unwrapped)
            html_parts.append(
                f'<section class="kids-callout" aria-label="讲给孩子听">\n'
                f'<h2 id="{slugify(heading_text)}">{html.escape(heading_text)}</h2>\n'
                f"{body_html}\n"
                f"</section>"
            )
        else:
            html_parts.append(render_blocks(sec_lines))

    return title, "\n".join(html_parts)


def render_toolbox_markdown(md_text: str) -> tuple[str, str]:
    """Render a workflows/*.md or toolbox/*.md file and return (title, html_content)."""
    lines = md_text.splitlines()
    title = ""
    if lines and lines[0].startswith("# "):
        title = lines[0][2:].strip()
        title = re.sub(r"（`[^`]+`）", "", title)
        title = re.sub(r"\(`[^`]+`\)", "", title)
        title = title.replace("`", "").strip()
    return title, render_blocks(lines)


def parse_agent_index_table(md_text: str) -> tuple[str, list[dict[str, str]]]:
    """Extract last-verified date and Master Tool Routing Table rows from AGENT_INDEX.md."""
    m_date = re.search(r"Last verified:\s*`([^`]+)`", md_text)
    last_verified = m_date.group(1) if m_date else ""

    rows: list[dict[str, str]] = []
    in_table = False
    for line in md_text.splitlines():
        stripped = line.strip()
        if stripped.startswith("| 场景 / Task"):
            in_table = True
            continue
        if in_table:
            if stripped.startswith("| :---"):
                continue
            if not stripped.startswith("|"):
                break
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if len(cells) < 6:
                continue
            scene, tool_raw, when, tier, status, playbook_raw = cells[:6]
            pb_path = playbook_raw.strip("` ")
            category, pb_href = PLAYBOOK_CATEGORY.get(pb_path, ("其他", pb_path))
            tool_html, tool_plain = render_tool_cell(tool_raw)
            raw_search = re.sub(r"[`*]", "", tool_raw).strip()
            search_blob = " ".join([scene, tool_plain, raw_search, when, tier, status, category, pb_path]).lower()
            rows.append(
                {
                    "scene": scene,
                    "tool_html": tool_html,
                    "tool_plain": tool_plain,
                    "when": when,
                    "tier": tier,
                    "status": status,
                    "pb_path": pb_path,
                    "pb_href": pb_href,
                    "category": category,
                    "search": search_blob,
                }
            )
    return last_verified, rows


def build_header(root_prefix: str, is_home: bool = False) -> str:
    lobby_href = "#lobby" if is_home else f"{root_prefix}index.html#lobby"
    guides_href = "#guides" if is_home else f"{root_prefix}index.html#guides"
    workflows_href = "#workflows" if is_home else f"{root_prefix}index.html#workflows"
    toolbox_href = "#toolbox" if is_home else f"{root_prefix}index.html#toolbox"
    side_door_href = "#ai-side-door" if is_home else f"{root_prefix}index.html#ai-side-door"
    home_href = f"{root_prefix}index.html"
    return f"""<header class="site-header" id="site-header">
  <div class="header-inner">
    <a class="site-title" href="{home_href}">
      <img class="site-emblem" src="{root_prefix}eunofield-emblem-white-inline.svg" alt="" aria-hidden="true">
      <span class="site-title-zh">AI 协作图书馆</span><span class="site-title-en">Human-First AI Library</span>
    </a>
    <nav class="site-nav" id="site-nav" aria-label="主导航">
      <a href="{lobby_href}">大厅导览</a>
      <a href="{guides_href}">AI 通识</a>
      <a href="{workflows_href}">实用工作流</a>
      <a href="{side_door_href}">AI 侧门</a>
      <a href="{toolbox_href}">精选工具箱</a>
    </nav>
    <div class="header-actions">
      <a class="nav-share" href="{home_href}#support">分享</a>
      <a class="nav-support" href="https://eunofield.com/support?lang=zh" target="_blank" rel="noopener noreferrer">支持</a>
      <button type="button" class="nav-toggle" id="nav-toggle" aria-expanded="false" aria-controls="site-nav">
        <svg class="nav-toggle-icon" width="15" height="15" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M2.5 4.25h11M2.5 8h11M2.5 11.75h11" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>
        <span class="nav-toggle-label">菜单</span>
      </button>
    </div>
  </div>
</header>"""


def build_footer(root_prefix: str = "", is_home: bool = False) -> str:
    support_item = "" if is_home else """
      <span aria-hidden="true">·</span>
      <a href="https://eunofield.com/support?lang=zh" target="_blank" rel="noopener noreferrer">支持与赞助</a>"""
    return f"""<footer class="site-footer">
  <div class="footer-inner">
    <p class="footer-copy"><span class="footer-meta"><img class="footer-emblem" src="{root_prefix}eunofield-emblem-white-inline.svg" alt="" aria-hidden="true"><span>© 2026 <a href="https://eunofield.com" target="_blank" rel="noopener noreferrer">Eunofield 晴旷之野</a> · AI 协作图书馆 (PolyForm Noncommercial 1.0.0)</span></span></p>
    <p class="footer-links">
      <a href="https://eunofield.com" target="_blank" rel="noopener noreferrer">eunofield.com</a>{support_item}
      <span aria-hidden="true">·</span>
      商业授权联系：<a href="mailto:hello@eunofield.com">hello@eunofield.com</a>
    </p>
    <p class="footer-source-note">源码公开 · 个人及非商业使用免费，商业使用欢迎联系</p>
  </div>
</footer>"""


def build_page_shell(
    title: str,
    description: str,
    body_html: str,
    root_prefix: str = "",
    is_home: bool = False,
) -> str:
    esc_title = html.escape(title)
    esc_desc = html.escape(description, quote=True)
    return f"""<!DOCTYPE html>
<html lang="zh-Hans">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc_title}</title>
  <meta name="description" content="{esc_desc}">
  <link rel="icon" type="image/svg+xml" href="{root_prefix}favicon.svg">
  <link rel="stylesheet" href="{root_prefix}styles.css?v=20261231r1">
</head>
<body>
<a class="skip-link" href="#main-content">跳至主要内容</a>
{build_header(root_prefix, is_home=is_home)}
<div id="main-content" tabindex="-1">
{body_html}
</div>
{build_footer(root_prefix, is_home=is_home)}
<script src="{root_prefix}main.js?v=20261231r1" defer></script>
</body>
</html>
"""


def build_toc_links(current_kind: str, current_key: str, root_prefix: str) -> str:
    topic_blocks = []
    for topic in GUIDE_TOPICS:
        card_items = []
        for card in topic["cards"]:
            key = f"{topic['id']}/{card['slug']}"
            cls = ' class="is-active" aria-current="page"' if (current_kind == "guide" and current_key == key) else ""
            card_items.append(
                f'<li><a href="{root_prefix}guide/{key}.html"{cls}>{html.escape(card["title"])}</a></li>'
            )
        topic_blocks.append(
            f'<div class="toc-sub">'
            f'<p class="toc-subhead">{html.escape(topic["title"])}</p>'
            f'<ul>{"".join(card_items)}</ul>'
            f'</div>'
        )

    wf_items = []
    for w in WORKFLOW_DOCS:
        cls = ' class="is-active" aria-current="page"' if (current_kind == "workflow" and current_key == w["slug"]) else ""
        wf_items.append(
            f'<li><a href="{root_prefix}workflows/{w["slug"]}.html"{cls}>{html.escape(w["title"])}</a></li>'
        )
    tb_items = []
    for t in TOOLBOX_DOCS:
        cls = ' class="is-active" aria-current="page"' if (current_kind == "toolbox" and current_key == t["slug"]) else ""
        tb_items.append(
            f'<li><a href="{root_prefix}toolbox/{t["slug"]}.html"{cls}>{html.escape(t["title"])}</a></li>'
        )
    return f"""<div class="toc-group">
  <p class="toc-heading">AI 通识卡片</p>
  {"".join(topic_blocks)}
</div>
<div class="toc-group">
  <p class="toc-heading">实用工作流</p>
  <ul>{"".join(wf_items)}</ul>
</div>
<div class="toc-group">
  <p class="toc-heading">精选工具箱</p>
  <ul>{"".join(tb_items)}</ul>
</div>
<div class="toc-group">
  <p class="toc-heading">给 AI 助手</p>
  <ul>
    <li><a href="{GITHUB_REPO_URL}" target="_blank" rel="noopener noreferrer">GitHub 仓库（AI 侧门）↗</a></li>
    <li><a href="{AGENT_RAW_URL}" target="_blank" rel="noopener noreferrer">AGENT_INDEX.md 原文 ↗</a></li>
  </ul>
</div>"""


def build_search_index_data(tools: list[dict[str, str]]) -> list[dict[str, str]]:
    """Build lightweight global search records for the Lobby Directory."""
    items: list[dict[str, str]] = []
    for card in ALL_GUIDE_CARDS:
        items.append(
            {
                "type": f"AI 通识 · {card['topic_short']}",
                "title": card["title"],
                "desc": card["summary"],
                "href": f"guide/{card['rel']}.html",
                "q": f"{card['title']} {card['summary']} {card['topic_title']} {card['topic_short']}".lower(),
            }
        )
    for w in WORKFLOW_DOCS:
        items.append(
            {
                "type": "实用工作流",
                "title": w["title"],
                "desc": w["summary"],
                "href": f"workflows/{w['slug']}.html",
                "q": f"{w['title']} {w['summary']} 工作流 协议".lower(),
            }
        )
    for row in tools:
        items.append(
            {
                "type": f"精选工具 · {row['category']}",
                "title": f"{row['tool_plain']}（{row['scene']}）",
                "desc": f"{row['when']} · {row['tier']}",
                "href": row["pb_href"],
                "q": row["search"],
            }
        )
    return items


def build_home_page(last_verified: str, tools: list[dict[str, str]]) -> str:
    lobby_path_cards = []
    for p in LOBBY_PATHS:
        lobby_path_cards.append(
            f'<a class="path-card" href="{html.escape(p["href"], quote=True)}">'
            f'<h3>{html.escape(p["title"])}</h3>'
            f'<p>{html.escape(p["desc"])}</p>'
            f'<span class="path-action">{html.escape(p["action"])}</span>'
            f"</a>"
        )

    map_nodes = []
    topic_tabs = [
        f'<button type="button" class="topic-tab is-active" data-topic-filter="all" aria-pressed="true">全部主题（{len(ALL_GUIDE_CARDS)}）</button>'
    ]
    topic_shelves = []

    for topic in GUIDE_TOPICS:
        tid = topic["id"]
        count = len(topic["cards"])
        map_nodes.append(
            f'<button type="button" class="kmap-node" data-topic-jump="{html.escape(tid, quote=True)}">'
            f'<span class="kmap-node-title">{html.escape(topic["short"])}</span>'
            f'<span class="kmap-node-meta">{count} 张卡片 · {html.escape(topic["map_note"])}</span>'
            f"</button>"
        )
        topic_tabs.append(
            f'<button type="button" class="topic-tab" data-topic-filter="{html.escape(tid, quote=True)}" aria-pressed="false">'
            f'{html.escape(topic["short"])}（{count}）</button>'
        )

        cards_html = []
        for card in topic["cards"]:
            href = f"guide/{tid}/{card['slug']}.html"
            cards_html.append(
                f'<a class="guide-card" href="{href}">'
                f'<h4>{html.escape(card["title"])}</h4>'
                f'<p>{html.escape(card["summary"])}</p>'
                f"</a>"
            )
        grid_cls = "guide-grid guide-grid--three" if count == 3 else "guide-grid"
        topic_shelves.append(
            f'<div class="topic-shelf" id="topic-{html.escape(tid, quote=True)}" data-topic-id="{html.escape(tid, quote=True)}">'
            f'<div class="topic-shelf-head">'
            f'<h3>{html.escape(topic["title"])}</h3>'
            f'<p>{html.escape(topic["intro"])}</p>'
            f"</div>"
            f'<div class="{grid_cls}">{"".join(cards_html)}</div>'
            f"</div>"
        )

    workflow_cards = []
    for idx, w in enumerate(WORKFLOW_DOCS):
        cls = "workflow-card workflow-card--featured" if (idx == 0 or w["slug"] == "open-protocols-and-refs") else "workflow-card"
        workflow_cards.append(
            f'<a class="{cls}" href="workflows/{w["slug"]}.html">'
            f'<h3>{html.escape(w["title"])}</h3>'
            f'<p>{html.escape(w["summary"])}</p>'
            f"</a>"
        )

    filter_btns = []
    for idx, cat in enumerate(FILTER_CATEGORIES):
        active = " is-active" if idx == 0 else ""
        pressed = "true" if idx == 0 else "false"
        filter_btns.append(
            f'<button type="button" class="filter-btn{active}" data-filter="{html.escape(cat, quote=True)}" aria-pressed="{pressed}">{html.escape(cat)}</button>'
        )

    rows_html = []
    for row in tools:
        rows_html.append(
            f'<tr data-category="{html.escape(row["category"], quote=True)}" data-search="{html.escape(row["search"], quote=True)}">'
            f'<td data-label="场景">{html.escape(row["scene"])}</td>'
            f'<td data-label="推荐工具">{row["tool_html"]}</td>'
            f'<td data-label="适用场景">{html.escape(row["when"])}</td>'
            f'<td data-label="费用与隐私">{html.escape(row["tier"])}</td>'
            f'<td data-label="核验状态">{html.escape(row["status"])}</td>'
            f'<td data-label="详情"><a class="table-link" href="{html.escape(row["pb_href"], quote=True)}">{html.escape(row["category"])} →</a></td>'
            f"</tr>"
        )

    playbook_links = []
    for t in TOOLBOX_DOCS:
        cls = "playbook-link playbook-link--featured" if t["slug"] == "VETTING_RULES" else "playbook-link"
        playbook_links.append(
            f'<a class="{cls}" href="toolbox/{t["slug"]}.html">'
            f'<strong>{html.escape(t["title"])}</strong>'
            f'<span>{html.escape(t["summary"])}</span>'
            f"</a>"
        )

    verified_note = f"最近核验：{html.escape(last_verified)}" if last_verified else ""
    prompt_preview = f"{AGENT_PROMPT_PREFIX}{AGENT_RAW_URL}{AGENT_PROMPT_SUFFIX}"

    body = f"""<main class="container home-main">
  <section class="intro-block" aria-labelledby="page-title">
    <h1 id="page-title">AI 协作图书馆</h1>
    <p class="intro-subtitle">Human-First AI Library · 源码公开 · 个人及非商业使用免费</p>
    <div class="manifesto" aria-label="开馆宣言">
      <p class="manifesto-zh">工具为人而生，书库为智识而建。这里不提供“用 AI 替代你”的捷径，只收录帮每个人把 AI 用成称手工具、更好地探究世界与创作表达的 AI 通识卡片、干净工具与实用工作流参考。</p>
      <p class="manifesto-en" lang="en">Built to make humans more capable, not replaceable. A curated library of plain-language AI knowledge cards, clean tools, and human-led workflows for inquiry, creation, and intellectual growth.</p>
    </div>
  </section>

  <section id="lobby" class="home-section lobby-section" aria-labelledby="lobby-heading">
    <div class="section-head">
      <h2 id="lobby-heading">入馆导览</h2>
      <p class="section-meta">先按来意找入口，或直接搜全馆卡片、工作流与工具</p>
    </div>

    <div class="lobby-search-box">
      <label class="search-label" for="lobby-search">全馆检索</label>
      <input id="lobby-search" class="lobby-search-input" type="search" placeholder="搜全馆：防骗、孩子、PDF、转写…" autocomplete="off">
      <div id="lobby-search-results" class="lobby-search-results" hidden aria-live="polite"></div>
    </div>

    <div class="floor-map" aria-label="全馆楼层导览">
      <a class="floor-item" href="#guides">
        <span class="floor-label">一楼 · AI 通识卡片</span>
        <span class="floor-desc">{len(GUIDE_TOPICS)} 大主题 · {len(ALL_GUIDE_CARDS)} 张卡片，每张 2–3 分钟读完</span>
      </a>
      <a class="floor-item" href="#workflows">
        <span class="floor-label">二楼 · 实用工作流</span>
        <span class="floor-desc">5 套常见任务步骤 · 总览与开放协议参考</span>
      </a>
      <a class="floor-item" href="#toolbox">
        <span class="floor-label">三楼 · 精选工具箱与 AI 侧门</span>
        <span class="floor-desc">{len(tools)} 款官方直链工具 · 一键复制给 AI 助手</span>
      </a>
    </div>

    <div class="path-grid" aria-label="按来意选择起点">
      {"".join(lobby_path_cards)}
    </div>
  </section>

  <section id="guides" class="home-section" aria-labelledby="guides-heading">
    <div class="section-head">
      <h2 id="guides-heading">AI 通识卡片</h2>
      <p class="section-meta">{len(GUIDE_TOPICS)} 大主题 · {len(ALL_GUIDE_CARDS)} 张卡片 · 每张 2–3 分钟读完，均附「讲给孩子听」</p>
    </div>

    <div class="kmap-wrap" aria-label="AI 通识知识脉络图">
      <div class="kmap-hub">
        <span class="kmap-hub-title">以人为先 · AI 协作通识脉络</span>
        <span class="kmap-hub-sub">点击任意主题节点，直接聚焦对应书架；按顺序读或按需跳读皆可</span>
      </div>
      <div class="kmap-nodes">
        {"".join(map_nodes)}
      </div>
    </div>

    <div class="topic-tabs" role="group" aria-label="按主题切换书架">
      {"".join(topic_tabs)}
    </div>

    <div class="topic-shelves">
      {"".join(topic_shelves)}
    </div>
  </section>

  <section id="workflows" class="home-section" aria-labelledby="workflows-heading">
    <div class="section-head">
      <h2 id="workflows-heading">实用工作流</h2>
      <p class="section-meta">人主导的常见任务步骤 · 附开发者与 AI 协议参考</p>
    </div>
    <div class="workflow-grid">
      {"".join(workflow_cards)}
    </div>
  </section>

  <section id="ai-side-door" class="home-section side-door-section" aria-labelledby="side-door-heading">
    <div class="agent-strip">
      <div class="agent-strip-row">
        <div class="agent-strip-copy">
          <div class="side-door-title-line">
            <h2 id="side-door-heading">AI 侧门：给 AI 助手的直连入口</h2>
          </div>
          <p class="side-door-desc">点一下复制提示词，直接发给你的 AI 助手，它就会按这份清单帮你挑干净工具、搭执行步骤；开发者也可直接读取仓库里的 <code>AGENT_INDEX.md</code>、<code>workflows/</code> 与 <code>toolbox/</code>。</p>
        </div>
        <div class="agent-actions">
          <button type="button" id="copy-agent-prompt" class="btn-primary">一键复制给 AI 的提示词</button>
          <a class="btn-secondary" href="{GITHUB_REPO_URL}" target="_blank" rel="noopener noreferrer">GitHub 仓库 ↗</a>
          <a class="text-link" href="{AGENT_RAW_URL}" target="_blank" rel="noopener noreferrer">AGENT_INDEX.md ↗</a>
          <a class="text-link" href="{GITHUB_REPO_URL}/blob/main/skills/human-first-collaboration/SKILL.md" target="_blank" rel="noopener noreferrer">协作 Skill ↗</a>
          <a class="text-link" href="{GITHUB_REPO_URL}/blob/main/skills/workflow-audit/SKILL.md" target="_blank" rel="noopener noreferrer">工作流体检 Skill ↗</a>
          <a class="text-link" href="toolbox/VETTING_RULES.html">核验标准</a>
        </div>
      </div>
      <p id="copy-feedback" class="copy-feedback" role="status" aria-live="polite"></p>
      <div class="agent-prompt-box">
        <p class="agent-prompt-label">发给 AI 助手的提示词全文（点击上方按钮复制的就是以下内容）：</p>
        <p class="agent-prompt-preview"><span id="prompt-preview-text">{html.escape(prompt_preview)}</span></p>
      </div>
    </div>
  </section>

  <section id="toolbox" class="home-section" aria-labelledby="toolbox-heading">
    <div class="section-head">
      <h2 id="toolbox-heading">精选工具箱</h2>
      <p class="section-meta">{verified_note} · 点击工具名直达官网</p>
    </div>
    <div class="tool-controls">
      <label class="search-label" for="tool-search">筛选工具</label>
      <input id="tool-search" class="tool-search" type="search" placeholder="搜索工具名、场景或费用隐私…" autocomplete="off">
      <div class="filter-group" role="group" aria-label="按场景筛选">
        {"".join(filter_btns)}
      </div>
    </div>
    <div class="table-wrap">
      <table class="tool-table" id="tool-table">
        <thead>
          <tr>
            <th scope="col">场景</th>
            <th scope="col">推荐工具</th>
            <th scope="col">适用场景</th>
            <th scope="col">费用与隐私</th>
            <th scope="col">核验状态</th>
            <th scope="col">详情</th>
          </tr>
        </thead>
        <tbody>
          {"".join(rows_html)}
        </tbody>
      </table>
      <p id="tool-empty" class="tool-empty" hidden>没有匹配的工具条目，请换个关键词或切换分类。</p>
    </div>

    <div class="playbooks-block">
      <h3 class="playbooks-heading">场景分册与核验规则</h3>
      <div class="playbook-list">
        {"".join(playbook_links)}
      </div>
    </div>
  </section>

  <section id="support" class="home-section" aria-labelledby="support-heading">
    <div class="section-head">
      <h2 id="support-heading">分享与支持</h2>
      <p class="section-meta">源码公开 · 个人及非商业使用免费</p>
    </div>
    <p class="support-desc">本项目不设付费门槛（限个人及非商业使用）。如果这些卡片和工具箱对你有帮助，欢迎分享给身边的朋友或家人；也欢迎自愿支持项目持续维护。</p>
    <div class="support-actions">
      <button type="button" id="share-library-btn" class="btn-primary">分享给朋友</button>
      <a class="btn-secondary" href="https://eunofield.com/support?lang=zh" target="_blank" rel="noopener noreferrer">支持项目 →</a>
    </div>
    <p id="share-feedback" class="copy-feedback" role="status" aria-live="polite"></p>
  </section>
</main>"""

    return build_page_shell(
        title="AI 协作图书馆 · Human-First AI Library",
        description="工具为人而生，书库为智识而建。面向普通读者、家庭、学生与 AI 助手的 AI 通识卡片、精选工具箱与人类主导实用工作流参考（源码公开，个人及非商业使用免费）。",
        body_html=body,
        root_prefix="",
        is_home=True,
    )


def get_git_dates(path: Path) -> tuple[str, str]:
    """Return (published_date, updated_date) in YYYY-MM-DD from git history."""
    rel = path.relative_to(ROOT).as_posix()
    try:
        res = subprocess.run(
            ["git", "log", "--follow", "--format=%cs", "--", rel],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            check=False,
        )
        dates = [ln.strip() for ln in res.stdout.splitlines() if ln.strip()]
        if dates:
            return dates[-1], dates[0]
    except OSError:
        pass
    today = datetime.date.today().isoformat()
    return today, today


def build_article_page(
    current_kind: str,
    current_key: str,
    doc_title: str,
    article_html: str,
    prev_link: tuple[str, str] | None,
    next_link: tuple[str, str] | None,
    root_prefix: str = "../",
    topic_label: str = "",
    topic_id: str = "",
    published_date: str = "",
    updated_date: str = "",
) -> str:
    toc_html = build_toc_links(current_kind, current_key, root_prefix)
    prev_label = "← 上一张" if current_kind == "guide" else "← 上一篇"
    next_label = "下一张 →" if current_kind == "guide" else "下一篇 →"

    nav_parts: list[str] = []
    if prev_link:
        nav_parts.append(
            f'<a class="pager-link pager-prev" href="{html.escape(prev_link[1], quote=True)}">'
            f'<span class="pager-dir">{prev_label}</span><span class="pager-title">{html.escape(prev_link[0])}</span></a>'
        )
    else:
        nav_parts.append("<span></span>")
    if next_link:
        nav_parts.append(
            f'<a class="pager-link pager-next" href="{html.escape(next_link[1], quote=True)}">'
            f'<span class="pager-dir">{next_label}</span><span class="pager-title">{html.escape(next_link[0])}</span></a>'
        )

    topic_badge_html = (
        f'<p class="card-breadcrumb"><a href="{root_prefix}index.html#topic-{html.escape(topic_id, quote=True)}">← {html.escape(topic_label)}</a></p>\n'
        if topic_label and topic_id
        else ""
    )
    if published_date or updated_date:
        pub = published_date or updated_date
        upd = updated_date or published_date
        dates_html = f'<p class="doc-dates">上线时间：{html.escape(pub)} · 最近更新：{html.escape(upd)}</p>'
        if "</h1>" in article_html:
            article_html = article_html.replace("</h1>", f"</h1>\n{dates_html}", 1)
        else:
            article_html = f"{dates_html}\n{article_html}"

    body = f"""<div class="container doc-layout">
  <aside class="doc-sidebar" aria-label="目录">
    <nav class="desktop-toc">
      {toc_html}
    </nav>
  </aside>
  <main class="doc-main">
    <details class="mobile-toc">
      <summary>目录切换</summary>
      <nav aria-label="移动端目录">
        {toc_html}
      </nav>
    </details>
    <article class="prose">
      {topic_badge_html}{article_html}
    </article>
    <nav class="doc-pager" aria-label="上下篇导航">
      {"".join(nav_parts)}
    </nav>
  </main>
</div>"""

    return build_page_shell(
        title=f"{doc_title} · AI 协作图书馆",
        description=f"AI 协作图书馆：{doc_title}（Eunofield 晴旷之野 制作，源码公开，个人及非商业使用免费）。",
        body_html=body,
        root_prefix=root_prefix,
        is_home=False,
    )


STYLES_CSS = """\
:root {
  --bg: #F8F8F5;
  --bg-subtle: #EFEFE9;
  --bg-kids: #F0F5F2;
  --accent: #174536;
  --accent-hover: #0F3126;
  --accent-soft: rgba(23, 69, 54, 0.08);
  --ink: #14211C;
  --ink-muted: #4A5953;
  --border: rgba(20, 33, 28, 0.12);
  --header-bg: rgba(248, 248, 245, 0.94);

  --font-serif: "Iowan Old Style", "Palatino Linotype", "Book Antiqua", "Songti SC", "STSong", Georgia, serif;
  --font-sans: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
}

*,
*::before,
*::after {
  box-sizing: border-box;
}

html {
  scroll-behavior: smooth;
  scroll-padding-top: 5.5rem;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

body {
  margin: 0;
  background-color: var(--bg);
  color: var(--ink);
  font-family: var(--font-sans);
  font-size: 1rem;
  line-height: 1.85;
  text-rendering: optimizeLegibility;
  overflow-x: clip;
}

a {
  color: var(--accent);
  text-decoration: underline;
  text-decoration-color: rgba(23, 69, 54, 0.35);
  text-underline-offset: 0.2em;
  transition: color 160ms ease, text-decoration-color 160ms ease;
}

a:hover {
  color: var(--accent-hover);
  text-decoration-color: var(--accent-hover);
}

.skip-link {
  position: absolute;
  left: -9999px;
  top: 0;
  z-index: 200;
  background: #174536;
  color: #FFFFFF;
  padding: 0.6rem 1rem;
  font-size: 0.875rem;
  text-decoration: none;
}
.skip-link:focus {
  left: 0.75rem;
  top: 0.75rem;
  outline: 2px solid #C8B898;
  outline-offset: 2px;
}
#main-content:focus {
  outline: none;
}

a:focus-visible,
button:focus-visible,
input:focus-visible,
summary:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

.site-header a:focus-visible,
.site-header button:focus-visible,
.site-footer a:focus-visible,
.site-footer button:focus-visible {
  outline-color: #C8B898;
}

code {
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  font-size: 0.9em;
  background-color: var(--bg-subtle);
  padding: 0.12em 0.35em;
  border-radius: 3px;
  color: var(--ink);
  word-break: break-word;
}

.inline-url {
  word-break: break-all;
  font-size: 0.9em;
}

.container {
  width: 100%;
  max-width: 1080px;
  margin: 0 auto;
  padding-left: clamp(1rem, 4vw, 2.5rem);
  padding-right: clamp(1rem, 4vw, 2.5rem);
}

/* Header */
.site-header {
  position: sticky;
  top: 0;
  z-index: 20;
  background-color: #174536;
  color: #FFFFFF;
  border-bottom: 1px solid rgba(200, 184, 152, 0.30);
}

.header-inner {
  max-width: 1080px;
  margin: 0 auto;
  padding: 0.78rem clamp(1rem, 4vw, 2.5rem);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem 1.15rem;
  flex-wrap: wrap;
}

.site-title {
  display: inline-flex;
  align-items: baseline;
  gap: 0.5rem;
  font-family: var(--font-serif);
  font-weight: 700;
  font-size: 1.12rem;
  line-height: 1;
  color: #FFFFFF;
  text-decoration: none;
  white-space: nowrap;
}

.site-emblem {
  display: block;
  height: 0.62em;
  width: auto;
  flex-shrink: 0;
}

.site-title-zh {
  letter-spacing: 0.02em;
}

.site-title-en {
  display: inline-flex;
  align-items: center;
  font-size: 0.82rem;
  font-weight: 500;
  color: rgba(248, 248, 245, 0.76);
  letter-spacing: -0.01em;
}

.site-title-en::before {
  content: "";
  display: inline-block;
  width: 1px;
  height: 0.76em;
  margin: 0 0.45rem 0 0;
  background-color: rgba(200, 184, 152, 0.42);
}

.site-nav {
  display: flex;
  align-items: center;
  gap: 1.1rem;
  flex-wrap: wrap;
  font-size: 0.88rem;
}

.site-nav a {
  color: rgba(248, 248, 245, 0.82);
  text-decoration: none;
  white-space: nowrap;
  transition: color 0.16s ease;
}

.site-nav a:hover {
  color: #FFFFFF;
}

.header-actions {
  display: inline-flex;
  align-items: center;
  gap: 0.7rem;
}

.nav-share {
  font-size: 0.84rem;
  font-weight: 600;
  color: #FFFFFF;
  text-decoration: none;
  border: 1px solid rgba(200, 184, 152, 0.45);
  background-color: rgba(255, 255, 255, 0.10);
  padding: 0.24rem 0.68rem;
  border-radius: 4px;
  white-space: nowrap;
  transition: background-color 0.16s ease, border-color 0.16s ease;
}

.nav-share:hover {
  background-color: rgba(255, 255, 255, 0.18);
  border-color: #C8B898;
}

.nav-support {
  font-size: 0.84rem;
  font-weight: 500;
  color: rgba(248, 248, 245, 0.82);
  text-decoration: none;
  white-space: nowrap;
  transition: color 0.16s ease;
}

.nav-support:hover {
  color: #FFFFFF;
}

.nav-toggle {
  display: none;
  appearance: none;
  align-items: center;
  justify-content: center;
  gap: 0.28rem;
  padding: 0.28rem 0.52rem;
  border: 1px solid rgba(200, 184, 152, 0.45);
  border-radius: 4px;
  background-color: rgba(255, 255, 255, 0.10);
  color: #FFFFFF;
  font-family: var(--font-sans);
  font-size: 0.78rem;
  font-weight: 500;
  line-height: 1;
  cursor: pointer;
  white-space: nowrap;
  transition: background-color 0.16s ease, border-color 0.16s ease;
}

.nav-toggle:hover,
.nav-toggle:focus-visible {
  background-color: rgba(255, 255, 255, 0.18);
  border-color: #C8B898;
}

.nav-toggle[aria-expanded="true"] {
  background-color: rgba(248, 248, 245, 0.20);
  border-color: #C8B898;
}

.nav-toggle-icon {
  display: block;
  flex-shrink: 0;
}

@media (max-width: 960px) {
  .site-title-en {
    display: none;
  }
}

/* Home */
.home-main {
  padding-top: 2rem;
  padding-bottom: 3.5rem;
}

.intro-block h1 {
  font-family: var(--font-serif);
  font-size: clamp(1.75rem, 3.2vw, 2.35rem);
  line-height: 1.25;
  margin: 0 0 0.25rem;
  color: var(--ink);
}

.intro-subtitle {
  margin: 0 0 1rem;
  color: var(--ink-muted);
  font-size: 0.9rem;
  letter-spacing: 0.01em;
}

.manifesto {
  margin: 0;
  padding: 0.85rem 1.1rem;
  border-left: 3px solid rgba(23, 69, 54, 0.35);
  background-color: var(--bg-subtle);
  border-radius: 0 4px 4px 0;
  max-width: 72ch;
}

.manifesto-zh {
  margin: 0 0 0.4rem;
  color: var(--ink);
  font-size: 0.98rem;
  line-height: 1.75;
}

.manifesto-en {
  margin: 0;
  color: var(--ink-muted);
  font-family: var(--font-serif);
  font-size: 0.92rem;
  line-height: 1.6;
  font-style: italic;
}

.sr-only-copy {
  position: fixed;
  top: -9999px;
  left: -9999px;
  opacity: 0;
  pointer-events: none;
}

/* Lobby Directory */
.lobby-search-box {
  position: relative;
  margin-bottom: 1.25rem;
}

.lobby-search-input {
  width: 100%;
  padding: 0.78rem 1.05rem;
  border: 1.5px solid rgba(23, 69, 54, 0.3);
  border-radius: 6px;
  background-color: #FFFFFF;
  color: var(--ink);
  font-family: var(--font-sans);
  font-size: 0.98rem;
  box-shadow: 0 1px 2px rgba(20, 33, 28, 0.04);
  transition: border-color 160ms ease, box-shadow 160ms ease;
}

.lobby-search-input:focus {
  border-color: var(--accent);
  box-shadow: 0 0 0 3px var(--accent-soft);
}

.lobby-search-results {
  margin-top: 0.45rem;
  background-color: #FFFFFF;
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 0.35rem 0;
}

.lobby-result-item {
  display: flex;
  flex-direction: column;
  gap: 0.1rem;
  padding: 0.55rem 0.9rem;
  text-decoration: none;
  color: inherit;
  border-bottom: 1px solid var(--border);
  transition: background-color 140ms ease;
}

.lobby-result-item:last-child {
  border-bottom: 0;
}

.lobby-result-item:hover {
  background-color: var(--bg-kids);
}

.lobby-result-type {
  font-size: 0.8125rem;
  color: var(--accent);
  font-weight: 600;
}

.lobby-result-title {
  font-size: 0.94rem;
  font-weight: 600;
  color: var(--ink);
  line-height: 1.4;
}

.lobby-result-desc {
  font-size: 0.85rem;
  color: var(--ink-muted);
  line-height: 1.5;
}

.lobby-result-empty {
  margin: 0;
  padding: 0.75rem 0.9rem;
  font-size: 0.88rem;
  color: var(--ink-muted);
}

.floor-map {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  border-top: 1px solid var(--border);
  border-bottom: 1px solid var(--border);
  margin-bottom: 1.35rem;
}

.floor-item {
  display: flex;
  flex-direction: column;
  gap: 0.14rem;
  padding: 0.72rem 1rem;
  background-color: transparent;
  border-right: 1px solid var(--border);
  text-decoration: none;
  color: inherit;
  transition: background-color 160ms ease;
}

.floor-item:first-child {
  padding-left: 0.35rem;
}

.floor-item:last-child {
  border-right: 0;
  padding-right: 0.35rem;
}

.floor-item:hover {
  background-color: var(--accent-soft);
}

.floor-label {
  font-family: var(--font-serif);
  font-size: 0.95rem;
  font-weight: 700;
  color: var(--accent);
}

.floor-desc {
  font-size: 0.83rem;
  color: var(--ink-muted);
  line-height: 1.5;
}

.path-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.85rem;
}

.path-card {
  display: flex;
  flex-direction: column;
  gap: 0.3rem;
  padding: 0.95rem 1.1rem;
  background-color: #FFFFFF;
  border: 1px solid var(--border);
  border-radius: 4px;
  text-decoration: none;
  color: inherit;
  transition: border-color 160ms ease, background-color 160ms ease;
}

.path-card:hover {
  border-color: var(--accent);
  background-color: var(--bg-kids);
}

.path-card h3 {
  font-family: var(--font-serif);
  font-size: 1.02rem;
  line-height: 1.4;
  margin: 0;
  color: var(--ink);
}

.path-card p {
  margin: 0;
  font-size: 0.88rem;
  color: var(--ink-muted);
  line-height: 1.6;
  flex: 1;
}

.path-action {
  font-size: 0.85rem;
  font-weight: 600;
  color: var(--accent);
  margin-top: 0.2rem;
}

/* Knowledge Map & Topic Tabs */
.kmap-wrap {
  background-color: var(--bg-subtle);
  border: 1px solid var(--border);
  border-radius: 4px;
  padding: 1rem 1.1rem;
  margin-bottom: 1.15rem;
}

.kmap-hub {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  justify-content: space-between;
  gap: 0.25rem 1rem;
  padding-bottom: 0.75rem;
  margin-bottom: 0.85rem;
  border-bottom: 1px dashed rgba(23, 69, 54, 0.25);
}

.kmap-hub-title {
  font-family: var(--font-serif);
  font-size: 1.02rem;
  font-weight: 700;
  color: var(--accent);
}

.kmap-hub-sub {
  font-size: 0.85rem;
  color: var(--ink-muted);
}

.kmap-nodes {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 0.6rem;
}

.kmap-node {
  appearance: none;
  text-align: left;
  display: flex;
  flex-direction: column;
  gap: 0.22rem;
  padding: 0.68rem 0.78rem;
  background-color: #FFFFFF;
  border: 1px solid var(--border);
  border-top: 3px solid rgba(23, 69, 54, 0.32);
  border-radius: 4px;
  cursor: pointer;
  font-family: var(--font-sans);
  transition: border-color 160ms ease, background-color 160ms ease, transform 160ms ease;
}

.kmap-node:hover {
  border-color: var(--accent);
  background-color: var(--bg-kids);
  transform: translateY(-1px);
}

.kmap-node.is-selected {
  border-color: var(--accent);
  border-top-color: var(--accent);
  background-color: var(--bg-kids);
}

.kmap-node-title {
  font-family: var(--font-serif);
  font-size: 0.94rem;
  font-weight: 700;
  color: var(--ink);
}

.kmap-node-meta {
  font-size: 0.8125rem;
  color: var(--ink-muted);
  line-height: 1.45;
}

.topic-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
  margin-bottom: 1.25rem;
}

.topic-tab {
  appearance: none;
  border: 1px solid var(--border);
  background-color: transparent;
  color: var(--ink-muted);
  font-family: var(--font-sans);
  font-size: 0.86rem;
  padding: 0.34rem 0.75rem;
  border-radius: 4px;
  cursor: pointer;
  transition: border-color 160ms ease, color 160ms ease, background-color 160ms ease;
}

.topic-tab:hover {
  border-color: var(--accent);
  color: var(--accent);
}

.topic-tab.is-active {
  background-color: var(--accent);
  border-color: var(--accent);
  color: #F8F8F5;
}

/* Topic shelves */
.topic-shelves {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

.topic-shelf[hidden] {
  display: none;
}

.topic-shelf-head {
  margin-bottom: 0.85rem;
}

.topic-shelf-head h3 {
  font-family: var(--font-serif);
  font-size: 1.18rem;
  margin: 0 0 0.2rem;
  color: var(--accent);
}

.topic-shelf-head p {
  margin: 0;
  font-size: 0.9rem;
  color: var(--ink-muted);
  line-height: 1.6;
  max-width: 68ch;
}

/* Quiet AI side-door strip */
.side-door-section {
  margin-top: 2.25rem;
}

.agent-strip {
  background-color: var(--bg-subtle);
  border: 1px solid var(--border);
  border-left: 3px solid rgba(23, 69, 54, 0.45);
  padding: 0.95rem 1.15rem;
  border-radius: 4px;
}

.agent-strip-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.85rem 1.5rem;
}

.agent-strip-copy {
  flex: 1 1 320px;
  min-width: 0;
}

.side-door-title-line {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  flex-wrap: wrap;
  margin-bottom: 0.2rem;
}

.side-door-title-line h2 {
  font-family: var(--font-serif);
  font-size: 1.08rem;
  margin: 0;
  color: var(--ink);
  line-height: 1.35;
}

.side-door-desc {
  margin: 0;
  font-size: 0.88rem;
  color: var(--ink-muted);
  line-height: 1.6;
  max-width: 64ch;
}

.agent-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.55rem 0.85rem;
}

.btn-primary {
  appearance: none;
  border: 1px solid var(--accent);
  background-color: var(--accent);
  color: #F8F8F5;
  font-family: var(--font-sans);
  font-size: 0.88rem;
  font-weight: 600;
  padding: 0.44rem 0.9rem;
  border-radius: 4px;
  cursor: pointer;
  transition: background-color 160ms ease;
}

.btn-primary:hover {
  background-color: var(--accent-hover);
}

.btn-secondary {
  display: inline-block;
  border: 1px solid var(--border);
  background-color: var(--bg);
  color: var(--ink);
  font-size: 0.86rem;
  padding: 0.36rem 0.75rem;
  border-radius: 4px;
  text-decoration: none;
}

.btn-secondary:hover {
  border-color: var(--accent);
  color: var(--accent);
}

.support-desc {
  margin: 0;
  max-width: 66ch;
  font-size: 0.94rem;
  color: var(--ink-muted);
  line-height: 1.7;
}

.support-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.75rem;
  margin-top: 0.9rem;
}

.text-link {
  font-size: 0.86rem;
  color: var(--ink-muted);
}

.copy-feedback {
  margin: 0.45rem 0 0;
  min-height: 0;
  font-size: 0.86rem;
  font-weight: 600;
  color: var(--accent);
}

.copy-feedback:empty {
  display: none;
}

.agent-prompt-box {
  margin-top: 0.65rem;
}

.agent-prompt-label {
  margin: 0 0 0.25rem;
  font-size: 0.82rem;
  font-weight: 600;
  color: var(--ink-muted);
}

.agent-prompt-preview {
  margin: 0;
  padding: 0.55rem 0.75rem;
  background-color: var(--bg);
  border: 1px solid var(--border);
  border-radius: 3px;
  font-size: 0.84rem;
  color: var(--ink-muted);
  max-width: 78ch;
  word-break: break-word;
  line-height: 1.6;
}

.home-section {
  margin-top: 2.75rem;
  scroll-margin-top: 5rem;
}

.intro-block + .home-section {
  margin-top: 1.85rem;
}

.section-head {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  justify-content: space-between;
  gap: 0.25rem 1rem;
  border-bottom: 1px solid var(--border);
  padding-bottom: 0.45rem;
  margin-bottom: 1.25rem;
}

.section-head h2 {
  font-family: var(--font-serif);
  font-size: 1.45rem;
  margin: 0;
  color: var(--ink);
}

.section-meta {
  margin: 0;
  font-size: 0.88rem;
  color: var(--ink-muted);
}

/* Guides & Workflows grids */
.guide-grid,
.workflow-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.9rem;
}

.guide-grid--three {
  grid-template-columns: repeat(3, minmax(0, 1fr));
}

.guide-card,
.workflow-card {
  display: block;
  padding: 1rem 1.15rem;
  background-color: #FFFFFF;
  border: 1px solid var(--border);
  border-radius: 4px;
  text-decoration: none;
  color: inherit;
  transition: border-color 160ms ease, background-color 160ms ease;
}

.workflow-card--featured {
  grid-column: 1 / -1;
  background-color: var(--bg-subtle);
}

.guide-card:hover,
.workflow-card:hover {
  border-color: var(--accent);
  background-color: var(--bg-kids);
}

.guide-card h4,
.workflow-card h3 {
  font-family: var(--font-serif);
  font-size: 1.04rem;
  line-height: 1.4;
  margin: 0 0 0.35rem;
  color: var(--ink);
}

.guide-card p,
.workflow-card p {
  margin: 0;
  font-size: 0.9rem;
  color: var(--ink-muted);
  line-height: 1.6;
}

/* Controls & tool table */
.tool-controls {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.75rem 1rem;
  margin-bottom: 1rem;
}

.search-label {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  border: 0;
}

.tool-search {
  flex: 1 1 240px;
  max-width: 340px;
  padding: 0.48rem 0.75rem;
  border: 1px solid var(--border);
  border-radius: 4px;
  background-color: #FFFFFF;
  color: var(--ink);
  font-family: var(--font-sans);
  font-size: 0.92rem;
}

.tool-search:focus {
  border-color: var(--accent);
}

.filter-group {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem;
}

.filter-btn {
  appearance: none;
  border: 1px solid var(--border);
  background-color: transparent;
  color: var(--ink-muted);
  font-family: var(--font-sans);
  font-size: 0.85rem;
  padding: 0.32rem 0.7rem;
  border-radius: 4px;
  cursor: pointer;
}

.filter-btn:hover {
  border-color: var(--accent);
  color: var(--accent);
}

.filter-btn.is-active {
  background-color: var(--accent);
  border-color: var(--accent);
  color: #F8F8F5;
}

.table-wrap {
  background-color: #FFFFFF;
  border: 1px solid var(--border);
  border-radius: 4px;
}

.tool-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.9rem;
  line-height: 1.55;
}

.tool-table th,
.tool-table td {
  text-align: left;
  padding: 0.75rem 0.85rem;
  border-bottom: 1px solid var(--border);
  vertical-align: top;
}

.tool-table thead th {
  background-color: var(--bg-subtle);
  color: var(--ink);
  font-weight: 600;
  font-size: 0.85rem;
  white-space: nowrap;
}

.tool-table tbody tr:last-child td {
  border-bottom: 0;
}

.tool-table tbody tr[hidden] {
  display: none;
}

.tool-name-link {
  font-weight: 600;
  color: var(--accent);
  text-decoration: underline;
  text-decoration-color: rgba(23, 69, 54, 0.3);
  white-space: nowrap;
}

.ext-arrow {
  font-size: 0.8em;
  opacity: 0.75;
}

.table-link {
  white-space: nowrap;
  font-size: 0.86rem;
}

.tool-empty {
  margin: 0;
  padding: 1.25rem;
  text-align: center;
  color: var(--ink-muted);
  font-size: 0.92rem;
}

/* Playbooks list */
.playbooks-block {
  margin-top: 2rem;
}

.playbooks-heading {
  font-family: var(--font-serif);
  font-size: 1.15rem;
  margin: 0 0 0.75rem;
  color: var(--ink);
}

.playbook-list {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.75rem;
}

.playbook-link {
  display: flex;
  flex-direction: column;
  gap: 0.2rem;
  padding: 0.85rem 1rem;
  background-color: var(--bg-subtle);
  border: 1px solid transparent;
  border-radius: 4px;
  text-decoration: none;
  color: inherit;
  transition: border-color 160ms ease, background-color 160ms ease;
}

.playbook-link--featured {
  grid-column: 1 / -1;
}

.playbook-link:hover {
  border-color: var(--accent);
  background-color: var(--bg-kids);
}

.playbook-link strong {
  color: var(--ink);
  font-size: 0.95rem;
}

.playbook-link span {
  color: var(--ink-muted);
  font-size: 0.86rem;
  line-height: 1.5;
}

/* Article layout */
.doc-layout {
  display: grid;
  grid-template-columns: 260px minmax(0, 1fr);
  gap: 2.5rem;
  padding-top: 2rem;
  padding-bottom: 3.5rem;
  align-items: start;
}

.doc-sidebar {
  position: sticky;
  top: 4.5rem;
  max-height: calc(100vh - 5.5rem);
  overflow-y: auto;
  border-right: 1px solid var(--border);
  padding-right: 1.15rem;
}

.toc-group + .toc-group {
  margin-top: 1.35rem;
}

.toc-heading {
  margin: 0 0 0.5rem;
  font-size: 0.8rem;
  font-weight: 700;
  color: var(--ink);
  letter-spacing: 0.04em;
}

.toc-sub + .toc-sub {
  margin-top: 0.85rem;
}

.toc-subhead {
  margin: 0 0 0.3rem;
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--accent);
}

.toc-group ul {
  list-style: none;
  margin: 0;
  padding: 0;
}

.toc-group li {
  margin-bottom: 0.28rem;
}

.toc-group a {
  display: block;
  font-size: 0.85rem;
  line-height: 1.45;
  color: var(--ink-muted);
  text-decoration: none;
  padding: 0.16rem 0.4rem;
  border-radius: 3px;
}

.toc-group a:hover {
  color: var(--accent);
  background-color: var(--accent-soft);
}

.toc-group a.is-active {
  color: var(--accent);
  font-weight: 600;
  background-color: var(--accent-soft);
}

.mobile-toc {
  display: none;
  margin-bottom: 1.5rem;
  border: 1px solid var(--border);
  border-radius: 4px;
  background-color: #FFFFFF;
}

.mobile-toc summary {
  padding: 0.6rem 0.9rem;
  font-size: 0.92rem;
  font-weight: 600;
  color: var(--ink);
  cursor: pointer;
}

.mobile-toc nav {
  padding: 0.25rem 0.9rem 0.9rem;
  border-top: 1px solid var(--border);
}

.card-breadcrumb {
  margin: 0 0 0.65rem;
  font-size: 0.86rem;
}

.card-breadcrumb a {
  color: var(--accent);
  text-decoration: none;
  font-weight: 600;
}

.card-breadcrumb a:hover {
  text-decoration: underline;
}

/* Prose */
.prose {
  max-width: 65ch;
  color: var(--ink);
}

.prose h1 {
  font-family: var(--font-serif);
  font-size: clamp(1.5rem, 2.7vw, 1.95rem);
  line-height: 1.32;
  margin: 0 0 0.45rem;
  color: var(--ink);
}

.doc-dates {
  margin: 0 0 1.1rem;
  font-size: 0.84rem;
  color: var(--ink-muted);
}

.prose h2 {
  font-family: var(--font-serif);
  font-size: 1.28rem;
  line-height: 1.38;
  margin: 1.85rem 0 0.65rem;
  padding-bottom: 0.25rem;
  border-bottom: 1px solid var(--border);
  color: var(--ink);
}

.prose h3 {
  font-family: var(--font-serif);
  font-size: 1.08rem;
  line-height: 1.4;
  margin: 1.35rem 0 0.45rem;
  color: var(--ink);
}

.prose p {
  margin: 0 0 1rem;
}

.prose ul,
.prose ol {
  margin: 0 0 1rem;
  padding-left: 1.4rem;
}

.prose li {
  margin-bottom: 0.45rem;
}

.prose li > p {
  margin-bottom: 0.4rem;
}

.prose blockquote {
  margin: 1rem 0 1.25rem;
  padding: 0.65rem 1rem;
  border-left: 3px solid rgba(23, 69, 54, 0.35);
  background-color: var(--bg-subtle);
  color: var(--ink);
  font-size: 0.96rem;
}

.prose blockquote p:last-child {
  margin-bottom: 0;
}

.code-block-wrap {
  margin: 1rem 0 1.35rem;
  border: 1px solid var(--border);
  border-radius: 4px;
  background-color: var(--bg-subtle);
  overflow: hidden;
}

.code-block-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  padding: 0.45rem 0.85rem;
  border-bottom: 1px solid var(--border);
  background-color: rgba(23, 69, 54, 0.05);
}

.code-block-label {
  font-size: 0.82rem;
  font-weight: 600;
  color: var(--ink-muted);
}

.code-block-actions {
  display: inline-flex;
  align-items: center;
  gap: 0.6rem;
}

.copy-code-feedback {
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--accent);
}

.copy-code-btn {
  appearance: none;
  border: 1px solid var(--accent);
  background-color: var(--accent);
  color: #F8F8F5;
  font-family: var(--font-sans);
  font-size: 0.8rem;
  font-weight: 600;
  padding: 0.24rem 0.68rem;
  border-radius: 4px;
  cursor: pointer;
  transition: background-color 160ms ease;
}

.copy-code-btn:hover {
  background-color: var(--accent-hover);
}

.prose pre {
  margin: 0;
  padding: 0.9rem 1.05rem;
  background-color: transparent;
  border: 0;
  overflow-x: auto;
  line-height: 1.6;
}

.prose pre code {
  background: transparent;
  padding: 0;
  border-radius: 0;
  font-size: 0.85rem;
  white-space: pre-wrap;
  overflow-wrap: break-word;
}

.prose hr {
  border: 0;
  border-top: 1px solid var(--border);
  margin: 1.75rem 0;
}

/* Embedded static SVG diagrams */
.diagram-figure {
  margin: 1.25rem 0 1.5rem;
  padding: 1rem 1rem 0.85rem;
  background-color: #FFFFFF;
  border: 1px solid var(--border);
  border-radius: 6px;
  overflow-x: auto;
}

.diagram-figure svg,
.diagram-figure img {
  display: block;
  width: 100%;
  max-width: 720px;
  height: auto;
  margin: 0 auto;
  border-radius: 4px;
}

.diagram-figure figcaption {
  margin-top: 0.65rem;
  font-size: 0.84rem;
  color: var(--ink-muted);
  text-align: center;
  line-height: 1.55;
}

/* Kids callout for parent-child co-reading */
.kids-callout {
  margin: 1.85rem 0 1.25rem;
  padding: 1.05rem 1.25rem 0.35rem;
  background-color: var(--bg-kids);
  border: 1px solid rgba(23, 69, 54, 0.16);
  border-left: 4px solid var(--accent);
  border-radius: 4px;
}

.kids-callout h2 {
  border-bottom: 0;
  margin: 0 0 0.6rem;
  padding-bottom: 0;
  color: var(--accent);
  font-size: 1.15rem;
}

/* Prev / Next */
.doc-pager {
  max-width: 65ch;
  margin-top: 2.5rem;
  padding-top: 1.25rem;
  border-top: 1px solid var(--border);
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 1rem;
}

.pager-link {
  display: flex;
  flex-direction: column;
  gap: 0.15rem;
  padding: 0.7rem 0.9rem;
  border: 1px solid var(--border);
  border-radius: 4px;
  text-decoration: none;
  color: var(--ink);
  background-color: #FFFFFF;
}

.pager-link:hover {
  border-color: var(--accent);
  background-color: var(--bg-kids);
}

.pager-next {
  text-align: right;
}

.pager-dir {
  font-size: 0.8rem;
  color: var(--ink-muted);
}

.pager-title {
  font-size: 0.92rem;
  font-weight: 600;
  color: var(--accent);
}

/* Footer */
.site-footer {
  border-top: 1px solid rgba(200, 184, 152, 0.30);
  background-color: #174536;
  padding: 1.75rem clamp(1rem, 4vw, 2.5rem);
  font-size: 0.86rem;
  color: rgba(248, 248, 245, 0.78);
  line-height: 1.7;
}

footer a {
  color: rgba(248, 248, 245, 0.88);
}

footer a:hover {
  color: #FFFFFF;
}

.footer-inner {
  max-width: 1080px;
  margin: 0 auto;
}

.footer-inner p {
  margin: 0.25rem 0;
}

.footer-meta {
  display: inline-flex;
  align-items: baseline;
  gap: 0.5rem;
}

.footer-emblem {
  display: block;
  height: 0.66em;
  width: auto;
  flex-shrink: 0;
}

.footer-links {
  display: flex;
  flex-wrap: wrap;
  gap: 0.2rem 0.55rem;
}

.footer-source-note {
  color: rgba(248, 248, 245, 0.76);
  font-size: 0.82rem;
}

/* Responsive */
@media (max-width: 899px) {
  .doc-layout {
    grid-template-columns: 1fr;
    gap: 0;
    padding-top: 1.25rem;
  }

  .doc-sidebar {
    display: none;
  }

  .mobile-toc {
    display: block;
  }

  .kmap-nodes {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .guide-grid--three {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 720px) {
  html { scroll-padding-top: 4rem; }
  .floor-map,
  .path-grid,
  .kmap-nodes,
  .guide-grid,
  .guide-grid--three,
  .workflow-grid,
  .playbook-list,
  .doc-pager {
    grid-template-columns: 1fr;
  }

  .floor-item,
  .floor-item:first-child,
  .floor-item:last-child {
    border-right: 0;
    border-bottom: 1px solid var(--border);
    padding: 0.65rem 0.25rem;
  }

  .floor-item:last-child {
    border-bottom: 0;
  }

  .pager-next {
    text-align: left;
  }

  .tool-search {
    max-width: none;
    width: 100%;
    flex: 1 1 100%;
  }

  .tool-table thead {
    display: none;
  }

  .tool-table,
  .tool-table tbody,
  .tool-table tr,
  .tool-table td {
    display: block;
    width: 100%;
  }

  .tool-table tr {
    padding: 0.85rem 0.9rem;
    border-bottom: 1px solid var(--border);
  }

  .tool-table tr:last-child {
    border-bottom: 0;
  }

  .tool-table td {
    border-bottom: 0;
    padding: 0.22rem 0;
    overflow-wrap: anywhere;
  }

  .tool-table td::before {
    content: attr(data-label) "：";
    font-weight: 600;
    color: var(--ink-muted);
    font-size: 0.84rem;
  }

  .tool-name-link {
    white-space: normal;
  }

  .header-inner {
    flex-wrap: nowrap;
    padding: 0.52rem clamp(1rem, 4vw, 2.5rem);
    gap: 0.55rem;
  }

  .agent-strip-row {
    align-items: flex-start;
  }

  .agent-strip-copy {
    flex: 1 1 100%;
  }

  .site-title {
    white-space: nowrap;
    line-height: 1;
    font-size: 0.98rem;
    gap: 0.42rem;
    min-width: 0;
  }

  .header-actions {
    gap: 0.42rem;
    flex-shrink: 0;
  }

  .nav-share {
    font-size: 0.78rem;
    padding: 0.24rem 0.5rem;
  }

  .nav-support {
    font-size: 0.78rem;
  }

  .nav-toggle {
    display: inline-flex;
  }

  .site-nav {
    display: none;
  }

  .site-header.is-nav-open .site-nav {
    display: flex;
    flex-direction: column;
    align-items: stretch;
    gap: 0;
    position: absolute;
    top: 100%;
    left: 0;
    right: 0;
    padding: 0.35rem clamp(1rem, 4vw, 2.5rem) 0.7rem;
    background-color: #174536;
    border-bottom: 1px solid rgba(200, 184, 152, 0.34);
    box-shadow: 0 12px 28px rgba(10, 28, 22, 0.24);
  }

  .site-header.is-nav-open .site-nav a {
    padding: 0.7rem 0.2rem;
    font-size: 0.95rem;
    color: rgba(248, 248, 245, 0.92);
    border-bottom: 1px solid rgba(200, 184, 152, 0.14);
  }

  .site-header.is-nav-open .site-nav a:last-child {
    border-bottom: 0;
  }

  .brand-mark {
    font-size: 0.78rem;
    padding: 0.16rem 0.48rem;
  }
}

@media (prefers-reduced-motion: reduce) {
  html {
    scroll-behavior: auto;
  }

  *,
  *::before,
  *::after {
    transition-duration: 0.01ms !important;
    animation-duration: 0.01ms !important;
  }
}

@media print {
  .site-header,
  .doc-sidebar,
  .mobile-toc,
  .doc-pager,
  .card-breadcrumb,
  .footer-source-note,
  .copy-code-btn,
  .copy-code-feedback,
  #copy-agent-prompt,
  #copy-feedback {
    display: none !important;
  }

  body {
    background-color: #FFFFFF;
    color: #000000;
  }

  .doc-layout {
    display: block;
    padding: 0;
  }

  .prose {
    max-width: none;
  }

  .code-block-wrap,
  .prose pre {
    overflow: visible;
  }

  .prose pre code {
    white-space: pre-wrap;
    overflow-wrap: break-word;
  }
}
"""

MAIN_JS_TEMPLATE = """\
(function () {
  "use strict";

  var AGENT_RAW_URL = "https://raw.githubusercontent.com/eunofield/human-first-ai-library/main/AGENT_INDEX.md";
  var LIBRARY_INDEX = __LIBRARY_INDEX_JSON__;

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
"""

TERMINAL_POSITION_DIAGRAM_HTML = """<figure class="diagram-figure" aria-label="终端在电脑与 AI 协作中的位置示意图">
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 330" role="img" aria-labelledby="terminal-diagram-title">
  <title id="terminal-diagram-title">终端在电脑与 AI 协作中的位置：本机通道与云端沙箱对比</title>
  <defs>
    <marker id="arr-solid" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="#174536"/>
    </marker>
    <marker id="arr-dashed" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="#4A5953"/>
    </marker>
  </defs>
  <rect x="0" y="0" width="720" height="330" rx="6" fill="#F8F8F5"/>
  <rect x="18" y="16" width="684" height="210" rx="6" fill="#FFFFFF" stroke="#C8B898" stroke-width="1.2"/>
  <text x="32" y="36" font-size="12" font-weight="700" fill="#174536" font-family="-apple-system, BlinkMacSystemFont, PingFang SC, Microsoft YaHei, sans-serif">你的电脑（本机环境：真实文件 · 软件 · 系统权限）</text>
  <rect x="32" y="52" width="118" height="56" rx="6" fill="#174536"/>
  <text x="91" y="76" text-anchor="middle" font-size="14" font-weight="700" fill="#F8F8F5" font-family="-apple-system, BlinkMacSystemFont, PingFang SC, Microsoft YaHei, sans-serif">人（你）</text>
  <text x="91" y="95" text-anchor="middle" font-size="11" fill="#E3ECE7" font-family="-apple-system, BlinkMacSystemFont, PingFang SC, Microsoft YaHei, sans-serif">掌舵者 / 安全闸门</text>
  <rect x="218" y="48" width="190" height="48" rx="6" fill="#EFEFE9" stroke="#14211C" stroke-opacity="0.2" stroke-width="1"/>
  <text x="313" y="69" text-anchor="middle" font-size="13" font-weight="600" fill="#14211C" font-family="-apple-system, BlinkMacSystemFont, PingFang SC, Microsoft YaHei, sans-serif">图形界面（GUI）</text>
  <text x="313" y="86" text-anchor="middle" font-size="11" fill="#4A5953" font-family="-apple-system, BlinkMacSystemFont, PingFang SC, Microsoft YaHei, sans-serif">桌面 · 窗口 · 按钮（平时点鼠标）</text>
  <rect x="218" y="124" width="150" height="66" rx="6" fill="#F0F5F2" stroke="#174536" stroke-width="1.6"/>
  <text x="293" y="147" text-anchor="middle" font-size="13" font-weight="700" fill="#174536" font-family="-apple-system, BlinkMacSystemFont, PingFang SC, Microsoft YaHei, sans-serif">本机终端窗口</text>
  <text x="293" y="164" text-anchor="middle" font-size="11" fill="#14211C" font-family="-apple-system, BlinkMacSystemFont, PingFang SC, Microsoft YaHei, sans-serif">Terminal（文字柜台）</text>
  <text x="293" y="180" text-anchor="middle" font-size="10.5" fill="#4A5953" font-family="-apple-system, BlinkMacSystemFont, PingFang SC, Microsoft YaHei, sans-serif">输密码 · 确认 · Ctrl+C</text>
  <rect x="414" y="124" width="118" height="66" rx="6" fill="#EFEFE9" stroke="#174536" stroke-opacity="0.5" stroke-width="1.2"/>
  <text x="473" y="151" text-anchor="middle" font-size="13" font-weight="700" fill="#14211C" font-family="-apple-system, BlinkMacSystemFont, PingFang SC, Microsoft YaHei, sans-serif">Shell</text>
  <text x="473" y="168" text-anchor="middle" font-size="11" fill="#4A5953" font-family="-apple-system, BlinkMacSystemFont, PingFang SC, Microsoft YaHei, sans-serif">zsh / PowerShell</text>
  <text x="473" y="183" text-anchor="middle" font-size="10.5" fill="#4A5953" font-family="-apple-system, BlinkMacSystemFont, PingFang SC, Microsoft YaHei, sans-serif">听懂并执行命令</text>
  <rect x="570" y="62" width="118" height="128" rx="6" fill="#174536" fill-opacity="0.08" stroke="#174536" stroke-width="1.3"/>
  <text x="629" y="106" text-anchor="middle" font-size="13" font-weight="700" fill="#14211C" font-family="-apple-system, BlinkMacSystemFont, PingFang SC, Microsoft YaHei, sans-serif">操作系统</text>
  <text x="629" y="126" text-anchor="middle" font-size="11.5" fill="#14211C" font-family="-apple-system, BlinkMacSystemFont, PingFang SC, Microsoft YaHei, sans-serif">本地文件</text>
  <text x="629" y="144" text-anchor="middle" font-size="11.5" fill="#14211C" font-family="-apple-system, BlinkMacSystemFont, PingFang SC, Microsoft YaHei, sans-serif">已装软件</text>
  <text x="629" y="162" text-anchor="middle" font-size="11.5" fill="#14211C" font-family="-apple-system, BlinkMacSystemFont, PingFang SC, Microsoft YaHei, sans-serif">系统权限</text>
  <rect x="18" y="242" width="684" height="72" rx="6" fill="#EFEFE9" stroke="#14211C" stroke-opacity="0.18" stroke-dasharray="5 4" stroke-width="1.2"/>
  <rect x="32" y="254" width="164" height="48" rx="6" fill="#FFFFFF" stroke="#174536" stroke-width="1.3"/>
  <text x="114" y="275" text-anchor="middle" font-size="13" font-weight="700" fill="#174536" font-family="-apple-system, BlinkMacSystemFont, PingFang SC, Microsoft YaHei, sans-serif">AI Agent / 编程助手</text>
  <text x="114" y="292" text-anchor="middle" font-size="11" fill="#4A5953" font-family="-apple-system, BlinkMacSystemFont, PingFang SC, Microsoft YaHei, sans-serif">擅长读写纯文本命令</text>
  <rect x="398" y="254" width="290" height="48" rx="6" fill="#FFFFFF" stroke="#4A5953" stroke-dasharray="4 3" stroke-width="1.2"/>
  <text x="543" y="275" text-anchor="middle" font-size="13" font-weight="700" fill="#14211C" font-family="-apple-system, BlinkMacSystemFont, PingFang SC, Microsoft YaHei, sans-serif">云端沙箱终端（隔离的临时云电脑）</text>
  <text x="543" y="292" text-anchor="middle" font-size="11" fill="#4A5953" font-family="-apple-system, BlinkMacSystemFont, PingFang SC, Microsoft YaHei, sans-serif">默认在此运行 · 碰不到你硬盘里的文件</text>
  <path d="M 150 72 L 214 72" fill="none" stroke="#174536" stroke-width="1.5" marker-end="url(#arr-solid)"/>
  <path d="M 150 92 L 182 92 L 182 152 L 214 152" fill="none" stroke="#174536" stroke-width="1.5" marker-end="url(#arr-solid)"/>
  <path d="M 408 72 L 566 96" fill="none" stroke="#4A5953" stroke-width="1.3" marker-end="url(#arr-dashed)"/>
  <path d="M 368 157 L 410 157" fill="none" stroke="#174536" stroke-width="1.6" marker-end="url(#arr-solid)"/>
  <path d="M 532 157 L 566 157" fill="none" stroke="#174536" stroke-width="1.6" marker-end="url(#arr-solid)"/>
  <path d="M 570 198 L 293 198 L 293 193" fill="none" stroke="#4A5953" stroke-dasharray="4 3" stroke-width="1.2" marker-end="url(#arr-dashed)"/>
  <text x="432" y="214" text-anchor="middle" font-size="10.5" fill="#4A5953" font-family="-apple-system, BlinkMacSystemFont, PingFang SC, Microsoft YaHei, sans-serif">返回执行结果 / 日志 / 报错</text>
  <path d="M 196 278 L 394 278" fill="none" stroke="#4A5953" stroke-width="1.4" marker-end="url(#arr-dashed)"/>
  <text x="295" y="271" text-anchor="middle" font-size="10.5" fill="#4A5953" font-family="-apple-system, BlinkMacSystemFont, PingFang SC, Microsoft YaHei, sans-serif">默认隔离运行</text>
  <path d="M 114 254 L 114 210 L 250 210 L 250 194" fill="none" stroke="#174536" stroke-dasharray="5 3" stroke-width="1.5" marker-end="url(#arr-solid)"/>
  <text x="182" y="236" text-anchor="middle" font-size="10.5" font-weight="600" fill="#174536" font-family="-apple-system, BlinkMacSystemFont, PingFang SC, Microsoft YaHei, sans-serif">仅在授权接入本机后借道</text>
</svg>
<figcaption>终端原本是人与操作系统直接对话的文字通道；AI 默认在云端沙箱隔离运行，仅在授权接入本机后才会借道你的本机终端。</figcaption>
</figure>"""

INLINE_EMBLEM_SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="80.79 176.48 350.42 151.04" fill="none">\n  <circle cx="256.0" cy="205.48" r="29.00" fill="#F8F8F5"/>\n  <path d="M 80.79 300.94 L 85.47 298.63 L 90.22 296.55 L 95.00 294.57 L 99.79 292.67 L 104.59 290.83 L 109.40 289.06 L 114.22 287.35 L 119.05 285.70 L 123.88 284.11 L 128.72 282.58 L 133.57 281.11 L 138.42 279.70 L 143.28 278.34 L 148.14 277.04 L 153.01 275.80 L 157.88 274.62 L 162.76 273.49 L 167.64 272.42 L 172.53 271.41 L 177.42 270.45 L 182.31 269.55 L 187.21 268.71 L 192.11 267.93 L 197.01 267.21 L 201.92 266.54 L 206.82 265.93 L 211.74 265.38 L 216.65 264.89 L 221.56 264.45 L 226.48 264.07 L 231.40 263.75 L 236.32 263.49 L 241.24 263.29 L 246.16 263.14 L 251.08 263.05 L 256.00 263.03 L 260.92 263.05 L 265.84 263.14 L 270.76 263.29 L 275.68 263.49 L 280.60 263.75 L 285.52 264.07 L 290.44 264.45 L 295.35 264.89 L 300.26 265.38 L 305.18 265.93 L 310.08 266.54 L 314.99 267.21 L 319.89 267.93 L 324.79 268.71 L 329.69 269.55 L 334.58 270.45 L 339.47 271.41 L 344.36 272.42 L 349.24 273.49 L 354.12 274.62 L 358.99 275.80 L 363.86 277.04 L 368.72 278.34 L 373.58 279.70 L 378.43 281.11 L 383.28 282.58 L 388.12 284.11 L 392.95 285.70 L 397.78 287.35 L 402.60 289.06 L 407.41 290.83 L 412.21 292.67 L 417.00 294.57 L 421.78 296.55 L 426.53 298.63 L 431.21 300.94 L 431.21 300.94 L 426.15 299.67 L 421.17 298.27 L 416.21 296.88 L 411.27 295.51 L 406.34 294.18 L 401.41 292.88 L 396.50 291.61 L 391.59 290.39 L 386.69 289.21 L 381.80 288.08 L 376.91 286.98 L 372.03 285.93 L 367.16 284.92 L 362.28 283.95 L 357.42 283.03 L 352.56 282.15 L 347.70 281.31 L 342.85 280.52 L 338.00 279.77 L 333.16 279.06 L 328.32 278.40 L 323.48 277.78 L 318.65 277.20 L 313.81 276.67 L 308.99 276.18 L 304.16 275.73 L 299.34 275.32 L 294.52 274.96 L 289.70 274.64 L 284.88 274.36 L 280.07 274.13 L 275.25 273.94 L 270.44 273.79 L 265.62 273.68 L 260.81 273.62 L 256.00 273.60 L 251.19 273.62 L 246.38 273.68 L 241.56 273.79 L 236.75 273.94 L 231.93 274.13 L 227.12 274.36 L 222.30 274.64 L 217.48 274.96 L 212.66 275.32 L 207.84 275.73 L 203.01 276.18 L 198.19 276.67 L 193.35 277.20 L 188.52 277.78 L 183.68 278.40 L 178.84 279.06 L 174.00 279.77 L 169.15 280.52 L 164.30 281.31 L 159.44 282.15 L 154.58 283.03 L 149.72 283.95 L 144.84 284.92 L 139.97 285.93 L 135.09 286.98 L 130.20 288.08 L 125.31 289.21 L 120.41 290.39 L 115.50 291.61 L 110.59 292.88 L 105.66 294.18 L 100.73 295.51 L 95.79 296.88 L 90.83 298.27 L 85.85 299.67 L 80.79 300.94 Z" fill="#F8F8F5"/>\n  <path d="M 138.19 327.52 L 141.34 326.00 L 144.55 324.63 L 147.76 323.32 L 150.99 322.06 L 154.22 320.85 L 157.45 319.67 L 160.70 318.54 L 163.95 317.45 L 167.20 316.40 L 170.45 315.39 L 173.71 314.41 L 176.98 313.48 L 180.24 312.58 L 183.51 311.72 L 186.79 310.90 L 190.06 310.12 L 193.34 309.37 L 196.62 308.66 L 199.91 307.99 L 203.20 307.36 L 206.48 306.77 L 209.78 306.21 L 213.07 305.69 L 216.36 305.21 L 219.66 304.77 L 222.96 304.37 L 226.26 304.00 L 229.56 303.68 L 232.86 303.39 L 236.17 303.14 L 239.47 302.93 L 242.78 302.76 L 246.08 302.62 L 249.39 302.52 L 252.69 302.47 L 256.00 302.45 L 259.31 302.47 L 262.61 302.52 L 265.92 302.62 L 269.22 302.76 L 272.53 302.93 L 275.83 303.14 L 279.14 303.39 L 282.44 303.68 L 285.74 304.00 L 289.04 304.37 L 292.34 304.77 L 295.64 305.21 L 298.93 305.69 L 302.22 306.21 L 305.52 306.77 L 308.80 307.36 L 312.09 307.99 L 315.38 308.66 L 318.66 309.37 L 321.94 310.12 L 325.21 310.90 L 328.49 311.72 L 331.76 312.58 L 335.02 313.48 L 338.29 314.41 L 341.55 315.39 L 344.80 316.40 L 348.05 317.45 L 351.30 318.54 L 354.55 319.67 L 357.78 320.85 L 361.01 322.06 L 364.24 323.32 L 367.45 324.63 L 370.66 326.00 L 373.81 327.52 L 373.81 327.52 L 370.42 326.66 L 367.08 325.71 L 363.75 324.77 L 360.43 323.85 L 357.11 322.95 L 353.81 322.07 L 350.50 321.22 L 347.21 320.40 L 343.91 319.61 L 340.63 318.84 L 337.34 318.10 L 334.06 317.40 L 330.78 316.72 L 327.51 316.07 L 324.23 315.44 L 320.96 314.85 L 317.70 314.29 L 314.44 313.75 L 311.17 313.25 L 307.92 312.77 L 304.66 312.33 L 301.41 311.91 L 298.15 311.52 L 294.90 311.16 L 291.66 310.83 L 288.41 310.53 L 285.16 310.26 L 281.92 310.01 L 278.68 309.80 L 275.44 309.61 L 272.20 309.45 L 268.96 309.32 L 265.72 309.22 L 262.48 309.15 L 259.24 309.11 L 256.00 309.09 L 252.76 309.11 L 249.52 309.15 L 246.28 309.22 L 243.04 309.32 L 239.80 309.45 L 236.56 309.61 L 233.32 309.80 L 230.08 310.01 L 226.84 310.26 L 223.59 310.53 L 220.34 310.83 L 217.10 311.16 L 213.85 311.52 L 210.59 311.91 L 207.34 312.33 L 204.08 312.77 L 200.83 313.25 L 197.56 313.75 L 194.30 314.29 L 191.04 314.85 L 187.77 315.44 L 184.49 316.07 L 181.22 316.72 L 177.94 317.40 L 174.66 318.10 L 171.37 318.84 L 168.09 319.61 L 164.79 320.40 L 161.50 321.22 L 158.19 322.07 L 154.89 322.95 L 151.57 323.85 L 148.25 324.77 L 144.92 325.71 L 141.58 326.66 L 138.19 327.52 Z" fill="#F8F8F5"/>\n</svg>\n'

FAVICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" fill="none">
  <rect width="64" height="64" rx="14" fill="#174536"/>
  <rect x="16" y="24" width="32" height="24" rx="4" stroke="#F8F8F5" stroke-width="3"/>
  <path d="M24 24V20C24 17.79 25.79 16 28 16H36C38.21 16 40 17.79 40 20V24" stroke="#F8F8F5" stroke-width="3" stroke-linecap="round"/>
  <path d="M16 33H48" stroke="#F8F8F5" stroke-opacity="0.7" stroke-width="2.5"/>
  <rect x="29" y="30" width="6" height="6" rx="1.5" fill="#F8F8F5"/>
</svg>
"""

HEADERS_FILE = """/*
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=()
  Strict-Transport-Security: max-age=31536000; includeSubDomains
  Cross-Origin-Opener-Policy: same-origin
  Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; connect-src 'self' https://pulse.eunofield.com; frame-ancestors 'none'; object-src 'none'; base-uri 'self'; form-action 'self'

/styles.css
  Cache-Control: public, max-age=0, must-revalidate

/main.js
  Cache-Control: public, max-age=0, must-revalidate
"""


def run_security_gate() -> None:
    res = subprocess.run(
        [sys.executable, str(SECURITY_GATE_PATH)],
        cwd=str(ROOT),
        check=False,
    )
    if res.returncode != 0:
        print(
            f"Build aborted: security_gate.py exited with code {res.returncode}.",
            file=sys.stderr,
        )
        raise SystemExit(res.returncode)


def main() -> None:
    # 0. Anti-poisoning gate before touching docs/
    run_security_gate()

    existing_headers_path = DOCS / "_headers"
    preserved_headers = (
        existing_headers_path.read_bytes() if existing_headers_path.exists() else None
    )

    if DOCS.exists():
        shutil.rmtree(DOCS)
    for topic in GUIDE_TOPICS:
        (DOCS / "guide" / topic["id"]).mkdir(parents=True, exist_ok=True)
    (DOCS / "workflows").mkdir(parents=True, exist_ok=True)
    (DOCS / "toolbox").mkdir(parents=True, exist_ok=True)

    # 1. Exact UTF-8 copy of AGENT_INDEX.md -> docs/llms.txt
    agent_bytes = AGENT_INDEX_PATH.read_bytes()
    (DOCS / "llms.txt").write_bytes(agent_bytes)
    agent_text = agent_bytes.decode("utf-8")

    # 2. Home page & search index
    last_verified, tools = parse_agent_index_table(agent_text)
    home_html = build_home_page(last_verified, tools)
    (DOCS / "index.html").write_text(home_html, encoding="utf-8")

    search_index = build_search_index_data(tools)
    safe_json = json.dumps(search_index, ensure_ascii=False).replace("</", "<\\/")
    main_js = MAIN_JS_TEMPLATE.replace("__LIBRARY_INDEX_JSON__", safe_json)

    # 3. Knowledge card pages (2 levels deep: docs/guide/<topic>/<card>.html)
    for idx, card in enumerate(ALL_GUIDE_CARDS):
        src = GUIDE_DIR / card["topic_id"] / f"{card['slug']}.md"
        md_text = src.read_text(encoding="utf-8")
        doc_title, article_html = render_guide_markdown(md_text)
        pub_date, upd_date = get_git_dates(src)
        prev_link = (
            (ALL_GUIDE_CARDS[idx - 1]["title"], f"../../guide/{ALL_GUIDE_CARDS[idx - 1]['rel']}.html")
            if idx > 0
            else None
        )
        if idx + 1 < len(ALL_GUIDE_CARDS):
            next_link = (
                ALL_GUIDE_CARDS[idx + 1]["title"],
                f"../../guide/{ALL_GUIDE_CARDS[idx + 1]['rel']}.html",
            )
        else:
            next_link = (WORKFLOW_DOCS[0]["title"], f"../../workflows/{WORKFLOW_DOCS[0]['slug']}.html")
        page = build_article_page(
            current_kind="guide",
            current_key=card["rel"],
            doc_title=doc_title or card["title"],
            article_html=article_html,
            prev_link=prev_link,
            next_link=next_link,
            root_prefix="../../",
            topic_label=card["topic_title"],
            topic_id=card["topic_id"],
            published_date=pub_date,
            updated_date=upd_date,
        )
        (DOCS / "guide" / card["topic_id"] / f"{card['slug']}.html").write_text(page, encoding="utf-8")

    # 4. Workflow pages (1 level deep: docs/workflows/<slug>.html)
    for idx, w in enumerate(WORKFLOW_DOCS):
        src = WORKFLOWS_DIR / f"{w['slug']}.md"
        md_text = src.read_text(encoding="utf-8")
        doc_title, article_html = render_toolbox_markdown(md_text)
        pub_date, upd_date = get_git_dates(src)
        if idx > 0:
            prev_link = (WORKFLOW_DOCS[idx - 1]["title"], f"{WORKFLOW_DOCS[idx - 1]['slug']}.html")
        else:
            last_card = ALL_GUIDE_CARDS[-1]
            prev_link = (last_card["title"], f"../guide/{last_card['rel']}.html")
        if idx + 1 < len(WORKFLOW_DOCS):
            next_link = (WORKFLOW_DOCS[idx + 1]["title"], f"{WORKFLOW_DOCS[idx + 1]['slug']}.html")
        else:
            next_link = (TOOLBOX_DOCS[0]["title"], f"../toolbox/{TOOLBOX_DOCS[0]['slug']}.html")
        page = build_article_page(
            current_kind="workflow",
            current_key=w["slug"],
            doc_title=doc_title or w["title"],
            article_html=article_html,
            prev_link=prev_link,
            next_link=next_link,
            root_prefix="../",
            published_date=pub_date,
            updated_date=upd_date,
        )
        (DOCS / "workflows" / f"{w['slug']}.html").write_text(page, encoding="utf-8")

    # 5. Toolbox pages (1 level deep: docs/toolbox/<slug>.html)
    for idx, t in enumerate(TOOLBOX_DOCS):
        src = TOOLBOX_DIR / f"{t['slug']}.md"
        md_text = src.read_text(encoding="utf-8")
        doc_title, article_html = render_toolbox_markdown(md_text)
        pub_date, upd_date = get_git_dates(src)
        if idx > 0:
            prev_link = (TOOLBOX_DOCS[idx - 1]["title"], f"{TOOLBOX_DOCS[idx - 1]['slug']}.html")
        else:
            prev_link = (WORKFLOW_DOCS[-1]["title"], f"../workflows/{WORKFLOW_DOCS[-1]['slug']}.html")
        next_link = (
            (TOOLBOX_DOCS[idx + 1]["title"], f"{TOOLBOX_DOCS[idx + 1]['slug']}.html")
            if idx + 1 < len(TOOLBOX_DOCS)
            else None
        )
        page = build_article_page(
            current_kind="toolbox",
            current_key=t["slug"],
            doc_title=doc_title or t["title"],
            article_html=article_html,
            prev_link=prev_link,
            next_link=next_link,
            root_prefix="../",
            published_date=pub_date,
            updated_date=upd_date,
        )
        (DOCS / "toolbox" / f"{t['slug']}.html").write_text(page, encoding="utf-8")

    # 6. Static assets & preserved _headers
    (DOCS / "styles.css").write_text(STYLES_CSS, encoding="utf-8")
    (DOCS / "main.js").write_text(main_js, encoding="utf-8")
    (DOCS / "favicon.svg").write_text(FAVICON_SVG, encoding="utf-8")
    (DOCS / "eunofield-emblem-white-inline.svg").write_text(INLINE_EMBLEM_SVG, encoding="utf-8")
    support_src_dir = ROOT / "assets" / "support"
    if support_src_dir.exists():
        for asset in sorted(support_src_dir.iterdir()):
            if asset.is_file():
                shutil.copy2(asset, DOCS / asset.name)
    for asset_sub in ("guide", "workflows"):
        sub_src = ROOT / "assets" / asset_sub
        if sub_src.exists():
            shutil.copytree(sub_src, DOCS / "assets" / asset_sub, dirs_exist_ok=True)
    if preserved_headers is not None:
        (DOCS / "_headers").write_bytes(preserved_headers)
    else:
        (DOCS / "_headers").write_text(HEADERS_FILE, encoding="utf-8")

    print(
        f"Built static site in {DOCS}: "
        f"index.html, llms.txt, {len(GUIDE_TOPICS)} topics ({len(ALL_GUIDE_CARDS)} cards), "
        f"{len(WORKFLOW_DOCS)} workflows, {len(TOOLBOX_DOCS)} toolbox docs, "
        f"{len(search_index)} global search entries."
    )


if __name__ == "__main__":
    main()
