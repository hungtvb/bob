"""Compare smoothed transforms and fallbacks, plus CLI-only peak RSS on Linux."""
from pathlib import Path
import os
import statistics
import subprocess
import sys
import tempfile
from batches import scene
from measure import measure


def rss(exe, source):
    p = subprocess.Popen([exe, 'eval', '--quiet', source])
    _, status, usage = os.wait4(p.pid, 0)
    p.returncode = os.waitstatus_to_exitcode(status)
    if p.returncode:
        raise RuntimeError(source)
    return usage.ru_maxrss


def run(folder, base, candidate):
    src = folder/'scene.pipe'
    image = folder/'test.png'
    def pair(text, expected):
        rows = []
        for exe, code in [(base, text.replace('shared=true,','')), (candidate, text)]:
            src.write_text(code)
            rows.append(measure([exe, 'eval', '--size','160','--spp','3','--render',image,src],image))
        if rows[0]['sha256'] != rows[1]['sha256'] or rows[1].get('prototypes',0) != expected:
            raise RuntimeError(rows)
    mesh = 'smooth(45)\n_leaf = sphere(.15,12)\n'
    copies = ('inst(_leaf,shared=true,at=[(i*.4,0,.3) for i in range(6)],'
              'rot=[(11*i,13*i,22*i) for i in range(6)],'
              'scale=[(1+i%2*.2,.65,.73) for i in range(6)])\n')
    pair(mesh + copies, 2)
    pair(mesh + copies + copies, 0)
    pair(mesh + copies + 'render(round=.002)\n', 0)
    pair(mesh + copies.replace('range(6)', 'range(65)').replace('i%2*.2','i*.01'), 0)
    print('smooth, repeated names, round, scale limit OK')
    peaks = [[], []]
    for i in range(21):
        for j in ([0,1] if i % 2 else [1,0]):
            src.write_text(scene(176,0,bool(j)))
            peaks[j].append(rss([base,candidate][j],src))
    print('eval RSS KiB', [statistics.median(v[1:]) for v in peaks])


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as folder:
        run(Path(folder), *[Path(x).resolve() for x in sys.argv[1:]])
