"""Run with python tools/atlas/test_surface.py."""
import ast
from math import tau
import unittest

from organic import fluted_trunk, spline


class SurfaceTests(unittest.TestCase):
    def test_controls(self):
        rows = [(0, 0, 0, .2), (1, 0, 1, .1), (1, 2, 2, .05)]
        self.assertEqual(list(spline(rows, 4))[::4], rows)

    def test_loft(self):
        points = [(0, 0, .19), (0, 0, .24), (.01, 0, .32), (.03, 0, .42)]
        roots = [(tau*i/8, .31) for i in range(8)]
        for draft in (True, False):
            shape = fluted_trunk(points, [.115, .082, .063, .056], roots, draft)
            rings = ast.literal_eval(shape[5:-1])
            self.assertEqual(len(rings), 7 if draft else 13)
            self.assertTrue(all(a[0][2] < b[0][2] for a,b in zip(rings, rings[1:])))
            for ring in rings:
                self.assertEqual(len(set(ring)), 48 if draft else 112)
                area2 = sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(ring, ring[1:]+ring[:1]))
                self.assertGreater(area2, 0)


if __name__ == '__main__':
    unittest.main()
