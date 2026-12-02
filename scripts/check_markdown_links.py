#!/usr/bin/env python3
"""Validate README presence and repository-relative Markdown links."""
from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"!?(?:\[[^\]]*\])\((<[^>]+>|[^)\s]+)(?:\s+[^)]*)?\)")
SKIP_DIRS = {".git", ".venv", "__pycache__", "node_modules"}


def resolve_nfc(path: Path) -> Path:
    if path.exists():
        return path
    if not path.parent.is_dir():
        return path
    wanted = unicodedata.normalize("NFC", path.name)
    for child in path.parent.iterdir():
        if unicodedata.normalize("NFC", child.name) == wanted:
            return child
    return path


def resolve_target(markdown_file: Path, raw_target: str) -> Path | None:
    parsed = urlsplit(raw_target)
    if parsed.scheme or parsed.netloc or raw_target.startswith("#"):
        return None
    target = unquote(parsed.path)
    if not target:
        return None
    current = ROOT if target.startswith("/") else markdown_file.parent
    parts = Path(target.lstrip("/") if target.startswith("/") else target).parts
    for part in parts:
        if part in {"", "."}:
            continue
        if part == "..":
            current = current.parent
        else:
            current = resolve_nfc(current / part)
    return current


def main() -> int:
    errors: list[str] = []
    checked = 0
    scanned = 0
    readme = ROOT / "README.md"
    if not readme.is_file() or not readme.read_text(encoding="utf-8").strip():
        errors.append("README.md is missing or empty")
    for markdown_file in ROOT.rglob("*.md"):
        if any(part in SKIP_DIRS for part in markdown_file.parts):
            continue
        scanned += 1
        content = markdown_file.read_text(encoding="utf-8", errors="replace")
        in_fence = False
        for line_number, line in enumerate(content.splitlines(), start=1):
            stripped = line.lstrip()
            if stripped.startswith(("~" * 3, chr(96) * 3)):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            for match in LINK.finditer(line):
                raw = match.group(1).strip()
                if raw.startswith("<") and raw.endswith(">"):
                    raw = raw[1:-1]
                destination = resolve_target(markdown_file, raw)
                if destination is None:
                    continue
                checked += 1
                try:
                    destination.resolve().relative_to(ROOT)
                except ValueError:
                    errors.append(
                        f"{markdown_file.relative_to(ROOT)}:{line_number}: "
                        f"path escapes repository: {raw}"
                    )
                    continue
                if not destination.exists():
                    errors.append(
                        f"{markdown_file.relative_to(ROOT)}:{line_number}: "
                        f"missing local target: {raw}"
                    )
    print(
        f"Scanned {scanned} Markdown files; checked {checked} local links; "
        f"errors={len(errors)}"
    )
    for error in errors:
        print(f"ERROR: {error}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
