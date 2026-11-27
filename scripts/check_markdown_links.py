#!/usr/bin/env python3
"""Check relative Markdown links in the repository; external URLs are left untouched."""
from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
MARKDOWN_FILES = (
    ROOT / "README.md",
    ROOT / "INSTALL.md",
    ROOT / "docs" / "INSTALLATION.md",
    *sorted((ROOT / "skills" / "engineer-hunter").rglob("*.md")),
)
LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\((?:<([^>]+)>|([^\s)]+))(?:\s+[^)]*)?\)")


def main() -> int:
    errors: list[str] = []
    checked = 0
    for markdown in MARKDOWN_FILES:
        if not markdown.is_file():
            errors.append(f"Missing Markdown file: {markdown.relative_to(ROOT)}")
            continue
        content = markdown.read_text(encoding="utf-8")
        for match in LINK_RE.finditer(content):
            target = match.group(1) or match.group(2)
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            if parsed.path.startswith("/"):
                candidate = ROOT / unquote(parsed.path.lstrip("/"))
            else:
                candidate = markdown.parent / unquote(parsed.path)
            checked += 1
            if not candidate.exists():
                line = content.count("\n", 0, match.start()) + 1
                errors.append(
                    f"{markdown.relative_to(ROOT)}:{line}: missing local target {target!r}"
                )

    if errors:
        print("\n".join(errors), file=sys.stderr)
        print(f"FAILED: {len(errors)} broken link(s); checked {checked} local link(s).", file=sys.stderr)
        return 1
    print(f"OK: checked {len(MARKDOWN_FILES)} Markdown file(s) and {checked} local link(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
