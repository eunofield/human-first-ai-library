#!/usr/bin/env python3
"""Zero-dependency static site generator for AI 协作图书馆 · Human-First AI Library.

Runs scripts/security_gate.py first, reads AGENT_INDEX.md, guide/*.md,
workflows/*.md, and toolbox/*.md, and writes a zero-build static reading site
plus llms.txt to docs/ while preserving docs/_headers.

Usage (from repository root):
    python3 scripts/build_site.py
"""

from __future__ import annotations

import html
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
AGENT_PROMPT_PREFIX = (
    "请先阅读这份以人为先的 AI 协作图书馆索引（"
)
AGENT_PROMPT_SUFFIX = (
    "），按“人类主导、隐私优先、只用官方源头”的原则，按需查阅同仓库内的 "
    "workflows/ 与 toolbox/ 分册，再结合你自己的知识，"
    "帮我为下面的任务挑选干净、低门槛的工具并给出由我主导的执行步骤。我的任务是："
)

GUIDES = [
    {
        "slug": "01-how-ai-works",
        "title": "01. AI 是怎么工作的",
        "short": "AI 是怎么工作的",
        "summary": "用“词元、书桌与概率接龙”三个直观概念，讲清大语言模型为什么聪明、又为什么会出错。",
    },
    {
        "slug": "02-collaboration-basics",
        "title": "02. 和 AI 协作的常用工具与文件格式",
        "short": "常用工具与文件格式",
        "summary": "认识 Markdown、HTML、结构化数据与 GitHub，打通人和 AI 顺畅配合的基本工作流。",
    },
    {
        "slug": "03-human-and-ai",
        "title": "03. 人与 AI 的关系与价值取向",
        "short": "人与 AI 的关系与价值取向",
        "summary": "AI 是副驾驶，人是掌舵者：外包重复劳动，但保留思考、审美与事实核查的责任。",
    },
    {
        "slug": "04-safety-and-privacy",
        "title": "04. AI 安全、防投毒与隐私底线",
        "short": "安全、防投毒与隐私底线",
        "summary": "分清哪些隐私不能上传，识别内容投毒、提示词注入与山寨网站，守住日常安全底线。",
    },
    {
        "slug": "05-elders-and-anti-scam",
        "title": "05. 给家人的 AI 防骗手册：识别换脸、仿声与虚假信息",
        "short": "给家人的 AI 防骗手册",
        "summary": "不恐慌也不轻信：掌握挂断回拨、家庭暗语与核验来源三条防线，识破换脸仿声与虚假科普。",
    },
    {
        "slug": "06-how-to-ask-and-think",
        "title": "06. 提问力与判断力：把模糊念头变成清晰行动",
        "short": "提问力与判断力",
        "summary": "用四步提问法把想法说清，保留自己的思考卡壳期，并用交叉核验守住独立判断。",
    },
]

WORKFLOW_DOCS = [
    {
        "slug": "README",
        "title": "工作流总览与组装原则",
        "summary": "把干净的传统软件与轻量 AI 串成人主导的端到端工作流，降低试错与隐私风险。",
    },
    {
        "slug": "voice-to-finished-doc",
        "title": "工作流 01：口述灵感 → 离线转写 → 协作改稿 → 导出成品",
        "summary": "先口述保留真实想法，再用 Buzz/whisper.cpp 离线转写、Markdown 理顺结构并导出文档。",
    },
    {
        "slug": "deep-inquiry-and-research",
        "title": "工作流 02：零基础主题探究与学术调研",
        "summary": "用 OpenAlex、Zotero、Docling/MinerU 与 Obsidian 先建可信材料库，再人主导核验写作。",
    },
    {
        "slug": "private-local-files",
        "title": "工作流 03：家庭与个人私密文件全离线处理",
        "summary": "全程 100% 本地与局域网：LocalSend、BentoPDF、RAWGraphs 与 Buzz 守住家庭隐私。",
    },
    {
        "slug": "open-protocols-and-refs",
        "title": "参考框架与开放协议",
        "summary": "面向 AI Agent 的 llms.txt、Agent Skills 安全扫描与 OWASP Agentic Top 10 参考。",
    },
]

