"""Alternate old and new Bob on an unchanged preview from check_lighting.py."""
import argparse
from pathlib import Path
from statistics import median
import subprocess
from time import perf_counter


def main():
    p = argparse.ArgumentParser()
    p.add_argument('old', type=Path)
    p.add_argument('new', type=Path)
    p.add_argument('dst', type=Path)
    args = p.parse_args()
    binaries = [args.old.resolve(), args.new.resolve()]
    for name in ('studio', 'env1'):
        scene = (args.dst / (name + '.pipe')).read_text().replace(',hdri_samples=1', '')
        scene = scene.replace('1080,1080','128,128').replace('spp=14','spp=2')
        times = [[], []]
        paths = [args.dst / f'{name}-preview-{i}.png' for i in range(2)]
        for i in range(20):
            for j in (i%2, 1-i%2):
                start = perf_counter()
                subprocess.run([binaries[j], 'eval','--render',paths[j].name,'-'],
                               cwd=args.dst, input=scene, text=True, check=True,
                               stdout=subprocess.DEVNULL)
                times[j].append((perf_counter()-start)*1000)
            assert paths[0].read_bytes() == paths[1].read_bytes()
        old, new = map(median, times)
        print(name, 'ms', old, new, 'change %', 100*(new/old-1), flush=True)


if __name__ == '__main__':
    main()
