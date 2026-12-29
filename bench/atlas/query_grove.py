"""Collect per-worker query durations from the optional ray_times build."""
import argparse
import csv
import hashlib
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('instrumented', type=Path)
    p.add_argument('output', type=Path)
    args = p.parse_args()
    with (HERE / 'grove_720p.csv').open() as f:
        expected = {r['sha256'] for r in csv.DictReader(f) if r['resolution'] == '1280x720'}
    fields = ['round', 'shared', 'primary_n', 'indirect_n', 'shadow_n',
              'primary_ms', 'indirect_ms', 'shadow_ms', 'sha256']
    counts = None
    with TemporaryDirectory() as tmp, args.output.open('x') as f:
        log = csv.DictWriter(f, fields, lineterminator='\n')
        log.writeheader()
        image = Path(tmp) / 'out.png'
        for i in range(5):
            for shared in (i % 2, 1 - i % 2):
                scene = HERE / ('grove_shared.pipe' if shared else 'grove.pipe')
                image.unlink(missing_ok=True)
                result = subprocess.run([args.instrumented.resolve(), 'eval', '--size', '1280x720',
                                         '--spp', '12', '--render', image, scene], cwd=tmp,
                                        check=True, text=True, capture_output=True)
                line = next(s for s in (result.stdout + result.stderr).splitlines()
                            if s.startswith('render '))
                row = dict(re.findall(r'((?:primary|indirect|shadow)_(?:n|ms))=([.0-9]+)', line))
                digest = hashlib.sha256(image.read_bytes()).hexdigest()
                current = tuple(int(row[k]) for k in fields[2:5])
                if counts is None:
                    counts = current
                if (len(row) != 6 or current != counts or current[0] != 1280*720*12
                        or expected != {digest} or ('instances=1024' in line) != bool(shared)):
                    raise RuntimeError((line, digest))
                if i:
                    log.writerow(dict(row, round=i, shared=shared, sha256=digest))
                    f.flush()


if __name__ == '__main__':
    main()
