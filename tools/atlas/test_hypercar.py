import unittest
from hypercar import Hypercar


class HypercarTests(unittest.TestCase):
    def test_preserve_detail(self):
        fast = Hypercar().pipe()
        full = Hypercar(detail='cinematic').pipe()
        self.assertEqual(fast.replace('spp=14', 'spp=32'), full)
        self.assertIn('holes=', fast)
        self.assertNotIn('holes=', Hypercar(detail='draft').pipe())

    def test_fit(self):
        pipe = Hypercar(length=4.6, width=2.05, style='aggressive').pipe('asset')
        self.assertIn('aerofoil =', pipe)
        self.assertNotIn('camera(', pipe)
        wheels = [line for line in pipe.splitlines() if 'tyre =' in line]
        self.assertEqual(len(wheels), 4)
        for line in wheels:
            self.assertNotIn('scale(', line)
        self.assertIn(str(-1.34*(4.6/4.4)), wheels[0])

    def test_invalid(self):
        for kwargs in (dict(length=0), dict(width=float('nan')), dict(style='truck'),
                       dict(detail='other'), dict(paint='other')):
            with self.assertRaises(ValueError):
                Hypercar(**kwargs)
