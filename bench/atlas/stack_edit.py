"""Measure fresh CLI evaluations for 20 angle edits on the bottle demo (Linux)."""
import re
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

here = Path(__file__).resolve().parent
demo = (here / "modifier_demo.pipe").read_text()
direct = re.sub(r"^_(turn|height|finish|recipe|reverse) = .*\n", "", demo, flags=re.M)
direct = direct.replace('stack(_recipe,disable=["turn","height"])', 'smooth(68)')
direct = direct.replace('stack(_recipe)', 'deform("twist",axis=z,angle=95,subdivs=5) | scale(1,1,1.12) | smooth(68)')
direct = direct.replace('stack(_recipe,disable=["height"],replace=[_reverse])',
                        'deform("twist",axis=z,angle=-125,subdivs=5) | smooth(68)')
assert "stack(" not in direct and direct.count("angle=95") == demo.count("angle=95") == 1


def main(baseline, current):
    samples = {"direct": [], "stack": []}
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        rss = root / "rss"
        subprocess.run(["cc", "-O2", here / "rss.c", "-o", rss], check=True)
        src = root / "scene.pipe"
        for name, code, binary in [("direct", direct, baseline), ("stack", demo, current)]:
            src.write_text(code)
            subprocess.run([binary, "eval", "--quiet", "--scene", "--out", root / (name + ".glb"), src], check=True)
        if (root / "direct.glb").read_bytes() != (root / "stack.glb").read_bytes():
            raise ValueError("GLB mismatch")
        pairs = [("direct", direct), ("stack", demo)]
        for i in range(-1, 20):
            for name, code in pairs[::(-1 if i % 2 else 1)]:
                src.write_text(code.replace("angle=95", f"angle={85+i}"))
                start = time.perf_counter_ns()
                run = subprocess.run([rss, current, "eval", "--quiet", src], check=True, capture_output=True)
                ms = (time.perf_counter_ns() - start) / 1e6
                if i >= 0:
                    samples[name].append((ms, int(re.search(rb"peak_kib=(\d+)", run.stderr)[1])))
    for name, rows in samples.items():
        ms, kib = map(statistics.median, zip(*rows))
        print(f"{name}: {ms:.3f} ms, {kib} KiB")


if __name__ == "__main__":
    main(*sys.argv[1:])
