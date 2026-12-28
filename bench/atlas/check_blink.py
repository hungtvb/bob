"""Check native two-grid sheets and the Bob-Pipe blink clock."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

from blink import KEYS, read


def check(exe, root, head=None):
    src = root / "test.pipe"
    top = "[[(0,0,1),(1,0,1)],[(0,1,1),(1,1,1)]]"
    base = "[[(0,0,0),(1,0,0)],[(0,1,0),(1,1,0)]]"
    for opts in [f"back={base}", "t=.1"]:
        src.write_text(f"a=sheet({top},{opts})\n")
        part = json.loads(subprocess.check_output([exe, "eval", "--full", src]))["parts"]["a"]
        assert part["watertight"] and part["verts"] == 8 and part["faces"] == 6
        assert abs(part["volume"] - (1 if opts.startswith("back") else .1)) < 1e-8
    for opts in [f"back={top}", f"back={base},t=.1", f"back={base},wrap_u=true",
                 "back=1", "back=[]", "back=[[(0,0,0)],[(0,1,0)]]"]:
        src.write_text(f"a=sheet({top},{opts})\n")
        result = subprocess.run([exe, "eval", src], capture_output=True)
        assert result.returncode and b"sheet" in result.stderr
    print("native sheets OK")
    if head is None:
        return
    template = Path(__file__).with_name("blink.pipe").read_text()
    out = root / "clock.glb"
    frames, weights = zip(*KEYS)
    for frame in [0, 36, 38, 39, 40, 42, 44, 46, 51, 55, 109, 113, 114, 116, 123, 127, 155]:
        src.write_text(template.replace("_phase = frame*60/fps", f"_phase = {frame}"))
        subprocess.run([exe, "eval", "--quiet", "--mesh", head, "--scene", "--out", out, src], check=True)
        _, _, geom = read(out)
        # At u=0 the outer rim has radius factor 1.068.
        for lid, offset in [("upper", .314), ("lower", -.085)]:
            rim = geom[lid]["POSITION"][23*204+192:23*204+198]
            mid = rim[np.abs(rim[:, 0]-.02931) < 1e-7]
            angle = -.122 + (1-np.interp(frame, frames, weights)/4)*offset
            expected = .1676 + .0155*1.068*np.sin(angle)
            assert abs(mid[mid[:, 2].argmax(), 1]-expected) < 1e-7
    print("native eyelid poses match animation timing")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        check(sys.argv[1], Path(tmp), *sys.argv[2:])
