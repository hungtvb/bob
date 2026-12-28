"""Paired P2.2d / P2.2e multi-frame renders. Linux, Python 3.9+, cc."""
import argparse
import json
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import time
from measure import summary


def scenes():
    leaf = '_leaf = sphere(.09,12) | scale(1,.46,.1) | mat(color=(.2,.5,.12))\n'
    cam = 'camera((3.4,-5,8),(3.4,2,0),fov=46)\n'
    def grid(index, dx='0', count='1024', extra=''):
        return (f'inst(_leaf,shared=true,at=[(({index})%32*.22+{dx},({index})//32*.13,.15) '
                f'for i in range({count})]{extra})\n')
    yield 'drift', leaf+grid('i','.15*sin(frame*.2)')+cam
    yield 'sparse', leaf+grid('i','.05*sin(frame*.2)*(i%32==0)')+cam
    yield 'rotate', leaf+grid('i',extra=',rot=[(0,0,i*11+frame*2) for i in range(1024)]')+cam
    # Permute slots every frame while giving each slot a distinct height.
    yield 'shuffle', leaf+grid('(i*(1+frame%2*192))%1024').replace(',.15)',',.15+i%11*.008)')+cam
    yield 'count', leaf+grid('i',count='1024-frame%2')+cam
    yield 'geometry', leaf.replace('.09,12','.09+frame*.001,12')+grid('i')+cam
    yield 'camera', leaf+grid('i')+cam.replace('3.4,-5','3.4+frame*.1,-5')
    yield 'scale', leaf+grid('i',extra=',scale=(1+.05*sin(frame),.8,1)')+cam


def execute(folder, exe, key, text, n):
    source = folder/(key+'.pipe')
    refit = ',refit=true' if key=='candidate' else ''
    source.write_text(text+f'render(frame_cache=true{refit})\n')
    frames = [folder/f'{key}_{i:04}.png' for i in range(n)]
    for f in frames:
        f.unlink(missing_ok=True)
    cmd = [folder/'rss',exe,'eval','--size','96','--spp','2','--frames',str(n),
           '--render',folder/(key+'.png'),source]
    start = time.perf_counter_ns()
    p = subprocess.run(cmd, capture_output=True)
    elapsed = (time.perf_counter_ns()-start)/1e6
    if p.returncode:
        raise RuntimeError(p.stderr[-500:])
    row = dict(wall_ms=elapsed, rss_kib=int(re.search(rb'peak_kib=(\d+)',p.stderr)[1]))
    line = next(s for s in p.stdout.decode().splitlines() if s.startswith('render '))
    for field in ['cache_hits','tree_builds','refits','quality_rebuilds','nodes_updated','refit_skips','mesh_reuses','bvh','trace']:
        match = re.search(rf'\b{field}=([.\d]+)',line)
        if match:
            row[field] = float(match[1])
    return row, [sha256(f.read_bytes()).hexdigest() for f in frames]


def main():
    p=argparse.ArgumentParser()
    for field in ('base','candidate','out'):
        p.add_argument(field,type=Path)
    p.add_argument('--runs',type=int,default=20)
    p.add_argument('--motion',action='store_true')
    p.add_argument('--large',action='store_true')
    args=p.parse_args()
    folder=args.out.resolve()
    folder.mkdir(parents=True)
    subprocess.run(['cc','-O2',Path(__file__).with_name('rss.c'),'-o',folder/'rss'],check=True)
    data={}
    for name,text in scenes():
        moving=name in ('drift','sparse','rotate','shuffle')
        if args.large:
            if name != 'drift':
                continue
            text=text.replace('1024','19008').replace('%32','%144').replace('//32','//144')
            text=text.replace('(3.4,-5,8),(3.4,2,0)','(15.8,-23,36),(15.8,8.5,0)')
        if args.motion and not moving:
            continue
        n=120 if args.motion else 4
        runs=args.runs if moving and not args.motion else 0
        rows={'base':[],'candidate':[]}
        for i in range(runs+1):
            imgs={}
            for key in list(rows)[::1 if i%2 else -1]:
                row,imgs[key]=execute(folder,getattr(args,key).resolve(),key,text,n)
                if i or not runs:
                    rows[key].append(row)
            if imgs['candidate']!=imgs['base']:
                raise RuntimeError((name,'image mismatch',[j for j in range(n) if imgs['candidate'][j]!=imgs['base'][j]]))
            if len(set(imgs['base']))<2:
                raise RuntimeError((name,'static sequence'))
        a=rows['candidate'][-1]
        expected={'camera':(n-1,1,0,0),'geometry':(0,n,0,0),'count':(0,n,0,0),
                  'shuffle':(0,n,0,2*((n-1)//8)+min((n-1)%8,2))}.get(name,(0,1,n-1,0))
        got=tuple(a[k] for k in ('cache_hits','tree_builds','refits','quality_rebuilds'))
        if name=='shuffle' and a['refit_skips']!=n-1-expected[3]:
            raise RuntimeError('unexpected cooldown')
        if got!=expected:
            raise RuntimeError((name,got,expected))
        data[name]={k:dict(median=summary(v),runs=v) for k,v in rows.items()}
        print(name,[x['median'] for x in data[name].values()],flush=True)
        (folder/'metrics.json').write_text(json.dumps(data,indent=2)+'\n')


if __name__=='__main__':
    main()
