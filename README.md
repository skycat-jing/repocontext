# repocontext

> Pack your entire codebase into a clean, token-optimized context document for LLMs and OpenAI Codex.
>
> repocontext is an open-source CLI utility engineered for developers building with LLMs, OpenAI Codex, and autonomous coding agents. It intelligently traverses your repository, respects .gitignore, filters binary clutter, automatically redacts confidential secrets, and formats source files into an optimal single context file.
>
> ## Key Features
> - Zero-Leak Secret Redaction: Automatically scans and redacts OpenAI keys, GitHub tokens, AWS credentials, and .env files before sending context to LLMs.
>   - Smart File Filtering: Deep .gitignore integration and automatic binary/cache exclusion (.git, node_modules, __pycache__, etc.).
>     - Token Estimation: Instant BPE-style token count estimation to prevent exceeding context window limits.
>       - Clean Tree Structure: Embeds an ASCII directory map for high LLM spatial comprehension.
>         - Zero Heavy Dependencies: Lightning fast, pure Python with minimal runtime footprint.
>
> ## Quick Start
> ```bash
> pip install repocontext
> repocontext pack . -o context.md
> ```
>
> ## License
> MIT License
