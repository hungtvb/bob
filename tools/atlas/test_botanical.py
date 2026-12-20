"""Check that the lighting modes do not change the model or lens."""
from pathlib import Path
import subprocess
import sys
import unittest


def scene(*args):
    return subprocess.check_output(
        [sys.executable, str(Path(__file__).with_name('mai.py')), *args],
        text=True, stderr=subprocess.PIPE).splitlines()


class BotanicalTest(unittest.TestCase):
    def test_fast(self):
        full = scene('--view', 'flower')
        fast = scene('--view', 'flower', '--fast')
        self.assertEqual(len(full), len(fast))
        changes = [(a, b) for a, b in zip(full, fast) if a != b]
        self.assertEqual(len(changes), 1)
        a, b = changes[0]
        self.assertTrue(a.startswith('_petals ='))
        self.assertEqual(a.split(' | mat(')[0], b.split(' | mat(')[0])
        for term in ('subsurface=', 'transmission='):
            self.assertIn(term, a)
            self.assertNotIn(term, b)

    def test_draft_asset(self):
        pipe = '\n'.join(scene('--view', 'asset', '--draft'))
        for term in ('subsurface=', 'transmission=', 'light(', 'ground(', 'camera('):
            self.assertNotIn(term, pipe)
