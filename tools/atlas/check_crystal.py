"""Compare a parallel pane to the two-way Fresnel prediction. Requires Pillow and NumPy."""
from math import hypot, sqrt
from pathlib import Path
import argparse
import subprocess

import numpy as np
from PIL import Image


def probe(x, mode):
    option = ',slab_shadow=true' if mode == 'glass' else ''
    pane = ('pane = box(7,7,.1) | move(0,0,.5) | mat("glass",color=(1,1,1),ior=1.5'
            + option + ')') if mode != 'open' else ''
    return f"""tile = box(8,8,.1) | mat(color=(.5,.5,.5),roughness=1)
{pane}
camera((0,-.001,4),(0,0,0),fov=18)
world(color=(0,0,0))
light("point",at=({x},0,2.5),power=100)
render(size=(96,96),ground=false,bounces=3,spp=4,denoise=false,tonemap=linear,bloom=0)
"""


def transmission(c):
    ct = sqrt(1-(1-c*c)/1.5**2)
    rs = (c-1.5*ct)/(c+1.5*ct)
    rp = (1.5*c-ct)/(1.5*c+ct)
    return 1-(rs*rs+rp*rp)/2


def main():
    p = argparse.ArgumentParser()
    p.add_argument('old')
    p.add_argument('new')
    p.add_argument('dst', type=Path)
    args = p.parse_args()
    args.dst.mkdir(parents=True, exist_ok=False)
    for x in [0, 2, 4, 6]:
        levels = {}
        for mode in ['open','legacy','glass','old']:
            path = args.dst / f'{x}-{mode}.png'
            scene = probe(x, mode)
            binary = args.old if mode == 'old' else args.new
            subprocess.run([binary,'eval','--render',path,'-'],input=scene,text=True,
                           check=True,stdout=subprocess.DEVNULL)
            with Image.open(path) as im:
                v = np.asarray(im.convert('L'),dtype=float)[44:52,44:52]/255
            assert v.max() < 1
            linear = np.where(v <= .04045, v/12.92, ((v+.055)/1.055)**2.4)
            levels[mode] = linear.mean()
        assert (args.dst / f'{x}-old.png').read_bytes() == (args.dst / f'{x}-legacy.png').read_bytes()
        predicted = transmission(1)**2 * transmission(2.45/hypot(x,2.45))**2
        ratio = levels['glass']/levels['open']
        print(x, 'expected', predicted, 'measured',ratio,'legacy',levels['legacy']/levels['open'],flush=True)
        assert abs(predicted-ratio) < .025
        if x >= 4:
            assert levels['legacy'] < .02 * levels['open']


if __name__ == '__main__':
    main()
