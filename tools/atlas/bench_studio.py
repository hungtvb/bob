"""Run from the checkout root. Check bounds and time paired Bob evaluations."""
import re
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

bob = sys.argv[1] if len(sys.argv) > 1 else 'dist/bob-linux-x86_64'
demo = Path(__file__).with_name('rangefinder.py')
with tempfile.TemporaryDirectory() as directory:
    folder = Path(directory)
    scenes = {}
    bounds = {}
    for name, options in [('bevel', ['--bevel']), ('lathe', [])]:
        path = scenes[name] = folder / (name + '.pipe')
        path.write_bytes(subprocess.check_output([sys.executable, demo, *options]))
        result = subprocess.run([bob, 'eval', path], check=True, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        parts = [line for line in result.stdout.splitlines() if line.startswith('- ')]
        if len(parts) != 227 or any('WT=ok' not in line for line in parts):
            raise ValueError('scene is incomplete or has open parts')
        bounds[name] = {line.split(':')[0]: [float(x) for x in re.findall(
            r'-?\d+\.\d+', line.split('bbox=')[1])] for line in parts}
    assert bounds['bevel'].keys() == bounds['lathe'].keys()
    delta = max(abs(a-b) for key in bounds['bevel']
                for a, b in zip(bounds['bevel'][key], bounds['lathe'][key]))
    print('Max difference in printed bounds:', delta, flush=True)
    assert delta < .021
    for mode in ['build', 'preview']:
        times = {name: [] for name in scenes}
        flags = [] if mode == 'build' else ['--preview', '--render', folder / 'view.png']
        for i in range(6):
            for key in list(times)[::1 if i % 2 else -1]:
                start = time.perf_counter()
                subprocess.run([bob, 'eval', *flags, scenes[key]], capture_output=True, check=True)
                if i:
                    times[key].append(round(time.perf_counter() - start, 4))
        print(mode, times, {key: statistics.median(v) for key, v in times.items()}, flush=True)
