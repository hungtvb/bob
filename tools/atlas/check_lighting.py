"""Measure run-to-run variation across seeds in fixed material masks."""
import argparse
from pathlib import Path
import statistics
import subprocess
import sys
from time import perf_counter

import numpy as np
from PIL import Image
from softbox import write_hdr, environment

SIZE = 192
SPP = 4


def scene(*flags):
    return subprocess.check_output([sys.executable, Path(__file__).with_name('calibre.py'),
                                    '--surface', *flags], text=True)


def preview(text, seed):
    prefix = text.split('render(size=')[0]
    return prefix + f'render(size=({SIZE},{SIZE}),spp={SPP},seed={seed},bounces=4,denoise=false,tonemap=aces)\n'


def mask_scene(text):
    lines = ['world(color=(0,0,0),strength=0)']
    for line in text.splitlines():
        if ' | mat(' in line:
            name = line.split()[0]
            color = '(0,0,0)'
            if name in ('plate', 'dial', 'wall') or name.startswith('bridge'):
                color = '(1,0,0)'
            if name in ('lip','edge','case','indices','track','outer','crown') or name.startswith('G'):
                color = '(0,1,0)'
            line = line.split(' | mat(')[0] + f' | mat(color=(0,0,0),emissive={color},emission=1)'
        elif not line.startswith(('camera(', 'smooth(')):
            continue
        lines.append(line)
    lines.append(f'render(size=({SIZE},{SIZE}),spp=8,bounces=1,ground=false,denoise=false)')
    return '\n'.join(lines) + '\n'


def main():
    p = argparse.ArgumentParser()
    p.add_argument('old', type=Path)
    p.add_argument('new', type=Path)
    p.add_argument('dst', type=Path)
    args = p.parse_args()
    dst = args.dst
    dst.mkdir(exist_ok=False, parents=True)
    write_hdr(dst/'studio.hdr', environment())
    modes = {'studio': scene(), 'env1': scene('--hdri'), 'env2': scene('--hdri','--hdri-samples','2'),
             'env4': scene('--hdri','--hdri-samples','4')}

    def render(name, text, binary=args.new):
        start = perf_counter()
        subprocess.run([binary.resolve(), 'eval', '--render', name+'.png', '-'], cwd=dst,
                       text=True, input=text, check=True, stdout=subprocess.DEVNULL)
        elapsed = perf_counter()-start
        with Image.open(dst/(name+'.png')) as im:
            return np.asarray(im.convert('RGB'), dtype=float), elapsed

    for value in ('0','9','1.5','-1'):
        bad = subprocess.run([args.new.resolve(),'eval','-'], input=f'world(hdri_samples={value})\n',
                             text=True, capture_output=True)
        assert bad.returncode and 'hdri_samples' in bad.stderr + bad.stdout
    mask, _ = render('mask', mask_scene(modes['studio']))
    regions = {name: (mask[:,:,i] > .95*mask[:,:,i].max()) & (mask[:,:,1-i] < 4)
               for i,name in enumerate(('dark','metal'))}
    assert all(region.sum()>500 for region in regions.values())
    print('pixels', {k:int(v.sum()) for k,v in regions.items()}, flush=True)
    data = {k:[] for k in modes}
    times = {k:[] for k in modes}
    for name, text in modes.items():
        (dst/(name+'.pipe')).write_text(text)
    for seed in range(1,9):
        keys = list(modes)
        for k in keys[seed%4:]+keys[:seed%4]:
            im, sec = render(f'{k}-{seed}', preview(modes[k],seed))
            data[k].append(im @ [.2126,.7152,.0722])
            times[k].append(sec)
            if seed == 1 and k in ('studio','env1'):
                legacy = preview(modes[k],seed).replace(',hdri_samples=1','')
                ref, _ = render('old-'+k, legacy, args.old)
                assert np.array_equal(ref, im), k
                if k == 'env1':
                    assert np.array_equal(ref, render('default',legacy)[0])
        print('seed', seed, flush=True)
    for name, frames in data.items():
        print(name, 'median seconds', round(statistics.median(times[name]),4))
        for region, mask in regions.items():
            samples = np.asarray(frames)[:,mask]
            print(region, 'mean', round(samples.mean(),3),
                  'RMS std', round(np.sqrt(samples.var(axis=0,ddof=1).mean()),3))


if __name__ == '__main__':
    main()
