"""Validate the native leaf solid and compare original and curved preview costs."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from canopy import scene
from measure import measure


def check(exe, out):
    out.mkdir(exist_ok=False)
    with tempfile.TemporaryDirectory() as tmp:
        code = Path(tmp)/'leaf.pipe'
        for args in ('', '.23,.11,.0008,-.42,-39,24', 'twist=75,segs=4', 'bend=0,twist=0,segs=128'):
            code.write_text(f'blade = leaf({args})\n')
            result = json.loads(subprocess.check_output([exe, 'eval', '--json', code]))
            part = result['parts']['blade']
            if (not part['watertight'] or part['volume'] <= 0 or part['components'] != 1
                    or part['genus'] != 0 or part['bbox_min'][0] != 0):
                raise RuntimeError(part)
        for args in ('0', 'width=-.1', 'thickness=0', 'twist=80', 'bend=2'):
            code.write_text(f'blade = leaf({args})\n')
            if not subprocess.run([exe, 'eval', code], capture_output=True).returncode:
                raise RuntimeError(args)
        fields = ['round','blades','tris','instances','prototypes','wall_ms','trace','bvh','rss_kib','sha256']
        hashes = {}
        with (out/'runs.csv').open('w') as f:
            log = csv.DictWriter(f, fields, extrasaction='ignore', lineterminator='\n')
            log.writeheader()
            for i in range(5):
                for blades in (i%2, 1-i%2):
                    code.write_text(scene(0, True, .58, True, bool(blades)))
                    target = out/f'preview-{blades}.png'
                    r = measure([exe,'eval','--size','480x270','--spp','12','--render',target,code],
                                target,cwd=tmp)
                    if (r['instances'] != 5780 or r['spp'] != 12 or r['resolution'] != '480x270'
                            or r['prototypes'] != (38 if blades else 6)
                            or hashes.setdefault(blades, r['sha256']) != r['sha256']):
                        raise RuntimeError(r)
                    if i:
                        log.writerow(dict(r, round=i, blades=blades))
        if hashes[0] == hashes[1]:
            raise RuntimeError('Native blades not visible')


if __name__ == '__main__':
    check(*[Path(x).resolve() for x in sys.argv[1:]])
