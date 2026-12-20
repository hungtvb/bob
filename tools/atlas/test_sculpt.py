import unittest
import numpy as np
from sculpt import Sculpt


def square():
    return Sculpt([[-1,-1,0],[1,-1,0],[1,1,0],[-1,1,0]],[[0,1,2,3]])


class BrushTests(unittest.TestCase):
    def test_subdivision(self):
        s=square().subdivide()
        self.assertEqual(s.f.shape,(4,4))
        np.testing.assert_allclose(s.v[0],[-.75,-.75,0])
        np.testing.assert_allclose(s.normals(),np.tile([0,0,1],(9,1)))

    def test_mask_and_keys(self):
        s=square()
        s.stroke('mask',s.v[0],.1,1).stroke('inflate',[0,0,0],3,.5)
        self.assertEqual(s.v[0,2],0)
        self.assertGreater(s.v[1,2],0)
        delta=s.v[1,2]
        s.save('rise').mix(rise=.5)
        self.assertAlmostEqual(s.v[1,2],delta/2)
        with self.assertRaises(ValueError):
            s.subdivide()

    def test_mirror(self):
        s=square().stroke('grab',[1,1,0],1,[.2,0,.1],True)
        np.testing.assert_allclose(s.v[2], [1.2,1,.1])
        np.testing.assert_allclose(s.v[3], [-1.2,1,.1])
        np.testing.assert_array_equal(s.f,square().f)

    def test_locality(self):
        for tool in ('smooth','pinch','crease'):
            s=square().stroke(tool,[.8,.8,0],.6,.3)
            np.testing.assert_array_equal(s.v[0],[-1,-1,0])
            self.assertLess(s.v[2,0],1)

    def test_bounds(self):
        with self.assertRaises(ValueError):
            square().stroke('smooth',[0,0,0],0,1)
        with self.assertRaises(ValueError):
            square().stroke('grab',[0,0,0],1,[1,0,0],True)
