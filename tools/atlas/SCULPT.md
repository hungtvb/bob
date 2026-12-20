# Sculpt S0.1

Python 3 and NumPy. Sculpt accepts a finite XYZ array and a rectangular
index array of polygons with consistent winding. One subdivision call
returns a new Catmull-Clark mesh. Use manifold input and subdivide before
applying masks and keys. This is not a live multiresolution stack.

```python
from sculpt import Sculpt
s = Sculpt(vertices, quads).subdivide()
s.stroke('mask', (0,0,0), .02, 1)
s.stroke('grab', (.04,0,0), .03, (.003,0,0), mirror=True)
s.save('Wide').mix(Wide=.5)
```

Distances use mesh units. Grab takes a vector. Inflate and crease take
signed distances. Smooth, mask and pinch use strengths in [0,1]. Mask
accumulates protection. Reset it with s.mask.fill(0). Brushes use a
Euclidean sphere and can affect nearby disconnected surfaces. Symmetry
reflects the stroke across X=0. Saved keys store absolute positions and
mix as deltas relative to Basis. No inversion or collision guard.

Run from the unpacked demo folder containing head.npz.

```sh
python test_sculpt.py
python sculpt_demo.py
bob eval --render Relief.png Relief.pipe
blender -b -P portrait_render.py
```

The accompanying demo archive supplies the cropped CC0 MakeHuman cage,
not tracked in git. Source assets are base.obj, asian-male-young.target
(0.68), caucasian-male-young.target (0.32) and
universal-male-young-maxmuscle-averageweight.target (0.45). Credit to
MakeHuman, Data Collection AB, Joel Palmius, Jonas Hauquier and Manuel
Bastioni. The head study uses metres. Blender 4.3 Cycles handles display,
eye spheres, pedestal and GLB export. Bob 0.1.8 renders the sheet example.
Both deformations are computed in sculpt.py. The neck is open at its base.
