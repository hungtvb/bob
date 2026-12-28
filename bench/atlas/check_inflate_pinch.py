"""Independent checks of normal and tangent strokes on exported triangles."""
import json
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile

import numpy as np

from check_grab import triangles
from check_surface import distances, weight


def check(exe, root):
    src, glb = root / "test.pipe", root / "test.glb"

    def run(code, export=True):
        src.write_text(code + "\n")
        cmd = [exe, "eval", "--full"]
        if export:
            cmd.extend(["--out", glb])
        result = json.loads(subprocess.check_output([*cmd, src]))
        info = result["parts"]["a"]
        assert info["watertight"] and not info["non_manifold_edges"]
        return result["eval_ms"]

    base = "a=icosphere(1,3) | scale(1,.8,.6)"
    run(base)
    corners = triangles(glb)
    v, inv = np.unique(corners, axis=0, return_inverse=True)
    inv = inv.ravel()
    faces = inv.reshape(-1, 3)
    t = v[faces]
    area = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0])
    normals = np.zeros_like(v)
    for col in faces.T:
        np.add.at(normals, col, area)
    normals /= np.linalg.norm(normals, axis=1, keepdims=True)
    assert (v * normals).sum(axis=1).min() > 0
    edges = [set() for _ in v]
    for a, b, c in faces:
        edges[a].update((b, c))
        edges[b].update((a, c))
        edges[c].update((a, b))

    center = (.227, .024, .587)
    mask = [((.13, 0, .6), .36, .76)]
    for surface in (False, True):
        def metric(c):
            if surface:
                return distances(v, edges, c)
            return np.linalg.norm(v - c, axis=1)

        protection = weight(metric(mask[0][0]), .36) * .76
        for op, key, amount in [("inflate", "amount", .09), ("inflate", "amount", -.1),
                                ("pinch", "strength", .36), ("pinch", "strength", -.2)]:
            total = np.zeros(len(v))
            shift = np.zeros_like(v)
            for sign in [1, -1]:
                c = np.array(center) * [sign, 1, 1]
                w = weight(metric(c), .79)
                total += w
                d = c - v
                tangent = d - normals * (d * normals).sum(axis=1, keepdims=True)
                shift += (normals if op == "inflate" else tangent) * amount * w[:, None]
            expected = v + shift * ((1-protection)/np.maximum(1, total))[:, None]
            args = f"{center},.79,{key}={amount},mirror=true,surface={str(surface).lower()},mask={mask}"
            run(base + f" | {op}({args})")
            np.testing.assert_allclose(triangles(glb), expected[inv], atol=5e-7, rtol=0)
            direct = glb.read_bytes()
            run(base + f' | stack([modifier("stroke","{op}",{args})])')
            assert glb.read_bytes() == direct
    for op in ("inflate", "pinch"):
        for args in ["(0,0,1),0,.2", "(1,0),1,.1", "(0,0,1),1", '(0,0,1),1,"bad"',
                     "(0,0,1),1,.2,mask=[1]", "(0,0,1),1,.2,surface=3"]:
            src.write_text(base + f" | {op}({args})\n")
            out = subprocess.run([exe, "eval", src], capture_output=True)
            assert out.returncode and op.encode() in out.stderr, out

    setup = Path(__file__).with_name("ear_demo.pipe").read_text().split("_shape =")[0]
    scenes = [setup + "a=" + expr for expr in
              ["_head | move(0,0,0)", "stack(_head,[_bowl,_fold,_rim,_tuck])"]]
    crosses = []
    for scene in scenes:
        run(scene)
        t = triangles(glb).reshape(-1, 3, 3)
        assert len(t) == 81920 and len(np.unique(t.reshape(-1, 3), axis=0)) == 40962
        crosses.append(np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]))
    assert np.all((crosses[0]*crosses[1]).sum(axis=1) > 0)
    samples = [[], []]
    for i in range(-1, 20):
        for k in ([0, 1] if i % 2 else [1, 0]):
            ms = run(scenes[k], False)
            if i >= 0:
                samples[k].append(ms)
    print("median eval_ms (base, four extra strokes)", *map(statistics.median, samples))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        check(sys.argv[1], Path(tmp))
