"""Time open, legacy and corrected watch previews with paired seeds."""
import argparse
from pathlib import Path
from statistics import median
import subprocess
import sys
from check_brush import render


def main():
    p = argparse.ArgumentParser()
    p.add_argument('binary')
    p.add_argument('dst',type=Path)
    p.add_argument('--runs',type=int,default=6)
    args = p.parse_args()
    args.dst.mkdir(exist_ok=False,parents=True)
    for view in ['front','oblique']:
        modes = ['open','legacy','glass']
        times = {m:[] for m in modes}
        scenes = {}
        for mode in modes:
            cmd = [sys.executable,Path(__file__).with_name('calibre.py'),'--view',view,
                   '--surface','--crystal',mode]
            full = subprocess.check_output(cmd,text=True)
            (args.dst/f'{view}-{mode}.pipe').write_text(full.replace('1080,1080','640,640').replace('spp=14','spp=12'))
            scenes[mode] = full.replace('1080,1080','160,160').replace('spp=14','spp=2')
        for i in range(args.runs):
            k = i % len(modes)
            for mode in modes[k:]+modes[:k]:
                text = scenes[mode].replace('spp=2',f'spp=2,seed={1+i}')
                times[mode].append(render(args.binary,text,args.dst/f'{view}-{mode}.png'))
        for mode, values in times.items():
            print(view, mode, 'median ms',round(median(values),2),'runs', [round(v) for v in values],flush=True)


if __name__ == '__main__':
    main()
