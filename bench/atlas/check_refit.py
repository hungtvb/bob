"""Exercise the refit backoff and two moving groups."""
from pathlib import Path
import subprocess
import sys
import tempfile
from refit import execute, scenes


def check(folder, base, candidate, text, expected):
    baseline, images = execute(folder,base,'base',text,12)
    stats, updated = execute(folder,candidate,'candidate',text,12)
    if updated != images or len(set(images)) != 12:
        raise RuntimeError('unexpected frames')
    observed = tuple(stats[k] for k in ('tree_builds','quality_rebuilds','refit_skips','refits'))
    if observed != expected:
        raise RuntimeError((observed,expected))
    print('OK',observed)


if __name__ == '__main__':
    base, candidate = [Path(x).resolve() for x in sys.argv[1:]]
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        subprocess.run(['cc','-O2',Path(__file__).with_name('rss.c'),'-o',folder/'rss'],check=True)
        # Two permutations trigger six direct rebuilds. Drift should then refit.
        text = dict(scenes())['shuffle'].replace('frame%2','(frame==1)').replace('*.22+0','*.22+frame*.001')
        check(folder,base,candidate,text,(9,2,6,3))
        text = dict(scenes())['rotate']
        first, camera = text.split('camera(')
        second = first.replace('_leaf','_other').replace('.2,.5,.12','.7,.16,.1').replace(',.15)',',.31)').replace('frame*2','frame*3')
        check(folder,base,candidate,first+second+'camera('+camera,(1,0,0,11))
