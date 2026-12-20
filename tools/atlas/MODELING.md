# Atlas GT exterior study

From the repo root with Python 3.9+ and Bob 0.1.8, run

```sh
B=dist/bob-linux-x86_64
python tools/atlas/coupe.py > studio.pipe
$B eval --render studio.png studio.pipe
python tools/atlas/coupe.py --asset > car.pipe
$B eval --scene --out car.glb car.pipe
python bench/check_glb.py car.glb
python -m unittest discover -s tools/atlas -p test_modeling.py
```

Use --draft for fewer stations and mirror subdivisions. Use --hard to
compare the same fenders without blending. The polynomial maximum blends
solid regions below two height functions within a vertical distance in
metres. It cannot combine arbitrary meshes or overhangs. The warp shifts
the nose and tail corners before native Bob wheel cuts. Keep stations
ordered and the warp free of folds. Bob supplies bevel and subsurf.

The concept uses an opaque canopy, separate trim and static wheels.
Individual solids can overlap. This is an exterior visualization only.
