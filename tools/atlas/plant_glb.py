"""Export mai with shared glTF meshes using Bob for prototype geometry."""
import argparse
import ast
import json
import math
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

from instances import unpack


def rotation(angles):
    """Conjugate Bob's ZYX Euler rotation into glTF Y-up coordinates."""
    x, y, z = [math.radians(a) / 2 for a in angles]
    a, b, c = map(math.sin, (x, y, z))
    d, e, f = map(math.cos, (x, y, z))
    return [a*e*f-d*b*c, d*e*c-a*b*f, -d*b*f-a*e*c, d*e*f+a*b*c]


def prototypes(scene, groups):
    # Only the exact line format emitted by organic.copies is supported.
    for line in scene.splitlines():
        if not line.startswith('inst(_'):
            yield line
            continue
        name, rest = line[6:-1].split(',at=')
        at, rest = rest.split(',rot=')
        rot, scale = rest.split(',scale=')
        arrays = list(map(ast.literal_eval, (at, rot, scale)))
        if len(set(map(len, arrays))) != 1 or name in groups:
            raise ValueError(name)
        groups[name] = list(zip(*arrays))
        yield f'inst(_{name},at=[(0,0,0)])'


def expand(data, groups):
    doc, tail = unpack(data)
    nodes = doc['nodes']
    indices = {node['name']: i for i, node in enumerate(nodes)}
    for name, placements in groups.items():
        index = indices[name + '_0']
        mesh = nodes[index]['mesh']
        for i, ((x, y, z), angles, (sx, sy, sz)) in enumerate(placements):
            node = dict(name=f'{name}_{i}', mesh=mesh, translation=[x, z, -y],
                        rotation=rotation(angles), scale=[sx, sz, sy])
            if i == 0:
                nodes[index] = node
            else:
                doc['scenes'][0]['nodes'].append(len(nodes))
                nodes.append(node)
    body = json.dumps(doc, separators=(',', ':'), allow_nan=False).encode()
    body += b' ' * (-len(body) % 4)
    return struct.pack('<4s4I', b'glTF', 2, 20+len(body)+len(tail),
                       len(body), 0x4E4F534A) + body + tail


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bob')
    parser.add_argument('out', type=Path)
    parser.add_argument('--seed', type=int, default=71)
    parser.add_argument('--draft', action='store_true')
    args = parser.parse_args()
    cmd = [sys.executable, str(Path(__file__).with_name('mai.py')),
           '--view', 'asset', '--seed', str(args.seed)]
    if args.draft:
        cmd.append('--draft')
    scene = subprocess.check_output(cmd, text=True)
    groups = {}
    with tempfile.TemporaryDirectory() as folder:
        pipe = Path(folder) / 'base.pipe'
        base = pipe.with_suffix('.glb')
        pipe.write_text('\n'.join(prototypes(scene, groups)) + '\n')
        subprocess.run([args.bob, 'eval', '--scene', '--out', base, pipe],
                       check=True, stdout=subprocess.DEVNULL)
        args.out.write_bytes(expand(base.read_bytes(), groups))
