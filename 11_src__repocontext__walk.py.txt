"""Walk a repository and yield the text files worth packing."""

from __future__ import annotations

import fnmatch
import os
from typing import Iterable, List, Tuple

SKIP_DIRS = {
    ".git",
    ".hg",
    ".svn",
    "node_modules",
    "__pycache__",
    ".venv",
    "venv",
    "dist",
    "build",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".idea",
    ".vscode",
}

BINARY_SUFFIXES = (
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".zip", ".gz",
    ".tar", ".whl", ".so", ".dll", ".dylib", ".exe", ".class", ".jar", ".o",
    ".a", ".pyc", ".woff", ".woff2", ".ttf", ".mp3", ".mp4", ".mov",
)


def load_gitignore(root: str) -> List[str]:
    """Read simple patterns from .gitignore and .git/info/exclude."""
    patterns: List[str] = []
    for rel in (".gitignore", os.path.join(".git", "info", "exclude")):
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            continue
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as handle:
                for line in handle:
                    line = line.strip()
                    if line and not line.startswith("#") and not line.startswith("!"):
                        patterns.append(line)
        except OSError:
            continue
    return patterns


def _matches(rel: str, name: str, patterns: Iterable[str]) -> bool:
    for raw in patterns:
        pattern = raw.rstrip("/")
        anchored = pattern.startswith("/")
        if anchored:
            pattern = pattern[1:]
        if pattern.endswith("/"):
            continue
        if "/" in pattern:
            if fnmatch.fnmatch(rel, pattern) or fnmatch.fnmatch(rel, pattern + "/*"):
                return True
        elif fnmatch.fnmatch(name, pattern):
            return True
        elif raw.endswith("/") and (name == pattern or rel.startswith(pattern + "/")):
            return True
    return False


def is_binary(path: str) -> bool:
    if path.lower().endswith(BINARY_SUFFIXES):
        return True
    try:
        with open(path, "rb") as handle:
            chunk = handle.read(4096)
    except OSError:
        return True
    return b"\x00" in chunk


def iter_files(root: str) -> Tuple[List[Tuple[str, str]], List[str]]:
    """Return (files, skipped) where files is [(relative_path, absolute_path)]."""
    patterns = load_gitignore(root)
    files: List[Tuple[str, str]] = []
    skipped: List[str] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            if _matches(rel, name, patterns):
                skipped.append(rel)
                continue
            if is_binary(full):
                skipped.append(rel)
                continue
            files.append((rel, full))
    return files, skipped
