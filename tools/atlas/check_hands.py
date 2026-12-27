"""Local luminance contrast on Meridian's hour and minute inlays at t=0."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image


def unit(v):
    return v / np.linalg.norm(v)


def project(points, view, glass):
    front = view == 'front'
    eye = np.array([0,-.001,10.8] if front else [1.6,-8.5,6])
    f = unit(np.array([0,0,.5 if front else .52]) - eye)
    right = unit(np.cross(f, [0,0,1]))
    up = np.cross(right,f)
    rays = points-eye
    if glass:
        # Parallel faces. Solve for the external slope giving the requested
        # lateral displacement through 0.12 cm of glass and the air gaps.
        dz = -rays[:,2]
        r = np.linalg.norm(rays[:,:2],axis=1)
        slope = r/dz
        for _ in range(5):
            internal = slope / np.sqrt(1.5**2 + (1.5**2-1)*slope**2)
            slope = (r-.12*internal)/(dz-.12)
        rays[:,:2] *= (slope*dz/r)[:,None]
    u = rays @ right
    v = rays @ up
    return .5 + np.stack([u,-v],axis=1)/(2*np.tan(np.deg2rad(14))*(rays@f)[:,None])


def contrast(im, view, glass, angle, length, height):
    a = np.deg2rad(angle)
    def sample(offset):
        r = np.linspace(.28,.73,60)*length
        points = np.stack([-np.sin(a)*r+np.cos(a)*offset,
                           np.cos(a)*r+np.sin(a)*offset, np.full_like(r,height)],axis=1)
        xy = project(points, view, glass)
        x,y = (xy*im.shape[0]).astype(int).T
        return im[y,x]
    return np.median(sample(0) - (sample(-.13)+sample(.13))*.5)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    root = p.parse_args().folder
    for view in ['oblique','front']:
        for mode in ['open','glass']:
            with Image.open(root/f'P15-{view}-{mode}.png') as photo:
                im = np.asarray(photo.convert('RGB'),dtype=float) @ [.2126,.7152,.0722]
            assert im.shape == (640,640)
            levels = [contrast(im,view,mode=='glass',*spec)
                      for spec in [(55,1.09,.723),(-60,1.51,.798)]]
            print(view,mode,'hour / minute',*(round(v,1) for v in levels))
            assert min(levels)>0
