#!/usr/bin/env python3
"""Validate the rendered site before transferring or publishing its files."""

import re
import sys
from pathlib import Path

_CHECKS: list[tuple[str, re.Pattern]] = [
    ("GitHub token", re.compile(r"ghp_[A-Za-z0-9]{36,}", re.I)),
    ("GitHub PAT", re.compile(r"github_pat_[A-Za-z0-9_]{82,}", re.I)),
    ("API key (sk-)", re.compile(r"\bsk-[A-Za-z0-9\-_]{20,}", re.I)),
    ("Slack token", re.compile(r"xox[baprs]-[A-Za-z0-9\-]{10,}", re.I)),
    ("Bearer token", re.compile(r"Bearer\s+[A-Za-z0-9\-_\.=]{20,}", re.I)),
    ("internal hostname (.local)", re.compile(r"[a-z0-9\-]+\.local\b", re.I)),
    ("internal hostname (.internal)", re.compile(r"[a-z0-9\-]+\.internal\b", re.I)),
    ("internal hostname (.corp)", re.compile(r"[a-z0-9\-]+\.corp\b", re.I)),
    ("internal hostname (.intranet)", re.compile(r"[a-z0-9\-]+\.intranet\b", re.I)),
    ("Tailscale hostname (.ts.net)", re.compile(r"[a-z0-9\-]+\.[a-z0-9\-]+\.ts\.net\b", re.I)),
    ("private IPv4 (10.x)", re.compile(r"\b10\.\d{1,3}\.\d{1,3}\.\d{1,3}\b")),
    ("private IPv4 (192.168.x)", re.compile(r"\b192\.168\.\d{1,3}\.\d{1,3}\b")),
    ("private IPv4 (172.16-31.x)", re.compile(r"\b172\.(1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}\b")),
    ("host home path", re.compile(r"(?<![\w/])/(?:Users|home)/[\w.-]+(?=/|\b)", re.I)),
    (
        "personal or family calendar sync time",
        re.compile(
            r"^(?=[^\n]*\b(?:personal|family|household)\b)"
            r"(?=[^\n]*\bcalendars?\b)"
            r"(?=[^\n]*\b(?:sync|refresh)\w*\b)"
            r"[^\n]*?\b(?:\d{1,2}(?::[0-5]\d)?[ \t]*[ap]\.?m\.?|(?:[01]?\d|2[0-3]):[0-5]\d)\b",
            re.I | re.M,
        ),
    ),
    ("private repo URL", re.compile(r"https?://github\.com/[^/]+/[^/]+-private", re.I)),
    (
        "private Octo repo URL",
        re.compile(r"\bgithub\.com/JeffSteinbok/octo(?![\w.-])", re.I),
    ),
    ("shared IPv4", re.compile(r"\b100\.(6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d{1,3}\.\d{1,3}\b")),
    ("email address", re.compile(r"\b[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}\b", re.I)),
    ("phone number", re.compile(r"(?<![\w.])(?:\+1[ .-]?)?(?:\(\d{3}\)[ .-]?|\d{3}[ .-])\d{3}[ .-]\d{4}(?![\w.])")),
    # Token-ish hex secrets (exclude bare git SHAs to avoid false positives)
    ("hex credential", re.compile(r"(?i)(?:token|key|secret|password|credential)\s*[:=]\s*['\"]?[0-9a-f]{40,}['\"]?")),
]

# Only these subtrees are fully owned by the generator and may be pruned.
_GENERATED_DIRS = {"harness", "hooks", "plugins", "releases", "services", "skills"}
_PAGE_NAME = re.compile(r"[a-z0-9][a-z0-9.-]*\.md")
_DIR_NAME = re.compile(r"[a-z0-9][a-z0-9.-]*")


def validate(root: Path) -> int:
    if root.is_symlink() or not root.is_dir():
        print("Rendered site directory is missing or invalid.", file=sys.stderr)
        return 1

    failed = False
    files = 0
    pending = [root]
    while pending:
        directory = pending.pop()
        for path in directory.iterdir():
            if path.is_symlink() or path.name.startswith("."):
                print("Rendered site contains a link or hidden entry.", file=sys.stderr)
                failed = True
            elif path.is_dir():
                if (
                    (directory == root and path.name not in _GENERATED_DIRS)
                    or not _DIR_NAME.fullmatch(path.name)
                ):
                    print("Rendered site contains an unsupported directory.", file=sys.stderr)
                    failed = True
                else:
                    pending.append(path)
            elif path.is_file() and (
                path.relative_to(root) == Path("release-notes.xml")
                or (
                    _PAGE_NAME.fullmatch(path.name)
                    and (directory != root or path.name not in {"index.md", "404.md"})
                )
            ):
                files += 1
                try:
                    content = path.read_text(encoding="utf-8")
                except (OSError, UnicodeError):
                    print("Rendered site contains unreadable text.", file=sys.stderr)
                    failed = True
                    continue
                for description, pattern in _CHECKS:
                    if pattern.search(content):
                        print(f"Rendered site matched rule: {description}.", file=sys.stderr)
                        failed = True
            else:
                print("Rendered site contains an unsupported file.", file=sys.stderr)
                failed = True
    if not files:
        print("Rendered site contains no pages.", file=sys.stderr)
        failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(validate(Path(sys.argv[1])))
