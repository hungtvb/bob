# Bob X · Yellow mai

Use Python 3.9+ and Bob 0.1.8 from the repository root.

```sh
B=dist/bob-linux-x86_64
python tools/atlas/mai.py --draft > draft.pipe
$B eval --preview --render draft.png draft.pipe
python tools/atlas/mai.py --view flower > flower.pipe
$B eval --render flower.png flower.pipe
python tools/atlas/plant_glb.py "$B" mai.glb
python bench/check_glb.py mai.glb
```

Views are tree (default), flower, root and asset (no studio). Pass the same
--seed to both generators for matching geometry. Draft keeps all placements,
reduces petal tessellation and omits filaments and anthers. Seed 71 has
591,760 draft triangles and 1,315,982 full triangles with the backdrop.

The exporter uses ordinary glTF nodes sharing meshes. This saves storage
and leaves the native Pipe renderer unchanged. Procedural bark and studio
lighting are best viewed in Bob. Branch and root joints overlap and are
unsuitable for solid printing without remeshing.

Optional regression test with NumPy and SciPy, allowing 10 micrometres
between corresponding vertex sets after transforms and smoothing splits.

```sh
python tools/atlas/mai.py --view asset > asset.pipe
$B eval --scene --out raw.glb asset.pipe
python tools/atlas/check_plant.py raw.glb mai.glb
```
