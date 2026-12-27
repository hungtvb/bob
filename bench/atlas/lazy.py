"""P2.2b and P2.2c comparison with shared=true on both binaries."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import time
from batches import scene
from measure import summary


def main():
    p = argparse.ArgumentParser()
    for arg in ('base', 'candidate', 'out'):
        p.add_argument(arg, type=Path)
    a = p.parse_args()
    folder = a.out.resolve()
    folder.mkdir(parents=True)
    helper = folder/'rss'
    subprocess.run(['cc', '-O2', Path(__file__).with_name('rss.c'), '-o', helper], check=True)
    data = {}
    for count, mode in [(176, 'eval'), (176, 'preview'), (176, 'report'), (688, 'eval'), (688, 'preview')]:
        source = folder/'shared.pipe'
        source.write_text(scene(count, 0, True))
        rows = {'base': [], 'candidate': []}
        for i in range(21):
            for key in list(rows)[::1 if i % 2 else -1]:
                image = folder/f'{mode}-{count}-{key}.png'
                image.unlink(missing_ok=True)
                cmd = [helper, getattr(a, key).resolve(), 'eval']
                if mode != 'report':
                    cmd.append('--quiet')
                if mode != 'eval':
                    cmd.extend(['--size','128','--spp','3','--render',image])
                start = time.perf_counter_ns()
                result = subprocess.run(cmd+[source], capture_output=True, check=True)
                row = dict(wall_ms=(time.perf_counter_ns()-start)/1e6,
                           rss_kib=int(re.search(rb'peak_kib=(\d+)', result.stderr)[1]))
                if mode != 'eval':
                    row['sha256'] = sha256(image.read_bytes()).hexdigest()
                if mode == 'report':
                    assert b'instances=1056' in result.stdout
                rows[key].append(row)
            if mode != 'eval' and rows['base'][-1]['sha256'] != rows['candidate'][-1]['sha256']:
                raise RuntimeError((mode, i))
        name = f'{count*6}-{mode}'
        data[name] = {key:dict(median=summary(v[1:]),runs=v[1:]) for key,v in rows.items()}
        print(name, [v['median'] for v in data[name].values()], flush=True)
        (folder/'metrics.json').write_text(json.dumps(data, indent=2)+'\n')


if __name__ == '__main__':
    main()
