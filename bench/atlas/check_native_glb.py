"""End-to-end CLI checks. Only the test harness needs Python."""
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile


def read(path):
    data = path.read_bytes()
    magic, version, size, n, tag = struct.unpack_from("<4s4I", data)
    assert (magic, version, size, tag) == (b"glTF", 2, len(data), 0x4e4f534a)
    doc = json.loads(data[20:20+n])
    binary = data[28+n:]
    assert len(binary) == doc["buffers"][0]["byteLength"]

    def values(i):
        a = doc["accessors"][i]
        v = doc["bufferViews"][a["bufferView"]]
        assert a["componentType"] == 5126
        count = a["count"] * (3 if a["type"] == "VEC3" else 1)
        assert v["byteLength"] == 4*count
        return struct.unpack_from(f"<{count}f", binary, v["byteOffset"])
    return doc, values


def check(exe, folder):
    src, out = folder/"test.pipe", folder/"out.glb"
    flags = ["--animate", "Demo", "--frames", "5", "--fps", "4"]
    body = """base=box(2,2,.1)
a=box(1) | move(0,0,frame)
b=box(.5) | move(frame%2,0,0)
c=box(.25) | move(0,frame,0)
"""

    def run(code, options, error=None):
        src.write_text(code + "\n")
        out.unlink(missing_ok=True)
        result = subprocess.run([exe, "eval", "--out", out, *options, src], capture_output=True)
        if error:
            assert result.returncode and not out.exists() and error in result.stderr, result
            return
        assert result.returncode == 0, result.stderr
        return read(out)

    static, _ = run(body, ["--scene", "--frames", "5"])
    assert "animations" not in static
    doc, get = run(body, flags)
    anim, = doc["animations"]
    assert anim["name"] == "Demo" and len(anim["samplers"]) == 2
    assert [c["target"]["node"] for c in anim["channels"]] == [1, 2, 3]
    assert [c["sampler"] for c in anim["channels"]] == [0, 1, 0]
    assert "targets" not in doc["meshes"][0]["primitives"][0]
    assert get(anim["samplers"][0]["input"]) == (0,.25,.5,.75,1)
    assert get(anim["samplers"][1]["output"]) == (0,1,0,1,0)
    # Bob Z maps to glTF Y. Match both exported attributes for every pose.
    for k in range(5):
        snapshot, ref = run(body.replace("frame",str(k)), ["--scene"])
        for channel in anim["channels"]:
            node = channel["target"]["node"]
            mesh = doc["meshes"][doc["nodes"][node]["mesh"]]
            prim = mesh["primitives"][0]
            fixed = snapshot["meshes"][node]["primitives"][0]
            weights = get(anim["samplers"][channel["sampler"]]["output"])
            count = len(prim["targets"])
            for key in ["POSITION","NORMAL"]:
                points = get(prim["attributes"][key])
                for w, target in zip(weights[k*count:(k+1)*count], prim["targets"]):
                    if w:
                        points = tuple(x+w*y for x,y in zip(points, get(target[key])))
                assert points == ref(fixed["attributes"][key])

    loop = "a=box(1) | move(frame%2,0,0)"
    run(loop, flags)
    expected = out.read_bytes()
    run(loop, flags + ["--keys", "0,1,2=0,3=1,4=2"])
    assert out.read_bytes() == expected
    for keys in ["1,4", "0,1", "0,2,2,4", "0,2=1,4", "0,4=4", "0,2=bad,4"]:
        run(loop, flags + ["--keys", keys], b"--keys")
    run(loop, ["--keys","0,1"], b"--keys")
    run("a=box(1)", flags, b"no mesh motion")
    run("a=sphere(1,segs=16+frame)", flags, b"topology")
    print("native GLB checks passed")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        check(sys.argv[1], Path(tmp))
