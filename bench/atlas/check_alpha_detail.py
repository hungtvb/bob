"""Check the high-detail canopy preset against reference images from check_alpha_noise.py."""
import argparse
import csv
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image

from canopy import scene
from check_alpha_noise import scores
from measure import measure


def read(path):
    with Image.open(path) as image:
        return np.array(image.convert('RGB'), dtype=float)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('bob', type=Path)
    p.add_argument('references', type=Path)
    p.add_argument('out', type=Path)
    args = p.parse_args()
    out = args.out.resolve()
    out.mkdir(exist_ok=False)
    fields = ['view', 'mode', 'spp', 'mean_spp', 'rmse', 'edge_mae', 'edge_pixels', 'sha256']
    with TemporaryDirectory() as tmp, (out/'metrics.csv').open('w') as f:
        source = Path(tmp)/'scene.pipe'
        log = csv.DictWriter(f, fields, extrasaction='ignore', lineterminator='\n')
        log.writeheader()
        for view, angle in [('wide', 36), ('close', 10)]:
            target = read(args.references/f'{view}-ref.png')
            results = []
            for detail in (False, True):
                mode = 'detail' if detail else 'preview'
                code = scene(0, True, .58, detail).replace('fov=36', f'fov={angle}')
                if not detail:
                    code = code.replace('bounces=6', 'bounces=6,denoise_alpha=true,spp=12')
                source.write_text(code)
                image = out/f'{view}-{mode}.png'
                row = measure([args.bob.resolve(), 'eval', '--size', '256x144',
                               '--render', image, source], image, cwd=tmp)
                if row['spp'] != (96 if detail else 12) or row['resolution'] != '256x144':
                    raise RuntimeError(row)
                if not detail and not np.array_equal(read(image), read(args.references/f'{view}-default-alpha.png')):
                    raise RuntimeError('preview differs from reference run')
                metrics = scores(read(image), target)
                results.append(metrics)
                log.writerow(dict(row, view=view, mode=mode, **metrics))
                f.flush()
            if any(results[1][k] >= results[0][k] for k in ('rmse', 'edge_mae')):
                raise RuntimeError((view, results))


if __name__ == '__main__':
    main()
