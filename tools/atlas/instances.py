"""Share one static Bob mesh between translated glTF nodes (Python 3.9+)."""
import argparse
import json
import math
from pathlib import Path
import struct
import subprocess
import tempfile


def unpack(data):
    magic, version, total, size, tag = struct.unpack_from('<4s4I', data)
    if (magic, version, total, tag) != (b'glTF', 2, len(data), 0x4E4F534A):
        raise ValueError('expected glTF 2 with JSON first')
    return json.loads(data[20:20 + size]), data[20 + size:]


def expand(data, offsets, name):
    doc, tail = unpack(data)
    nodes = doc['nodes']
    if len(doc['scenes']) != 1 or 'animations' in doc or 'skins' in doc:
        raise ValueError('expected one static scene')
    meshes = [i for i, node in enumerate(nodes) if 'mesh' in node]
    if len(meshes) != 1 or not isinstance(offsets, list) or not offsets:
        raise ValueError('expected a single mesh node and nonempty XYZ list')
    index = meshes[0]
    original = nodes[index]
    roots = doc['scenes'][0]['nodes']
    if index not in roots or set(original) - {'mesh', 'name'}:
        raise ValueError('prototype must be an untransformed root mesh')
    for i, xyz in enumerate(offsets):
        if not isinstance(xyz, (list, tuple)) or len(xyz) != 3 or not all(
                type(x) in (int, float) and math.isfinite(x) and abs(x) <= 3.4e38 for x in xyz):
            raise ValueError(f'invalid XYZ at index {i}')
        x, y, z = xyz
        node = dict(original, name=f'{name}_{i}', translation=[x, z, -y])
        if i == 0:
            nodes[index] = node
        else:
            roots.append(len(nodes))
            nodes.append(node)
    payload = json.dumps(doc, separators=(',', ':'), allow_nan=False).encode()
    payload += b' ' * (-len(payload) % 4)
    return struct.pack('<4s4I', b'glTF', 2, 20 + len(payload) + len(tail),
                       len(payload), 0x4E4F534A) + payload + tail


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('prototype', type=Path)
    parser.add_argument('translations', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--name', default='instance')
    parser.add_argument('--bob', default='dist/bob-linux-x86_64')
    args = parser.parse_args()
    if args.output.suffix.lower() != '.glb' or args.output.resolve() in (
            args.prototype.resolve(), args.translations.resolve()):
        parser.error('choose a separate .glb output')
    offsets = json.loads(args.translations.read_text())
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / 'prototype.glb'
        subprocess.run([args.bob, 'eval', '--scene', '--out', source, args.prototype], check=True)
        args.output.write_bytes(expand(source.read_bytes(), offsets, args.name))


if __name__ == '__main__':
    main()
