"""Secret detection and redaction.

Matched values are replaced before anything is written to the context file, so a
packed repository does not carry API keys or passwords into a prompt.
"""

from __future__ import annotations

import re
from typing import List, Tuple

SECRET_PATTERNS: List[Tuple[re.Pattern, str]] = [
    (re.compile(r"sk-(?:proj-|live-|test-)?[A-Za-z0-9_-]{20,}"), "[REDACTED_OPENAI_KEY]"),
    (re.compile(r"gh[pousr]_[A-Za-z0-9]{36,}"), "[REDACTED_GITHUB_TOKEN]"),
    (re.compile(r"github_pat_[A-Za-z0-9_]{22,}"), "[REDACTED_GITHUB_TOKEN]"),
    (re.compile(r"AKIA[0-9A-Z]{16}"), "[REDACTED_AWS_KEY]"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----"), "[REDACTED_PRIVATE_KEY]"),
    (
        re.compile(r'(?i)(password|passwd|secret|api_key|apikey|token)\s*[:=]\s*["\']([^"\']{6,})["\']'),
        r'\1: "[REDACTED_SECRET]"',
    ),
]

DANGEROUS_FILENAMES = {
    ".env",
    ".env.local",
    ".env.production",
    ".env.development",
    "id_rsa",
    "id_dsa",
    "id_ecdsa",
    "id_ed25519",
    "credentials.json",
    "secrets.yaml",
    "secrets.yml",
}

DANGEROUS_SUFFIXES = (".pem", ".key", ".p12", ".pfx")


def is_sensitive_file(filename: str) -> bool:
    """Return True when a file should be left out of the packed context entirely."""
    lower = filename.lower()
    if lower in DANGEROUS_FILENAMES:
        return True
    if lower.startswith(".env."):
        return True
    return lower.endswith(DANGEROUS_SUFFIXES)


def sanitize_content(content: str) -> Tuple[str, int]:
    """Return (redacted_text, number_of_replacements)."""
    total = 0
    text = content
    for pattern, replacement in SECRET_PATTERNS:
        text, count = pattern.subn(replacement, text)
        total += count
    return text, total
