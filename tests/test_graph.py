import unittest
from app.common import ROOT,rows
from app.graph import Graph
from app.chunk import build

class Tests(unittest.TestCase):
    g=Graph(rows(ROOT/"examples/demo.jsonl"),{"tthcm":"Tư tưởng Hồ Chí Minh"})

    def test_depth(self):
        self.assertEqual(len(self.g.search(["TTHCM"],depth=1)["evidence"]),1)

    def test_trace(self):
        self.assertEqual(self.g.search(["TTHCM"])["evidence"][-1]["path"],["F000001","F000003"])

    def test_filter(self):
        self.assertFalse(self.g.search(["TTHCM"],["CONSISTS_OF"])["evidence"])

    def test_missing(self):
        self.assertFalse(self.g.search(["xyz"])["roots"])

    def test_stats(self):
        self.assertEqual(self.g.stats()["components"],1)

    def test_overlap(self):
        _,c=build([dict(id="x",page=1,text="A"*460+". Bài học. "+"C"*90+".")],len)
        self.assertEqual(c[1]["context"],["S000002"])
