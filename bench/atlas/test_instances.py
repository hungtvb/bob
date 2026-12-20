import json
import struct
import unittest
from tools.atlas.instances import expand, unpack


def sample(nodes):
    data = json.dumps(dict(nodes=nodes, scenes=[dict(nodes=list(range(len(nodes))))])).encode()
    data += b' ' * (-len(data) % 4)
    return struct.pack('<4s4I', b'glTF', 2, 20 + len(data), len(data), 0x4E4F534A) + data


class InstanceTests(unittest.TestCase):
    def test_axis_and_order(self):
        data = sample([dict(camera=0), dict(mesh=0)])
        doc, _ = unpack(expand(data, [[1, -2, 3], [0, 0, 0]], 'leaf'))
        self.assertEqual(doc['nodes'][1]['translation'], [1, 3, 2])
        self.assertEqual(doc['nodes'][2]['name'], 'leaf_1')
        self.assertEqual(doc['nodes'][0], dict(camera=0))
        self.assertEqual(doc['scenes'][0]['nodes'], [0, 1, 2])

    def test_offsets(self):
        for xyz in [[], [[True, 1, 2]], [[1, 2]], [[1, 2, float('nan')]], [[1, 2, 1e80]]]:
            with self.assertRaises(ValueError):
                expand(sample([dict(mesh=0)]), xyz, 'x')

    def test_unsupported_prototypes(self):
        for nodes in [[], [dict(mesh=1), dict(mesh=0)], [dict(mesh=0, scale=[1, 2, 3])]]:
            with self.assertRaises(ValueError):
                expand(sample(nodes), [[0, 0, 0]], 'x')
