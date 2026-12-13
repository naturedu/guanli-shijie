"""Run with python -m unittest discover -s tests from the repository root."""
import json
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_browser
import lookup


class IndexTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.peers, cls.papers = json.loads(build_browser.load_index())

    def test_grid(self):
        positions = [(int(row["图"]), int(row["行"]), int(row["列"])) for row in self.rows]
        expected = [(n, j // 11 + 1, j % 11 + 1)
                    for n, size in ((1, 396), (2, 522)) for j in range(size)]
        self.assertEqual(positions, expected)
        self.assertEqual([int(r["序号"]) for r in self.rows], list(range(1, 919)))
        self.assertTrue(all(re.fullmatch("[一-鿿]{2,4}", r["姓名"]) for r in self.rows))

    def test_name_vs_authorship(self):
        self.assertEqual(lookup.query("王贞")[0], [])
        self.assertEqual([r["编号"] for r in lookup.query("王贞")[1]], ["11", "35"])
        self.assertEqual([r["序号"] for r in lookup.query(" 王 震 ")[0]], ["66"])
        self.assertEqual(lookup.query("封"), ([], []))
        self.assertRaises(ValueError, lookup.query, " ")

    def test_topics(self):
        names, papers = lookup.query("基本公共卫生", False)
        self.assertEqual([p["编号"] for p in papers], ["18"])
        self.assertEqual([p["姓名"] for p in names], ["焦长权"])
        self.assertEqual(lookup.query("不在索引中的虚构词条", False), ([], []))

    def test_crosswalk(self):
        self.assertEqual(len(self.peers), 14)
        self.assertEqual(len(self.papers), 40)
        self.assertEqual(len({p["来源"] for p in self.papers}), len(self.papers))
        for p in self.peers:
            rows, _ = lookup.query(p["姓名"])
            self.assertEqual(len(rows), 1)
            self.assertIn({"1": "图一", "2": "图二"}[rows[0]["图"]], p["说明"])
            self.assertIn('https://', p["依据"])
        for p in self.papers:
            self.assertIn('https://', p["来源"])
            self.assertTrue(p["对读问题"])

    def test_links(self):
        for md in ROOT.rglob("*.md"):
            for link in re.findall(r"\]\(([^)\n]+)\)", md.read_text(encoding="utf-8-sig")):
                if not link.startswith("https://"):
                    path = (md.parent / link.split("#", 1)[0]).resolve()
                    self.assertTrue(path.is_file() and ROOT in path.parents, (md.name, link))
        self.assertNotIn("href=", build_browser.anchor("file:///private", "示例"))
        self.assertNotIn("<b>", build_browser.citation("<b>示例</b>"))


if __name__ == "__main__":
    unittest.main()
