"""Command line entry point for repocontext."""

from __future__ import annotations

import argparse
import os
import sys
from typing import List, Optional

from . import __version__
from .pack import build_tree, estimate_tokens, pack_files, render, summary
from .walk import iter_files


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="repocontext",
        description="Pack a codebase into one token-estimated context file for LLMs.",
    )
    parser.add_argument("path", nargs="?", default=".", help="Repository root (default: .)")
    parser.add_argument("-o", "--output", help="Write the context to this file instead of stdout")
    parser.add_argument("--max-file-bytes", type=int, default=200_000,
                        help="Truncate a file longer than this many bytes (default: 200000)")
    parser.add_argument("--tree-only", action="store_true", help="Print only the directory tree")
    parser.add_argument("--stats", action="store_true", help="Print a summary to stderr")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    root = os.path.abspath(args.path)
    if not os.path.isdir(root):
        print(f"repocontext: not a directory: {args.path}", file=sys.stderr)
        return 2

    entries, ignored = iter_files(root)
    if args.tree_only:
        text = build_tree([rel for rel, _ in entries]) + "\n"
        if args.output:
            with open(args.output, "w", encoding="utf-8") as handle:
                handle.write(text)
        else:
            sys.stdout.write(text)
        return 0

    result = pack_files(entries, max_file_bytes=args.max_file_bytes)
    result.skipped_ignored.extend(ignored)
    document = render(result, root_name=os.path.basename(root) or ".")
    if args.output:
        with open(args.output, "w", encoding="utf-8") as handle:
            handle.write(document)
    else:
        sys.stdout.write(document)
    if args.stats:
        print(summary(result, document), file=sys.stderr)
        print(f"estimated tokens: {estimate_tokens(document)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
