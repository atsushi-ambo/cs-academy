import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ParseInstructions(unittest.TestCase):
    def test_parses_and_skips_comments(self):
        text = """
        # Stage 3 API
        from python:3.13-slim

        WORKDIR /app
        COPY requirements.txt .
        CMD ["uvicorn", "app:app"]
        """
        self.assertEqual(
            practice.parse_instructions(text),
            [
                ("FROM", "python:3.13-slim"),
                ("WORKDIR", "/app"),
                ("COPY", "requirements.txt ."),
                ("CMD", '["uvicorn", "app:app"]'),
            ],
        )


class CheckCacheOrder(unittest.TestCase):
    def test_good_cache_order(self):
        insts = [
            ("FROM", "python:3.13-slim"),
            ("COPY", "requirements.txt ."),
            ("RUN", "pip install -r requirements.txt"),
            ("COPY", ". ."),
        ]
        self.assertIs(practice.check_cache_order(insts), True)

    def test_copy_all_before_install_fails(self):
        insts = [
            ("FROM", "python:3.13-slim"),
            ("COPY", ". ."),
            ("RUN", "pip install -r requirements.txt"),
        ]
        self.assertIs(practice.check_cache_order(insts), False)

    def test_missing_run_between_copies_fails(self):
        insts = [
            ("COPY", "pyproject.toml ."),
            ("COPY", "./ /app"),
            ("RUN", "pip install ."),
        ]
        self.assertIs(practice.check_cache_order(insts), False)


class LintDockerfile(unittest.TestCase):
    def test_clean_dockerfile(self):
        text = """
        FROM python:3.13-slim
        WORKDIR /app
        COPY . .
        CMD ["python", "app.py"]
        """
        self.assertEqual(practice.lint_dockerfile(text), [])

    def test_flags_all_three_issues(self):
        text = """
        FROM python:latest
        COPY . .
        CMD python app.py
        """
        self.assertEqual(
            practice.lint_dockerfile(text),
            ["unpinned_latest", "missing_workdir", "shell_form_cmd"],
        )
