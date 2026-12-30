"""Build the context document: tree, token estimate and redacted file bodies."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Tuple

from .security import is_sensitive_file, sanitize_content

LANGUAGE_BY_SUFFIX = {
    ".py": "python",
    ".js": "javascript",
    ".ts": "typescript",
    ".tsx": "tsx",
    ".jsx": "jsx",
    ".go": "go",
    ".rs": "rust",
    ".java": "java",
    ".c": "c",
    ".h": "c",
    ".cpp": "cpp",
    ".md": "markdown",
    ".toml": "toml",
    ".yaml": "yaml",
    ".yml": "yaml",
    ".json": "json",
    ".sh": "bash",
    ".sql": "sql",
    ".css": "css",
    ".html": "html",
}


@dataclass
class PackedFile:
    path: str
    text: str
    redactions: int = 0


@dataclass
class PackResult:
    files: List[PackedFile] = field(default_factory=list)
    skipped_sensitive: List[str] = field(default_factory=list)
    skipped_ignored: List[str] = field(default_factory=list)
    redactions: int = 0


def estimate_tokens(text: str) -> int:
    """Rough BPE estimate: about four characters per token."""
    return max(1, (len(text) + 3) // 4)


def language_for(path: str) -> str:
    dot = path.rfind(".")
    if dot == -1:
        return "text"
    return LANGUAGE_BY_SUFFIX.get(path[dot:].lower(), "text")


def build_tree(paths: List[str]) -> str:
    """Render an ASCII directory tree for a sorted list of relative paths."""
    lines: List[str] = []
    seen = set()
    for path in paths:
        parts = path.split("/")
        for depth in range(len(parts) - 1):
            prefix = "/".join(parts[: depth + 1])
            if prefix in seen:
                continue
            seen.add(prefix)
            indent = "  " * depth
            lines.append(f"{indent}{parts[depth]}/")
        indent = "  " * (len(parts) - 1)
        lines.append(f"{indent}{parts[-1]}")
    return "\n".join(lines)


def split_sensitive(entries: List[Tuple[str, str]]) -> Tuple[List[Tuple[str, str]], List[str]]:
    """Split entries into (packable, skipped_sensitive) by file name."""
    kept: List[Tuple[str, str]] = []
    skipped: List[str] = []
    for rel, full in entries:
        base = rel.rsplit("/", 1)[-1]
        if is_sensitive_file(base):
            skipped.append(rel)
        else:
            kept.append((rel, full))
    return kept, skipped


def pack_files(entries: List[Tuple[str, str]], max_file_bytes: int = 200_000) -> PackResult:
    """entries is [(relative_path, absolute_path)] from walk.iter_files."""
    result = PackResult()
    entries, result.skipped_sensitive = split_sensitive(entries)
    for rel, full in entries:
        try:
            with open(full, "rb") as handle:
                data = handle.read(max_file_bytes + 1)
        except OSError:
            result.skipped_ignored.append(rel)
            continue
        truncated = len(data) > max_file_bytes
        if truncated:
            data = data[:max_file_bytes]
        raw = data.decode("utf-8", errors="replace")
        if truncated:
            raw = raw + "\n... [truncated]\n"
        cleaned, count = sanitize_content(raw)
        result.redactions += count
        result.files.append(PackedFile(path=rel, text=cleaned, redactions=count))
    return result


def render(result: PackResult, root_name: str = ".") -> str:
    paths = [f.path for f in result.files]
    out: List[str] = []
    out.append(f"# Repository context: {root_name}")
    out.append("")
    out.append(f"Files: {len(result.files)} | Redactions: {result.redactions}")
    out.append("")
    out.append("## Tree")
    out.append("```text")
    out.append(build_tree(paths))
    out.append("```")
    out.append("")
    out.append("## Files")
    for item in result.files:
        out.append("")
        out.append(f"### {item.path}")
        out.append(f"```{language_for(item.path)}")
        out.append(item.text.rstrip("\n"))
        out.append("```")
    return "\n".join(out) + "\n"


def summary(result: PackResult, document: str) -> str:
    lines = [
        f"files: {len(result.files)}",
        f"redactions: {result.redactions}",
        f"estimated tokens: {estimate_tokens(document)}",
    ]
    if result.skipped_sensitive:
        lines.append("skipped sensitive: " + ", ".join(result.skipped_sensitive))
    if result.skipped_ignored:
        lines.append("skipped ignored: " + ", ".join(result.skipped_ignored[:20]))
    return "\n".join(lines)
