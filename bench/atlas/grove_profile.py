"""Compare three Linux Bob builds with balanced Grove render order."""
import argparse
import itertools
import json
from pathlib import Path
import tempfile

from measure import measure, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executables", type=Path, nargs=3, metavar="BOB")
    parser.add_argument("--cycles", type=int, default=7,
                        help="each cycle runs all six permutations once")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.cycles < 1:
        parser.error("expected at least one cycle")
    builds = [p.resolve() for p in args.executables]
    scene = Path(__file__).with_name("grove.pipe").resolve()
    samples = [[] for _ in builds]
    orders = list(itertools.permutations(range(3)))
    reference = None
    with tempfile.TemporaryDirectory() as tmp:
        image = Path(tmp) / "grove.png"
        for iteration, order in enumerate([orders[0]] + orders * args.cycles):
            for i in order:
                row = measure([builds[i], "eval", "--size", "128", "--spp", "3",
                               "--render", image, scene], image, cwd=tmp)
                if not {"geom", "tree", "trace", "denoise"} <= row.keys():
                    raise RuntimeError(f"missing render stages for {builds[i]}")
                if row.get("instances") or row["tris"] != 270336 or row["spp"] != 3:
                    raise RuntimeError(f"unexpected Grove workload: {row}")
                identity = (row["sha256"], row["resolution"], row["threads"])
                if reference is None:
                    reference = identity
                if identity != reference:
                    raise RuntimeError(f"image or configuration mismatch at {iteration}, {builds[i]}")
                if iteration:
                    samples[i].append(row)
    report = []
    for build, rows in zip(builds, samples):
        median = summary(rows)
        print(build, len(rows), median)
        report.append(dict(binary=str(build), median=median, samples=rows))
    args.out.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
