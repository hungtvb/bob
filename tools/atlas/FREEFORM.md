# Atlas freeform surfaces

Run from tools/atlas with Python 3.9+ and Bob 0.1.8. Replace sora with
kestrel for the angular design. Use --draft to reduce tessellation.

```sh
B=../../dist/bob-linux-x86_64
python concepts.py sora > studio.pipe
$B eval --render sora.png studio.pipe
python concepts.py sora --asset > model.pipe
$B eval --scene --out sora.glb model.pipe
python test_freeform.py
```

Curve and Patch accept XYZ controls or XYZW with a positive weight.
Parameters are normalized to [0,1]. Knot vectors default to uniform
clamped splines. Four controls of degree three give a cubic Bézier curve.
Rows are indexed by u, points in each row by v. For example, a quarter
cylinder independent of either vehicle design can be generated as follows.

```python
from freeform import Patch
from math import sqrt

net = [[(1,0,z), (1,1,z,sqrt(.5)), (0,1,z)] for z in (0,2)]
surface = Patch(net, degree=(1,2))
print('panel = ' + surface.sheet(8,32,.01))
```

The two body designs supply independent control nets. Body sections
are mirrored and closed with Bob lofts. Glass, trim, wheel hardware
and body panels are separate static parts. Wheel cuts use Bob booleans.
The examples focus on front three-quarter views, with opaque glass and
no cabin interior. The output is tessellated. There is no automatic
patch stitching, trimming or self-intersection repair.
