"""Data extracted from published standards: never approved without its page, and never read by a module."""
import unittest

from lightingharness.knowledge.standards import Standards
from tests.support import ROOT

STANDARDS = ROOT / "knowledge" / "standards"
SOURCES = ROOT / "src"


class StandardsDataTest(unittest.TestCase):
    def setUp(self):
        self.standards = Standards(STANDARDS)

    def test_lighting_standards_are_present_and_searchable(self):
        self.assertIn("d351-79", self.standards.names())
        self.assertIn("aea90364-7-771", self.standards.names())
        self.assertTrue(self.standards.search(["emergency"]))

    def test_every_table_says_where_it_comes_from_and_how_far_to_trust_it(self):
        for name in self.standards.names():
            for table in self.standards.tables(name):
                with self.subTest(standard=name, table=table["id"]):
                    self.assertTrue(table["title"] and table["keywords"] and table["rows"])
                    self.assertIn(table["review"], ("pending", "approved"))
                    self.assertIn("pages", table["source"])

    def test_nothing_is_approved_without_a_file_and_pages(self):
        for name in self.standards.names():
            for table in self.standards.tables(name):
                if table["review"] == "approved":
                    with self.subTest(standard=name, table=table["id"]):
                        self.assertTrue(table["source"]["file"] and table["source"]["pages"])

    def test_no_module_reads_the_standards_yet(self):
        for path in (SOURCES / "lightingharness" / "modules").rglob("*.py"):
            with self.subTest(file=path.name):
                self.assertNotIn("knowledge", path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
