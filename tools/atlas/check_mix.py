"""Run after check_sampling.py. Compare adaptive denoise strengths at six seeds."""
import argparse
from pathlib import Path
from time import perf_counter
import subprocess
import numpy as np
from check_sampling import rgb


def main():
    p=argparse.ArgumentParser()
    p.add_argument('binary',type=Path)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    dst=args.output.resolve()
    binary=args.binary.resolve()
    ref=rgb(dst/'reference.png')
    scene=(dst/'adaptive.pipe').read_text()
    for bad in ['-1','1.1']:
        r=subprocess.run([binary,'eval','-'],input=f'render(denoise_mix={bad})\n',capture_output=True,text=True)
        assert r.returncode and 'denoise_mix' in r.stderr+r.stdout
    for mix in [1,0,.5]:
        stats=[]
        for seed in range(1,7):
            text=scene.replace('seed=1',f'seed={seed}').replace('denoise=true',f'denoise=true,denoise_mix={mix}')
            name=f'mix{mix}-{seed}.png'
            start=perf_counter()
            subprocess.run([binary,'eval','--render',name,'-'],input=text,text=True,
                           cwd=dst,stdout=subprocess.DEVNULL,check=True)
            elapsed=perf_counter()-start
            im=rgb(dst/name)
            if mix==1:
                assert np.array_equal(im,rgb(dst/f'adaptive-{seed}.png'))
            if mix==0 and seed==6:
                assert np.array_equal(im,rgb(dst/'raw.png'))
            e=np.abs(im-ref)
            stats.append([elapsed,e.mean(),e[70:130,69:145].mean(),e[57:105,37:74].mean(),
                          np.sqrt((e**2).mean())])
        print('mix',mix,'median seconds',np.median(stats,axis=0)[0],
              'mean MAE, gear, ticks, RMSE',np.mean(stats,axis=0)[1:],flush=True)


if __name__=='__main__':
    main()
