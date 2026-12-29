"""Reconstruct smooth fans independently from a single portrait's exported GLB."""
import json
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np


def verify(data, obj):
    n = struct.unpack_from('<I', data, 12)[0]
    doc = json.loads(data[20:20+n])
    prim = doc['meshes'][0]['primitives'][0]

    def read(idx):
        a = doc['accessors'][idx]
        v = doc['bufferViews'][a['bufferView']]
        offset = 28+n+v.get('byteOffset', 0)+a.get('byteOffset', 0)
        dtype = {5126: '<f4', 5125: '<u4', 5123: '<u2'}[a['componentType']]
        width = 3 if a['type'] == 'VEC3' else 1
        return np.frombuffer(data, dtype, a['count']*width, offset).reshape(-1, width)

    idx = read(prim['indices']).ravel()
    pos, normal = [read(prim['attributes'][k])[idx] for k in ('POSITION', 'NORMAL')]
    # Restore original precision and vertex identity before computing face angles.
    points = np.array([line.split()[1:4] for line in obj.read_text().splitlines()
                       if line.startswith('v ')], dtype=float)[:, [0, 2, 1]]
    points[:, 2] *= -1
    lookup = {tuple(v): i for i, v in enumerate(points.astype('f4'))}
    assert len(lookup) == len(points), 'ambiguous OBJ vertex'
    ids = [lookup[tuple(p)] for p in pos]
    assert len(set(ids)) == len(points)
    tri = points[ids].reshape(-1, 3, 3)
    a, b = (np.roll(tri, k, axis=1)-tri for k in (-1, -2))
    cross = np.cross(a, b)
    size = np.linalg.norm(cross, axis=2)
    assert np.all(size > 0)
    angles = np.arctan2(size, (a*b).sum(axis=2))
    face = cross[:, 0]/size[:, :1]
    parent = list(range(len(ids)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    edges = {}
    limit = np.cos(np.deg2rad(63))
    for i in range(len(ids)):
        j = i-2 if i % 3 == 2 else i+1
        u, v = (i, j) if ids[i] < ids[j] else (j, i)
        key = ids[u], ids[v]
        if key in edges:
            x, y = edges[key]
            if face[x//3] @ face[u//3] >= limit:
                parent[root(u)] = root(x)
                parent[root(v)] = root(y)
        else:
            edges[key] = u, v
    roots = [root(i) for i in range(len(ids))]
    sums = np.zeros(normal.shape)
    np.add.at(sums, roots, (cross*angles[:, :, None]).reshape(-1, 3))
    expected = sums[roots]
    expected /= np.linalg.norm(expected, axis=1)[:, None]
    normal = normal.astype(float)
    length = np.linalg.norm(normal, axis=1)
    dot = (normal*expected).sum(axis=1)/length
    err = np.degrees(np.arccos(np.clip(dot, -1, 1)))
    print(len(ids), 'corners, max degrees', err.max(), 'max length error', abs(length-1).max())
    assert err.max() < .001 and abs(length-1).max() < 1e-6


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        src, out = Path(tmp)/'test.pipe', Path(tmp)/'test.glb'
        src.write_text('bust = _input | smooth(63)\n')
        subprocess.run([sys.argv[1], 'eval', '--mesh', sys.argv[2], '--out', out, src], check=True)
        verify(out.read_bytes(), Path(sys.argv[2]))
