"""Keep both editions consistent in structure, code fences, and figures."""

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FENCE_RE = re.compile(r"^([ \t]*)```([\w+-]*)[^\n]*\n(.*?)^[ \t]*```", re.S | re.M)


def summary_pages(root):
    summary = (root / "SUMMARY.md").read_text(encoding="utf-8")
    return re.findall(r"\]\(([^)]+\.md)\)", summary)


def shape(text):
    prose = FENCE_RE.sub("", text)
    return {
        "headings": len(re.findall(r"(?m)^#{1,6} ", prose)),
        "code blocks": len(FENCE_RE.findall(text)),
        "list items": len(re.findall(r"(?m)^\s*(?:[*+-]|\d+\.) ", prose)),
        "table rows": len(re.findall(r"(?m)^\|", prose)),
        "images": len(re.findall(r"!\[|<img ", prose)),
    }


class PageFormatTest(unittest.TestCase):
    def setUp(self):
        self.pages = [
            root / page for root in (ROOT, ROOT / "en") for page in summary_pages(root)
        ]
        self.assertGreater(len(self.pages), 200)

    def test_editions_have_the_same_structure(self):
        for page in summary_pages(ROOT):
            chinese = (ROOT / page).read_text(encoding="utf-8")
            english = (ROOT / "en" / page).read_text(encoding="utf-8")
            with self.subTest(page=page):
                self.assertEqual(shape(chinese), shape(english))

    def test_code_blocks_name_a_known_language(self):
        for path in self.pages:
            for _, language, _ in FENCE_RE.findall(path.read_text(encoding="utf-8")):
                with self.subTest(page=str(path.relative_to(ROOT))):
                    self.assertTrue(language, "code block without a language")
                    self.assertNotEqual("golang", language, "use go")

    def test_pages_end_with_one_newline(self):
        for path in self.pages:
            with self.subTest(page=str(path.relative_to(ROOT))):
                self.assertRegex(path.read_text(encoding="utf-8"), r"[^\n]\n\Z")

    def test_figures_exist_and_use_the_redrawn_version(self):
        for path in self.pages:
            text = FENCE_RE.sub("", path.read_text(encoding="utf-8"))
            for groups in re.findall(r"!\[[^\]]*\]\(([^)\s]+)|<img [^>]*src=\"([^\"]+)", text):
                source = groups[0] or groups[1]
                if source.startswith("http"):
                    continue
                image = path.parent / source
                with self.subTest(page=str(path.relative_to(ROOT)), image=source):
                    self.assertTrue(image.is_file())
                    if image.suffix != ".svg":
                        self.assertFalse(image.with_suffix(".svg").exists(), "use the SVG")

    def test_consistent_terms(self):
        for page in summary_pages(ROOT):
            text = (ROOT / page).read_text(encoding="utf-8")
            for old, new in (("其它", "其他"), ("秘钥", "密钥"), ("初始区块", "创世区块")):
                with self.subTest(page=page):
                    self.assertNotIn(old, text, f"use {new}")


if __name__ == "__main__":
    unittest.main()
