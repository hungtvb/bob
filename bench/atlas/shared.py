"""Compare native instancing with the expanded P2.1 reference on Linux."""
import argparse
import json
from pathlib import Path
from measure import measure, summary


def grove(n):
    text = Path(__file__).with_name("grove.pipe").read_text()
    if n == 4096:
        text = text.replace("32", "64").replace("1024", "4096")
        text = text.replace("(3.4,-5,8),(3.4,2,0)", "(6.8,-10,16),(6.8,4,0)")
    return text


def compare(base, candidate, folder, name, scene, runs, expected, size=128):
    rows = {"base": [], "candidate": []}
    for i in range(runs + 1):
        for key in list(rows)[::1 if i % 2 else -1]:
            source = folder / f"{name}-{key}.pipe"
            image = source.with_suffix(".png")
            shared = key == "candidate"
            source.write_text(scene.replace("inst(_leaf,", "inst(_leaf,shared=true,") if shared else scene)
            row = measure([candidate if shared else base, "eval", "--size", str(size),
                           "--spp", "3", "--render", image, source], image)
            if row.get("instances", 0) != (expected if shared else 0):
                raise RuntimeError((name, key, row))
            rows[key].append(row)
        x, y = rows["base"][-1], rows["candidate"][-1]
        if x["sha256"] != y["sha256"] or x["tris"] != y["tris"] * max(expected, 1):
            raise RuntimeError((name, i, x, y))
    return {k: dict(median=summary(v[1:]), runs=v[1:]) for k, v in rows.items()}


def main():
    p = argparse.ArgumentParser()
    for name in ("base", "candidate", "folder"):
        p.add_argument(name, type=Path)
    p.add_argument("--runs", type=int, default=20)
    a = p.parse_args()
    if a.runs < 1:
        p.error("positive run count required")
    folder = a.folder.resolve()
    folder.mkdir(parents=True)
    result = {}
    for n in (1024, 4096):
        name = f"grove-{n}"
        pair = compare(a.base.resolve(), a.candidate.resolve(), folder, name, grove(n), a.runs, n)
        result[name] = pair
        print(name, [v["median"] for v in pair.values()], flush=True)
        (folder / "metrics.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
