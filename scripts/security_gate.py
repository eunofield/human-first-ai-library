#!/usr/bin/env python3
"""Static anti-poisoning and hygiene gate for Human-First AI Library.

Run before building or pushing:
    python3 scripts/security_gate.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Invisible Unicode characters frequently abused in indirect prompt injection
FORBIDDEN_CHARS = {
    "\u200b": "ZERO WIDTH SPACE",
    "\u200c": "ZERO WIDTH NON-JOINER",
    "\u200d": "ZERO WIDTH JOINER",
    "\u2060": "WORD JOINER",
    "\u202a": "LEFT-TO-RIGHT EMBEDDING",
    "\u202b": "RIGHT-TO-LEFT EMBEDDING",
    "\u202c": "POP DIRECTIONAL FORMATTING",
    "\u202d": "LEFT-TO-RIGHT OVERRIDE",
    "\u202e": "RIGHT-TO-LEFT OVERRIDE",
    "\u2066": "LEFT-TO-RIGHT ISOLATE",
    "\u2067": "RIGHT-TO-LEFT ISOLATE",
    "\u2068": "FIRST STRONG ISOLATE",
    "\u2069": "POP DIRECTIONAL ISOLATE",
}

SHORTENER_RE = re.compile(
    r"https?://(?:bit\.ly|tinyurl\.com|t\.co|goo\.gl|rb\.gy|is\.gd|cutt\.ly)/",
    re.IGNORECASE,
)
INSECURE_HTTP_RE = re.compile(
    r"http://(?!localhost\b|127\.0\.0\.1\b)", re.IGNORECASE
)
PIPE_SHELL_RE = re.compile(
    r"(?:curl|wget)\s+[^\n`|]+?\|\s*(?:ba)?sh\b|base64\s+-d\s*\|\s*(?:ba)?sh\b",
    re.IGNORECASE,
)


def iter_markdown_files() -> list[Path]:
    files: list[Path] = []
    for rel in ("README.md", "AGENT_INDEX.md", "SECURITY.md"):
        p = ROOT / rel
        if p.exists():
            files.append(p)
    for folder in ("guide", "toolbox", "workflows", "skills"):
        d = ROOT / folder
        if d.exists():
            files.extend(sorted(d.rglob("*.md")))
    return files


def scan_file(path: Path) -> list[str]:
    errors: list[str] = []
    rel = path.relative_to(ROOT)
    text = path.read_text(encoding="utf-8")

    # 1. Hidden Unicode / Bidi control characters
    for idx, line in enumerate(text.splitlines(), start=1):
        for ch, name in FORBIDDEN_CHARS.items():
            if ch in line:
                errors.append(f"{rel}:{idx} contains forbidden invisible char {name}")

        # 2. Disallow URL shorteners
        if SHORTENER_RE.search(line):
            errors.append(f"{rel}:{idx} contains URL shortener (use official canonical URL)")

        # 3. Disallow plain http:// links (except localhost)
        if INSECURE_HTTP_RE.search(line):
            errors.append(f"{rel}:{idx} contains insecure http:// link (use https://)")

        # 4. Disallow executable pipe-to-shell commands outside prose warnings
        if PIPE_SHELL_RE.search(line) and "curl ... | sh" not in line and "base64 -d | sh" not in line:
            errors.append(f"{rel}:{idx} contains suspicious pipe-to-shell command")

    # 5. Licensing redline on root README
    if rel.as_posix() == "README.md":
        if re.search(r"\bMIT\s*开源\b|\bOpen\s+Source\b", text, re.IGNORECASE):
            errors.append(
                f"{rel}: must not label this PolyForm-Noncommercial repo as MIT/Open Source"
            )

    return errors


def main() -> int:
    targets = iter_markdown_files()
    all_errors: list[str] = []
    for path in targets:
        all_errors.extend(scan_file(path))

    if all_errors:
        print("SECURITY GATE FAILED:", file=sys.stderr)
        for err in all_errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"SECURITY GATE PASSED: {len(targets)} markdown files clean.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
