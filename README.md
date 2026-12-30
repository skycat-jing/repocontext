# repocontext

Pack a codebase into one token-estimated context file for LLMs, with `.gitignore`
filtering and secret redaction. Standard library only, Python 3.9+.

## What it does

- Walks a repository, skipping `.git`, `node_modules`, `__pycache__`, virtualenvs and
  build output, and respects `.gitignore`.
- Skips binary files and sensitive files (`.env*`, private keys, `credentials.json`,
  `secrets.yaml`, `*.pem`, `*.key`).
- Redacts API keys, tokens, private key blocks and `password = "..."` style
  assignments before writing anything out.
- Emits an ASCII directory tree, then every file in a fenced code block, and
  prints a rough token estimate.

## Install

```console
$ pip install .
```

or run it from the source tree:

```console
$ PYTHONPATH=src python3 -m repocontext --help
```

## Usage

```console
$ repocontext . -o context.md
$ repocontext ./src --stats
$ repocontext . --tree-only
```

Options:

| Option | Meaning |
| --- | --- |
| `-o, --output FILE` | Write the context to a file instead of stdout. |
| `--max-file-bytes N` | Truncate a file longer than N bytes (default 200000). |
| `--tree-only` | Print only the directory tree (sensitive files are left out, same as a full pack). |
| `--stats` | Print a summary (file count, redactions, token estimate) to stderr. |

## Output shape

The document starts with a heading, a file/redaction count, an ASCII tree, then
one section per file:

    # Repository context: my-repo

    Files: 2 | Redactions: 1

    ## Tree
    README.md
    src/
      app.py

    ## Files

    ### src/app.py
    (the file body in a fenced code block)

## Tests

```console
$ PYTHONPATH=src python3 -m unittest discover -s tests
```

20 tests cover secret redaction, sensitive file skipping, `.gitignore` handling,
tree rendering, byte-accurate truncation and the CLI.

## License

MIT
