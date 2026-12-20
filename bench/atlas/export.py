"""Validate shared GLB geometry against Bob and measure end-to-end export on Linux."""
import json
import subprocess
from pathlib import Path
import struct
import sys
import tempfile

from measure import measure, summary

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.atlas.instances import unpack

BOB = 'dist/bob-linux-x86_64'


def vertices(doc, buf, index):
    acc = doc['accessors'][index]
    view = doc['bufferViews'][acc['bufferView']]
    offset = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
    assert acc['componentType'] == 5126 and acc['type'] == 'VEC3'
    stride = view.get('byteStride', 12)
    for i in range(acc['count']):
        yield struct.unpack_from('<3f', buf, offset + stride * i)


def index_bytes(doc, buf, prim):
    acc = doc['accessors'][prim['indices']]
    view = doc['bufferViews'][acc['bufferView']]
    assert 'byteStride' not in view
    offset = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
    size = {5123: 2, 5125: 4}[acc['componentType']]
    return buf[offset:offset + size * acc['count']]


def validate(original, shared):
    a, ab = unpack(original.read_bytes())
    b, bb = unpack(shared.read_bytes())
    assert len(b['meshes']) == 1 and a['cameras'] == b['cameras']
    assert [n for n in a['nodes'] if 'camera' in n] == [n for n in b['nodes'] if 'camera' in n]
    copies = {n['name']: n for n in b['nodes'] if 'mesh' in n}
    assert len(copies) == len(a['meshes']) == 1024
    assert sorted(b['scenes'][0]['nodes']) == list(range(len(b['nodes'])))
    proto = b['meshes'][0]['primitives'][0]
    xyz = list(vertices(b, bb[8:], proto['attributes']['POSITION']))
    normals = list(vertices(b, bb[8:], proto['attributes']['NORMAL']))
    indices = index_bytes(b, bb[8:], proto)
    error = 0
    buf = memoryview(ab)[8:]
    for node in a['nodes']:
        if 'mesh' not in node:
            continue
        out = copies[node['name']]
        assert out['mesh'] == 0
        prim = a['meshes'][node['mesh']]['primitives'][0]
        assert a['materials'][prim['material']] == b['materials'][proto['material']]
        points = list(vertices(a, buf, prim['attributes']['POSITION']))
        assert index_bytes(a, buf, prim) == indices
        actual = list(vertices(a, buf, prim['attributes']['NORMAL']))
        assert len(actual) == len(normals)
        assert max(abs(x-y) for p, q in zip(actual, normals) for x, y in zip(p, q)) < 1e-6
        assert len(points) == len(xyz)
        for p, q in zip(points, xyz):
            error = max(error, *(abs(x - y - d) for x, y, d in zip(p, q, out['translation'])))
    assert error < 1e-6
    return error


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        offsets = path / 'xyz.json'
        offsets.write_text(json.dumps([[i % 32 * .22, i // 32 * .13, .15] for i in range(1024)]))
        original, shared = path / 'stock.glb', path / 'shared.glb'
        commands = [
            ([BOB, 'eval', '--scene', '--out', str(original), 'bench/atlas/grove.pipe'], original),
            ([sys.executable, 'tools/atlas/instances.py', 'bench/atlas/leaf.pipe',
              str(offsets), str(shared), '--name', 'leaf'], shared)]
        results = {'stock': [], 'shared': []}
        for i in range(21):
            for cmd, target in commands[::1 if i % 2 else -1]:
                row = measure(cmd, target)
                if i:
                    results[target.stem].append(row)
        for glb in (original, shared):
            subprocess.run([sys.executable, 'bench/check_glb.py', glb], check=True, stdout=sys.stderr)
        print(json.dumps(dict(max_error_m=validate(original, shared),
                              median={k: summary(v) for k, v in results.items()},
                              samples=results), indent=2))
