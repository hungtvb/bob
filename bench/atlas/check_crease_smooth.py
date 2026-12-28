"""Check native crease and simultaneous local smoothing against independent NumPy."""
import json
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile

import numpy as np

from check_surface import distances, weight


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
        return v, f, info["volume"]

    base = "a=icosphere(1,3) | scale(1,.8,.6)"
    v, faces, _ = run(base)
    t = v[faces]
    area = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0])
    normals = np.zeros_like(v)
    for col in faces.T:
        np.add.at(normals, col, area)
    normals /= np.linalg.norm(normals, axis=1, keepdims=True)
    edges = [set() for _ in v]
    for a, b, c in faces:
        edges[a].update((b, c))
        edges[b].update((a, c))
        edges[c].update((a, b))
    lap = np.array([v[list(ns)].mean(axis=0) for ns in edges]) - v
    center = (.227, .024, .587)
    mask = [((.13, 0, .6), .36, .76)]
    for surface in (False, True):
        def metric(c):
            if surface:
                return distances(v, edges, c)
            return np.linalg.norm(v - c, axis=1)

        protection = weight(metric(mask[0][0]), .36) * .76
        for op, args, depth, pinch in [("crease", "depth=.035", .035, .28),
                                       ("crease", "-.04,pinch=.1", -.04, .1),
                                       ("smooth_local", "strength=.63", 0, 0)]:
            total = np.zeros(len(v))
            shift = np.zeros_like(v)
            for sign in [1, -1]:
                c = np.array(center) * [sign, 1, 1]
                w = weight(metric(c), .79)
                total += w
                d = c - v
                tangent = d - normals * (d * normals).sum(axis=1, keepdims=True)
                move = lap*.63 if op == "smooth_local" else tangent*pinch - normals*depth
                shift += move * w[:, None]
            expected = v + shift * ((1-protection)/np.maximum(1, total))[:, None]
            opts = f"{center},.79,{args},mirror=true,surface={str(surface).lower()},mask={mask}"
            actual, f, _ = run(base + f" | {op}({opts})")
            np.testing.assert_array_equal(f, faces)
            np.testing.assert_allclose(actual, expected, atol=1e-10, rtol=0)
            direct = obj.read_bytes()
            run(base + f' | stack([modifier("stroke","{op}",{opts})])')
            assert obj.read_bytes() == direct

    for op, args in [("smooth_local", "-.01"), ("smooth_local", "1.1"),
                     ("crease", '".2"'), ("crease", '.1,pinch="bad"'),
                     ("smooth_local", ".5,mask=[1]"), ("crease", ".1,surface=3")]:
        src.write_text(base + f" | {op}((0,0,1),1,{args})\n")
        out = subprocess.run([exe, "eval", src], capture_output=True)
        assert out.returncode and op.encode() in out.stderr, out

    setup = Path(__file__).with_name("eyelid_demo.pipe").read_text().split("upper_lid =")[0]
    scenes = [setup.split("_cut =")[0] + "a=_lid | move(0,0,0)",
              setup.split("_finish =")[0] + "a=_cut | move(0,0,0)",
              setup + "a=_finish | move(0,0,0)"]
    volumes = []
    for i, scene in enumerate(scenes):
        points, quads, volume = run(scene)
        volumes.append(volume)
        assert len(points) == 19642 and quads.shape == (19640, 4)
        tri = points[quads[:, [[0, 1, 2], [0, 2, 3]]]].reshape(-1, 3, 3)
        n = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0])
        if i == 0:
            original, f0, n0 = points, quads, n
            assert original[1, 1] > original[0, 1]
        np.testing.assert_array_equal(quads, f0)
        np.testing.assert_array_equal(points[1::2], original[1::2])
        assert np.all((n*n0).sum(axis=1) > 0)
    print("volumes", volumes)
    assert volumes[1] < volumes[0] and abs(volumes[2]/volumes[1]-1) < .005
    samples = [[], [], []]
    for i in range(-1, 20):
        for k in ([0, 1, 2] if i % 2 else [2, 1, 0]):
            ms = run(scenes[k], False)
            if i >= 0:
                samples[k].append(ms)
    print("median eval_ms (blank, crease, polished)", *map(statistics.median, samples))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        check(sys.argv[1], Path(tmp))
