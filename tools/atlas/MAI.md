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
604,594 draft triangles including the backdrop.

The exporter uses ordinary glTF nodes sharing meshes. This saves storage
and leaves the native Pipe renderer unchanged. Procedural bark and studio
lighting are best viewed in Bob. The trunk and root flare form one closed loft. Branch joints still overlap and are
unsuitable for solid printing without remeshing.

Optional regression test with NumPy and SciPy, allowing 10 micrometres
between corresponding vertex sets after transforms and smoothing splits.

```sh
python tools/atlas/mai.py --view asset > asset.pipe
$B eval --scene --out raw.glb asset.pipe
python tools/atlas/check_plant.py raw.glb mai.glb
```

## Surface modeling

Run `python tools/atlas/test_surface.py` to check spline interpolation,
section spacing and winding. The loft uses 112 samples per ring and four
steps per span in full mode, 48 and two in draft. It assumes an ascending
trunk with horizontal sections and root pairs (azimuth in radians, fade
height in metres) above 0.2 m. The flare profile is tuned to this pot.
Surface relief and grit use a separate random stream to preserve the canopy.

## Botanical light and materials

The default studio uses a warm rear area light, side key and cool fill.
Petals combine procedural pigment with 9% transmission and subsurface
scattering tuned for 0.28 mm sheets. Bark and glaze use Bob's wear
variation. Dirt adds short-range crevice shading to the bark and floor.

```sh
python tools/atlas/mai.py --view flower --fast > fast.pipe
$B eval --preview --render fast.png fast.pipe
python -m unittest discover -s tools/atlas -p 'test_botanical.py'
```

Use --fast to disable petal transmission and scattering at full tessellation.
Draft already does this. Use the Pipe scene for the studio look. GLB viewers
need KHR_materials_transmission for transmission and do not reproduce Bob's
procedural pigment, wear, crevice shading or random-walk scattering.
