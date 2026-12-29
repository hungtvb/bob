"""Regression cases for native shared batches and automatic fallback."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from shared import compare


def cases():
    mesh = '_leaf = sphere(.15,12) | mat(color=(.2,.65,.12))\n'
    batch = 'inst(_leaf,name="bud",at=[(-.5,0,.3),(0,.1,.4),(.4,.1,.25),(.2,-.3,.2),(.1,.5,.55)]'
    cam = 'camera((1,-2,1.6),(0,0,.3),fov=47)\n'
    for key, args, tail, count in [
        ("translation", "", "", 5),
        ("anisotropic", ",rot=(19,4,35),scale=(1.35,.68,.49)", "", 5),
        ("overlap", ",scale=2", "", 5),
        ("variable", ",scale=[(1+i*.1,1,1) for i in range(5)]", "", 5),
        ("vary-angle", ",rot=[(0,0,i*15) for i in range(5)]", "", 5),
        ("replace", "", "bud_1 = box(.3,.3,.3)\n", 0),
        ("delete", "", 'del("bud_2")\n', 0),
        ("mixed", "", "pillar = cyl(.1,.8)\n", 0),
    ]:
        yield key, mesh + batch + args + ")\n" + tail + cam, count
    for kind in ("glass", "neon"):
        yield kind, f'_leaf = sphere(.15,12) | mat("{kind}")\n' + batch + ")\n" + cam, 5 if kind == "glass" else 0


if __name__ == "__main__":
    base, candidate = [Path(arg).resolve() for arg in sys.argv[1:]]
    with TemporaryDirectory() as folder:
        for name, text, count in cases():
            compare(base, candidate, Path(folder), name, text, 1, count, size=96)
            print(name, "OK")
