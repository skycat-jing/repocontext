import io
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

from repocontext.cli import main


class CliTests(unittest.TestCase):
    def run_cli(self, args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(args)
        return code, out.getvalue(), err.getvalue()

    def test_pack_prints_context(self):
        root = tempfile.mkdtemp()
        with open(os.path.join(root, "hello.py"), "w", encoding="utf-8") as handle:
            handle.write("print('hi')\n")
        code, out, _ = self.run_cli([root])
        self.assertEqual(code, 0)
        self.assertIn("### hello.py", out)

    def test_output_file(self):
        root = tempfile.mkdtemp()
        with open(os.path.join(root, "a.txt"), "w", encoding="utf-8") as handle:
            handle.write("alpha\n")
        target = os.path.join(root, "context.md")
        code, out, _ = self.run_cli([root, "-o", target])
        self.assertEqual(code, 0)
        self.assertEqual(out, "")
        with open(target, encoding="utf-8") as handle:
            self.assertIn("alpha", handle.read())

    def test_missing_directory_returns_2(self):
        code, _, err = self.run_cli(["/nonexistent/path/xyz"])
        self.assertEqual(code, 2)
        self.assertIn("not a directory", err)


if __name__ == "__main__":
    unittest.main()
