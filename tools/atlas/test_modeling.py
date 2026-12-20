import ast
import unittest
from modeling import loft_top, smooth_union


class ModelingTests(unittest.TestCase):
    def test_blend(self):
        self.assertEqual(smooth_union(1, 2, 0), 2)
        self.assertEqual(smooth_union(2, 1, .5), 2)
        self.assertAlmostEqual(smooth_union(1, 1, .2), 1.05)
        for x in (-.2, 0, .2):
            h = 1e-6
            y = [smooth_union(x+i*h, 0, .2) for i in (-1, 0, 1)]
            self.assertAlmostEqual((y[2]-y[1])/h, (y[1]-y[0])/h, places=5)
        with self.assertRaises(ValueError):
            smooth_union(0, 1, -1)

    def test_warp(self):
        shape = loft_top([0,1], lambda x: 1, lambda x,y: 2, 0, 8,
                         lambda x,y,z: (x+y*y, y, z))
        a,b = ast.literal_eval(shape[5:-1])
        self.assertEqual(a[0], (1,1,2))
        self.assertEqual(b[4], (1,0,2))
        self.assertEqual(len(set(a)), len(b))
        with self.assertRaises(ValueError):
            loft_top([0,1], lambda x: 1, lambda x,y: -1, 0)
