"""Compare the original and new Bob binaries. Writes test renders to a fresh directory."""
import argparse
import statistics
import subprocess
import sys
import time
from pathlib import Path


def render(binary, scene, output):
    start = time.perf_counter()
    subprocess.run([binary, 'eval', '--render', output, '-'], input=scene,
                   text=True, stdout=subprocess.DEVNULL, check=True)
    return (time.perf_counter() - start) * 1000


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('old')
    parser.add_argument('new')
    parser.add_argument('folder', type=Path)
    parser.add_argument('--runs', type=int, default=20)
    args = parser.parse_args()
    dst = args.folder
    dst.mkdir(parents=True, exist_ok=False)
    probe = """sample = sphere(1,48) | smooth() | mat(metallic=.92,roughness=.37,color=(.83,.58,.33),aniso=.87)
camera((0,-4,3),(0,0,0),fov=27)
light("area",at=(1,-3,3),look=(0,0,0),size=.6,power=160)
world(color=(.05,.05,.05))
render(size=(192,192),spp=5,ground=false,denoise=false)
"""
    def test(binary, name, scene):
        path = dst / (name + '.png')
        render(binary, scene, path)
        return path.read_bytes()

    ref = test(args.old, 'original', probe)
    for angle in [0, 90, 180]:
        scene = probe.replace('aniso=.87', f'aniso=.87,brush_angle={angle}')
        assert (test(args.new, str(angle), scene) == ref) == (angle != 90)
    rose = probe.replace('metallic=.92,roughness=.37,color=(.83,.58,.33),aniso=.87',
                         'color=(.86,.365,.154),metallic=.91,roughness=.25,aniso=.65,brush_angle=35')
    assert test(args.new, 'rose25', rose) != test(args.new, 'rose40', rose.replace('roughness=.25', 'roughness=.40'))
    steel = probe.replace('metallic=.92,roughness=.37,color=(.83,.58,.33),aniso=.87',
                          'color=(.55,.62,.71),metallic=.91,roughness=.245,aniso=.82,brush_angle=0')
    assert test(args.new, 'steel0', steel) != test(args.new, 'steel90', steel.replace('angle=0', 'angle=90'))
    plain = probe.replace('aniso=.87', 'aniso=0')
    assert test(args.new, 'plain', plain) == test(args.new, 'inert', plain.replace('aniso=0','aniso=0,brush_angle=35'))
    for view in ['hero', 'macro']:
        def watch(*opts):
            cmd = [sys.executable, Path(__file__).with_name('calibre.py'), '--view', view, *opts]
            return subprocess.check_output(cmd, text=True).replace('1080,1080','420,420').replace('spp=14','spp=6')
        scene = watch()
        old = test(args.old, view+'-old', scene)
        assert test(args.new, view+'-new', scene) == old
        assert test(args.new, view+'-brushed', watch('--brushed')) != old
        small = scene.replace('420,420','160,160').replace('spp=6','spp=2')
        times = [[], []]
        for i in range(args.runs):
            for j in (i%2, 1-i%2):
                times[j].append(render([args.old,args.new][j], small, dst/'preview.png'))
        before, after = map(statistics.median, times)
        print(view, before, after, 100*(after/before-1), flush=True)


if __name__ == '__main__':
    main()
