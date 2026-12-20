"""Compare all world positions against Bob's baked asset (NumPy + SciPy)."""
import sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from instances import unpack


def positions(path):
    doc, tail = unpack(Path(path).read_bytes())
    for i in doc['scenes'][0]['nodes']:
        node = doc['nodes'][i]
        mesh = doc['meshes'][node['mesh']]
        parts = []
        for p in mesh['primitives']:
            a = doc['accessors'][p['attributes']['POSITION']]
            v = doc['bufferViews'][a['bufferView']]
            start = 8 + v.get('byteOffset', 0) + a.get('byteOffset', 0)
            parts.append(np.ndarray((a['count'], 3), '<f4', tail, start,
                                    strides=(v.get('byteStride', 12), 4)))
        pts = np.concatenate(parts)
        if 'rotation' in node:
            pts = Rotation.from_quat(node['rotation']).apply(pts * node['scale'])
            pts += node['translation']
        yield node['name'], pts


if __name__ == '__main__':
    raw, shared = [dict(positions(path)) for path in sys.argv[1:]]
    assert raw.keys() == shared.keys()
    from scipy.spatial import cKDTree
    # Smoothing splits vertices differently after baking. Compare both sets.
    def distance(a, b):
        return cKDTree(a).query(b)[0].max()
    delta = max((max(distance(raw[k], shared[k]), distance(shared[k], raw[k])), k) for k in raw)
    print(len(raw), 'nodes, worst coordinate error (m)', delta)
    assert delta[0] < 1e-5
