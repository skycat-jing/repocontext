import os
import tempfile
import unittest

from repocontext.pack import build_tree, estimate_tokens, pack_files, render, split_sensitive
from repocontext.walk import iter_files


class PackTests(unittest.TestCase):
    def make_repo(self, files):
        root = tempfile.mkdtemp()
        for rel, body in files.items():
            path = os.path.join(root, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(body)
        return root

    def test_gitignore_is_respected(self):
        root = self.make_repo({
            ".gitignore": "ignored.txt\n",
            "keep.py": "print('keep')\n",
            "ignored.txt": "nope\n",
        })
        entries, _ = iter_files(root)
        names = [rel for rel, _ in entries]
        self.assertIn("keep.py", names)
        self.assertNotIn("ignored.txt", names)

    def test_sensitive_file_is_skipped(self):
        root = self.make_repo({".env": "API_KEY=abc\n", "app.py": "x = 1\n"})
        entries, _ = iter_files(root)
        result = pack_files(entries)
        self.assertEqual([f.path for f in result.files], ["app.py"])
        self.assertIn(".env", result.skipped_sensitive)

    def test_secret_in_code_is_redacted(self):
        root = self.make_repo({"cfg.py": 'API_KEY = "' + "sk-" + "z" * 30 + '"\n'})
        entries, _ = iter_files(root)
        result = pack_files(entries)
        self.assertGreaterEqual(result.redactions, 1)
        self.assertNotIn("z" * 30, result.files[0].text)

    def test_render_has_tree_and_code_block(self):
        root = self.make_repo({"pkg/a.py": "x = 1\n", "README.md": "# hi\n"})
        entries, _ = iter_files(root)
        document = render(pack_files(entries), root_name="demo")
        self.assertIn("# Repository context: demo", document)
        self.assertIn("pkg/", document)
        self.assertIn("### pkg/a.py", document)
        self.assertIn("```python", document)

    def test_tree_is_sorted_and_indented(self):
        tree = build_tree(["pkg/a.py", "pkg/sub/b.py", "top.py"])
        self.assertEqual(tree, "pkg/\n  a.py\n  sub/\n    b.py\ntop.py")

    def test_split_sensitive_keeps_regular_files(self):
        entries = [("app.py", "/tmp/app.py"), ("config/.env", "/tmp/config/.env"),
                   ("keys/server.key", "/tmp/keys/server.key")]
        kept, skipped = split_sensitive(entries)
        self.assertEqual([rel for rel, _ in kept], ["app.py"])
        self.assertEqual(skipped, ["config/.env", "keys/server.key"])

    def test_short_file_is_not_truncated(self):
        root = self.make_repo({"a.txt": "hello\n"})
        entries, _ = iter_files(root)
        result = pack_files(entries, max_file_bytes=100)
        self.assertEqual(result.files[0].text, "hello\n")

    def test_token_estimate_is_positive(self):
        self.assertGreater(estimate_tokens("hello"), 0)


if __name__ == "__main__":
    unittest.main()
