"""Check shared shadow transmission against separately expanded geometry."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from measure import measure
from refit import execute

LIGHT = '''ground(color=(.85,.85,.85))
world(color=(.01,.01,.01))
light("area",at=(.4,.8,4),look=(0,0,0),power=320,size=.5)
camera((2,-4,2.3),(0,0,.65),fov=42)
'''
PANES = '''_pane = box(1.5,1.2,.045) | mat(color=(.74,.98,.66),transmission=.93,ior=1.42,slab_shadow=true)
inst(_pane,name="panes",shared=true,at=[(0,0,.55),(.12,.05,1.21),(-.08,0,1.62)],rot=(5,12,18),scale=[(1.25,.82,.71)])
'''
BLOCK = '''_bar = box(.19,1.1,.16) | mat(color=(.32,.1,.04))
inst(_bar,name="bars",shared=true,at=[(-.25,0,1.95),(.4,0,2.08)])
'''


def cases():
    yield 'layers', PANES, 3
    yield 'blocked', PANES + BLOCK, 5
    yield 'reverse-batches', BLOCK + PANES, 5
    yield 'absorption', PANES.replace('ior=', 'depth=2.2,ior='), 3
    parallel = PANES.replace('(5,12,18)', '(0,0,0)')
    yield 'raised', parallel + BLOCK.replace('1.95', '.08').replace('2.08', '.08'), 5
    yield 'floor-contact', parallel, 0
    yield 'alpha-glass', PANES.replace('ior=', 'alpha=.57,ior='), 3
    sheets = PANES.replace('transmission=.93', 'alpha=.42')
    yield 'alpha-layers', sheets, 3
    yield 'alpha-blocked', sheets + BLOCK, 5
    yield 'alpha-reverse', BLOCK + sheets, 5
    yield 'alpha-floor', sheets.replace('(5,12,18)', '(0,0,0)'), 0
    yield 'alpha-zero', sheets.replace('alpha=.42', 'alpha=0'), 3
    yield 'alpha-near-opaque', sheets.replace('alpha=.42', 'alpha=.999'), 3
    yield 'curved', PANES.replace('box(1.5,1.2,.045)', 'sphere(.36,12)'), 3
    yield 'smooth', 'smooth(45)\n' + PANES.replace('box(1.5,1.2,.045)', 'sphere(.36,12)'), 3


def check(base, candidate):
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        source = folder/'shadow.pipe'
        image = folder/'out.png'
        hashes = {}
        for name, objects, count in cases():
            for index, binary in enumerate((base, candidate)):
                code = objects + LIGHT
                source.write_text(code if index else code.replace('shared=true', 'shared=false'))
                row = measure([binary, 'eval', '--size', '192', '--spp', '8',
                               '--render', image, source], image, cwd=tmp)
                if (row.get('instances', 0) != index*count or
                        hashes.setdefault(name, row['sha256']) != row['sha256']):
                    raise RuntimeError((name, index, row))
            print(name, 'OK')
        if hashes['layers'] == hashes['blocked'] or hashes['blocked'] != hashes['reverse-batches']:
            raise RuntimeError('unexpected occluder or batch ordering response')
        if (hashes['alpha-blocked'] != hashes['alpha-reverse'] or
                len({hashes[k] for k in ('alpha-zero', 'alpha-layers', 'alpha-blocked',
                                         'alpha-near-opaque', 'alpha-glass')}) != 5):
            raise RuntimeError('unexpected alpha or blocker response')
        subprocess.run(['cc', '-O2', Path(__file__).with_name('rss.c'), '-o', folder/'rss'], check=True)
        moving = PANES.replace('5,12,18', '5,12,18+frame*3').replace('.93,ior', '.93-frame*.05,ior')
        for name, panes in [('glass', moving),
                            ('alpha', moving.replace('transmission=.93-frame*.05', 'alpha=.14+frame*.12'))]:
            code = panes + BLOCK + LIGHT
            _, expected = execute(folder, base, 'base', code.replace('shared=true', 'shared=false'), 6)
            stats, actual = execute(folder, candidate, 'candidate', code, 6)
            if actual != expected or len(set(actual)) != 6 or stats['refits'] != 5:
                raise RuntimeError(stats)
            print(name, 'animation and refit OK')


if __name__ == '__main__':
    check(*[Path(x).resolve() for x in sys.argv[1:]])
