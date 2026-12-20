"""Geometry and scene regression checks for the Atlas coupe."""
import ast
import math
from pathlib import Path
import subprocess
import sys
import unittest

from hard_surface import rotor
from modeling import WALL, wall_scale


class DetailTests(unittest.TestCase):
    def test_side_stations(self):
        for width, height in [(1,1)] + WALL:
            self.assertAlmostEqual(wall_scale(height), width)
        with self.assertRaises(ValueError):
            wall_scale(-.01)

    def test_drilling_clearances(self):
        holes = ast.literal_eval(rotor(False).split('holes=')[1][:-1])
        self.assertEqual(len(holes), 73)
        centers = []
        for ring in holes[1:]:
            p = tuple(sum(v)/len(v) for v in zip(*ring))
            self.assertTrue(.095+.0046 < math.hypot(*p) < .214-.0046)
            for other in centers:
                self.assertGreater(math.dist(p, other), .0092)
            centers.append(p)
        self.assertNotIn('holes=', rotor(True))

    def test_view_geometry(self):
        cmd = [sys.executable, str(Path(__file__).with_name('coupe.py'))]
        asset = subprocess.check_output(cmd+['--asset'])
        self.assertEqual(asset.count(b'_rotor ='), 1)
        self.assertEqual(asset.count(b'disc = _rotor'), 4)
        for view in ('hero','wheel','nose'):
            self.assertTrue(subprocess.check_output(cmd+['--view',view]).startswith(asset))
