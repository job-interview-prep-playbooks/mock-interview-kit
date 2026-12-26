#!/usr/bin/env python3
"""Validation suite for Mock Interview Kit PSEO HTML output, JSON-LD, CLI, and Humanizer rules."""

from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

BANNED_HUMANIZER_PATTERNS = [
    r"\u2014",  # em dash
    r"\u2013",  # en dash
    r" -- ",  # spaced double hyphen
    r"[\u2018\u2019\u201c\u201d]",  # curly quotes
    r"\u2192",  # decorative arrow
    r"\bnot (?:just|only|merely)\b",
    r"\brather than\b",
    r"\bactually\b",
    r"\badditionally\b",
    r"\balign with\b",
    r"\bbolstered\b",
    r"\bcrucial\b",
    r"\bdeep dive\b",
    r"\bdelve(?:s|d)?\b",
    r"\benduring\b",
    r"\benhance(?:s|d|ing)?\b",
    r"\bgarner(?:s|ed)?\b",
    r"\bhighlight(?:s|ed|ing)?\b",
    r"\binterplay\b",
    r"\bintricate\b",
    r"\bintricacies\b",
    r"\bkey\b",
    r"\blandscape\b",
    r"\bmeticulous(?:ly)?\b",
    r"\bpivotal\b",
    r"\bquietly\b",
    r"\brobust\b",
    r"\bshowcase(?:s|d|ing)?\b",
    r"\btapestry\b",
    r"\btestament\b",
    r"\bunderscore(?:s|d|ing)?\b",
    r"\bvaluable\b",
    r"\bvibrant\b",
    r"\bserves as\b",
    r"\bstands as\b",
    r"\bfunctions as\b",
    r"\bboasts\b",
    r"\bensuring\b",
    r"\bfostering\b",
    r"\blet's dive\b",
    r"\bat its core\b",
    r"\bfundamentally\b",
]

REPO1_TECH_BAN = re.compile(
    r"\b(java|javascript|typescript|react|angular|dotnet|kubernetes|docker|leetcode|sql|"
    r"data engineer|software engineer|quant)\b",
    re.IGNORECASE,
)


class MockInterviewKitTests(unittest.TestCase):
    def test_html_pages_gsc_jsonld_and_links(self) -> None:
        html_files = sorted(DOCS.rglob("*.html"))
        self.assertGreaterEqual(len(html_files), 40)

        for hf in html_files:
            text = hf.read_text(encoding="utf-8")
            self.assertIn(
                'name="google-site-verification" content="HqgfQrEQATXaycciOAu8GzuJP8BSRHtaR1JrgBtnApU"',
                text,
                f"Missing GSC verification tag in {hf}",
            )
            blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', text, re.S)
            self.assertGreaterEqual(len(blocks), 2, f"Expected >=2 JSON-LD schemas in {hf}")
            for block in blocks:
                parsed = json.loads(block)
                self.assertIn("@type", parsed)

            for href in re.findall(r'href="([^"#?]+)"', text):
                if href.startswith(("http://", "https://", "mailto:")):
                    continue
                target = (hf.parent / href).resolve()
                self.assertTrue(target.exists(), f"Broken relative link '{href}' in {hf}")

    def test_sitemap_matches_html_count(self) -> None:
        tree = ET.parse(DOCS / "sitemap.xml")
        urls = [el.text for el in tree.iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
        html_files = list(DOCS.rglob("*.html"))
        self.assertEqual(len(urls), len(html_files))
        self.assertTrue((DOCS / ".nojekyll").exists())
        self.assertTrue((DOCS / "robots.txt").exists())
        self.assertTrue((DOCS / "llms.txt").exists())
        self.assertTrue((DOCS / "llms-full.txt").exists())
        self.assertTrue((ROOT / "llms.txt").exists())

    def test_cli_jd_prep_checklist(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            jd_file = pathlib.Path(td) / "jd.txt"
            out_file = pathlib.Path(td) / "plan.md"
            jd_file.write_text(
                "Store Shift Lead\n- Supervise 7 floor associates during fast-paced weekend shifts.\n"
                "- Calm customer complaints and reconcile closing cash drawers with accuracy.\n",
                encoding="utf-8",
            )
            subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "templates" / "jd_prep_checklist.py"),
                    str(jd_file),
                    "-o",
                    str(out_file),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            generated = out_file.read_text(encoding="utf-8")
            self.assertIn("Store Shift Lead", generated)
            self.assertIn("https://interviewquestioncoach.com/tools/mock-interview/", generated)

    def test_humanizer_and_zero_cannibalization(self) -> None:
        md_files = (
            [ROOT / "README.md", ROOT / "llms.txt"]
            + sorted((ROOT / "templates").glob("*.md"))
            + sorted((ROOT / "playbooks").rglob("*.md"))
        )
        html_files = sorted(DOCS.rglob("*.html"))

        for path in md_files + html_files:
            raw = path.read_text(encoding="utf-8")
            prose = re.sub(r"<script\b[^>]*>.*?</script>", "", raw, flags=re.S)
            prose = re.sub(r"<style\b[^>]*>.*?</style>", "", prose, flags=re.S)
            for pat in BANNED_HUMANIZER_PATTERNS:
                m = re.search(pat, prose, flags=re.IGNORECASE)
                self.assertIsNone(
                    m,
                    f"Banned Humanizer tell '{pat}' matched '{m.group(0) if m else ''}' in {path}",
                )
            m_tech = REPO1_TECH_BAN.search(prose)
            self.assertIsNone(
                m_tech,
                f"Repo 1 tech keyword '{m_tech.group(0) if m_tech else ''}' leaked into {path}",
            )


if __name__ == "__main__":
    unittest.main()
