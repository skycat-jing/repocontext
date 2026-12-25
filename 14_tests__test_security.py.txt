import unittest

from repocontext.security import is_sensitive_file, sanitize_content


class SecurityTests(unittest.TestCase):
    def test_openai_key_is_redacted(self):
        key = "sk-proj-" + "a" * 30
        text, count = sanitize_content(f'KEY = "{key}"')
        self.assertEqual(count, 1)
        self.assertNotIn(key, text)
        self.assertIn("[REDACTED_OPENAI_KEY]", text)

    def test_github_token_is_redacted(self):
        token = "ghp_" + "b" * 36
        text, count = sanitize_content(f"token: {token}")
        self.assertEqual(count, 1)
        self.assertNotIn(token, text)

    def test_aws_key_is_redacted(self):
        text, count = sanitize_content("AKIA" + "A" * 16)
        self.assertEqual(count, 1)
        self.assertIn("[REDACTED_AWS_KEY]", text)

    def test_password_assignment_is_redacted(self):
        text, count = sanitize_content('password = "hunter2hunter2"')
        self.assertEqual(count, 1)
        self.assertNotIn("hunter2hunter2", text)

    def test_plain_text_is_untouched(self):
        text, count = sanitize_content("def add(a, b):\n    return a + b\n")
        self.assertEqual(count, 0)
        self.assertIn("return a + b", text)

    def test_sensitive_filenames(self):
        for name in [".env", ".env.local", "id_rsa", "server.pem", "secrets.yaml"]:
            self.assertTrue(is_sensitive_file(name), name)
        for name in ["main.py", "README.md", "env.py"]:
            self.assertFalse(is_sensitive_file(name), name)


if __name__ == "__main__":
    unittest.main()
