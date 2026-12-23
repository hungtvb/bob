"""Regression checks for Bob X. Run with python3 tools/atlas/check_smooth_add.py bazel-bin/bob."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

def evaluate(expr, error=None, extra=()):
    p = subprocess.run([sys.argv[1], 'eval', '--json', *extra, '-'], input='p = '+expr+'\n',
                       text=True, capture_output=True, timeout=60)
    if error:
        assert p.returncode and error in p.stderr+p.stdout, (expr, p.stdout, p.stderr)
        return
    assert p.returncode == 0, (expr, p.stdout, p.stderr)
    part = json.loads(p.stdout)['parts']['p']
    assert part['watertight'] and part['volume'] > 0, part
    return part

def main():
    s = 'sphere(1,20) | '
    tool = 'sphere(.79,20) | move(1.2,0,.54)'
    exact = evaluate(s+'add('+tool+')')
    assert exact == evaluate(s+'smooth_add('+tool+',radius=0)')
    soft = evaluate(s+'smooth_add('+tool+',radius=.55,res=36)')
    assert soft['components'] == 1 and soft['genus'] == 0
    assert exact['volume'] < soft['volume'] < exact['volume'] * 1.1
    assert soft == evaluate(s+'smooth_add(sphere(.79,20),.55,36,at=(1.2,0,.54))')
    far = evaluate(s+'smooth_add(box(1,1,1),radius=.2,at=(5,0,0))')
    assert far['components'] == 2
    a = evaluate('box(2,2,2) | smooth_add(sphere(.85,16),.25,32,at=(0,0,1))')
    assert a['components'] == 1 and a['genus'] == 0
    for arg in ('-1', '8'):
        evaluate(s+'smooth_add(sphere(.8),'+arg+')', 'radius')
    for arg in ('15', '32.5', '97'):
        evaluate(s+'smooth_add(sphere(.8),.2,'+arg+')', 'res')
    with tempfile.TemporaryDirectory() as folder:
        obj = Path(folder) / 'open.obj'
        obj.write_text('v 0 0 0\nv 1 0 0\nv 0 1 0\nf 1 2 3\n')
        evaluate(s+'smooth_add(_input,.2)', 'closed solids', ('--mesh', str(obj)))
    print('smooth_add checks passed')

if __name__ == '__main__':
    main()
