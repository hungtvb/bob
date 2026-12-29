"""Compare changes between frames against the same moving camera at high spp."""
import argparse
import csv
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image
from canopy import scene
from check_alpha_noise import scores


def main():
    p = argparse.ArgumentParser()
    p.add_argument('bob', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--frames', type=int, default=16)
    args = p.parse_args()
    if args.frames < 3:
        p.error('at least three frames required')
    out = args.output.resolve()
    out.mkdir(exist_ok=False)
    code = scene(0, True, .58).replace('camera((3,', 'camera((3+.013*frame,')
    code = code.replace('fov=36', 'fov=20')
    sequences = {}
    for mode, spp, options in [('reference', 96, 'denoise=false,seed=73'),
                               ('standard', 12, 'denoise=true'),
                               ('alpha', 12, 'denoise=true,denoise_alpha=true')]:
        src = out/f'{mode}.pipe'
        src.write_text(code.replace('bounces=6', f'bounces=6,frame_cache=true,{options}'))
        cmd = [args.bob.resolve(), 'eval', '--size', '112x64', '--spp', str(spp),
               '--frames', str(args.frames), '--render', out/f'{mode}.png', src]
        with (out/f'{mode}.log').open('w') as log:
            subprocess.run(cmd, cwd=out, stdout=log, stderr=subprocess.STDOUT, check=True)
        frames = []
        for i in range(args.frames):
            with Image.open(out/f'{mode}_{i:04}.png') as im:
                frames.append(np.array(im.convert('RGB'), dtype=float))
        sequences[mode] = np.stack(frames)
    ref = sequences['reference']
    if np.any(np.all(np.diff(ref, axis=0) == 0, axis=(1, 2, 3))):
        raise RuntimeError('stationary reference frames')
    with (out/'frames.csv').open('w') as f:
        log = csv.DictWriter(f, ['mode','frame','delta_rmse','rmse','edge_mae','edge_pixels'], lineterminator='\n')
        log.writeheader()
        for mode in ('standard', 'alpha'):
            frames = sequences[mode]
            delta = np.diff(frames - ref, axis=0)
            for i, frame in enumerate(frames):
                error = np.sqrt(np.mean(delta[i-1]**2)) if i else ''
                log.writerow(dict(mode=mode, frame=i, delta_rmse=error, **scores(frame, ref[i])))


if __name__ == '__main__':
    main()
