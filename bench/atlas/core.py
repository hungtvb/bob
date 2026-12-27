"""Linux comparison of Bob binaries. Run from repo root with two binary paths."""
from pathlib import Path
import argparse
import json
import subprocess
import sys
import tempfile
from measure import measure, summary

ROOT = Path(__file__).resolve().parents[2]


def main():
    p = argparse.ArgumentParser()
    p.add_argument('base',type=Path)
    p.add_argument('candidate',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--runs',type=int,default=20)
    p.add_argument('--size',type=int,default=128)
    p.add_argument('--spp',type=int,default=3)
    p.add_argument('--hdri-stress', action='store_true',
                   help='use eight HDRI samples and rotated lighting on two scenes')
    a = p.parse_args()
    if min(a.runs,a.size,a.spp)<1:
        p.error('positive runs, size and spp required')
    out = a.output.resolve()
    out.mkdir(exist_ok=False,parents=True)
    exe = {'base':a.base.resolve(), 'candidate':a.candidate.resolve()}
    report = {}
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        cmd = [sys.executable,ROOT/'tools/atlas/atelier.py','--view','hero']
        atelier = folder/'atelier.pipe'
        atelier.write_bytes(subprocess.check_output(cmd,cwd=folder))
        scenes = [atelier,ROOT/'bench/atlas/grove.pipe',ROOT/'examples/bicycle.pipe',
                  ROOT/'examples/emissive_lights.pipe']
        if a.hdri_stress:
            scenes = []
            for src, rotation in [(atelier, 179.75), (ROOT/'examples/emissive_lights.pipe', -92)]:
                lines = src.read_text().splitlines()
                indices = [i for i, line in enumerate(lines) if line.startswith('world(')]
                if len(indices) != 1:
                    raise ValueError(f'expected one world declaration in {src}')
                target = folder / f'{src.stem}-hdri.pipe'
                lines[indices[0]] = (f'world(hdri="tent.hdr", strength=.85, '
                                     f'rotation={rotation}, hdri_samples=8)')
                target.write_text('\n'.join(lines) + '\n')
                scenes.append(target)
        for path in scenes:
            runs = {key:[] for key in exe}
            for i in range(a.runs+1):
                for key in list(exe)[::1 if i%2 else -1]:
                    image = out/f'{path.stem}-{key}.png'
                    cmd = [exe[key],'eval','--size',str(a.size),'--spp',str(a.spp),
                           '--render',image,path]
                    row = measure(cmd,image,cwd=folder)
                    if 'denoise' not in row:
                        raise ValueError('missing render stats')
                    if i:
                        runs[key].append(row)
                if i and runs['base'][-1]['sha256'] != runs['candidate'][-1]['sha256']:
                    raise RuntimeError(f'{path.stem} image mismatch at pair {i}')
            report[path.stem] = {k:dict(median=summary(v),runs=v) for k,v in runs.items()}
            (out/'metrics.json').write_text(json.dumps(report,indent=2)+'\n')
            for key in exe:
                print(path.stem,key,report[path.stem][key]['median'],flush=True)


if __name__=='__main__':
    main()
