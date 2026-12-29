# -*- coding: utf-8 -*-
"""Stanford 课程地图：不启动浏览器、不改运行时的最小回归契约（≥10 用例）。"""
from __future__ import annotations

import ast
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(p: str):
    return json.loads((ROOT / p).read_text(encoding="utf-8"))


class MinimalContract(unittest.TestCase):
    def test_01_data_files_parse(self):
        for name in ("catalog.json", "courses.json", "courses.en.json", "more_courses.json",
                     "prereqs.json", "resources.json", "search_aliases.json"):
            with self.subTest(name=name):
                self.assertIsNotNone(load(f"data/{name}"))

    def test_02_catalog_fields_and_scale(self):
        cat = load("data/catalog.json")
        self.assertGreaterEqual(len(cat), 1000)
        for row in cat:
            for k in ("subject", "code", "title", "description"):
                self.assertIsInstance(row.get(k), str, k)
                if k != "description":
                    self.assertTrue(row[k].strip(), k)

    def test_03_catalog_keys_unique(self):
        cat = load("data/catalog.json")
        keys = [(c["subject"], c["code"]) for c in cat]
        self.assertEqual(len(keys), len(set(keys)))

    def test_04_course_sets_nonempty_and_unique(self):
        zh = load("data/courses.json")
        en = load("data/courses.en.json")
        self.assertGreaterEqual(len(zh), 40)
        self.assertGreaterEqual(len(en), len(zh))
        self.assertEqual(len({c["id"] for c in zh}), len(zh))
        self.assertEqual(len({c["id"] for c in en}), len(en))
        self.assertTrue({c["id"] for c in zh} <= {c["id"] for c in en})

    def test_05_course_required_fields(self):
        for c in load("data/courses.en.json"):
            for k in ("id", "slug", "title", "cat", "cat_en", "one", "tags", "links"):
                self.assertIn(k, c, c.get("id"))
            self.assertTrue(c["one"].strip(), c["id"])

    def test_06_course_links_are_https(self):
        for c in load("data/courses.en.json"):
            for title, url in c["links"]:
                self.assertTrue(title, c["id"])
                self.assertTrue(url.startswith("https://"), f"{c['id']}:{url}")

    def test_07_course_docs_exist(self):
        for c in load("data/courses.json"):
            src = ROOT / c["doc"]  # 如 courses/cs221-artificial-intelligence.md
            self.assertTrue(src.is_file(), f"缺课程源文档 {src}")
            page = ROOT / "docs" / "courses" / f"{c['slug']}.html"
            self.assertTrue(page.is_file(), f"缺课程生成页 {page}")

    def test_08_more_courses_and_prereqs(self):
        more = load("data/more_courses.json")
        self.assertGreaterEqual(len(more), 30)
        for c in more:
            self.assertTrue(c.get("id") and c.get("cat"), c)
        prereq = load("data/prereqs.json")
        self.assertIn("levels", prereq)
        self.assertIn("note", prereq)

    def test_09_resources_and_aliases(self):
        res = load("data/resources.json")
        aliases = load("data/search_aliases.json")
        self.assertGreaterEqual(len(res), 20)
        self.assertGreaterEqual(len(aliases), 20)

    def test_10_index_html_skeleton_and_local_links(self):
        h = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
        self.assertRegex(h.lower(), r"<!doctype html>")
        self.assertIn('name="viewport"', h)
        self.assertRegex(h, r"<title>[^<]+</title>")
        for href in re.findall(r'href="([^"]+)"', h):
            if href.startswith(("http://", "https://", "data:", "#", "mailto:")):
                continue
            target = (ROOT / "docs" / href.split("#")[0]).resolve()
            self.assertTrue(target.exists(), f"断链 {href}")

    def test_11_python_scripts_parse(self):
        for p in sorted((ROOT / "scripts").glob("*.py")):
            with self.subTest(p=p.name):
                ast.parse(p.read_text(encoding="utf-8"), filename=str(p))

    def test_12_no_hardcoded_secrets(self):
        pat = re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9]{20,}")
        files = list((ROOT / "scripts").glob("*.py")) + list((ROOT / ".github" / "workflows").glob("*.yml"))
        for p in files:
            with self.subTest(p=p.name):
                self.assertIsNone(pat.search(p.read_text(encoding="utf-8")), p.name)

    def test_13_docs_and_ci(self):
        for f in ("README.md", "CONTRIBUTING.md", "LICENSE", "SECURITY.md", "requirements.txt"):
            self.assertTrue((ROOT / f).is_file(), f)
        build = (ROOT / ".github" / "workflows" / "build.yml").read_text(encoding="utf-8")
        self.assertIn("scripts/check.py", build)


if __name__ == "__main__":
    unittest.main()
