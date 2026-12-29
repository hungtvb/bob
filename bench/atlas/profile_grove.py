"""Balance expanded/shared Grove renders across two Linux Bob builds."""
import argparse
import csv
from pathlib import Path
from tempfile import TemporaryDirectory

from measure import measure, summary
from shared import grove


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    builds = [args.base.resolve(), args.candidate.resolve()]
    fields = ['resolution', 'spp', 'threads', 'round', 'build', 'shared', 'tris',
              'wall_ms', 'cpu_ms', 'rss_kib', 'bvh', 'trace', 'sha256']
    with TemporaryDirectory() as tmp, args.output.open('x') as f:
        log = csv.DictWriter(f, fields, extrasaction='ignore', lineterminator='\n')
        log.writeheader()
        scene = Path(tmp) / 'grove.pipe'
        image = scene.with_suffix('.png')
        source = grove(1024)
        for size, spp, runs in [('128', 3, 12), ('1280x720', 12, 4)]:
            rows = [[], [], [], []]
            reference = None
            # Latin square after one warm-up per configuration.
            for i in range(runs + 1):
                for offset in (0, 1, 3, 2):
                    slot = (i + offset) % 4
                    shared, build = divmod(slot, 2)
                    scene.write_text(source.replace('inst(_leaf,', 'inst(_leaf,shared=true,')
                                     if shared else source)
                    row = measure([builds[build], 'eval', '--size', size, '--spp', str(spp),
                                   '--render', image, scene], image, cwd=tmp)
                    identity = row['resolution'], row['threads'], row['sha256']
                    if reference is None:
                        reference = identity
                    if (identity != reference or row['spp'] != spp
                            or row.get('instances', 0) != 1024 * shared
                            or row['tris'] != (264 if shared else 270336)
                            or row['resolution'] != ('128x128' if size == '128' else size)):
                        raise RuntimeError((slot, i, row))
                    if i:
                        rows[slot].append(row)
                        log.writerow(dict(row, round=i, build=build, shared=shared))
                f.flush()
            for slot, samples in enumerate(rows):
                print(size, slot, summary(samples), flush=True)


if __name__ == '__main__':
    main()
