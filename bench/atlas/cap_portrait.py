"""Close only the specific CC0 study exported by tools/atlas/mesh_portrait.py."""
from pathlib import Path
import sys


def cap(source, target):
    lines = source.read_text().splitlines()
    vertices = [tuple(map(float, line.split()[1:])) for line in lines if line.startswith("v ")]
    edges = set()
    for line in lines:
        if not line.startswith("f "):
            continue
        face = list(map(int, line.split()[1:]))
        for a, b in zip(face, face[1:] + face[:1]):
            if (b, a) in edges:
                edges.remove((b, a))
            else:
                edges.add((a, b))
    indices = sorted({a for a, b in edges})
    if len(vertices) != 17489 or len(edges) != 112 or len(indices) != len(edges):
        raise ValueError("Expected the S0.1 portrait with 112 open base edges")
    for a, b in edges:
        x, y, z = vertices[a-1]
        u, w, _ = vertices[b-1]
        if abs(z+.008) >= 1e-6 or x*(w+.012) - u*(y+.012) <= 0:
            raise ValueError("Unexpected base plane or winding")
    # Support ring limits subdivision shrinkage near the shoulder.
    for index in indices:
        x, y, _ = vertices[index-1]
        lines.append(f"v {x} {y} -0.020")
    ring = {a: len(vertices)+i+1 for i, a in enumerate(indices)}
    for a, b in sorted(edges):
        lines.append(f"f {b} {a} {ring[a]} {ring[b]}")
    lines.append("v 0 -0.012 -0.020")
    for a, b in sorted(edges):
        lines.append(f"f {ring[b]} {ring[a]} {len(vertices)+len(ring)+1}")
    with target.open("x") as out:
        out.write("\n".join(lines)+"\n")


if __name__ == "__main__":
    cap(Path(sys.argv[1]), Path(sys.argv[2]))
