"""Check P1.3 on planar coupons and a legacy watch. Requires Pillow and numpy."""
import argparse
from math import cos, radians, sin
from pathlib import Path
import statistics
import subprocess
import sys

import numpy as np
from PIL import Image
from check_brush import render


def coupon(kind, distance, degrees, enabled=True, scale=40):
    a = radians(degrees)
    shader = f',shader={kind}' if enabled else ''
    material = {
        'milled': 'color=(.085,.175,.29),metallic=.8,roughness=.37',
        'scratches': 'color=(.7,.32,.13),metallic=.9,roughness=.33,brush_angle=35',
        'hide': 'color=(.18,.052,.024),roughness=.55',
    }[kind]
    return f"""tile = box(3,3,.1) | mat({material},scale={scale},bump=1{shader})
camera((0,{-distance*sin(a)},{.05+distance*cos(a)}),(0,0,.05),fov=32)
world(color=(.22,.24,.26))
light("area",at=(.4,1,2),look=(0,0,0),size=1.4,power=22)
render(size=(128,128),ground=false,spp=6,denoise=false,bounces=2)
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('old')
    parser.add_argument('new')
    parser.add_argument('folder', type=Path)
    parser.add_argument('--runs', type=int, default=20)
    parser.add_argument('--timing-only', action='store_true')
    args = parser.parse_args()
    dst = args.folder
    dst.mkdir(parents=True, exist_ok=False)

    def pixels(name, scene):
        path = dst / (name + '.png')
        render(args.new, scene, path)
        with Image.open(path) as im:
            return np.asarray(im.convert('RGB'), dtype=float)

    for k in (() if args.timing_only else ('milled', 'scratches', 'hide')):
        for label, distance in [('near', 1.15), ('far', 4.5)]:
            residuals = []
            for i in range(7):
                tag = f'{k}-{label}-{i}'
                detail = pixels(tag, coupon(k, distance, 22 + i * .5))
                plain = pixels(tag + '-plain', coupon(k, distance, 22 + i * .5, False))
                residuals.append(detail - plain)
                assert np.array_equal(detail, plain) == (label == 'far'), tag
            delta = np.abs(np.diff(residuals, axis=0)).mean(axis=(1, 2, 3))
            print(k, label, 'frame delta mean/max', delta.mean(), delta.max(), flush=True)
        assert np.array_equal(pixels(k+'-zero', coupon(k, 1.15, 22, scale=0)),
                              pixels(k+'-base', coupon(k, 1.15, 22, False)))
        # Dolly through the cutoff. Require visible detail at the start,
        # a partially attenuated sample, and exact base pixels at the end.
        levels = []
        for i in range(13):
            tag = f'{k}-dolly-{i}'
            radius = 1.1 + i * .2
            detail = pixels(tag, coupon(k, radius, 22))
            plain = pixels(tag+'-plain', coupon(k, radius, 22, False))
            levels.append(float(np.abs(detail - plain).mean()))
        assert levels[0] > 0 and levels[-1] == 0
        assert any(0 < x < levels[0] * .5 for x in levels[1:])
        print(k, 'dolly', [round(x, 4) for x in levels], flush=True)
    if args.runs == 0:
        return
    for view in ('hero', 'macro'):
        cmd = [sys.executable, Path(__file__).with_name('calibre.py'), '--view', view, '--brushed']
        scene = subprocess.check_output(cmd, text=True).replace('1080,1080','160,160').replace('spp=14','spp=2')
        times = [[], []]
        for i in range(args.runs):
            for j in (i%2, 1-i%2):
                times[j].append(render([args.old,args.new][j], scene, dst/f'{view}-{j}.png'))
        assert (dst/f'{view}-0.png').read_bytes() == (dst/f'{view}-1.png').read_bytes()
        before, after = map(statistics.median, times)
        print(view, before, after, 100*(after/before-1), flush=True)


if __name__ == '__main__':
    main()
