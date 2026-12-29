"""Quickly verify canopy sharing, smooth-scale limits and transmission."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from canopy import scene
from measure import measure


def check(binary):
    with TemporaryDirectory() as tmp:
        source = Path(tmp)/'tree.pipe'
        image = source.with_suffix('.png')
        hashes = set()
        cases = [('opaque', '', 0, 1), ('smooth', 'smooth(38)\n', 0, 1),
                 ('transmission', '', .38, 1), ('alpha', '', 0, .58),
                 ('alpha-close', '', 0, .58), ('mixed-close', '', .38, .58)]
        for name, prefix, transmission, alpha in cases:
            expected = None
            for shared in (False, True):
                code = prefix + scene(transmission, shared, alpha)
                if name.endswith('-close'):
                    code = code.replace('fov=36', 'fov=10').replace('bounces=6', 'bounces=6,denoise=false')
                source.write_text(code)
                row = measure([Path(binary).resolve(), 'eval', '--size', '256x144', '--spp', '3',
                               '--render', image, source], image, cwd=tmp)
                layout = tuple(row.get(k, 0) for k in ('instances', 'prototypes', 'tris'))
                active = shared and name != 'smooth'
                if layout != ((5780, 6, 256) if active else (0, 0, 263360)):
                    raise RuntimeError((name, layout))
                if shared and row['sha256'] != expected:
                    raise RuntimeError(f'{name} changed with sharing requested')
                expected = row['sha256']
            hashes.add(expected)
            print(name, 'OK')
        if len(hashes) != len(cases):
            raise RuntimeError('Expected distinct test images')


if __name__ == '__main__':
    check(*sys.argv[1:])
