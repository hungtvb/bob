# Adaptive surface sampling

From tools/atlas with Python 3.9+ and Bob 0.1.8, run

```sh
B=../../dist/bob-linux-x86_64
python seam_demo.py 2 --tolerance .00025 > Adaptive.pipe
python check_adaptive.py
python concepts.py kestrel --tolerance .003 > car.pipe
$B eval --render car.png car.pipe
python concepts.py kestrel --asset --tolerance .003 > asset.pipe
$B eval --scene --out car.glb asset.pipe
```

Omit --tolerance for the existing uniform grids. Car tolerance overrides
draft resolution for the body and canopy only. Wheel detail still follows
--draft. Tolerances are positive distances in metres in these examples.

adaptive() starts at knot spans and bisects entire parameter strips.
It probes quarter points and midpoints along both axes and checks the
centre against both diagonals. Joined patches share v stations. A single
seam row is emitted. This avoids hanging nodes but can oversample an
entire strip for one local feature. The algorithm raises on refinement
limits. It is a sampled heuristic, with no global error guarantee.

check_adaptive.py compares 9 positions per cell against both triangle
splits using six-decimal rounded vertices on the G2 midsurface. It
excludes sheet thickness, shading, offsets and subsequent Boolean cuts.

The 0.25 mm study used 32 x 64 cells per patch. At 0.5 mm the v spacing
varied and each patch used 32 x 46 cells. Two render runs per mode at
1100 x 620 and 16 samples averaged 6.46 s uniform and 6.20 s adaptive
(BVH, trace and denoise). Runtime varied between runs. Mesh reduction
depends on curvature and does not imply a proportional render speedup.
