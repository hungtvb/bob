import math
import unittest

from calibre import TRAIN, M, TEETH


class GearTests(unittest.TestCase):
    def test_pitch_and_phase(self):
        for i in range(3):
            x,y,p = TRAIN[i]
            u,v,q = TRAIN[i+1]
            z,w = TEETH[i:i+2]
            self.assertAlmostEqual(math.hypot(u-x,v-y),M*(z+w)/2)
            a = math.degrees(math.atan2(v-y,u-x))
            for t in (0,.1,1,3,12):
                rotation = 30*t*TEETH[0]*(-1)**i
                left = (a-p-rotation/z)*z
                right = (a+180-q+rotation/w)*w
                self.assertAlmostEqual((left+right)%360,180)

    def test_non_neighbours(self):
        for i,(x,y,_) in enumerate(TRAIN):
            for j in range(i+2,len(TRAIN)):
                u,v,_ = TRAIN[j]
                self.assertGreater(math.hypot(u-x,v-y),M*((TEETH[i]+TEETH[j])/2+2))
