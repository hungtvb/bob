import tempfile
import unittest
from pathlib import Path
import numpy as np
from sculpt import Sculpt
from mesh_portrait import write_obj


class InputTests(unittest.TestCase):
    def test_no_bleed(self):
        plane=np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0]],float)
        v=np.vstack((plane,plane+[0,0,.01]))
        s=Sculpt(v,[[0,1,2,3],[4,5,6,7]])
        s.stroke('grab',v[0],1.6,[0,0,.1],surface=True)
        np.testing.assert_array_equal(s.v[4:],v[4:])
        self.assertGreater(s.v[1,2],0)
        self.assertEqual(s.v[2,2],0)

    def test_obj_order(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/'test.obj'
            write_obj(p,np.eye(3),np.array([[0,1,2]]))
            self.assertEqual(p.read_text().splitlines()[-1],'f 1 2 3')
