"""Isolated Linux preview samples. Usage: python3 bench/atlas/measure.py [--candidate PATH]."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import statistics
import subprocess
import tempfile
import time


def measure(command, target, cwd=None):
    target.unlink(missing_ok=True)
    with tempfile.TemporaryFile() as log:
        start = time.perf_counter_ns()
        process = subprocess.Popen(command, stdout=log, stderr=log, cwd=cwd)
        _, status, usage = os.wait4(process.pid, 0)
        elapsed = (time.perf_counter_ns() - start) / 1e6
        process.returncode = os.waitstatus_to_exitcode(status)
        log.seek(0)
        lines = log.read().decode().splitlines()
    if process.returncode or not target.is_file():
        raise RuntimeError((command, lines[-5:]))
    digest = hashlib.sha256()
    with target.open("rb") as artifact:
        for chunk in iter(lambda: artifact.read(65536), b""):
            digest.update(chunk)
    result = dict(wall_ms=round(elapsed, 3), rss_kib=usage.ru_maxrss,
                  cpu_ms=round(1000*(usage.ru_utime+usage.ru_stime),3),
                  size=target.stat().st_size, sha256=digest.hexdigest())
    for line in lines:
        if line.startswith('render '):
            result.update({k: float(v) for k, v in re.findall(
                r'\b(spp|threads|tris|instances|prototypes|bvh|trace|denoise|post|rgb|geom|tree|mean_spp|primary_n|indirect_n|shadow_n|primary_ms|indirect_ms|shadow_ms)=([.\d]+)', line)})
            result['resolution'] = line.split()[1]
    return result


def summary(rows):
    return {key: statistics.median(r[key] for r in rows)
            for key in rows[0] if isinstance(rows[0][key], (int, float))}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', default='dist/bob-linux-x86_64')
    parser.add_argument('--candidate')
    parser.add_argument('--runs', type=int, default=20)
    args = parser.parse_args()
    if args.runs < 1:
        parser.error('positive --runs required')
    binaries = {'base': args.base}
    if args.candidate:
        binaries['candidate'] = args.candidate
    report = {'versions': {key: subprocess.check_output([exe, 'version'], text=True).strip()
                           for key, exe in binaries.items()}, 'cases': {}}
    with tempfile.TemporaryDirectory() as folder:
        target = Path(folder) / 'out.png'
        for scene in ['bench/atlas/grove.pipe', 'examples/bicycle.pipe', 'examples/emissive_lights.pipe']:
            samples = {key: [] for key in binaries}
            for i in range(args.runs + 1):
                for key in list(binaries)[::1 if i % 2 else -1]:
                    row = measure([binaries[key], 'eval', '--preview', '--render', str(target), scene], target)
                    if 'denoise' not in row:
                        raise ValueError('missing render metrics')
                    if i:
                        samples[key].append(row)
            report['cases'][scene] = {key: {'median': summary(rows), 'runs': rows}
                                      for key, rows in samples.items()}
    print(json.dumps(report, indent=2))
