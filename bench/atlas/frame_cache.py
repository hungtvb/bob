"""Run actual multi-frame CLI commands. Compare every PNG and final cache counters."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import time
from batches import scene
from measure import summary

CAM = 'camera((1.8+frame*.003,-3,3.1),(1.8,1,.2),fov=51)\n'


def scenarios():
    batch = scene(32, 0, True).split('camera(')[0]
    moved = batch.replace('i*31%360','(i*31+frame*7)%360')
    changed = batch.replace('sphere(.1,12)', 'sphere(.1+frame*.002,12)', 1)
    ordinary = batch.replace('shared=true,','')
    yield 'camera', ordinary + CAM, (1,0)
    yield 'shared_camera', batch + CAM, (1,0)
    yield 'rotation', moved + CAM, (0,6)
    yield 'translation', batch.replace('i%16*.23','i%16*.23+frame*.03') + CAM, (0,6)
    yield 'one_mesh', changed + CAM, (0,5)
    yield 'material', batch.replace('0.08,','0.08+frame*.06,',1) + CAM, (1,0)
    yield 'topology', 'a=sphere(.7,12+frame*2)\n', (0,0)
    yield 'round', 'a=box(1,1,1)\nrender(round=frame*.02)\n', (0,0)
    yield 'crease', 'smooth(frame*22)\na=sphere(.7,12)\n', (0,0)
    yield 'lighting', 'a=box(1,1,1)\nlight("point",at=(2,-2,3),power=30+frame*20)\n', (1,0)
    yield 'emission', 'a=sphere(.25,12) | mat("neon", emission=1+frame)\n', (1,0)


def run(folder, helper, exe, name, text, n, key, expected):
    path = folder/(key+'.pipe')
    path.write_text(text + ('render(frame_cache=true)\n' if key=='candidate' else ''))
    stem = folder/key
    cmd = [helper,exe,'eval','--size','96','--spp','2','--frames',str(n),'--render',str(stem)+'.png',path]
    frames = [folder/f'{key}_{i:04}.png' for i in range(n)]
    for f in frames:
        f.unlink(missing_ok=True)
    start = time.perf_counter_ns()
    result = subprocess.run(cmd,capture_output=True)
    elapsed = (time.perf_counter_ns()-start)/1e6
    if result.returncode:
        raise RuntimeError((name, result.stderr[-500:]))
    stats = dict(wall_ms=elapsed, rss_kib=int(re.search(rb'peak_kib=(\d+)',result.stderr)[1]))
    if key == 'candidate':
        observed = tuple(map(int,re.search(rb'cache_hits=(\d+) tree_builds=(\d+) mesh_reuses=(\d+)',result.stdout).groups()))
        target = ((n-1 if expected[0] else 0), (1 if expected[0] else n), expected[1]*(n-1))
        if observed != target:
            raise RuntimeError((name,observed,target))
        stats.update(zip(('hits','builds','reuses'),observed))
    return stats, [sha256(f.read_bytes()).hexdigest() for f in frames]


def main():
    p = argparse.ArgumentParser()
    for arg in ('base','candidate','out'):
        p.add_argument(arg,type=Path)
    p.add_argument('--runs',type=int,default=20)
    p.add_argument('--motion',action='store_true')
    a=p.parse_args()
    folder=a.out.resolve()
    folder.mkdir(parents=True)
    helper=folder/'rss'
    subprocess.run(['cc','-O2',Path(__file__).with_name('rss.c'),'-o',helper],check=True)
    report={}
    for name,text,expected in scenarios():
        if a.motion and name not in ('camera','shared_camera','rotation','one_mesh'):
            continue
        n=120 if a.motion else 4
        runs=0 if a.motion or name not in ('camera','shared_camera','rotation','one_mesh') else a.runs
        rows={'base':[],'candidate':[]}
        for i in range(runs+1):
            images={}
            for key in list(rows)[::1 if i%2 else -1]:
                row,images[key]=run(folder,helper,getattr(a,key).resolve(),name,text,n,key,expected)
                if i or not runs:
                    rows[key].append(row)
            if images['base']!=images['candidate']:
                raise RuntimeError((name,i,'PNG mismatch'))
            if len(set(images['base']))<2 and name not in ('crease','round'):
                raise RuntimeError((name,'no visible change'))
        report[name]={k:dict(median=summary(v),runs=v) for k,v in rows.items()}
        print(name,[v['median'] for v in report[name].values()],flush=True)
        (folder/'metrics.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    main()
