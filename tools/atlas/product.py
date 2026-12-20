"""Build the rangefinder with a physical-scale GLB and a separate studio render."""
import argparse
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

from instances import unpack


def centimeters_to_meters(data):
    doc, binary = unpack(data)
    scene = doc['scenes'][doc['scene']]
    if not scene['nodes'] or any('mesh' not in node for node in doc['nodes']):
        raise ValueError('expected a product-only scene')
    doc['nodes'].append(dict(name='Atlas 35', scale=[.01]*3, children=scene['nodes']))
    scene['nodes'] = [len(doc['nodes'])-1]
    payload = json.dumps(doc, separators=(',', ':')).encode()
    payload += b' ' * (-len(payload) % 4)
    return struct.pack('<4s4I', b'glTF', 2, 20+len(payload)+len(binary),
                       len(payload), 0x4E4F534A) + payload + binary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bob', default='dist/bob-linux-x86_64')
    parser.add_argument('--output', type=Path, default=Path('out/atlas'))
    parser.add_argument('--final', action='store_true')
    args = parser.parse_args()
    out = args.output
    out.mkdir(parents=True, exist_ok=True)
    generator = [sys.executable, Path(__file__).with_name('rangefinder.py')]
    source = out / 'Atlas35.pipe'
    source.write_bytes(subprocess.check_output(generator))
    model = out / 'Atlas35-Model.glb'
    with tempfile.TemporaryDirectory() as tmp:
        asset = Path(tmp) / 'product.pipe'
        asset.write_bytes(subprocess.check_output(generator + ['--asset']))
        raw = Path(tmp) / 'product.glb'
        subprocess.run([args.bob, 'eval', '--scene', '--out', raw, asset], check=True)
        model.write_bytes(centimeters_to_meters(raw.read_bytes()))
    flags = [] if args.final else ['--preview']
    subprocess.run([args.bob, 'eval', *flags, '--render',
                    out / ('Bob.png' if args.final else 'Preview.png'), source], check=True)


if __name__ == '__main__':
    main()
