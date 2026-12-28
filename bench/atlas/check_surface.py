"""Independent edge-distance, mask and thin-shell tests (Python + NumPy)."""
import heapq
import json
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile

import numpy as np

from check_grab import triangles


def distances(vertices, edges, center):
    start = np.linalg.norm(vertices - center, axis=1)
    seed = int(start.argmin())
    dist = np.full(len(vertices), np.inf)
    dist[seed] = start[seed]
    queue = [(dist[seed], seed)]
    while queue:
        d, i = heapq.heappop(queue)
        if d > dist[i]:
            continue
        for j in edges[i]:
            candidate = d + np.linalg.norm(vertices[i] - vertices[j])
            if candidate < dist[j]:
                dist[j] = candidate
                heapq.heappush(queue, (candidate, j))
    return dist


def weight(d, radius):
    t = np.clip(1 - d / radius, 0, 1)
    return t*t*(3 - 2*t)


def check(exe, root):
    src, glb = root / "test.pipe", root / "test.glb"

    def run(code, export=True):
        src.write_text(code + "\n")
        cmd = [exe, "eval", "--full"]
        if export:
            cmd.extend(["--out", glb])
        result = json.loads(subprocess.check_output([*cmd, src]))
        info = result["parts"]["a"]
        assert info["watertight"] and info["non_manifold_edges"] == 0
        return result["eval_ms"]

    base = "a=icosphere(1,4) | scale(1,1,.05)"
    run(base)
    v, inv = np.unique(triangles(glb), axis=0, return_inverse=True)
    inv = inv.ravel()
    edges = [set() for _ in v]
    for a, b, c in inv.reshape(-1, 3):
        edges[a].update((b, c))
        edges[b].update((a, c))
        edges[c].update((a, b))
    # Two overlapping brushes, two asymmetric masks, centers off vertices.
    ctr = (.189, .018, .055)
    delta = (.021, 0, .15)
    mask = [((0, 0, .05), .37, 1), ((.22, .08, .05), .31, .65)]
    for surface in (False, True):
        def metric(c):
            if surface:
                return distances(v, edges, c)
            return np.linalg.norm(v - c, axis=1)

        protection = np.maximum.reduce([s*weight(metric(c), r) for c, r, s in mask])
        shift = np.zeros_like(v)
        total = np.zeros(len(v))
        for sign in [1, -1]:
            flip = np.array([sign, 1, 1])
            w = weight(metric(ctr*flip), .75)
            total += w
            shift += w[:, None] * (delta*flip)
        expected = v + shift * ((1-protection)/np.maximum(1, total))[:, None]
        args = f"{ctr},.75,{delta},mirror=true,surface={str(surface).lower()},mask={mask}"
        run(base + f" | grab({args})")
        np.testing.assert_allclose(triangles(glb), expected[inv], atol=6e-7, rtol=0)
        direct = glb.read_bytes()
        run(base + f' | stack([modifier("pull","grab",{args})])')
        assert direct == glb.read_bytes()

    for bad in ["surface=2", "mask=1", "mask=[1]", "mask=[((0,0),1,1)]",
                "mask=[((0,0,0),0,1)]", "mask=[((0,0,0),1,1.2)]", "mask=[((0,0,0),1,-1)]"]:
        src.write_text(base + f" | grab((0,0,0),1,(0,0,.1),{bad})\n")
        result = subprocess.run([exe, "eval", src], capture_output=True)
        assert result.returncode and b"grab" in result.stderr

    demo = Path(__file__).with_name("surface_demo.pipe").read_text().split("_a =")[0]
    scenes = [demo + "a=" + expression for expression in
              ["_blank | move(0,0,0)", "pull(false,[])", "pull(true,[])", "pull(true,_keep)"]]
    shapes = []
    for scene in scenes:
        run(scene)
        points = np.unique(triangles(glb), axis=0)
        assert len(points) == 10114
        shapes.append(points)
    # The back pole is nearest to the front through the thin shell.
    back = shapes[0][shapes[0][:, 2] < 0]
    for points in shapes[2:]:
        np.testing.assert_array_equal(points[points[:, 2] < 0], back)
    poles = [np.sort(p[np.linalg.norm(p[:, :2], axis=1) < 1e-6, 2]) for p in shapes]
    assert poles[1][0] > .4
    np.testing.assert_allclose(poles[2], [-.05, .54], atol=1e-6)
    np.testing.assert_array_equal(poles[3], poles[0])
    print("back vertices", len(back), "poles", poles)
    samples = [[] for _ in scenes]
    for i in range(-1, 20):
        for k in (range(4) if i % 2 else reversed(range(4))):
            ms = run(scenes[k], False)
            if i >= 0:
                samples[k].append(ms)
    print("median eval_ms (blank, spatial, surface, masked)", *map(statistics.median, samples))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        check(sys.argv[1], Path(tmp))
