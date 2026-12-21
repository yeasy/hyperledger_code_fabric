"""Check both GitBook reading paths without requiring a site build."""

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ContentsTest(unittest.TestCase):
    def test_editions_have_matching_pages_with_body_text(self):
        editions = []
        for root in (ROOT, ROOT / "en"):
            summary = (root / "SUMMARY.md").read_text(encoding="utf-8")
            pages = re.findall(r"\]\(([^)]+\.md)\)", summary)
            self.assertIn("process/README.md", pages)
            self.assertEqual(len(pages), len(set(pages)))
            for page in pages:
                path = root / page
                self.assertTrue(path.is_file(), path)
                body = re.sub(r"(?m)^#+ .*?$", "", path.read_text(encoding="utf-8"))
                self.assertTrue(body.strip(), f"Empty page: {path}")
            editions.append(pages)
        self.assertEqual(*editions)
