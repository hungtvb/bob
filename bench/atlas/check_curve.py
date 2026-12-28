"""Check path geometry and compare the P3.4 and P3.5 eyelid recipes."""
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
    path = [(-.45, 0, .51), (0, .18, .59), (.45, 0, .51)]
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

    expected = ramp(1-dist/.38)*ramp(np.minimum(along, length-along)/.17)
    actual, f = run(base + f" | grab(path={path},delta=(0,0,.12),radius=.38,taper=.17)")
    np.testing.assert_array_equal(f, faces)
    np.testing.assert_allclose(actual, v + expected[:, None]*[0, 0, .12], atol=1e-10, rtol=0)

    simple = "[(.1,0,.6),(.6,0,.6)]"
    dense = "[(.1,0,.6),(.2,0,.6),(.2,0,.6),(.4,0,.6),(.6,0,.6)]"
    for op, arg in [("grab", "delta=(.02,0,.05)"), ("inflate", "amount=.04"),
                    ("pinch", "strength=.2"), ("crease", "depth=.04"), ("smooth_local", "strength=.7")]:
        for surface in ("true", "false"):
            opts = f"radius=.38,{arg},mirror=true,surface={surface},mask=[((0,0,.6),.31,.8)]"
            points, _ = run(base + f" | {op}(path={simple},{opts})")
            assert np.max(np.abs(points-v)) > 1e-5
            refined, _ = run(base + f' | stack([modifier("path","{op}",path={dense},{opts})])')
            np.testing.assert_allclose(points, refined, atol=1e-12, rtol=0)
    for args in ["path=[]", "path=[(0,0,0)]", "path=[(1,1,1),(1,1,1)]",
                 "path=[(0,0), (1,0)]", f"path={simple},center=(0,0,0)",
                 f"path={simple},taper=-1", f"path={simple},taper=\"bad\""]:
        src.write_text(base + f" | crease({args},radius=.5,depth=.1)\n")
        result = subprocess.run([exe, "eval", src], capture_output=True)
        assert result.returncode and b"crease" in result.stderr, result

    def scene(name):
        code = Path(__file__).with_name(name + "_demo.pipe").read_text()
        return code.split("upper_lid =")[0] + "a=_finish | move(0,0,0)"

    scenes = [scene("eyelid"), scene("curve")]
    blank, quads = run(scenes[0].split("def crease_at")[0] + "a=_lid | move(0,0,0)")
    assert blank.shape == (19642, 3) and quads.shape == (19640, 4)
    assert blank[1, 1] > blank[0, 1]

    def normals(points):
        tri = points[quads[:, [[0, 1, 2], [0, 2, 3]]]].reshape(-1, 3, 3)
        return np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0])

    depth, ripple = [], []
    for code in scenes:
        points, f = run(code)
        np.testing.assert_array_equal(f, quads)
        np.testing.assert_array_equal(points[1::2], blank[1::2])
        assert np.all((normals(blank)*normals(points)).sum(axis=1) > 0)
        # Central 41 columns of the 161-column front grid, x in [-.5,.5].
        displacements = np.linalg.norm((points-blank)[::2], axis=1).reshape(61, 161)
        peak = displacements[:, 60:101].max(axis=0)
        depth.append(peak.mean().item())
        ripple.append(np.sqrt(np.mean(np.diff(peak, 2)**2)).item())
    print("mean peak displacement", depth, "RMS second difference", ripple)
    assert abs(depth[1]/depth[0]-1) < .02 and ripple[1] < ripple[0]
    samples = [[], []]
    for i in range(-1, 20):
        for k in ([0, 1] if i % 2 else [1, 0]):
            ms = run(scenes[k], False)
            if i >= 0:
                samples[k].append(ms)
    print("median eval_ms (point, path)", *map(statistics.median, samples))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        check(sys.argv[1], Path(tmp))
