# Bob X · Smooth union S0.3 (experimental)

Build the native branch first. The original 0.1.8 binary does not include this operator.

```sh
python3 tools/atlas/check_smooth_add.py bazel-bin/bob
bazel-bin/bob eval --scene --out comparison.glb --render comparison.png tools/atlas/smooth_add.pipe
```

Use `a | smooth_add(b,radius=.55,res=48)` on two closed solids. Radius is in scene units and controls the blend width. It does not specify an exact circular fillet. Zero delegates to the standard union. Optional `at=` places the tool. Output uses the base material. Resolution is an integer from 16 to 96 along the padded longest span.

The operator samples signed distances from triangles with bounding-box and plane rejection. RayGrid supplies the sign. It subtracts max(0, radius − |a − b|)² / (4 × radius) from the smaller signed distance. Surface nets place one vertex per mixed cell and connect four neighboring cells across each crossing. A gap greater than half the radius on any bounding-box axis skips resampling. Unresolved open output is rejected.

## Limits

The entire combined domain is resampled for nearby shapes. Fine details can vanish, disconnected pieces can merge and even a closed output can have the wrong topology. Check the silhouette and component count. Keep several cells across the smallest feature. Existing UVs and per-part materials are not transferred. Use ordinary add for sharp machining edges. No automatic cache or animation reuse yet.

## Measurement · 2026-12-23

Five independent CLI calls per case with the two spheres from smooth_add.pipe, one operation at the origin. Median eval time reported by the optimized Bazel binary, excluding image rendering and export.

| Operation | ms | Faces | Volume |
|---|---:|---:|---:|
| add | 2.851 | 1006 | 5.885 |
| smooth_add radius .55 res 32 | 86.95 | 2496 | 6.060 |
| smooth_add radius .55 res 48 | 240 | 5604 | 6.096 |

All three reported one closed component of genus zero. No renderer speedup is claimed. The next optimization is to restrict field evaluation to the junction and reuse unchanged geometry. The release-style build skips proofs.
