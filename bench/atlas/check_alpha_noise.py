"""Measure RGB and luminance-edge errors against a raw reference. Needs Pillow and NumPy."""
import argparse
import csv
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image

from canopy import scene
from measure import measure


def gradient(rgb):
    return np.hypot(*np.gradient(rgb @ np.array([.2126, .7152, .0722])))


def scores(rgb, target):
    g = gradient(target)
    edges = g > 25
    if not edges.any():
        raise ValueError('no strong reference edges')
    err = rgb - target
    return dict(rmse=float(np.sqrt(np.mean(err**2))),
                edge_mae=float(np.abs(gradient(rgb) - g)[edges].mean()),
                edge_pixels=int(edges.sum()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(exist_ok=False)
    base, candidate = args.base.resolve(), args.candidate.resolve()
    with TemporaryDirectory() as tmp, (out/'quality.csv').open('w') as f:
        log = csv.DictWriter(f, ['view', 'seed', 'mode', 'rmse', 'edge_mae', 'edge_pixels',
                                 'sha256', 'reference_sha256'], lineterminator='\n')
        log.writeheader()
        source = Path(tmp)/'tree.pipe'

        def render(exe, label, code, spp=12):
            image = out/f'{label}.png'
            source.write_text(code)
            row = measure([exe, 'eval', '--size', '256x144', '--spp', str(spp),
                           '--render', image, source], image, cwd=tmp)
            if row['spp'] != spp or row['resolution'] != '256x144':
                raise RuntimeError(row)
            with Image.open(image) as im:
                return np.array(im.convert('RGB'), dtype=float), row['sha256']

        for name, fov in [('wide', 36), ('close', 10)]:
            code = scene(0, True, .58).replace('fov=36', f'fov={fov}')
            target, digest = render(base, name+'-ref',
                                    code.replace('bounces=6', 'bounces=6,denoise=false'), 256)
            for seed in ['default', '17', '91']:
                sample = code if seed == 'default' else code.replace('bounces=6', 'bounces=6,seed='+seed)
                metrics = []
                for mode, exe in [('base', base), ('alpha', candidate)]:
                    text = sample if mode == 'base' else sample.replace('bounces=6', 'bounces=6,denoise_alpha=true')
                    rgb, sha = render(exe, f'{name}-{seed}-{mode}', text)
                    result = scores(rgb, target)
                    metrics.append(result)
                    log.writerow(dict(result, view=name, seed=seed, mode=mode, sha256=sha,
                                      reference_sha256=digest))
                if any(metrics[1][k] >= metrics[0][k] for k in ('rmse', 'edge_mae')):
                    raise RuntimeError((name, seed, metrics))
                f.flush()
        for label, code in [('opaque', scene(0, True, 1)),
                            ('raw', scene(0, True, .58).replace('bounces=6', 'bounces=6,denoise=false'))]:
            enabled = code.replace('bounces=6', 'bounces=6,denoise_alpha=true')
            if render(base, label+'-base', code)[1] != render(candidate, label+'-alpha', enabled)[1]:
                raise RuntimeError(label+' control changed')


if __name__ == '__main__':
    main()
