"""Compare adaptive and fixed sampling against an independent unfiltered render."""
import argparse
import re
import subprocess
import sys
from pathlib import Path
from statistics import median
from time import perf_counter

import numpy as np
from PIL import Image


def rgb(path):
    with Image.open(path) as im:
        return np.asarray(im.convert('RGB'),dtype=float)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('old',type=Path)
    p.add_argument('new',type=Path)
    p.add_argument('output',type=Path)
    args = p.parse_args()
    folder = args.output.resolve()
    folder.mkdir(parents=True,exist_ok=False)
    old,new = args.old.resolve(),args.new.resolve()
    scene = subprocess.check_output([sys.executable, Path(__file__).resolve().with_name('atelier.py'),
                                    '--size','288','--spp','24'],text=True,cwd=folder)

    def run(binary, name, text):
        path = folder/(name+'.png')
        start = perf_counter()
        log = subprocess.check_output([binary,'eval','--render',path.name,'-'],cwd=folder,input=text,text=True)
        elapsed = perf_counter()-start
        m = re.search(r'mean_spp=([0-9.]+)',log)
        return rgb(path),elapsed,float(m[1]) if m else None

    for bad in ('-.01','1.1'):
        r = subprocess.run([new,'eval','-'],text=True,input=f'render(adaptive={bad})\n',capture_output=True)
        assert r.returncode and 'adaptive' in r.stdout+r.stderr
    flat = """s = sphere(1,32)
world(color=(0,0,0))
render(size=(65,47),spp=8,ground=false,denoise=false)
"""
    for cap in [1,8,9,24]:
        text = flat.replace('spp=8',f'spp={cap}')
        ref = run(old,'flat-old',text)[0]
        assert np.array_equal(ref,run(new,'flat-off',text.replace('render(','render(adaptive=0,'))[0])
        _,_,used = run(new,'flat-on',text.replace('render(','render(adaptive=.12,'))
        assert used == cap if cap <= 8 else 8 <= used < cap
    print('bounds, odd width and low sample limits passed',flush=True)
    ref_text = scene.replace('spp=24','spp=128,seed=73').replace('denoise=true','denoise=false')
    ref = run(old,'reference',ref_text)[0]
    (folder/'reference.pipe').write_text(ref_text)
    print('reference ready',flush=True)
    results = {'fixed':[], 'adaptive':[]}
    for seed in range(1,7):
        fixed = scene.replace('spp=24',f'spp=24,seed={seed}')
        pair = [('fixed',fixed), ('adaptive',fixed.replace('spp=24','spp=24,adaptive=.12'))]
        for key,text in (pair if seed%2 else reversed(pair)):
            im,t,used = run(new,f'{key}-{seed}',text)
            if seed==1:
                (folder/(key+'.pipe')).write_text(text)
                if key=='fixed':
                    assert np.array_equal(im,run(old,'legacy',fixed)[0])
            errors = np.abs(im-ref)
            # Full frame, upper-left gear, minute track at about ten o'clock.
            row = [t,used or 24,errors.mean(),errors[70:130,69:145].mean(),
                   errors[57:105,37:74].mean(),(im-ref).mean()]
            results[key].append(row)
            print(key,seed,*[round(float(x),4) for x in row],flush=True)
    for k,rows in results.items():
        print(k,'median seconds',median(x[0] for x in rows),'mean spp, MAE, gear, ticks, bias',
              np.array(rows).mean(axis=0)[1:],flush=True)
    raw = run(new,'raw',pair[1][1].replace('denoise=true','denoise=false'))[0]
    print('seed 6 adaptive unfiltered MAE',np.abs(raw-ref).mean())


if __name__=='__main__':
    main()
