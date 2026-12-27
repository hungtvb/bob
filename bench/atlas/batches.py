"""Paired previews of six instance groups plus a moving camera regression."""
from pathlib import Path
from math import sin, cos, tau
import argparse
import json
from measure import measure, summary


def scene(n, frame, shared):
    lines = []
    for j in range(6):
        mat = f'({.08+j*.024}, {.32+j*.035}, {.05+j*.012})'
        lines.append(f'_leaf{j} = sphere(.1,12) | scale(1,{.35+j*.055},.12) | mat(color={mat})')
        lines.append(f'inst(_leaf{j},shared=true,at=[(i%16*.23,(i//16*6+{j})*.16,.2+i%5*.023) for i in range({n})],'
                     f'rot=[(i%29-14,i%37-18,i*31%360) for i in range({n})],'
                     f'scale=[(.65+i%9*.04,.6+i%7*.08,1) for i in range({n})])')
    a = frame * tau / 120
    y = .16 * (n // 16 * 6 - 1) / 2
    r = max(2.4, y * 1.75)
    lines.append(f'camera(({1.725+r*sin(a):.8f},{y-r*cos(a):.8f},{r*1.3:.8f}),(1.725,{y},.16),fov=49)')
    text = '\n'.join(lines) + '\n'
    return text if shared else text.replace('shared=true,', '')


def main():
    p = argparse.ArgumentParser()
    for arg in ('base','candidate','out'):
        p.add_argument(arg, type=Path)
    p.add_argument('--motion', action='store_true')
    a = p.parse_args()
    a.out.mkdir(parents=True)
    n, size, spp = (16, 72, 2) if a.motion else (176, 128, 3)
    rows = {'base': [], 'candidate': []}
    for i in range(120 if a.motion else 21):
        for key in list(rows)[::1 if i % 2 else -1]:
            path = a.out / (key+'.pipe')
            path.write_text(scene(n, i if a.motion else 0, key=='candidate'))
            img = path.with_suffix('.png')
            row = measure([getattr(a,key).resolve(), 'eval','--size',str(size),'--spp',str(spp),
                           '--render',img.resolve(),path.resolve()],img)
            if key=='candidate' and (row.get('instances')!=n*6 or row.get('prototypes')!=6):
                raise RuntimeError(row)
            rows[key].append(row)
        x,y=rows['base'][-1],rows['candidate'][-1]
        if x['sha256']!=y['sha256'] or x['tris']!=n*y['tris']:
            raise RuntimeError((i,x,y))
    if not a.motion:
        for v in rows.values():
            v.pop(0)
    for key,v in rows.items():
        print(key,len(v),summary(v))
    (a.out/'results.json').write_text(json.dumps(rows,indent=2)+'\n')


if __name__=='__main__':
    main()
