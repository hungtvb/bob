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

## Hard surface details

Use --view hero (default, 32 samples), --view wheel or --view nose (16
samples each). All three use the same exterior. The GLB export omits the
studio. The generator uses stock Bob 0.1.8 and Python 3.9+.

```sh
python tools/atlas/coupe.py --view wheel > wheel.pipe
$B eval --render wheel.png wheel.pipe
python -m unittest discover -s tools/atlas -p 'test_*.py'
```

The full rotor has three rows of 24 through holes. Draft replaces them
with a plain annulus. One Pipe helper defines all four rotors. Calipers
are separate from the discs and have a slot for the rotor. No suspension,
rig or mechanical tolerance certification is included. Door outlines
follow the side profile as dark tubes. The doors are fixed.
The lamps use emissive cores inside bezels with an accent strip. The studio
adds a fourth area light to pick up the side panels and machined faces.

## Hypercar API

From tools/atlas or with that directory on PYTHONPATH, run

```python
from hypercar import Hypercar

car = Hypercar(length=4.6, width=2.05, style="aggressive",
               paint="ocean", detail="fast")
car.write("Atlas-Ocean.pipe")
car.write("Ocean-asset.pipe", "asset")
```

Render and export with Bob 0.1.8 on PATH.

```sh
bob eval --render Atlas-Ocean.png Atlas-Ocean.pipe
bob eval --scene --out Atlas-Ocean.glb Ocean-asset.pipe
```

Nominal shell dimensions in metres are length 4.25–4.8 and width
1.94–2.15. Mirrors, trim, flares and aero parts may extend beyond them.
Wheel centres and arch cuts follow the shell, preserving tyre diameter.
Choose gt or aggressive, and ember, ocean or frost. Views are hero, nose,
wheel and asset. The Python API defaults to fast (14 samples). The CLI
retains cinematic (32 hero, 16 close-up). Draft simplifies geometry and
uses 8 samples. Fast trades sample count for time and can show more noise
in reflections. Use --detail fast on the CLI to match the API.
