"""Compare canopy materials and verify optional ray counters against stock Bob."""
import argparse
import csv
from pathlib import Path
from tempfile import TemporaryDirectory

from canopy import scene
from measure import measure


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('base', type=Path)
    p.add_argument('timed', type=Path)
    p.add_argument('out', type=Path)
    args = p.parse_args()
    out = args.out.resolve()
    out.mkdir(exist_ok=False)
    keys = ('mode round transmission requested_shared instances prototypes tris resolution '
            'spp threads wall_ms cpu_ms bvh trace rss_kib primary_n indirect_n shadow_n '
            'primary_ms indirect_ms shadow_ms sha256').split()
    with TemporaryDirectory() as tmp, (out/'runs.csv').open('w') as f:
        log = csv.DictWriter(f, keys, extrasaction='ignore', lineterminator='\n')
        log.writeheader()
        sources = []
        for i in range(4):
            source = Path(tmp)/f'{i}.pipe'
            source.write_text(scene(.38 if i >= 2 else 0, bool(i % 2)))
            sources.append(source)
        hashes = {}
        counts = {}
        for mode, exe, rounds in [('base', args.base, 4), ('timed', args.timed, 2)]:
            for r in range(rounds):
                for offset in (0, 1, 3, 2):
                    i = (offset+r) % 4
                    material = .38 if i >= 2 else 0
                    image = out/f'{mode}-{i}.png'
                    row = measure([exe.resolve(), 'eval', '--size', '1280x720', '--spp', '12',
                                   '--render', image, sources[i]], image, cwd=tmp)
                    layout = tuple(row.get(k, 0) for k in ('instances', 'prototypes', 'tris'))
                    expected = (5780, 6, 256) if i == 1 else (0, 0, 263360)
                    if (layout != expected or row['resolution'] != '1280x720' or row['spp'] != 12
                            or hashes.setdefault(material, row['sha256']) != row['sha256']):
                        raise RuntimeError((mode, i, row))
                    if mode == 'timed':
                        queries = tuple(row[k] for k in ('primary_n', 'indirect_n', 'shadow_n'))
                        if queries[0] != 1280*720*12 or counts.setdefault(material, queries) != queries:
                            raise RuntimeError((i, queries))
                    log.writerow(dict(row, mode=mode, round=r+1, transmission=material,
                                      requested_shared=i % 2))
                    f.flush()
                    print(mode, r, i, row['wall_ms'], flush=True)
        if len(set(hashes.values())) != 2:
            raise RuntimeError('transmission did not affect the image')


if __name__ == '__main__':
    main()
