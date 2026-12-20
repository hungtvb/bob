# Fitting two rational surfaces

Use Python 3.9+ and Bob 0.1.8 from tools/atlas. Select 0, 1 or 2.

```sh
python seam_demo.py 2 > demo.pipe
../../dist/bob-linux-x86_64 eval --render demo.png demo.pipe
python test_continuity.py
```

Call join(left, right, order=2, speed=1) to return a new right patch.
The last u edge of left and first u edge of right must be clamped and
have the same v knots, degree and orientation. The first order+1 rows
of right are replaced. The opposite edge remains fixed. Degree and
available control rows must support the requested order.

The fit matches homogeneous boundary curves and, according to order,
their first and second transverse derivatives scaled by speed and
speed squared. Positive weights allow projection to Euclidean space.
This gives G0, G1 or G2 at regular points with the required derivatives
along the seam. Singularities, folds and collisions are not detected.
Nonpositive weights after fitting are rejected.

joined_sheet(left,right,64,64,.024) samples both patches and emits one
Bob sheet with a single seam row. The rendered triangles approximate
the continuous surface. The demo reports maximum gap, tangent angle
and signed curvature jump for 41 planar cross sections of the analytic
example via one-sided finite differences. This diagnostic assumes
constant y along each section and is specific to the example.
