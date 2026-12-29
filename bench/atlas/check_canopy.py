"""Quickly verify canopy sharing, smooth-scale limits and transmission fallback."""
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
        for name, prefix, transmission in [('opaque', '', 0), ('smooth', 'smooth(38)\n', 0),
                                            ('transmission', '', .38)]:
            expected = None
            for shared in (False, True):
                source.write_text(prefix+scene(transmission, shared))
                row = measure([Path(binary).resolve(), 'eval', '--size', '256x144', '--spp', '3',
                               '--render', image, source], image, cwd=tmp)
                layout = tuple(row.get(k, 0) for k in ('instances', 'prototypes', 'tris'))
                active = shared and name == 'opaque'
                if layout != ((5780, 6, 256) if active else (0, 0, 263360)):
                    raise RuntimeError((name, layout))
                if shared and row['sha256'] != expected:
                    raise RuntimeError(f'{name} changed with sharing requested')
                expected = row['sha256']
            hashes.add(expected)
            print(name, 'OK')
        if len(hashes) != 3:
            raise RuntimeError('Expected three distinct images')


if __name__ == '__main__':
    check(*sys.argv[1:])
