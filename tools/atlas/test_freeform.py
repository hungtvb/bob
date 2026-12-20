import unittest
from math import sqrt
from freeform import Curve, Patch


class FreeformTests(unittest.TestCase):
    def test_cubic_bezier(self):
        c = Curve([(0,0,0),(0,1,0),(1,1,0),(1,0,0)])
        self.assertEqual(c(0),(0,0,0))
        self.assertEqual(c(.5),(.5,.75,0))
        self.assertEqual(c(1),(1,0,0))

    def test_exact_quarter_cylinder(self):
        net = [[(1,0,z),(1,1,z,sqrt(.5)),(0,1,z)] for z in [0,2]]
        p = Patch(net,(1,2))
        for i,row in enumerate(p.grid(4,9)):
            for j,(x,y,z) in enumerate(row):
                self.assertAlmostEqual(x*x+y*y,1)
                self.assertAlmostEqual(z,i/2)
                self.assertEqual(p(i/4,j/9),(x,y,z))
        self.assertTrue(p.sheet(3,4,.01).startswith('sheet('))

    def test_weighted_tensor(self):
        p = Patch([[(0,0,0),(0,1,0)],[(1,0,0),(1,1,1,3)]],(1,1))
        for value,expected in zip(p(.5,.5),(2/3,2/3,.5)):
            self.assertAlmostEqual(value,expected)

    def test_corner_knot(self):
        c = Curve([(0,0,0),(1,0,0),(1,1,0)],1,[2,2,3,6,6])
        self.assertEqual(c(.25),(1,0,0))
        self.assertEqual(c(1),(1,1,0))

    def test_errors(self):
        with self.assertRaises(ValueError):
            Curve([(0,0,0,0),(1,1,1)],1)
        with self.assertRaises(ValueError):
            Curve([(0,0,0),(1,1,1)],1,[0,1,0,1])
        with self.assertRaises(ValueError):
            Patch([[(1,2,3)],[]])
