"""Time the opt-in alpha denoiser with a byte-exact default-mode control."""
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
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    builds = [args.base.resolve(), args.candidate.resolve()]
    out = args.output.resolve()
    out.mkdir(exist_ok=False)
    keys = ('round mode resolution spp threads tris instances wall_ms cpu_ms '
            'trace denoise rss_kib sha256').split()
    code = scene(0, True, .58)
    hashes = {}
    with TemporaryDirectory() as tmp, (out/'runs.csv').open('w') as f:
        log = csv.DictWriter(f, keys, extrasaction='ignore', lineterminator='\n')
        log.writeheader()
        source = Path(tmp)/'tree.pipe'
        for r in range(5):
            for mode in (['base', 'default', 'alpha'] if r == 0 else
                         ['alpha', 'base'] if r % 2 else ['base', 'alpha']):
                active = mode == 'alpha'
                source.write_text(code.replace('bounces=6', 'bounces=6,denoise_alpha=true')
                                  if active else code)
                image = out/f'{mode}.png'
                row = measure([builds[int(mode != 'base')], 'eval', '--size', '1280x720',
                               '--spp', '12', '--render', image, source], image, cwd=tmp)
                if (row['resolution'] != '1280x720' or row['spp'] != 12 or row['instances'] != 5780
                        or row['tris'] != 256 or hashes.setdefault(active, row['sha256']) != row['sha256']
                        or hashes.setdefault('threads', row['threads']) != row['threads']):
                    raise RuntimeError((r, mode, row))
                log.writerow(dict(row, round=r, mode=mode))
                f.flush()
        if hashes[True] == hashes[False]:
            raise RuntimeError('alpha denoiser was inactive')


if __name__ == '__main__':
    main()
