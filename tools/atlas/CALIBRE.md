# Meridian 04

Kinetic wristwatch study. Run from this folder with Bob 0.1.8 on PATH
and Python 3.9+. NumPy is only needed for the GLB clearance check.

```sh
python calibre.py --view hero > hero.pipe
bob eval --render hero.png hero.pipe
python calibre.py --view asset > asset.pipe
bob eval --scene --out raw.glb asset.pipe
python calibre_glb.py raw.glb Meridian-04.glb
python test_calibre.py
python check_calibre.py Meridian-04.glb
```

Use --view macro and --time in seconds to render movement frames.
Geometry uses centimetres internally. The animated GLB root converts
to metres. The case is 42.52 mm across without its crown.

The train uses 44, 32, 40 and 24 teeth on a 0.29 mm module. Absolute
shaft speed is inversely proportional to tooth count. The first wheel
is driven at 30 degrees per second. Each subsequent wheel reverses.
For the 12-second demonstration, eight rotation tracks are sampled at
60 Hz. A player looping the clip will reset to the start.

check_calibre.py extracts projected tooth segments from the triangles
of the four GLB rims and evaluates adjacent pairs at every keyframe.
It measures nearest flank separation for the nominal phases under no
load. This is a sampled intersection check, not a manufacturing tolerance
or a continuous contact simulation. The hands and oscillator are driven
independently. The hairspring is static. The barrel, escapement, bearing
loads, strap clasp and crystal are outside this exterior study.
