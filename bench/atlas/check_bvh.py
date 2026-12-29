"""Compare sparse, tied and degenerate BVH partitions before and after P3.14."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

from measure import measure


def cases():
    yield "coincident", [(0, 0, 0)] * 33
    yield "one-axis", [((i - 6) / 6, 0, 0) for i in range(13)]
    yield "sparse", [(x + i / 500, 0, i / 500) for x in (-1, 0, 1) for i in range(7)]
    yield "symmetric", [(x / 3, y / 3, z / 3) for x in range(-2, 3)
                        for y in range(-2, 3) for z in range(-2, 3)]
    yield "nearly-flat", [(i / 8, i * 1e-14, 0) for i in range(-7, 8)]


def check(base, candidate):
    with TemporaryDirectory() as tmp:
        scene = Path(tmp) / "test.pipe"
        image = scene.with_suffix(".png")
        for label, points in cases():
            for shared in ("false", "true"):
                scene.write_text('_piece = box(.22,.19,.21) | mat(color=(.94,.31,.04))\n'
                                 f'inst(_piece, at={points}, shared={shared})\n'
                                 'camera((1.6,-3,2),(0,0,0),fov=49)\n')
                rows = [measure([exe, "eval", "--render", image, "--size", "128",
                                 "--spp", "3", scene], image) for exe in (base, candidate)]
                expected = len(points) if shared == "true" else 0
                if any(r.get("instances", 0) != expected for r in rows):
                    raise RuntimeError(f"{label}: unexpected instance mode")
                if rows[0]["sha256"] != rows[1]["sha256"]:
                    raise RuntimeError(f"{label}: image changed with shared={shared}")
                print(label, shared, "OK")


if __name__ == "__main__":
    check(*sys.argv[1:])
