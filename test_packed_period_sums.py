import itertools
import random
import unittest

from packed_period_sums import PeriodSums


class PeriodTests(unittest.TestCase):
    def check(self, n, streams):
        values = [0] * n
        for a, d, w in streams:
            for j in range(a, n, d):
                values[j] += w
        p = PeriodSums(n, iter(streams))
        self.assertEqual(p.total, sum(values))
        self.assertEqual([p.prefix(j) for j in range(n+1)],
                         list(itertools.accumulate(values, initial=0)))
        for j, expected in enumerate(values):
            self.assertEqual(p.window(j, j+1), expected)
            if expected:
                lo = sum(values[:j])
                hi = lo + expected
                self.assertEqual(p.select(lo), j)
                self.assertEqual(p.select(hi-1), j)
                self.assertEqual(p.above(lo), (1 << n) - (1 << j))
        self.assertEqual(p.above(p.total), 0)

    def test_exhaustive_pairs(self):
        batch = list(itertools.product(range(3), range(1,4), range(3)))
        for n in range(7):
            for pair in itertools.product(batch, repeat=2):
                self.check(n, pair)

    def test_random_large(self):
        rng = random.Random(149)
        for _ in range(120):
            self.check(rng.randrange(80), [(rng.randrange(95), rng.randrange(1,10),
                       rng.getrandbits(rng.randrange(190))) for _ in range(rng.randrange(16))])

    def test_mersenne(self):
        for k in range(1, 80):
            self.check(4, [(0, 5, (1 << k)-1)])

    def test_large_period(self):
        self.check(8, [(2, 10**90, 17)])

    def test_errors(self):
        for bad in ([(3,0,0)], [(2,-1,0)], [(-1,1,0)], [(0,1,-1)]):
            self.assertRaises(ValueError, PeriodSums, 1, bad)
        for bad in (True, 1.0, "2", None):
            self.assertRaises(TypeError, PeriodSums, bad, [])
            self.assertRaises(TypeError, PeriodSums, 4, [(1,1,bad)])

    def test_boundaries(self):
        p = PeriodSums(4, [(0,2,1)])
        self.assertEqual(p.window(1,1), 0)
        self.assertRaises(IndexError, p.select, 2)
        self.assertRaises(IndexError, p.prefix, 5)
        self.assertRaises(ValueError, p.prefix, -1)
        self.assertRaises(ValueError, p.select, -1)
        self.assertRaises(ValueError, p.window, 3, 2)

    def test_empty(self):
        p = PeriodSums(0, [])
        self.assertEqual(p.prefix(0), 0)
        self.assertRaises(IndexError, p.select, 0)


if __name__ == "__main__":
    unittest.main()
