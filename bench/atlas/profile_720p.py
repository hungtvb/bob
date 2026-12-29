"""Balanced 1280x720 CPU render comparison of two or three Bob builds on Linux."""
import argparse
import csv
from itertools import permutations
from pathlib import Path
from tempfile import TemporaryDirectory

from measure import measure, summary

ROOT = Path(__file__).resolve().parents[2]
SCENES = ['bicycle', 'emissive_lights']


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('builds', nargs='+', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--cycles', type=int, default=1)
    p.add_argument('--spp', type=int, default=3)
    args = p.parse_args()
    if min(args.cycles, args.spp) < 1:
        p.error('positive cycles and samples required')
    if len(args.builds) not in (2, 3):
        p.error('expected two or three builds')
    builds = [path.resolve() for path in args.builds]
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    keys = ['scene', 'build', 'round', 'position', 'resolution', 'spp', 'threads',
            'tris', 'wall_ms', 'cpu_ms', 'bvh', 'trace', 'denoise', 'post', 'rgb', 'rss_kib', 'sha256']
    orders = list(permutations(range(len(builds))))
    with TemporaryDirectory() as tmp, (out / 'runs.csv').open('w') as f:
        log = csv.DictWriter(f, keys, extrasaction='ignore', lineterminator='\n')
        log.writeheader()
        for scene in SCENES:
            source = ROOT / 'examples' / (scene + '.pipe')
            reference = None
            rows = [[] for _ in builds]
            for i, order in enumerate([orders[0]] + orders * args.cycles):
                for position, index in enumerate(order):
                    image = out / f'{scene}-{index}.png'
                    row = measure([builds[index], 'eval', '--size', '1280x720', '--spp',
                                   str(args.spp), '--render', image, source], image, cwd=tmp)
                    if (row['resolution'], row['spp']) != ('1280x720', args.spp):
                        raise ValueError(row)
                    identity = row['sha256'], row['threads'], row['tris']
                    if reference is None:
                        reference = identity
                    if identity != reference:
                        raise RuntimeError((scene, i, index, identity, reference))
                    if i:
                        rows[index].append(row)
                        log.writerow(dict(row, scene=scene, build=index, round=i, position=position))
                f.flush()
            for binary, samples in zip(builds, rows):
                print(scene, binary, summary(samples), flush=True)


if __name__ == '__main__':
    main()
