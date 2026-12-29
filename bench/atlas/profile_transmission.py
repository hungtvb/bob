"""Compare P3.18 and P3.19 with shared=true against an expanded baseline."""
import argparse
import csv
from pathlib import Path
from tempfile import TemporaryDirectory

from canopy import scene
from measure import measure


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    builds = [args.base.resolve(), args.candidate.resolve()]
    out = args.out.resolve()
    out.mkdir(exist_ok=False)
    keys = ('transmission round build instances prototypes tris resolution spp threads '
            'wall_ms cpu_ms bvh trace rss_kib sha256').split()
    with TemporaryDirectory() as tmp, (out/'runs.csv').open('w') as f:
        log = csv.DictWriter(f, keys, extrasaction='ignore', lineterminator='\n')
        log.writeheader()
        source = Path(tmp)/'tree.pipe'
        for transmission in (.38, 0):
            expected = None
            for r in range(5):
                source.write_text(scene(transmission, shared=r > 0))
                for build in (r % 2, 1 - r % 2):
                    image = out/f'tree-{transmission}-{build}.png'
                    row = measure([builds[build], 'eval', '--size', '1280x720', '--spp', '12',
                                   '--render', image, source], image, cwd=tmp)
                    active = r > 0 and (build == 1 or transmission == 0)
                    layout = tuple(row.get(k, 0) for k in ('instances', 'prototypes', 'tris'))
                    if expected is None:
                        expected = row['sha256'], row['threads']
                    if (layout != ((5780, 6, 256) if active else (0, 0, 263360))
                            or row['resolution'] != '1280x720' or row['spp'] != 12
                            or (row['sha256'], row['threads']) != expected):
                        raise RuntimeError((transmission, r, build, row, expected))
                    log.writerow(dict(row, transmission=transmission, round=r, build=build))
                    f.flush()


if __name__ == '__main__':
    main()
