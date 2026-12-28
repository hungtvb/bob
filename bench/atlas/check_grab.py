"""Check every exported triangle corner against an independent NumPy brush."""
import json
import statistics
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np


def triangles(path):
    data = path.read_bytes()
    size = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20:20 + size])
    prim = doc["meshes"][0]["primitives"][0]

    def fetch(index, width):
        a = doc["accessors"][index]
        view = doc["bufferViews"][a["bufferView"]]
        offset = 28 + size + view.get("byteOffset", 0) + a.get("byteOffset", 0)
        dtype = {5126: "<f", 5125: "<I", 5123: "<H"}[a["componentType"]]
        return np.frombuffer(data, dtype, a["count"] * width, offset)

    pos = fetch(prim["attributes"]["POSITION"], 3).reshape(-1, 3)
    return pos[fetch(prim["indices"], 1)][:, [0, 2, 1]] * [1, -1, 1]


def check(exe, root):
    src, glb = root / "test.pipe", root / "test.glb"

    def run(code, export=True):
        src.write_text(code + "\n")
        cmd = [exe, "eval", "--full"]
        if export:
            cmd.extend(["--out", glb])
        return json.loads(subprocess.check_output([*cmd, src]))

    base = "a=icosphere(1,4)"
    run(base)
    p = triangles(glb)
    cases = [((1, 0, 0), .5, (.1, 0, 0), False),
             ((.18, 0, .98), .8, (.06, .04, .08), True),
             ((0, 0, 1), .7, (0, .05, -.1), True),
             ((3, 0, 0), 1, (1, 1, 1), False)]
    for c, r, d, mirror in cases:
        args = f"center={c},radius={r},delta={d},mirror={str(mirror).lower()}"
        total = np.zeros((len(p), 1))
        shift = np.zeros_like(p)
        for sign in ([1, -1] if mirror and c[0] else [1]):
            flip = np.array([sign, 1, 1])
            t = np.clip(1 - np.linalg.norm(p - c * flip, axis=1) / r, 0, 1)[:, None]
            w = t**2 * (3 - 2*t)
            total += w
            shift += w * (d * flip)
        info = run(base + f" | grab({args})")["parts"]["a"]
        assert info["watertight"] and info["verts"] == 2562 and info["tris"] == 5120
        expected = p + shift / np.maximum(1, total)
        np.testing.assert_allclose(triangles(glb), expected, atol=3e-7, rtol=0)
        direct = glb.read_bytes()
        run(base + f' | stack([modifier("pull","grab",{args})])')
        assert direct == glb.read_bytes()

    for args in ["(0,0,0),0,(1,0,0)", "(1,0,0),-1,(1,0,0)", "(0,0),1,(1,0,0)",
                 "(0,0,0),1", "(0,0,0),1,(1,0,0),mirror=true", "(0,0,0),1,(0,0,1),mirror=2"]:
        src.write_text(base + f" | grab({args})\n")
        out = subprocess.run([exe, "eval", src], capture_output=True)
        assert out.returncode and b"grab" in out.stderr, out

    demo = Path(__file__).with_name("grab_demo.pipe").read_text()
    setup = demo.split("_head =")[0]
    scenes = [setup + "head=cream(_blank) | move(0,0,1.63)", demo.split("body =")[0]]
    samples = [[], []]
    for i in range(-1, 20):
        for k in ([0, 1] if i % 2 else [1, 0]):
            result = run(scenes[k], False)
            head = result["parts"]["head"]
            assert head["watertight"] and head["verts"] == 40962 and head["tris"] == 81920
            if i >= 0:
                samples[k].append(result["eval_ms"])
    print("grab OK, median eval_ms (blank, sculpted)", *map(statistics.median, samples))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        check(sys.argv[1], Path(tmp))
