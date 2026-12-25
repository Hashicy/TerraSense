import unittest
import numpy as np
from .check import compare,dates

class AlignmentTests(unittest.TestCase):
    def test_translation(self):
        rng=np.random.default_rng(301)
        reference=[rng.normal(size=s) for s in ((128,127),(127,128))]
        self.assertEqual(compare(reference,reference)[:2],(0,0))
        moved=[np.roll(g,(2,-3),(0,1)) for g in reference]
        result=compare(reference,moved)
        self.assertEqual(result[:2],(3,-2))
        self.assertTrue(result[-1])

    def test_bad_calendar(self):
        with self.assertRaises(AssertionError):
            dates({'dates-S1D':{'0':20190401,'1':20190401}},'S1D')
