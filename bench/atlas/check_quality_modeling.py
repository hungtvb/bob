"""Run from the repo root with the previous and candidate Bob executables."""
import csv
import json
import os
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile

old, new = sys.argv[1:3]
cases = {
    'subdivision': 'sphere(1,48) | subsurf(3,preview_levels=1)',
    'smooth': 'sphere(1,32) | smooth_add(sphere(.79,32),radius=.55,res=48,preview_res=24,at=(1.2,0,.54))',
}

def run(exe, code, preview=False, out=None, error=None):
    args = [exe,'eval','--json']
    if preview:
        args.append('--preview')
    if out:
        args.extend(['--out',out])
    with tempfile.TemporaryFile() as log:
        p = subprocess.Popen(args+['-'],stdin=subprocess.PIPE,stdout=log,stderr=log,text=True)
        p.stdin.write('p='+code+'\n')
        p.stdin.close()
        _, status, usage = os.wait4(p.pid,0)
        p.returncode = os.waitstatus_to_exitcode(status)
        log.seek(0)
        msg = log.read().decode()
    if error:
        assert p.returncode and error in msg, msg
        return
    assert not p.returncode, msg
    part = json.loads(msg)['parts']['p']
    assert part['watertight'], part
    return (part['faces'],json.loads(msg)['elapsed_ms'],round(1000*(usage.ru_utime+usage.ru_stime),3),usage.ru_maxrss)

def strip(code):
    return code.replace(',preview_levels=1','').replace(',preview_res=24','')

with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp)/'out.glb'
    def mesh(exe,code,preview=False):
        path.unlink(missing_ok=True)
        run(exe,code,preview,path)
        return path.read_bytes()
    pin = 'box(2) | smooth_add(box(.115,.115,.6),.08,20,at=(.55,0,1),max_cell=.04)'
    # The padded span is 2.34, requiring ceil(2.34/.04) = 59 cells.
    assert mesh(new,pin) == mesh(old,pin.replace(',20,',',59,').replace(',max_cell=.04',''))
    run(new,pin.replace('=.04','=0.01'),error='max_cell')
    run(new,pin.replace('=.04','=-1'),error='max_cell')
    run(new,pin.replace('=.04','=0,reuse=2'),error='reuse')
    stack = 'box(2) | stack([modifier("edge","subsurf",2,preview_levels=1)],preview=true)'
    assert mesh(new,stack) == mesh(old,'box(2) | subsurf(1)')
    assert mesh(new,stack.replace('true','false'),True) == mesh(old,'box(2) | subsurf(2)')
    for code in [*cases.values(),
                 'box(2) | smooth_add(sphere(.85,16),.25,32,at=(0,0,1))',
                 'box(2) | smooth_add(box(.17,.2,.6),.08,72,at=(.55,0,1))',
                 'cyl(1,2,24) | subsurf(2,strength=.25)']:
        assert mesh(old,strip(code)) == mesh(new,code), code
    for code in cases.values():
        explicit = strip(code).replace('subsurf(3','subsurf(1').replace('res=48','res=24')
        assert mesh(old,explicit) == mesh(new,code,True), code
    for name,opt,values in [('smooth','preview_res',['15','49','18.4']),
                            ('subdivision','preview_levels',['-1','4','1.3'])]:
        for v in values:
            run(new,cases[name].replace(opt+'='+('24' if name=='smooth' else '1'),opt+'='+v),error=opt)

writer = csv.writer(sys.stdout,lineterminator='\n')
writer.writerow(['case','mode','trial','faces','eval_ms','cpu_ms','rss_kib'])
for name,code in cases.items():
    jobs = [('base',old,strip(code),False),('final',new,code,False),('preview',new,code,True)]
    rows = {k:[] for k,*_ in jobs}
    for i in range(21):
        for mode,*args in jobs[::1 if i%2 else -1]:
            result = run(*args)
            if i:
                writer.writerow([name,mode,i,*result])
                rows[mode].append(result)
    for key,values in rows.items():
        print(name,key, list(map(statistics.median,zip(*values))),file=sys.stderr)
