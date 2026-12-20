# Sculpt S0.2 · Mesh input

The branch adds an experimental CLI flag in src/cli.rt. The CLI reads
one OBJ or STL with the inspect loader and binds a copy as _input before
each frame. File reads stay outside Bob-Pipe. This loader welds positions,
ignores UVs and supplied normals and does not load material libraries.
Use trusted geometry. Inspect boundaries and winding before rendering.
The new flag requires rebuilding Bob. The 0.1.8 binary lacks it.

Run from the repository root after building with Bazel and Rattle.

```sh
sh tools/atlas/test_native_input.sh bazel-bin/bob
bazel-bin/bob eval --mesh Portrait.obj --render direct.png native.pipe
```

Build and smoke test are pending. Bazel failed to load registry dependencies
with a TLS certificate error. No bootstrapped Rattle binary was available.

## Working demo on stock 0.1.8

Run these commands inside the unpacked demo with Python 3, NumPy and bob
on PATH. No Blender dependency.

```sh
python sculpt_demo.py
python mesh_portrait.py portrait.npz --obj Portrait.obj > native.pipe
bob inspect Portrait.obj
python mesh_portrait.py portrait.npz --compat > compat.pipe
bob eval --render Bob-Portrait.png compat.pipe
python portrait_glb.py portrait.npz Sculpt-Head.glb
```

The OBJ preserves the original head quads and open neck. The GLB preserves
the vertices and two morph targets, triangulates quads and contains only
the head. Eyes and pedestal belong to the Pipe scene. The compatibility
loft uses 270 horizontal slices with 280 radial samples each. It closes
cavities and loses undercuts at the ears, mouth and eyes. It does not
demonstrate native mesh loading.

Use stroke(...,surface=True) to restrict a brush to connected vertices
by shortest path along current mesh edges from the nearest vertex.
This approximation depends on edge direction and rebuilds distances
per stroke. The default remains Euclidean.
