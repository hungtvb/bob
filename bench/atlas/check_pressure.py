"""Independent pressure reference and paired evaluation timings (NumPy)."""
import json
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile

import numpy as np


def check(exe, root):
    src, obj = root / "test.pipe", root / "test.obj"

    def run(code, export=True):
        src.write_text(code + "\n")
        cmd = [exe, "eval", "--full"]
        if export:
            cmd.extend(["--out", obj])
        result = json.loads(subprocess.check_output([*cmd, src]))
        info = result["parts"]["a"]
        assert info["watertight"] and not info["non_manifold_edges"]
        if not export:
            return result["eval_ms"]
        lines = obj.read_text().splitlines()
        v = np.array([l.split()[1:] for l in lines if l.startswith("v ")], float)
        f = np.array([l.split()[1:] for l in lines if l.startswith("f ")], int) - 1
        return v, f

    base = "a=icosphere(1,3) | scale(1,.8,.6)"
    v, faces = run(base)
    path = [(-.54, 0, .5), (-.31, .16, .56), (.57, 0, .5)]
    dist = np.full(len(v), np.inf)
    along = np.zeros(len(v))
    length = 0
    for a, b in zip(path, path[1:]):
        delta = np.subtract(b, a)
        t = np.clip((v-a) @ delta / (delta @ delta), 0, 1)
        d = np.linalg.norm(v-a-t[:, None]*delta, axis=1)
        closer = d < dist
        along[closer] = length + t[closer]*np.linalg.norm(delta)
        length += np.linalg.norm(delta)
        dist = np.minimum(d, dist)

    def ramp(t):
        t = np.clip(t, 0, 1)
        return t*t*(3-2*t)

    keys = [(.09, .28), (.31, 1), (.52, 0), (.88, .63)]
    u = along / length
    pressure = np.full_like(u, keys[0][1])
    for (x0, y0), (x1, y1) in zip(keys, keys[1:]):
        pressure += (y1-y0)*ramp((u-x0)/(x1-x0))
    w = ramp(1-dist/.38)*ramp(np.minimum(along, length-along)/.12)
    actual, f = run(base + f" | grab(path={path},delta=(0,0,.12),radius=.38,taper=.12,pressure={keys})")
    np.testing.assert_array_equal(f, faces)
    np.testing.assert_allclose(actual, v + (pressure*w)[:, None]*[0, 0, .12], atol=1e-10, rtol=0)

    # Sample both sides of an interior maximum on an exactly planar row.
    sheet = "a=sheet([[(i/200,j,0) for i in range(201)] for j in [-1,0,1]],t=.1)"
    plane, _ = run(sheet)
    row = np.where((plane[:, 1] == 0) & (plane[:, 2] > 0))[0]
    row = row[np.argsort(plane[row, 0])]
    assert len(row) == 201
    result, _ = run(sheet + " | grab(path=[(0,0,.05),(1,0,.05)],radius=.3,"
                    "delta=(0,0,.1),pressure=[(0,0),(.5,1),(1,0)])")
    profile = (result-plane)[row, 2]/.1
    np.testing.assert_allclose(profile[::50], [0, .5, 1, .5, 0], atol=1e-10)
    # Halving distance to the knot should quarter the lost force (zero slope).
    for side in (-1, 1):
        assert 0 < 1-profile[100+side] < .26*(1-profile[100+2*side])

    for op, arg in [("grab", "delta=(.02,0,.05)"), ("inflate", "amount=.04"),
                    ("pinch", "strength=.2"), ("crease", "depth=.04"), ("smooth_local", "strength=.7")]:
        for surface in ("true", "false"):
            opts = f"path={path},radius=.41,{arg},mirror=true,surface={surface},mask=[((0,0,.6),.31,.8)]"
            points, _ = run(base + f" | {op}({opts})")
            assert np.max(np.abs(points-v)) > 1e-5
            for force in [0, .5, 1]:
                code = f' | stack([modifier("p","{op}",{opts},pressure=[(.3,{force})])])'
                scaled, _ = run(base + code)
                np.testing.assert_allclose(scaled, v+(points-v)*force, atol=1e-12, rtol=0)
    for bad in ["[]", "1", "[(0,1),(0,.5)]", "[(.7,1),(.3,0)]", "[(1.1,.1)]",
                "[(-.1,0)]", "[(0,-.1)]", "[(1,1.1)]", "[(0,1,2)]", '[(0,"one")]']:
        src.write_text(base + f" | crease(path={path},radius=.5,depth=.1,pressure={bad})\n")
        result = subprocess.run([exe, "eval", src], capture_output=True)
        assert result.returncode and b"pressure" in result.stderr, result

    def scene(name):
        code = Path(__file__).with_name(name + "_demo.pipe").read_text()
        return code.split("upper_lid =")[0] + "a=_finish | move(0,0,0)"

    scenes = [scene("curve"), scene("pressure")]
    blank, quads = run(scenes[0].split("_line =")[0] + "a=_lid | move(0,0,0)")

    def normals(points):
        tri = points[quads[:, [[0, 1, 2], [0, 2, 3]]]].reshape(-1, 3, 3)
        return np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0])

    for code in scenes:
        points, f = run(code)
        np.testing.assert_array_equal(f, quads)
        np.testing.assert_array_equal(points[1::2], blank[1::2])
        assert np.all((normals(blank)*normals(points)).sum(axis=1) > 0)
        grid = np.linalg.norm((points-blank)[::2], axis=1).reshape(61, 161)
        print("peak displacement at x=-.5,0,.5", grid[:, [60, 80, 100]].max(axis=0))
    # Keep depth and taper fixed to isolate the cost of pressure evaluation.
    profile = "pressure=[(0,.06),(.22,.55),(.48,.94),(.69,1),(.86,.63),(1,.04)],"
    assert scenes[1].count(profile) == 1
    scenes[0] = scenes[1].replace(profile, "")
    samples = [[], []]
    for i in range(-1, 20):
        for k in ([0, 1] if i % 2 else [1, 0]):
            ms = run(scenes[k], False)
            if i >= 0:
                samples[k].append(ms)
    print("median eval_ms (fixed, variable)", *map(statistics.median, samples))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        check(sys.argv[1], Path(tmp))
