import re
from typing import Tuple

SECRET_PATTERNS = [
    (r"(sk-[a-zA-Z0-9]{20,T3BlbkFJ[a-zA-Z0-9]{20,})", "[REDACTED_OPENAI_KEY]"),
    (r"(gh[pousr]-[a-zA-Z0-9]{36,})", "[REDACTED_GITHUB_TOKEN]"),
    (r"(AKIA[0-9A-Z]{16})", "[REDACTED_AWS_KEY]"),
    (r'(?i)(password|secret|api_key|token)\s*[:=]\s*["\']([^"\']{8,})["\']', r'\1: "[REDACTED_SECRET]"'),
]

DANGEROUS_FILENAMES = {
    ".env",
    ".env.local",
    ".env.production",
    "id_rsa",
    "id_ed25519",
    "credentials.json",
    "secrets.yaml",
}

def is_sensitive_file(filename: str) -> bool:
    return filename.lower() in DANGEROUS_FILENAMES or filename.lower().endswith(".pem")

def sanitize_content(content: str) -> Tuple[str, int]:
    redacted_count = 0
    sanitized = content
    for pattern, replacement in SECRET_PATTERNS:
        matches = len(re.findall(pattern, sanitized))
        if matches > 0:
            redacted_count += matches
            sanitized = re.sub(pattern, replacement, sanitized)
            return sanitized, redacted_count