TOOLBOX_DOCS = [
    {
        "slug": "writing-and-research",
        "title": "写作与学术调研",
        "category": "写作与调研",
        "summary": "Markdown、Zotero、Obsidian 等写作、文献管理与长期知识库工具。",
    },
    {
        "slug": "visual-and-docs",
        "title": "文档转换与视觉",
        "category": "文档与视觉",
        "summary": "Pandoc 文档格式无损互转，以及后续待核验的图表与排版方案。",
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
        "summary": "本地离线 Whisper 音视频转写，以及隐私优先的日常整理工具。",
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

    # Inline code (`...`) — auto-linkify bare https:// URLs inside backticks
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

    # Markdown links [label](url)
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

    # Escape remaining HTML
    work = html.escape(work)

    # Bold and italic
    work = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", work)
    work = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", work)

    # Restore stashed HTML tokens
    for idx, fragment in enumerate(tokens):
        work = work.replace(f"\x00T{idx}\x00", fragment)
    return work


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
            # Look ahead: only break the list if the next non-empty line is not a list item/continuation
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
                    # Check if indented continuation follows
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

            # Flush nested/continuation lines
            if sub_lines:
                sub_chunks: list[str] = []
                k = 0
                while k < len(sub_lines):
                    if not sub_lines[k].strip():
                        k += 1
                        continue
                    sl = sub_lines[k]
                    if re.match(r"^\s*[-*]\s+", sl):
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

            # Decide inline vs block formatting inside <li>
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

        # Horizontal rule
        if re.match(r"^-{3,}$", stripped):
            out.append("<hr>")
            i += 1
            continue

        # Headings
        hm = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if hm:
            level = len(hm.group(1))
            content = hm.group(2).strip()
            hid = unique_id(content)
            out.append(f'<h{level} id="{hid}">{render_inline(content, rel_prefix)}</h{level}>')
            i += 1
            continue

        # Blockquote
        if stripped.startswith(">"):
            bq_lines: list[str] = []
            while i < n and (lines[i].strip().startswith(">")):
                bq_lines.append(re.sub(r"^>\s?", "", lines[i].lstrip()))
                i += 1
            inner = render_blocks(bq_lines, rel_prefix)
            out.append(f"<blockquote>\n{inner}\n</blockquote>")
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", line):
            list_html, i = _parse_list_items(lines, i, True, rel_prefix)
            out.append(list_html)
            continue

        # Unordered list
        if re.match(r"^[-*]\s+", line):
            list_html, i = _parse_list_items(lines, i, False, rel_prefix)
            out.append(list_html)
            continue

        # Paragraph
        para: list[str] = [stripped]
        i += 1
        while i < n:
            nxt = lines[i]
            ns = nxt.strip()
            if (
                not ns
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
    """Render a guide/*.md file, wrapping '## 讲给孩子听' in a callout section.

    Returns (title, html_content).
    """
    lines = md_text.splitlines()
    title = ""
    if lines and lines[0].startswith("# "):
        title = lines[0][2:].strip()

    # Split out '## 讲给孩子听' section if present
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
            # Render heading as section title and unwrap outer blockquote for cleaner reading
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
    """Render a toolbox/*.md file and return (title, html_content)."""
    lines = md_text.splitlines()
    title = ""
    if lines and lines[0].startswith("# "):
        title = lines[0][2:].strip()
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
            # Preserve every official URL in multi-tool cells
            tool_html = render_inline(tool_raw)
            tool_plain = re.sub(r"[`*]", "", tool_raw).strip()
            search_blob = " ".join([scene, tool_plain, when, tier, status, category, pb_path]).lower()
            rows.append(
                {
                    "scene": scene,
                    "tool_html": tool_html,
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
    guides_href = "#guides" if is_home else f"{root_prefix}index.html#guides"
    workflows_href = "#workflows" if is_home else f"{root_prefix}index.html#workflows"
    toolbox_href = "#toolbox" if is_home else f"{root_prefix}index.html#toolbox"
    home_href = f"{root_prefix}index.html"
    return f"""<header class="site-header">
  <div class="header-inner">
    <a class="site-title" href="{home_href}">AI 协作图书馆 · Human-First AI Library</a>
    <nav class="site-nav" aria-label="主导航">
      <a href="{guides_href}">通识读本</a>
      <a href="{workflows_href}">工作流与协议</a>
      <a href="{toolbox_href}">工具箱</a>
      <a href="{GITHUB_REPO_URL}" target="_blank" rel="noopener noreferrer">AI 侧门 (GitHub)</a>
    </nav>
    <a class="brand-mark" href="https://eunofield.com" target="_blank" rel="noopener noreferrer">晴旷之野（Eunofield）↗</a>
  </div>
</header>"""


def build_footer() -> str:
    return """<footer class="site-footer">
  <div class="footer-inner">
    <p class="footer-copy">© 2026 <a href="https://eunofield.com" target="_blank" rel="noopener noreferrer">晴旷之野（Eunofield）</a> · AI 协作图书馆 (PolyForm Noncommercial 1.0.0)</p>
    <p class="footer-links">
      <a href="https://eunofield.com" target="_blank" rel="noopener noreferrer">eunofield.com</a>
      <span aria-hidden="true">·</span>
      <a href="https://eunofield.com/support" target="_blank" rel="noopener noreferrer">支持与赞助</a>
      <span aria-hidden="true">·</span>
      商业授权联系：<a href="mailto:hello@eunofield.com">hello@eunofield.com</a>
    </p>
    <p class="footer-source-note">源码公开 · 个人与非商业免费（严禁有偿倒卖）</p>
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
  <link rel="stylesheet" href="{root_prefix}styles.css">
</head>
<body>
{build_header(root_prefix, is_home=is_home)}
{body_html}
{build_footer()}
<script src="{root_prefix}main.js" defer></script>
</body>
</html>
"""


def build_toc_links(current_kind: str, current_slug: str, root_prefix: str) -> str:
    guide_items = []
    for g in GUIDES:
        cls = ' class="is-active" aria-current="page"' if (current_kind == "guide" and current_slug == g["slug"]) else ""
        guide_items.append(
            f'<li><a href="{root_prefix}guide/{g["slug"]}.html"{cls}>{html.escape(g["title"])}</a></li>'
        )
    wf_items = []
    for w in WORKFLOW_DOCS:
        cls = ' class="is-active" aria-current="page"' if (current_kind == "workflow" and current_slug == w["slug"]) else ""
        wf_items.append(
            f'<li><a href="{root_prefix}workflows/{w["slug"]}.html"{cls}>{html.escape(w["title"])}</a></li>'
        )
    tb_items = []
    for t in TOOLBOX_DOCS:
        cls = ' class="is-active" aria-current="page"' if (current_kind == "toolbox" and current_slug == t["slug"]) else ""
        tb_items.append(
            f'<li><a href="{root_prefix}toolbox/{t["slug"]}.html"{cls}>{html.escape(t["title"])}</a></li>'
        )
    return f"""<div class="toc-group">
  <p class="toc-heading">通识读本</p>
  <ul>{"".join(guide_items)}</ul>
</div>
<div class="toc-group">
  <p class="toc-heading">工作流与协议</p>
  <ul>{"".join(wf_items)}</ul>
</div>
<div class="toc-group">
  <p class="toc-heading">核验工具箱</p>
  <ul>{"".join(tb_items)}</ul>
</div>
<div class="toc-group">
  <p class="toc-heading">给 AI Agent</p>
  <ul>
    <li><a href="{GITHUB_REPO_URL}" target="_blank" rel="noopener noreferrer">GitHub 仓库（AI 侧门）↗</a></li>
    <li><a href="{AGENT_RAW_URL}" target="_blank" rel="noopener noreferrer">AGENT_INDEX.md 原文 ↗</a></li>
  </ul>
</div>"""


def build_home_page(last_verified: str, tools: list[dict[str, str]]) -> str:
    guide_cards = []
    for g in GUIDES:
        guide_cards.append(
            f'<a class="guide-card" href="guide/{g["slug"]}.html">'
            f'<h3>{html.escape(g["title"])}</h3>'
            f'<p>{html.escape(g["summary"])}</p>'
            f"</a>"
        )

    workflow_cards = []
    for w in WORKFLOW_DOCS:
        workflow_cards.append(
            f'<a class="workflow-card" href="workflows/{w["slug"]}.html">'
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
            f'<td data-label="适用条件">{html.escape(row["when"])}</td>'
            f'<td data-label="费用与隐私">{html.escape(row["tier"])}</td>'
            f'<td data-label="核验状态">{html.escape(row["status"])}</td>'
            f'<td data-label="详情"><a class="table-link" href="{html.escape(row["pb_href"], quote=True)}">{html.escape(row["category"])} →</a></td>'
            f"</tr>"
        )

    playbook_links = []
    for t in TOOLBOX_DOCS:
        playbook_links.append(
            f'<a class="playbook-link" href="toolbox/{t["slug"]}.html">'
            f'<strong>{html.escape(t["title"])}</strong>'
            f'<span>{html.escape(t["summary"])}</span>'
            f"</a>"
        )

    verified_note = f"最近核验：{html.escape(last_verified)}" if last_verified else ""
    prompt_preview = f"{AGENT_PROMPT_PREFIX}{AGENT_RAW_URL}{AGENT_PROMPT_SUFFIX}"

    body = f"""<main class="container home-main">
  <section class="intro-block" aria-labelledby="page-title">
    <h1 id="page-title">AI 协作图书馆</h1>
    <p class="intro-subtitle">Human-First AI Library · 源码公开 · 个人与非商业免费</p>
    <div class="manifesto" aria-label="开馆宣言">
      <p class="manifesto-zh">工具为人而生，书库为智识而建。这里不提供“用 AI 替代你”的捷径，只收录帮每个人把 AI 用成称手工具、更好地探究世界与创作表达的通识读本、干净工具与工作流参考。</p>
      <p class="manifesto-en" lang="en">Built to make humans more capable, not replaceable. A curated library of plain-language guides, clean tools, and human-led workflows for inquiry, creation, and intellectual growth.</p>
    </div>
  </section>

  <section id="guides" class="home-section" aria-labelledby="guides-heading">
    <div class="section-head">
      <h2 id="guides-heading">通识读本</h2>
      <p class="section-meta">6 篇通识读本 · 覆盖零基础入门、亲子共读与家庭防骗</p>
    </div>
    <div class="guide-grid">
      {"".join(guide_cards)}
    </div>
  </section>

  <section id="workflows" class="home-section" aria-labelledby="workflows-heading">
    <div class="section-head">
      <h2 id="workflows-heading">工作流与协议</h2>
      <p class="section-meta">人主导的端到端配方 · 含开放协议与安全框架参考</p>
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
            <span class="side-door-badge">AI 侧门</span>
            <h2 id="side-door-heading">给 AI Agent 的直连入口</h2>
          </div>
          <p class="side-door-desc">前厅留给人类安心阅读；需要 AI 帮忙选工具时，直接把仓库里的 <code>AGENT_INDEX.md</code> Raw 直链交给它，它会按需查阅 <code>workflows/</code> 与 <code>toolbox/</code> 分册。</p>
        </div>
        <div class="agent-actions">
          <button type="button" id="copy-agent-prompt" class="btn-primary">一键复制给 AI 的提示词</button>
          <a class="btn-secondary" href="{GITHUB_REPO_URL}" target="_blank" rel="noopener noreferrer">GitHub 仓库 ↗</a>
          <a class="text-link" href="{AGENT_RAW_URL}" target="_blank" rel="noopener noreferrer">AGENT_INDEX.md ↗</a>
          <a class="text-link" href="toolbox/VETTING_RULES.html">核验标准</a>
        </div>
      </div>
      <p id="copy-feedback" class="copy-feedback" role="status" aria-live="polite"></p>
      <details class="prompt-details">
        <summary>查看给 AI 的提示词全文</summary>
        <p class="agent-prompt-preview"><span id="prompt-preview-text">{html.escape(prompt_preview)}</span></p>
      </details>
    </div>
  </section>

  <section id="toolbox" class="home-section" aria-labelledby="toolbox-heading">
    <div class="section-head">
      <h2 id="toolbox-heading">核验工具总表</h2>
      <p class="section-meta">{verified_note}</p>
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
            <th scope="col">一句话适用条件</th>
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
</main>"""

    return build_page_shell(
        title="AI 协作图书馆 · Human-First AI Library",
        description="工具为人而生，书库为智识而建。面向零技术背景读者、家庭、学生与 AI Agent 的通识读本、干净工具与人类主导工作流参考（源码公开，个人与非商业免费）。",
        body_html=body,
        root_prefix="",
        is_home=True,
    )


def build_article_page(
    current_kind: str,
    current_slug: str,
    doc_title: str,
    article_html: str,
    prev_link: tuple[str, str] | None,
    next_link: tuple[str, str] | None,
) -> str:
    toc_html = build_toc_links(current_kind, current_slug, "../")
    nav_parts: list[str] = []
    if prev_link:
        nav_parts.append(
            f'<a class="pager-link pager-prev" href="{html.escape(prev_link[1], quote=True)}">'
            f'<span class="pager-dir">← 上一篇</span><span class="pager-title">{html.escape(prev_link[0])}</span></a>'
        )
    else:
        nav_parts.append("<span></span>")
    if next_link:
        nav_parts.append(
            f'<a class="pager-link pager-next" href="{html.escape(next_link[1], quote=True)}">'
            f'<span class="pager-dir">下一篇 →</span><span class="pager-title">{html.escape(next_link[0])}</span></a>'
        )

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
      {article_html}
    </article>
    <nav class="doc-pager" aria-label="上下篇导航">
      {"".join(nav_parts)}
    </nav>
  </main>
</div>"""

    return build_page_shell(
        title=f"{doc_title} · AI 协作图书馆",
        description=f"AI 协作图书馆：{doc_title}（晴旷之野 Eunofield 出品，个人与非商业免费）。",
        body_html=body,
        root_prefix="../",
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

a:focus-visible,
button:focus-visible,
input:focus-visible,
summary:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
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
  background-color: var(--header-bg);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border-bottom: 1px solid var(--border);
}

.header-inner {
  max-width: 1080px;
  margin: 0 auto;
  padding: 0.75rem clamp(1rem, 4vw, 2.5rem);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem 1.25rem;
  flex-wrap: wrap;
}

.site-title {
  font-family: var(--font-serif);
  font-weight: 700;
  font-size: 1.05rem;
  color: var(--ink);
  text-decoration: none;
  white-space: nowrap;
}

.site-nav {
  display: flex;
  align-items: center;
  gap: 1.15rem;
  flex-wrap: wrap;
  font-size: 0.92rem;
}

.site-nav a {
  color: var(--ink-muted);
  text-decoration: none;
  white-space: nowrap;
}

.site-nav a:hover {
  color: var(--accent);
}

.brand-mark {
  font-size: 0.85rem;
  color: var(--ink-muted);
  text-decoration: none;
  border: 1px solid var(--border);
  padding: 0.2rem 0.6rem;
  border-radius: 4px;
  white-space: nowrap;
  background-color: transparent;
}

.brand-mark:hover {
  color: var(--accent);
  border-color: var(--accent);
  background-color: var(--accent-soft);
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

/* Quiet AI side-door strip */
.side-door-section {
  margin-top: 2.25rem;
}

.agent-strip {
  background-color: var(--bg-subtle);
  border: 1px solid var(--border);
  border-left: 2px solid rgba(23, 69, 54, 0.45);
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

.side-door-badge {
  display: inline-block;
  font-size: 0.75rem;
  font-weight: 600;
  color: var(--accent);
  background-color: var(--accent-soft);
  border: 1px solid rgba(23, 69, 54, 0.18);
  padding: 0.05rem 0.42rem;
  border-radius: 3px;
  line-height: 1.5;
}

.side-door-title-line h2 {
  font-family: var(--font-serif);
  font-size: 1.05rem;
  margin: 0;
  color: var(--ink);
  line-height: 1.35;
}

.side-door-desc {
  margin: 0;
  font-size: 0.88rem;
  color: var(--ink-muted);
  line-height: 1.6;
  max-width: 62ch;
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

.prompt-details {
  margin-top: 0.45rem;
  font-size: 0.84rem;
  color: var(--ink-muted);
}

.prompt-details summary {
  cursor: pointer;
  display: inline-block;
  color: var(--ink-muted);
}

.prompt-details summary:hover {
  color: var(--accent);
}

.agent-prompt-preview {
  margin: 0.35rem 0 0;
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
  margin-top: 1.75rem;
}

.section-head {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  justify-content: space-between;
  gap: 0.25rem 1rem;
  border-bottom: 1px solid var(--border);
  padding-bottom: 0.45rem;
  margin-bottom: 1.15rem;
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
  gap: 1rem;
}

.guide-card,
.workflow-card {
  display: block;
  padding: 1.15rem 1.2rem;
  background-color: #FFFFFF;
  border: 1px solid var(--border);
  border-radius: 4px;
  text-decoration: none;
  color: inherit;
  transition: border-color 160ms ease, background-color 160ms ease;
}

.guide-card:hover,
.workflow-card:hover {
  border-color: var(--accent);
  background-color: var(--bg-kids);
}

.guide-card h3,
.workflow-card h3 {
  font-family: var(--font-serif);
  font-size: 1.1rem;
  margin: 0 0 0.4rem;
  color: var(--ink);
}

.guide-card p,
.workflow-card p {
  margin: 0;
  font-size: 0.92rem;
  color: var(--ink-muted);
  line-height: 1.65;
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
  grid-template-columns: 240px minmax(0, 1fr);
  gap: 2.5rem;
  padding-top: 2rem;
  padding-bottom: 3.5rem;
  align-items: start;
}

.doc-sidebar {
  position: sticky;
  top: 4.5rem;
  border-right: 1px solid var(--border);
  padding-right: 1.25rem;
}

.toc-group + .toc-group {
  margin-top: 1.35rem;
}

.toc-heading {
  margin: 0 0 0.45rem;
  font-size: 0.8rem;
  font-weight: 700;
  color: var(--ink-muted);
  letter-spacing: 0.04em;
}

.toc-group ul {
  list-style: none;
  margin: 0;
  padding: 0;
}

.toc-group li {
  margin-bottom: 0.35rem;
}

.toc-group a {
  display: block;
  font-size: 0.88rem;
  line-height: 1.45;
  color: var(--ink-muted);
  text-decoration: none;
  padding: 0.18rem 0.4rem;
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

/* Prose */
.prose {
  max-width: 65ch;
  color: var(--ink);
}

.prose h1 {
  font-family: var(--font-serif);
  font-size: clamp(1.55rem, 2.8vw, 2.05rem);
  line-height: 1.3;
  margin: 0 0 1rem;
  color: var(--ink);
}

.prose h2 {
  font-family: var(--font-serif);
  font-size: 1.32rem;
  line-height: 1.38;
  margin: 2rem 0 0.7rem;
  padding-bottom: 0.25rem;
  border-bottom: 1px solid var(--border);
  color: var(--ink);
}

.prose h3 {
  font-family: var(--font-serif);
  font-size: 1.1rem;
  line-height: 1.4;
  margin: 1.45rem 0 0.45rem;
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
  padding: 0.6rem 1rem;
  border-left: 3px solid rgba(23, 69, 54, 0.35);
  background-color: var(--bg-subtle);
  color: var(--ink-muted);
  font-size: 0.95rem;
}

.prose blockquote p:last-child {
  margin-bottom: 0;
}

.prose hr {
  border: 0;
  border-top: 1px solid var(--border);
  margin: 1.75rem 0;
}

/* Kids callout for parent-child co-reading */
.kids-callout {
  margin: 2rem 0 1.5rem;
  padding: 1.1rem 1.25rem 0.4rem;
  background-color: var(--bg-kids);
  border: 1px solid rgba(23, 69, 54, 0.16);
  border-left: 4px solid var(--accent);
  border-radius: 4px;
}

.kids-callout h2 {
  border-bottom: 0;
  margin: 0 0 0.65rem;
  padding-bottom: 0;
  color: var(--accent);
  font-size: 1.2rem;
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
  border-top: 1px solid var(--border);
  background-color: var(--bg-subtle);
  padding: 1.5rem clamp(1rem, 4vw, 2.5rem);
  font-size: 0.86rem;
  color: var(--ink-muted);
  line-height: 1.7;
}

.footer-inner {
  max-width: 1080px;
  margin: 0 auto;
}

.footer-inner p {
  margin: 0.2rem 0;
}

.footer-links {
  display: flex;
  flex-wrap: wrap;
  gap: 0.2rem 0.55rem;
}

.footer-source-note {
  color: var(--ink-muted);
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
}

@media (max-width: 720px) {
  .guide-grid,
  .workflow-grid,
  .playbook-list,
  .doc-pager {
    grid-template-columns: 1fr;
  }

  .pager-next {
    text-align: left;
  }

  .tool-search {
    max-width: none;
    width: 100%;
    flex: 1 1 100%;
  }

  /* Stack table into readable cards on narrow mobile viewports */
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

  .header-inner {
    gap: 0.45rem 0.75rem;
  }

  .agent-strip-row {
    align-items: flex-start;
  }

  .agent-strip-copy {
    flex: 1 1 100%;
  }

  .site-title {
    white-space: normal;
    line-height: 1.3;
    font-size: 0.98rem;
  }

  .site-nav {
    gap: 0.65rem 0.85rem;
    font-size: 0.86rem;
    order: 3;
    width: 100%;
  }

  .brand-mark {
    font-size: 0.78rem;
    padding: 0.16rem 0.48rem;
  }
}

@media print {
  .site-header,
  .doc-sidebar,
  .mobile-toc,
  .doc-pager,
  .footer-source-note {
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
}
"""

MAIN_JS = """\
(function () {
  "use strict";

  var AGENT_RAW_URL = "https://raw.githubusercontent.com/eunofield/human-first-ai-library/main/AGENT_INDEX.md";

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

  setupCopyPrompt();
  setupToolFilter();
})();
"""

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
  Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; connect-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'self'; form-action 'self'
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
    (DOCS / "guide").mkdir(parents=True, exist_ok=True)
    (DOCS / "workflows").mkdir(parents=True, exist_ok=True)
    (DOCS / "toolbox").mkdir(parents=True, exist_ok=True)

    # 1. Exact UTF-8 copy of AGENT_INDEX.md -> docs/llms.txt
    agent_bytes = AGENT_INDEX_PATH.read_bytes()
    (DOCS / "llms.txt").write_bytes(agent_bytes)
    agent_text = agent_bytes.decode("utf-8")

    # 2. Home page
    last_verified, tools = parse_agent_index_table(agent_text)
    home_html = build_home_page(last_verified, tools)
    (DOCS / "index.html").write_text(home_html, encoding="utf-8")

    # 3. Guide pages
    for idx, g in enumerate(GUIDES):
        src = GUIDE_DIR / f"{g['slug']}.md"
        md_text = src.read_text(encoding="utf-8")
        doc_title, article_html = render_guide_markdown(md_text)
        prev_link = (GUIDES[idx - 1]["title"], f"{GUIDES[idx - 1]['slug']}.html") if idx > 0 else None
        if idx + 1 < len(GUIDES):
            next_link = (GUIDES[idx + 1]["title"], f"{GUIDES[idx + 1]['slug']}.html")
        else:
            next_link = (WORKFLOW_DOCS[0]["title"], f"../workflows/{WORKFLOW_DOCS[0]['slug']}.html")
        page = build_article_page("guide", g["slug"], doc_title or g["title"], article_html, prev_link, next_link)
        (DOCS / "guide" / f"{g['slug']}.html").write_text(page, encoding="utf-8")

    # 4. Workflow pages
    for idx, w in enumerate(WORKFLOW_DOCS):
        src = WORKFLOWS_DIR / f"{w['slug']}.md"
        md_text = src.read_text(encoding="utf-8")
        doc_title, article_html = render_toolbox_markdown(md_text)
        if idx > 0:
            prev_link = (WORKFLOW_DOCS[idx - 1]["title"], f"{WORKFLOW_DOCS[idx - 1]['slug']}.html")
        else:
            prev_link = (GUIDES[-1]["title"], f"../guide/{GUIDES[-1]['slug']}.html")
        if idx + 1 < len(WORKFLOW_DOCS):
            next_link = (WORKFLOW_DOCS[idx + 1]["title"], f"{WORKFLOW_DOCS[idx + 1]['slug']}.html")
        else:
            next_link = (TOOLBOX_DOCS[0]["title"], f"../toolbox/{TOOLBOX_DOCS[0]['slug']}.html")
        page = build_article_page("workflow", w["slug"], doc_title or w["title"], article_html, prev_link, next_link)
        (DOCS / "workflows" / f"{w['slug']}.html").write_text(page, encoding="utf-8")

    # 5. Toolbox pages
    for idx, t in enumerate(TOOLBOX_DOCS):
        src = TOOLBOX_DIR / f"{t['slug']}.md"
        md_text = src.read_text(encoding="utf-8")
        doc_title, article_html = render_toolbox_markdown(md_text)
        if idx > 0:
            prev_link = (TOOLBOX_DOCS[idx - 1]["title"], f"{TOOLBOX_DOCS[idx - 1]['slug']}.html")
        else:
            prev_link = (WORKFLOW_DOCS[-1]["title"], f"../workflows/{WORKFLOW_DOCS[-1]['slug']}.html")
        next_link = (TOOLBOX_DOCS[idx + 1]["title"], f"{TOOLBOX_DOCS[idx + 1]['slug']}.html") if idx + 1 < len(TOOLBOX_DOCS) else None
        page = build_article_page("toolbox", t["slug"], doc_title or t["title"], article_html, prev_link, next_link)
        (DOCS / "toolbox" / f"{t['slug']}.html").write_text(page, encoding="utf-8")

    # 6. Static assets & preserved _headers
    (DOCS / "styles.css").write_text(STYLES_CSS, encoding="utf-8")
    (DOCS / "main.js").write_text(MAIN_JS, encoding="utf-8")
    (DOCS / "favicon.svg").write_text(FAVICON_SVG, encoding="utf-8")
    if preserved_headers is not None:
        (DOCS / "_headers").write_bytes(preserved_headers)
    else:
        (DOCS / "_headers").write_text(HEADERS_FILE, encoding="utf-8")

    print(
        f"Built static site in {DOCS}: "
        f"index.html, llms.txt, {len(GUIDES)} guides, "
        f"{len(WORKFLOW_DOCS)} workflows, {len(TOOLBOX_DOCS)} toolbox docs."
    )


if __name__ == "__main__":
    main()
