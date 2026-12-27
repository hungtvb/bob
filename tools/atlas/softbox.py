"""Generate an original linear Radiance studio environment for Bob."""
import argparse
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from totex import rle


def environment(w=512, h=256):
    y, x = np.mgrid[:h, :w]
    angle = (0.5 - (x + .5) / w) * (2 * np.pi)
    polar = (y + .5) * np.pi / h
    rays = np.stack([np.sin(polar)*np.cos(angle), np.sin(polar)*np.sin(angle),
                     np.cos(polar)], axis=-1)
    rgb = (.035 + .085 * np.maximum(rays[..., 2:3], 0)) * [.72, .85, 1.]
    for aim, width, height, power, tint in [
            ((-3,-3,6), .42, .32, 14, (1,.86,.72)),
            ((4,2,4), .31, .46, 8, (.62,.8,1)),
            ((-3,3,2), .52, .11, 12, (.95,.98,1)),
            ((-.2,.3,1), .14, .39, 3.5, (.82,.92,1)),
            ((2,-1,.4), .09, .65, 5, (1,.8,.54))]:
        axis = aim / np.linalg.norm(aim)
        u = np.cross(axis, [0,0,1])
        u /= np.linalg.norm(u)
        v = np.cross(axis, u)
        z = rays @ axis
        r = np.maximum(abs(rays @ u)/width, abs(rays @ v)/height) / np.maximum(z, 1e-6)
        gain = np.clip((1.06-r)/.12, 0, 1) * np.maximum(z, 0)**2
        rgb += gain[...,None] * power * np.array(tint)
    return rgb


def write_hdr(path, rgb):
    h, w, _ = rgb.shape
    assert 8 <= w < 32768
    _, exponent = np.frexp(rgb.max(axis=2))
    rgbe = np.empty((h,w,4), dtype=np.uint8)
    rgbe[:,:,:3] = np.ldexp(rgb, 8-exponent[...,None])
    rgbe[:,:,3] = np.where(rgb.max(axis=2)>0, exponent+128, 0)
    with path.open('wb') as f:
        f.write(f'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y {h} +X {w}\n'.encode())
        for row in rgbe:
            f.write(bytes((2,2,w>>8,w&255)))
            for channel in row.T:
                f.write(rle(channel.tobytes()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('path', type=Path)
    write_hdr(parser.parse_args().path, environment())
