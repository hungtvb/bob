import unittest
from math import dist
from continuity import join, joined_sheet
from seam_demo import panel, measure
from freeform import Patch


class SeamTests(unittest.TestCase):
    def test_demo(self):
        a,b = panel()
        gaps = [measure(a,join(a,b,k)) for k in range(3)]
        self.assertTrue(all(g[0]<1e-12 for g in gaps))
        self.assertGreater(gaps[0][1], 30)
        self.assertLess(gaps[1][1], 1e-7)
        self.assertGreater(gaps[1][2], .6)
        self.assertLess(gaps[2][2], 1e-6)
        self.assertEqual(join(a,b).net[-1], b.net[-1])
        self.assertEqual(b.net[1][0][0], .45)

    def test_rational_nonuniform(self):
        def net(n):
            return [[(i,j,i*i*.1+j*.2,1+.012*i*j) for j in range(4)] for i in range(n)]
        a=Patch(net(4),(2,3),([1,1,1,2,5,5,5],None))
        b=Patch(net(5),(3,3),([0,0,0,0,.37,1,1,1,1],None))
        speed=.74
        result=join(a,b,2,speed)
        for v in (0,.23,.5,.98,1):
            h=1e-4
            left=[a(1-i*h*speed,v) for i in range(4)]
            right=[result(i*h,v) for i in range(4)]
            self.assertLess(dist(left[0],right[0]),1e-12)
            for weights,power,tol in [([-3,4,-1],1,1e-6),([2,-5,4,-1],2,1e-5)]:
                def diff(pts):
                    return [sum(w*x for w,x in zip(weights,col))/h**power for col in zip(*pts)]
                self.assertLess(dist(diff(left),[(-1)**power*x for x in diff(right)]),tol)

    def test_invalid(self):
        a,b=panel()
        with self.assertRaises(ValueError):
            join(a,b,speed=0)
        with self.assertRaises(ValueError):
            join(a,b,3)
        with self.assertRaises(ValueError):
            join(a,Patch([[(i,j,0) for j in range(5)] for i in range(4)]))
        with self.assertRaises(ValueError):
            joined_sheet(a,b,4,4,0)
