"""Run two matched CPU zoom sequences and measure their center crops."""
import argparse
import csv
from math import atan, degrees, radians, tan
from pathlib import Path
from subprocess import run
import numpy as np
from PIL import Image
from canopy import scene
from check_alpha_noise import scores

def render(exe, path, name, fov, options, size, spp, frames):
    src = path/f'{name}.pipe'
    code = scene(0, True, .58).replace('fov=36', 'fov='+str(fov))
    src.write_text(code.replace('bounces=6', 'bounces=6,'+options))
    cmd = [exe, 'eval', '--size', size, '--spp', str(spp)]
    if frames > 1:
        cmd += ['--frames', str(frames)]
    with (path/f'{name}.log').open('w') as log:
        run(cmd+['--render', path/f'{name}.png', src], check=True, stdout=log, stderr=log)

def compare(path):
    with (path/'zoom.csv').open('w') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(['mode','fov','rmse','edge_mae','edge_pixels','delta_rmse'])
        for mode in ['standard','alpha']:
            prev = None
            for i in range(3):
                with Image.open(path/f'{mode}_{i:04}.png') as im:
                    assert im.size == (1920,1080)
                    sample = np.array(im.convert('RGB').crop((880,495,1040,585)),float)
                with Image.open(path/f'ref{i}.png') as im:
                    ref = np.array(im.convert('RGB'),float)
                err = sample-ref
                delta = '' if prev is None else np.sqrt(np.mean((err-prev)**2))
                prev = err
                result = scores(sample,ref)
                writer.writerow([mode,12-i,result['rmse'],result['edge_mae'],result['edge_pixels'],delta])

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('old')
    parser.add_argument('new')
    parser.add_argument('out',type=Path)
    parser.add_argument('--stage', choices=['all','refs','compare'],default='all')
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True)
    if args.stage == 'all':
        for mode,exe,flag in [('standard',args.old,'false'),('alpha',args.new,'true')]:
            render(exe,args.out,mode,'12-frame','frame_cache=true,denoise=true,denoise_alpha='+flag,'1920x1080',6,3)
    if args.stage != 'compare':
        for i in range(3):
            # Preserve the pixel pitch of the original perspective camera.
            fov = 2*degrees(atan(tan(radians(12-i)/2)/12))
            render(args.old,args.out,f'ref{i}',fov,'denoise=false,seed=73','160x90',128,1)
    if args.stage != 'refs':
        compare(args.out)
