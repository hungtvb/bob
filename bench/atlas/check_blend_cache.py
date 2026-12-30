"""Run with the candidate Bob. Force changes on each side of the cache key."""
from pathlib import Path
import subprocess
import sys
import tempfile
from time import perf_counter

exe = Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as tmp:
    out = Path(tmp)
    src = out/'input.pipe'
    def render(option, expr):
        src.write_text(expr.replace('REUSE',option)+'\nrender(bounces=2)\n')
        start = perf_counter()
        subprocess.run([exe,'eval','--size','80x48','--spp','2','--frames','8',
                        '--render',out/f'{option}.png',src],check=True,stdout=subprocess.DEVNULL)
        print(option,round(perf_counter()-start,3))
        return [(out/f'{option}_{i:04}.png').read_bytes() for i in range(8)]

    for name,expr in [
        ('color', 'p=sphere(1,24) | mat(color=(.1+.1*frame,.3,.15)) | smooth_add(sphere(.8,24),.41,40,at=(1,0,.4),reuse=REUSE)'),
        ('geometry', '''p=box(2+.1*frame,2,2) | smooth_add(sphere(.8,16),.2,24,at=(1,0,.4),reuse=REUSE)'''),
        ('tool', 'p=box(2) | smooth_add(sphere(.8,16),.2,24,at=(1,0,.1*frame),reuse=REUSE)'),
        ('radius','p=box(2) | smooth_add(sphere(.8,16),.1+.09*frame,24,at=(1,0,.4),reuse=REUSE)'),
        ('resolution','p=box(2) | smooth_add(sphere(.8,16),.4,20+frame,at=(1,0,.4),reuse=REUSE)')]:
        print(name)
        ref = render('false',expr)
        assert len(set(ref)) > 1, name
        assert ref == render('true',expr), name
