import unittest
from adaptive import adaptive, adaptive_sheet
from freeform import Patch
from seam_demo import panel
from continuity import join


class AdaptiveTests(unittest.TestCase):
    def test_plane_and_twist(self):
        def surface(z):
            return Patch([[(0,0,0),(0,1,0)],[(1,0,0),(1,1,z)]],(1,1))
        self.assertEqual(len(adaptive([surface(0)],.01)[0][0]),2)
        self.assertGreater(len(adaptive([surface(1)],.01)[0][0]),2)
        with self.assertRaises(RuntimeError):
            adaptive([surface(1)],.01,limit=0)

    def test_seam_and_density(self):
        a,b=panel()
        x,y=adaptive([a,join(a,b)],.0005)
        self.assertEqual(x[1],y[1])
        self.assertEqual(x[2][-1],y[2][0])
        self.assertGreater(len(set(j-i for i,j in zip(x[1],x[1][1:]))),1)
        with self.assertRaises(ValueError):
            adaptive_sheet(a,b,.02,0)

    def test_local_curve(self):
        p=Patch([[(i,j,i**3 if i==3 else 0) for j in range(2)]
                 for i in range(4)],(3,1))
        u,v,_=adaptive([p],.1)[0]
        self.assertGreater(u[1],1-u[-2])
        self.assertEqual(v,[0,1])
        with self.assertRaises(RuntimeError):
            adaptive([p],.1,max_cells=1)
