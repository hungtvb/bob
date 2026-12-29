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

## Reproducing the native build

Use Linux x86-64, Git, rustup and Bazel 9.3.1. Allow 32 GiB RAM for a
fresh bootstrap. The wrapper pins Rattle to
`3237c1496bb7566637d2bacf51c67d8c984d4e56` and installs Rust nightly
2026-08-15 with the musl target. Use a dedicated checkout. Upstream
bootstrap clears stage directories, so the wrapper stops if they exist.
After a failed attempt, preserve the old checkout and retry in a fresh one.

```sh
bash tools/atlas/build_native.sh bootstrap
```

With a trusted matching compiler at third_party/rattle/rattle/build/rattle,
use `bash tools/atlas/build_native.sh build` to skip bootstrap and run the
build and smoke test. Set PORTRAIT_DIR to the directory containing
Portrait.obj and native.pipe to also render direct.png.

With the Rattle sources present, `bash tools/atlas/build_native.sh resolve`
only analyzes //:bob. Set BAZEL for a custom executable. If SSL_CERT_FILE
is set, install keytool and provide a trusted PEM bundle. The wrapper
copies JAVA_CACERTS (default /etc/ssl/certs/java/cacerts) into a temporary
store and adds those certificates for this Bazel invocation.

On 2026-12-20 dependency analysis passed. Rust compilation of antt-refiner
ended with SIGKILL, cause unconfirmed. The host had 9.7 GiB RAM without
swap. The [stage 0 notes](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/reference/stage0/README.md)
estimate 17 GB for std name resolution even with lower JOB_MEMORY.
The [Actions build](https://github.com/hungtvb/bob/actions/runs/50611959227) and native smoke test succeeded. The compiler was reused locally on 2026-12-23. On 2026-12-29 the [native portrait check](../../bench/atlas/MOTION-SURFACE.md) passed for 104,592 triangle corners at 63 degrees.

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
