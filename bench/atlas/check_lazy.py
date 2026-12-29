"""Validate part reports, warning behavior, editing and binary exports."""
from pathlib import Path
import json
import subprocess
import sys
from tempfile import TemporaryDirectory
from batches import scene


def probe(exe, text, folder, whole):
    src = folder/'model.pipe'
    src.write_text(text)
    outputs = [folder/f'model.{ext}' for ext in ('glb', 'obj', 'stl')]
    args = [exe, 'eval', '--full']
    if whole:
        args.append('--scene')
    for path in outputs:
        path.unlink(missing_ok=True)
        args.extend(['--out', path])
    report = json.loads(subprocess.check_output(args+[src]))
    for field in ('elapsed_ms', 'eval_ms'):
        report.pop(field)
    return [list(report['parts']), report] + [p.read_bytes() for p in outputs]


if __name__ == '__main__':
    base, candidate = [Path(x).resolve() for x in sys.argv[1:]]
    small = ('_part = box(.2,.2,.2)\n'
             'inst(_part,shared=true,name="test",at=[(0,0,0),(.201,0,0)])\n')
    multi = 'smooth(40)\n' + scene(16, 0, True)
    with TemporaryDirectory() as tmp:
        for case, src in [('gap', small), ('multiple', multi),
                          ('glass', small.replace('box(.2,.2,.2)', 'box(.2,.2,.2) | mat("glass")')),
                          ('delete', multi+'del("leaf1_1")\n'),
                          ('replace', multi+'leaf1_1 = cyl(.1,.2)\n'),
                          ('ordinary', multi.replace('shared=true,','')),
                          ('repeat', small+small), ('rounded', small+'render(round=.002)\n')]:
            for whole in [False, True]:
                old, new = [probe(exe,src,Path(tmp),whole) for exe in (base,candidate)]
                if old != new:
                    raise RuntimeError((case,whole,[i for i in range(len(old)) if old[i]!=new[i]]))
            print(case, 'OK')
