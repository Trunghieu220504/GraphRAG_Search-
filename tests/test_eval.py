import unittest
from app.evaluate import prf

class TestScoring(unittest.TestCase):
    def test_prf(self):
        m = prf({"a", "b"}, {"b", "c"})
        self.assertEqual(m["f1"], 0.5)
