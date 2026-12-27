import * as T from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { GLTFExporter } from "three/addons/exporters/GLTFExporter.js";
import { writeFileSync } from "node:fs";
globalThis.FileReader = class {
  readAsArrayBuffer(blob) {
    blob.arrayBuffer().then((b) => {
      this.result = b;
      this.onloadend();
    });
  }
};
const pi = Math.PI,
  tau = 2 * pi,
  rad = (d) => (d * pi) / 180,
  V = (...a) => new T.Vector3(...a);
const Y = 0xffb313,
  H = 0xffcf39,
  O = 0xde7510,
  D = 0x26323b,
  K = 0x151e26,
  S = 0x596874,
  A = 0xb1c0c5,
  W = 0xfff4d8,
  R = 0xe84a30,
  G = 0x38617a,
  B = 0x77b3c6;
const kinds = {
  paint: [0.17, 0.46],
  metal: [0.68, 0.38],
  rubber: [0, 0.89],
  glass: [0.32, 0.19],
  leaf: [0, 0.88],
};
let root, lines, clips, rigs;
function node(p, name, x = 0, y = 0, z = 0) {
  const g = new T.Group();
  g.name = name;
  g.position.set(x, y, z);
  p?.add(g);
  return g;
}
function begin(name) {
  root = node(null, name);
  lines = new Map();
  clips = [];
  rigs = [];
  root.userData = { forward: "+X", up: "+Y", unit: "m" };
  return root;
}
function part(p, geo, c, x, y, z, rot, kind) {
  kind ??=
    c === G || c === B
      ? "glass"
      : c === K
        ? "rubber"
        : [D, S, A].includes(c)
          ? "metal"
          : "paint";
  let bins = lines.get(p);
  if (!bins) lines.set(p, (bins = new Map()));
  let bin = bins.get(kind);
  if (!bin)
    bins.set(kind, (bin = { v: [], n: [], c: [], i: [], map: new Map() }));
  if (rot)
    geo.applyQuaternion(
      rot.isQuaternion
        ? rot
        : new T.Quaternion().setFromEuler(new T.Euler(...rot)),
    );
  geo.translate(x, y, z);
  const color = new T.Color(c).toArray().map((v) => Math.round(v * 255)),
    pos = geo.attributes.position,
    n = geo.attributes.normal,
    ids = [];
  for (let k = 0; k < pos.count; k++) {
    let xyz = [pos.getX(k), pos.getY(k), pos.getZ(k)].map(
      (v) => Math.round(v * 1e5) / 1e5,
    );
    let nn = [n.getX(k), n.getY(k), n.getZ(k)].map((v) => Math.round(v * 127));
    let hash = [...xyz, ...nn, ...color].join(",");
    if (!bin.map.has(hash)) {
      bin.map.set(hash, bin.v.length / 3);
      bin.v.push(...xyz);
      bin.n.push(...nn);
      bin.c.push(...color, 255);
    }
    ids.push(bin.map.get(hash));
  }
  const arr = geo.index?.array ?? Array.from(ids.keys());
  for (let i = 0; i < arr.length; i += 3) {
    let a = ids[arr[i]],
      b = ids[arr[i + 1]],
      d = ids[arr[i + 2]];
    if (a !== b && b !== d && a !== d) bin.i.push(a, b, d);
  }
  geo.dispose();
}
function box(p, c, x, y, z, w, h, d, r = 0, rot = null, k) {
  part(
    p,
    r ? new RoundedBoxGeometry(w, h, d, 1, r) : new T.BoxGeometry(w, h, d),
    c,
    x,
    y,
    z,
    rot,
    k,
  );
}
function cyl(p, c, x, y, z, r, h, axis = "z", seg = 20, k) {
  part(
    p,
    new T.CylinderGeometry(r, r, h, seg),
    c,
    x,
    y,
    z,
    axis === "z" ? [pi / 2, 0, 0] : axis === "x" ? [0, 0, pi / 2] : null,
    k,
  );
}
function poly(p, c, pts, z, d, b = 0.012, k) {
  let s = new T.Shape(pts.map((a) => new T.Vector2(...a)));
  part(
    p,
    new T.ExtrudeGeometry(s, {
      depth: d - 2 * b,
      bevelEnabled: b > 0,
      bevelSegments: 1,
      bevelSize: b,
      bevelThickness: b,
    }),
    c,
    0,
    0,
    z - d / 2 + b,
    null,
    k,
  );
}
function pipe(p, c, a, b, r = 0.025, k, seg = 8, top = r) {
  const v = V(...b).sub(V(...a)),
    mid = V(...a).addScaledVector(v, 0.5);
  part(
    p,
    new T.CylinderGeometry(top, r, v.length(), seg),
    c,
    ...mid.toArray(),
    new T.Quaternion().setFromUnitVectors(V(0, 1, 0), v.normalize()),
    k,
  );
}
function rail(p, c, pts, r = 0.023) {
  for (let i = 1; i < pts.length; i++) pipe(p, c, pts[i - 1], pts[i], r);
}
function pin(p, x, y, z, d, r = 0.13) {
  cyl(p, D, x, y, z, r, d);
  for (let s of [-1, 1]) {
    cyl(p, A, x, y, z + s * (d / 2 + 0.012), r * 0.68, 0.024, "z", 14);
    cyl(p, K, x, y, z + s * (d / 2 + 0.03), r * 0.32, 0.016, "z", 6);
  }
}
function bolts(p, x, y, z, r, n = 8, sz = 0.025) {
  for (let j = 0; j < n; j++)
    cyl(
      p,
      A,
      x + r * Math.cos((tau * j) / n),
      y + r * Math.sin((tau * j) / n),
      z,
      sz,
      0.025,
      "z",
      6,
    );
}
function hub(p, s, r, w) {
  let z = (s * w) / 2;
  for (let [f, off, h, col] of [
    [0.68, 0, 0.03, D],
    [0.58, 0.025, 0.045, Y],
    [0.43, 0.05, 0.055, O],
    [0.34, 0.065, 0.06, Y],
    [0.18, 0.095, 0.05, D],
  ])
    cyl(p, col, 0, 0, z + s * off, r * f, h, "z", 24);
  bolts(p, 0, 0, z + s * 0.102, r * 0.275, 8, r * 0.045);
}
function wheel(p, name, x, r, z, w) {
  let g = node(p, name, x, r, z),
    s = Math.sign(z);
  cyl(g, K, 0, 0, 0, r * 0.945, w, "z", 32);
  for (let t of [-1, 1]) {
    cyl(g, D, 0, 0, t * w * 0.456, r * 0.82, w * 0.15, "z", 28);
    cyl(g, K, 0, 0, t * w * 0.5, r * 0.77, w * 0.11, "z", 28);
    if (t === s) hub(g, t, r, w * 1.09);
  }
  for (let i = 0; i < 24; i++) {
    let a = (tau * i) / 24;
    for (let j of [-1, 1])
      box(
        g,
        0x263039,
        r * 0.957 * Math.cos(a),
        r * 0.957 * Math.sin(a),
        j * w * 0.25,
        0.077 * r,
        0.118 * r,
        w * 0.53,
        0,
        [j * 0.32, 0, a, "ZXY"],
        "rubber",
      );
  }
  // Trim the outside of each tread to the rolling circle.
  for (let { v } of lines.get(g).values())
    for (let i = 0; i < v.length; i += 3) {
      const d = Math.hypot(v[i], v[i + 1]);
      if (d > 0.98 * r) {
        v[i] *= r / d;
        v[i + 1] *= r / d;
      }
    }
  cyl(g, K, 0, 0, 0, r, w * 0.095, "z", 48);
  g.userData.radius = r;
  return g;
}
async function save(name) {
  const shared = new Map();
  for (let [g, bins] of lines)
    for (let [kind, b] of bins) {
      const geo = new T.BufferGeometry();
      geo.setAttribute("position", new T.Float32BufferAttribute(b.v, 3));
      geo.setAttribute(
        "normal",
        new T.Float32BufferAttribute(
          b.n.map((v) => v / 127),
          3,
        ),
      );
      geo.setAttribute("color", new T.Uint8BufferAttribute(b.c, 4, true));
      geo.normalizeNormals();
      geo.setIndex(b.i);
      let [metalness, roughness] = kinds[kind],
        m =
          shared.get(kind) ??
          new T.MeshStandardMaterial({
            metalness,
            roughness,
            vertexColors: true,
          });
      shared.set(kind, m);
      m.name = kind;
      let obj = new T.Mesh(geo, m);
      obj.name = g.name + "_" + kind;
      g.add(obj);
    }
  let data = await new GLTFExporter().parseAsync(root, {
    binary: true,
    trs: true,
    animations: clips,
  });
  writeFileSync("glb/" + name + ".glb", Buffer.from(data));
  console.log(name, data.byteLength);
}
function joint(p, name, x, y, z = 0) {
  return node(p, name, x, y, z);
}
function hydraulic(name, p, a, q, b, r = 0.085) {
  const tube = node(p, name + "_CYLINDER", ...a),
    rod = node(q, name + "_ROD", ...b);
  rigs.push({ tube, rod, r, lo: Infinity, hi: 0 });
}
function aim(g, target) {
  let v = g.parent.worldToLocal(target.getWorldPosition(V())).sub(g.position);
  g.rotation.z = Math.atan2(v.y, v.x);
  return v.length();
}
function animate(name, duration, pose, targets) {
  const tracks = [],
    times = [],
    keys = [...targets, ...rigs.flatMap((o) => [o.tube, o.rod])],
    data = keys.map(() => []);
  for (let i = 0; i <= duration * 24; i++) {
    let t = i / 24;
    times.push(t);
    pose(t);
    root.updateMatrixWorld(true);
    for (let o of rigs) {
      let d = aim(o.tube, o.rod);
      aim(o.rod, o.tube);
      o.lo = Math.min(o.lo, d);
      o.hi = Math.max(o.hi, d);
    }
    keys.forEach((g, j) => data[j].push(...g.quaternion.toArray()));
  }
  keys.forEach((g, j) =>
    tracks.push(
      new T.QuaternionKeyframeTrack(g.name + ".quaternion", times, data[j]),
    ),
  );
  for (let o of rigs) {
    let { tube, rod, r, lo, hi } = o;
    let len = lo * 0.83,
      reach = hi - len + r * 0.7;
    console.log(
      tube.name,
      lo.toFixed(2),
      hi.toFixed(2),
      "margin",
      (lo - reach).toFixed(2),
    );
    for (let [g, L, radius, col] of [
      [tube, len, r, D],
      [rod, reach, r * 0.62, A],
    ]) {
      cyl(g, col, L * 0.5, 0, 0, radius, L, "x", 12);
      cyl(g, Y, 0, 0, 0, r * 1.34, r * 2.1, "z", 14);
      pin(g, 0, 0, 0, r * 2.44, r * 0.72);
    }
    for (let f of [0.14, 0.92])
      cyl(tube, Y, len * f, 0, 0, r * 1.12, r * 0.68, "x", 12);
    tube.userData = { target: rod.name, length: len };
    rod.userData = { target: tube.name, length: reach };
  }
  pose(0);
  keys.forEach((g, j) => g.quaternion.fromArray(data[j]));
  clips.push(new T.AnimationClip(name, duration, tracks));
}
function curve(t, values) {
  let f = Math.min(t, values.length - 1),
    i = Math.floor(f),
    u = f - i;
  return rad(
    T.MathUtils.lerp(
      values[i],
      values[i + 1] ?? values[i],
      u * u * (3 - 2 * u),
    ),
  );
}
function roll(wheels) {
  let times = Array.from({ length: 17 }, (_, i) => i / 8);
  clips.push(
    new T.AnimationClip(
      "Roll_4m",
      2,
      wheels.map(
        (g) =>
          new T.QuaternionKeyframeTrack(
            g.name + ".quaternion",
            times,
            times.flatMap((t) =>
              new T.Quaternion()
                .setFromAxisAngle(V(0, 0, 1), (-2 * t) / g.userData.radius)
                .toArray(),
            ),
          ),
      ),
    ),
  );
}
function tracks(parent, width = 2.88, length = 4.38) {
  const frame = node(parent, "TRACK_BASE");
  box(frame, D, 0, 0.58, 0, 2.81, 0.42, width - 0.63, 0.085);
  cyl(frame, K, 0, 0.886, 0, 0.97, 0.17, "y", 36);
  cyl(frame, S, 0, 0.982, 0, 0.92, 0.08, "y", 36);
  for (let s of [-1, 1]) {
    const g = node(
      frame,
      "TRACK_" + (s < 0 ? "L" : "R"),
      0,
      0.455,
      s * (width / 2 - 0.326),
    );
    let h = length / 2 - 0.455;
    box(g, K, 0, 0, 0, h * 2, 0.816, 0.526, 0.09);
    for (let j of [-1, 1]) cyl(g, K, h * j, 0, 0, 0.407, 0.53, "z", 24);
    box(g, D, 0, 0, s * 0.25, h * 1.95, 0.39, 0.062, 0.08);
    for (let j = -4; j <= 4; j++) {
      let x = (j * h) / 4,
        y = Math.abs(j) === 4 ? 0 : -0.168,
        r = y === 0 ? 0.337 : 0.179;
      cyl(g, S, x, y, s * 0.272, r, 0.056, "z", 16);
      cyl(g, D, x, y, s * 0.3, r * 0.8, 0.04, "z", 16);
      cyl(g, y === 0 ? O : A, x, y, s * 0.325, r * 0.39, 0.033, "z", 10);
      if (!y) bolts(g, x, y, s * 0.328, 0.201, 8, 0.024);
    }
    const pad = (x, y, a, w) => {
      box(g, 0x343f49, x, y, 0, w, 0.077, 0.645, 0, [0, 0, a], "metal");
      box(
        g,
        S,
        x - 0.043 * Math.sin(a),
        y + 0.043 * Math.cos(a),
        0,
        0.045,
        0.022,
        0.65,
        0,
        [0, 0, a],
      );
    };
    for (let j of [-1, 1]) {
      let n = Math.round((h * 2) / 0.184);
      for (let i = 0; i < n; i++)
        pad(
          -h + ((i + 0.5) * 2 * h) / n,
          j * 0.401,
          j === 1 ? 0 : pi,
          ((2 * h) / n) * 0.945,
        );
      for (let i = 0; i < 8; i++) {
        let a = (pi * (i + 0.5)) / 8 + (j === 1 ? 0 : pi);
        pad(j * h + 0.401 * Math.sin(a), 0.401 * Math.cos(a), -a, 0.151);
      }
    }
    box(g, S, 0, -0.047, s * 0.326, 2.6, 0.107, 0.04);
    for (let i of [-1, 1])
      box(g, Y, i * 0.92, -0.046, s * 0.35, 0.26, 0.063, 0.014);
  }
  return frame;
}
function cab(p, x, y, z, w, h, d) {
  const g = node(p, p === root ? "CAB" : p.name + "_CABIN", x, y, z);
  const a = w / 2,
    b = d / 2;
  box(g, Y, 0, 0.136 * h, 0, w, h * 0.272, d, 0.06);
  box(g, D, 0, 0.29 * h, 0, w + 0.025, 0.07, d + 0.02, 0.02);
  poly(
    g,
    G,
    [
      [-a + 0.045, h * 0.28],
      [a - 0.032, h * 0.28],
      [a - 0.158, h - 0.1],
      [-a + 0.045, h - 0.1],
    ],
    0,
    d - 0.068,
    0.013,
  );
  box(g, K, -0.046, h - 0.082, 0, w + 0.045, 0.114, d + 0.085, 0.041);
  box(g, Y, -0.046, h - 0.011, 0, w + 0.088, 0.076, d + 0.127, 0.032);
  for (let s of [-1, 1]) {
    let t = s * b;
    rail(
      g,
      K,
      [
        [a - 0.008, h * 0.28, t],
        [a - 0.132, h - 0.086, t],
        [-a + 0.018, h - 0.086, t],
        [-a + 0.018, h * 0.26, t],
        [a - 0.008, h * 0.26, t],
      ],
      0.044,
    );
    box(g, D, -w * 0.188, h * 0.62, t, 0.059, h * 0.674, 0.064);
    box(g, K, -w * 0.09, h * 0.304, t, 0.145, 0.033, 0.051);
    box(g, A, -w * 0.09, h * 0.305, t + s * 0.032, 0.112, 0.02, 0.013);
    rail(
      g,
      A,
      [
        [a - 0.107, 0.15, t],
        [a - 0.096, 0.15, t + s * 0.092],
        [a - 0.105, h * 0.58, t + s * 0.092],
        [a - 0.112, h * 0.58, t],
      ],
      0.017,
    );
    box(g, O, 0, h * 0.12, t, w * 0.78, 0.045, 0.013);
    box(g, W, a - 0.004, h - 0.077, t * 0.73, 0.088, 0.078, 0.133, 0.01);
  }
  box(g, K, a - 0.082, h * 0.624, 0, 0.052, h * 0.668, 0.047, 0, [0, 0, 0.105]);
  rail(
    g,
    D,
    [
      [a + 0.03, h * 0.28, -b * 0.53],
      [a - 0.035, h * 0.6, b * 0.26],
    ],
    0.014,
  );
  box(
    g,
    D,
    a - 0.04,
    h * 0.62,
    b * 0.26,
    0.024,
    0.046,
    d * 0.53,
    0,
    [0.11, 0, 0],
  );
  return g;
}
function stack(p, x, y, z, h, side = false) {
  cyl(p, D, x, y + h * 0.27, z, 0.094, h * 0.54, "y", 14);
  pipe(p, K, [x, y, z], [x, y + h, z], 0.059);
  pipe(
    p,
    K,
    [x, y + h, z],
    [side ? x : x - 0.155, y + h + 0.063, side ? z + 0.155 : z],
    0.059,
  );
  for (let i of [0.12, 0.46]) cyl(p, S, x, y + i * h, z, 0.102, 0.037, "y", 12);
}
function steps(p, x, y, z, s, n, w = 0.5) {
  for (let i = 0; i < n; i++) {
    box(p, D, x, y + i * 0.235, z, w, 0.064, 0.22, 0.014);
    box(p, A, x, y + i * 0.235, z + s * 0.109, w, 0.035, 0.016);
  }
  for (let j of [-1, 1])
    box(
      p,
      K,
      x + j * w * 0.42,
      y + (0.235 * (n - 1)) / 2,
      z - s * 0.087,
      0.045,
      0.235 * n,
      0.039,
    );
}
function grille(p, x, y, z, w, h, n, side = 1) {
  box(p, K, x, y, z, w, h, 0.032, 0.014);
  for (let i = 0; i < n; i++)
    box(
      p,
      S,
      x,
      y + ((i - (n - 1) / 2) * h) / (n + 1),
      z + side * 0.021,
      w * 0.92,
      0.018,
      0.028,
    );
}
function beacon(p, x, y, z) {
  cyl(p, K, x, y, z, 0.081, 0.06, "y", 12);
  cyl(p, 0xff6312, x, y + 0.078, z, 0.064, 0.115, "y", 12);
}
async function excavator() {
  begin("EXCAVATOR_ROOT");
  tracks(root);
  let u = joint(root, "UPPER_BODY", 0, 1.026);
  box(u, D, -0.323, 0.141, 0, 3.88, 0.272, 2.74, 0.095);
  box(u, Y, -0.395, 0.326, 0, 3.8, 0.178, 2.754, 0.047);
  box(u, Y, -1.521, 0.705, 0, 1.56, 0.987, 2.79, 0.18);
  box(u, D, -1.795, 0.508, 0, 1.005, 0.195, 2.797, 0.068);
  box(u, Y, -0.147, 0.686, 0.882, 1.875, 0.668, 0.97, 0.071);
  box(u, D, -1.49, 1.204, 0, 1.044, 0.071, 1.74, 0.034);
  for (let j = -4; j < 5; j++)
    box(u, S, -1.49 + j * 0.1, 1.25, 0, 0.04, 0.025, 1.327);
  stack(u, -1.18, 1.14, 0.913, 0.611);
  for (let s of [-1, 1]) {
    grille(u, -1.593, 0.877, 1.401 * s, 0.93, 0.39, 6, s);
    box(u, R, -2.293, 0.692, s * 0.956, 0.038, 0.116, 0.37);
    box(u, K, -0.971, 0.151, s * 1.38, 0.89, 0.13, 0.024);
    for (let i = 0; i < 3; i++)
      box(
        u,
        H,
        -1.26 + i * 0.151,
        0.151,
        s * 1.397,
        0.075,
        0.131,
        0.02,
        0,
        [0, 0, -0.38],
      );
  }
  cab(u, 0.552, 0.408, -0.912, 1.57, 1.656, 0.929);
  beacon(u, -0.04, 2.108, -0.72);
  steps(u, 0.68, 0.022, -1.419, -1, 2, 0.767);
  grille(u, -0.154, 0.714, 1.375, 1.17, 0.321, 5);
  rail(
    u,
    D,
    [
      [-0.77, 1.032, 1.283],
      [-0.77, 1.533, 1.283],
      [0.547, 1.533, 1.283],
      [0.865, 1.244, 1.283],
      [0.865, 0.413, 1.283],
    ],
    0.027,
  );
  pipe(u, D, [-0.1, 1.014, 1.283], [-0.1, 1.532, 1.283]);
  for (let s of [-1, 1])
    poly(
      u,
      Y,
      [
        [0.22, 0.384],
        [1.25, 0.393],
        [1.13, 0.763],
        [0.78, 0.938],
        [0.484, 0.863],
      ],
      s * 0.233,
      0.076,
    );
  const b = joint(u, "BOOM", 0.79, 0.696),
    k = joint(b, "STICK", 4.8, 0),
    t = joint(k, "BUCKET", 2.6, 0);
  poly(
    b,
    Y,
    [
      [-0.147, -0.111],
      [0.083, -0.235],
      [2.19, 0.59],
      [2.54, 0.596],
      [4.75, -0.181],
      [4.94, -0.09],
      [4.924, 0.148],
      [2.57, 1.202],
      [2.145, 1.222],
      [-0.15, 0.185],
    ],
    0,
    0.363,
    0.035,
  );
  for (let s of [-1, 1]) {
    poly(
      b,
      O,
      [
        [0.38, 0.139],
        [2.24, 0.95],
        [2.77, 0.951],
        [2.48, 1.102],
        [2.206, 1.102],
      ],
      s * 0.188,
      0.016,
      0.003,
    );
    poly(
      b,
      D,
      [
        [2.847, 0.643],
        [3.815, 0.238],
        [3.839, 0.411],
        [2.867, 0.837],
      ],
      s * 0.191,
      0.02,
      0.004,
    );
    rail(
      b,
      K,
      [
        [0.05, 0.32, s * 0.116],
        [2.12, 1.283, s * 0.116],
        [2.601, 1.26, s * 0.116],
        [4.694, 0.293, s * 0.116],
        [4.79, 0.28, s * 0.116],
      ],
      0.026,
    );
    hydraulic(
      "LIFT_" + (s < 0 ? "L" : "R"),
      u,
      [1.402, 0.47, s * 0.332],
      b,
      [2.33, 0.696, s * 0.332],
      0.088,
    );
  }
  poly(
    k,
    Y,
    [
      [-0.56, -0.125],
      [-0.51, 0.256],
      [-0.21, 0.315],
      [0.595, 0.275],
      [2.544, 0.148],
      [2.704, 0.059],
      [2.67, -0.102],
      [2.457, -0.153],
      [0.031, -0.255],
    ],
    0,
    0.287,
    0.025,
  );
  pin(b, 0, 0, 0, 0.591, 0.166);
  pin(k, 0, 0, 0, 0.486, 0.157);
  pin(t, 0, 0, 0, 0.53, 0.128);
  hydraulic("REACH", b, [2.67, 1.27, 0], k, [-0.445, 0.16, 0], 0.095);
  poly(
    b,
    Y,
    [
      [2.51, 1.13],
      [2.719, 1.033],
      [2.79, 1.325],
      [2.596, 1.365],
    ],
    0,
    0.199,
  );
  for (let s of [-1, 1])
    hydraulic(
      "CURL_" + (s < 0 ? "L" : "R"),
      k,
      [0.56, 0.18, s * 0.247],
      t,
      [-0.079, 0.322, s * 0.247],
      0.062,
    );
  const profile = [
    [-0.13, 0.17],
    [0.057, 0.369],
    [0.481, 0.382],
    [0.805, 0.242],
    [0.934, -0.024],
    [0.931, -0.658],
    [0.838, -0.82],
    [0.692, -0.506],
    [0.536, -0.284],
    [0.12, -0.113],
  ];
  for (let s of [-1, 1]) {
    poly(t, S, profile, s * 0.492, 0.063, 0.016);
    poly(
      t,
      D,
      [
        [0.083, 0.193],
        [0.463, 0.288],
        [0.742, 0.132],
        [0.807, -0.038],
        [0.744, -0.33],
        [0.532, -0.199],
      ],
      s * 0.528,
      0.018,
      0.005,
    );
    poly(
      t,
      D,
      [
        [-0.19, -0.045],
        [-0.186, 0.323],
        [-0.061, 0.419],
        [0.156, 0.32],
        [0.219, -0.033],
      ],
      s * 0.165,
      0.081,
    );
  }
  for (let i = 0; i < 6; i++) {
    let [x, y] = profile[i],
      [a, d] = profile[i + 1];
    box(
      t,
      D,
      (x + a) / 2,
      (y + d) / 2,
      0,
      Math.hypot(a - x, d - y) + 0.044,
      0.089,
      1.002,
      0,
      [0, 0, Math.atan2(d - y, a - x)],
    );
  }
  for (let i = -2; i <= 2; i++)
    poly(
      t,
      A,
      [
        [0.933, -0.648],
        [0.956, -0.807],
        [0.76, -1.012],
        [0.766, -0.803],
        [0.839, -0.655],
      ],
      i * 0.219,
      0.118,
      0.012,
    );
  pin(t, -0.079, 0.322, 0, 0.723, 0.076);
  animate(
    "Dig_Lift_Dump",
    6,
    (time) => {
      u.rotation.y = curve(time, [0, 0, 0, 34, 65, 34, 0]);
      b.rotation.z = curve(time, [25, 17.6, 21.9, 32, 34, 29, 25]);
      k.rotation.z = curve(time, [-92, -58, -95, -95, -65, -85, -92]);
      t.rotation.z = curve(time, [-5, 8, -42, -42, 22, 0, -5]);
    },
    [u, b, k, t],
  );
  await save("excavator");
}
async function roller() {
  begin("ROLLER_ROOT");
  let chassis = node(root, "CHASSIS"),
    rear = node(chassis, "REAR_FRAME"),
    front = node(chassis, "FRONT_FRAME", 0.14, 0.915, 0);
  cyl(chassis, K, 0.14, 0.926, 0, 0.199, 0.527, "y");
  for (let y of [0.735, 1.11]) cyl(chassis, Y, 0.14, y, 0, 0.246, 0.071, "y");
  poly(
    rear,
    D,
    [
      [-2.49, 0.664],
      [-2.4, 1.268],
      [-0.157, 1.268],
      [0.077, 1.06],
      [0.077, 0.797],
      [-0.27, 0.62],
    ],
    0,
    1.081,
    0.042,
  );
  box(rear, Y, -1.737, 1.578, 0, 1.473, 0.361, 1.947, 0.08);
  poly(
    rear,
    Y,
    [
      [-2.446, 1.54],
      [-2.401, 1.927],
      [-1.31, 2.046],
      [-1.224, 1.54],
    ],
    0,
    1.512,
    0.052,
  );
  box(rear, D, -2.47, 1.579, 0, 0.069, 0.646, 1.41, 0.026);
  for (let i = -6; i <= 6; i++)
    box(rear, S, -2.518, 1.581, i * 0.096, 0.036, 0.542, 0.023);
  box(rear, K, -2.487, 0.941, 0, 0.15, 0.302, 1.726, 0.05);
  box(rear, Y, -0.495, 1.206, 0, 0.953, 0.207, 1.805, 0.035);
  cab(rear, -0.624, 1.314, 0, 1.222, 1.487, 1.43);
  beacon(rear, -1.059, 2.862, -0.492);
  stack(rear, -1.76, 1.962, 0.498, 0.625);
  cyl(rear, D, -1.71, 0.684, 0, 0.135, 1.456);
  const tires = [];
  for (let s of [-1, 1]) {
    tires.push(
      wheel(
        rear,
        "REAR_WHEEL_" + (s < 0 ? "L" : "R"),
        -1.71,
        0.684,
        s * 0.825,
        0.461,
      ),
    );
    box(rear, Y, -1.726, 1.466, s * 0.845, 1.548, 0.11, 0.533, 0.039);
    box(rear, R, -2.495, 1.473, s * 0.86, 0.061, 0.104, 0.228);
    grille(rear, -1.844, 1.765, s * 0.776, 0.8, 0.253, 4, s);
    steps(rear, -0.53, 0.464, s * 0.956, s, 4, 0.541);
    rail(
      rear,
      D,
      [
        [-0.955, 1.282, s * 0.937],
        [-0.955, 1.91, s * 0.937],
        [-0.812, 1.978, s * 0.937],
        [-0.151, 1.978, s * 0.937],
        [-0.056, 1.861, s * 0.937],
        [-0.056, 1.268, s * 0.937],
      ],
      0.023,
    );
    poly(
      front,
      Y,
      [
        [0.387, -0.11],
        [0.494, 0.237],
        [1.601, 0.118],
        [1.89, -0.113],
        [1.814, -0.322],
        [0.591, -0.253],
      ],
      s * 1.124,
      0.127,
      0.025,
    );
    cyl(front, K, 1.57, -0.1646, s * 1.059, 0.14, 0.022);
    box(front, K, 1.165, -0.043, s * 1.196, 0.671, 0.079, 0.012);
    cyl(front, D, 1.57, -0.1646, s * 1.196, 0.224, 0.032);
    cyl(front, Y, 1.57, -0.1646, s * 1.216, 0.135, 0.017);
    bolts(front, 1.57, -0.1646, s * 1.219, 0.172);
    pipe(front, Y, [0.121, 0.031, s * 0.09], [0.53, 0.08, s * 1.116], 0.099);
    pipe(front, D, [0.715, 0.129, s * 1.09], [1.186, 0.729, s * 1.09], 0.046);
    box(front, W, 0.62, 0.206, s * 1.082, 0.12, 0.083, 0.154, 0.018);
  }
  box(front, Y, 0.541, 0.028, 0, 0.22, 0.291, 2.216, 0.043);
  box(front, D, 0.747, 0.137, 0, 0.131, 0.07, 1.99, 0.02);
  box(front, D, 1.186, 0.725, 0, 0.11, 0.09, 2.25, 0.021);
  let drum = node(front, "FRONT_DRUM", 1.57, -0.1646, 0);
  cyl(drum, 0x8797a0, 0, 0, 0, 0.75, 2, "z", 64, "metal");
  for (let s of [-1, 1]) {
    cyl(drum, D, 0, 0, s * 1.002, 0.704, 0.021, "z", 48);
    cyl(drum, Y, 0, 0, s * 1.016, 0.609, 0.019, "z", 36);
    cyl(drum, O, 0, 0, s * 1.029, 0.428, 0.018, "z", 32);
    cyl(drum, S, 0, 0, s * 1.044, 0.335, 0.026, "z", 32);
    bolts(drum, 0, 0, s * 1.032, 0.5, 12, 0.034);
    cyl(drum, D, 0, 0, s * 0.966, 0.7504, 0.025, "z", 64);
  }
  drum.userData.radius = 0.7504;
  roll([...tires, drum]);
  animate(
    "Steer",
    4,
    (t) => (front.rotation.y = curve(t, [0, 17, 0, -17, 0])),
    [front],
  );
  await save("roller");
}
async function forest(style, height, count, seed) {
  const shrub = style === "shrub",
    tall = style === "tall",
    slim = style === "slender",
    layer = style === "layered";
  begin("FOREST_" + style.toUpperCase());
  let random = () =>
    (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296;
  const stems = [0x665043, 0x715c49, 0x59463a, 0x77604c],
    greens = tall
      ? [0x24634d, 0x377d4a, 0x528e43, 0x72a947, 0x98b951]
      : layer
        ? [0x265442, 0x326645, 0x47824c, 0x638e48, 0x8aa94b]
        : slim
          ? [0x225246, 0x2b6953, 0x398258, 0x609a52, 0x86ad56]
          : [0x355e35, 0x507f35, 0x709837, 0x8fb647, 0xa6c74f];
  const branch = (a, b, r, t) =>
    pipe(root, stems[Math.floor(random() * 4)], a, b, r, "leaf", 5, t);
  const tuft = (x, y, z, w, h, d, index) => {
    let geom = new T.DodecahedronGeometry(1, 0),
      p = geom.attributes.position;
    let shift = random() * 30;
    for (let i = 0; i < p.count; i++) {
      let a = p.getX(i),
        b = p.getY(i),
        c = p.getZ(i);
      const f =
        1 +
        0.186 * Math.sin(shift + a * 7 + c * 4 + b * 9) +
        0.107 * Math.cos(a * 13 - b * 5 + c * 7);
      p.setXYZ(
        i,
        w * (a * f + 0.16 * b),
        h * (b * f + 0.12 * c - 0.09 * a * a),
        d * c * f,
      );
    }
    geom.computeVertexNormals();
    part(
      root,
      geom,
      greens[Math.max(0, Math.min(4, index))],
      x,
      y,
      z,
      [random() * 0.26, random() * tau, random() * 0.26],
      "leaf",
    );
  };
  let center = (t) => [
    0.033 * height * Math.sin(t * 6) * t,
    t * height,
    0.035 * height * Math.sin(t * 4) * t,
  ];
  let radius = height * (shrub ? 0.037 : slim ? 0.017 : 0.024);
  let trunk = shrub ? 0.55 : 0.91;
  for (let i = 0; i < 6; i++)
    branch(
      center((i * trunk) / 6),
      center(((i + 1) * trunk) / 6),
      radius * (1.22 - i * 0.17),
      radius * (1.08 - i * 0.17),
    );
  for (let j = 0; j < 6; j++) {
    let a = (j * tau) / 6;
    branch(
      [0, radius * 1.7, 0],
      [Math.cos(a) * radius * 2.4, 0.29 * radius, Math.sin(a) * radius * 2.4],
      radius * 0.81,
      radius * 0.24,
    );
  }
  for (let i = 0; i < count; i++) {
    let f = i / (count - 1),
      a = i * 2.39996 + random() * 0.5;
    let level = tall
      ? 0.59 + 0.32 * f
      : layer
        ? 0.35 + 0.56 * (Math.floor(i / 4) / Math.floor((count - 1) / 4))
        : slim
          ? 0.4 + 0.56 * f
          : 0.32 + 0.45 * f;
    let reach =
      height *
      (shrub ? 0.79 : slim ? 0.145 : tall ? 0.371 : 0.425) *
      (1 - 0.78 * f ** 1.8) *
      (0.77 + random() * 0.33);
    let start = center(Math.max(0.09, level - (shrub ? 0.32 : 0.255)));
    let end = [
      reach * Math.cos(a),
      height * (level + 0.04 * random()),
      reach * Math.sin(a),
    ];
    let elbow = [
      start[0] * 0.7 + end[0] * 0.62,
      end[1] - height * 0.12,
      start[2] * 0.7 + end[2] * 0.62,
    ];
    branch(start, elbow, radius * 0.6, radius * 0.4);
    branch(elbow, end, radius * 0.411, radius * 0.095);
    let w =
      height *
      (tall ? 0.189 : slim ? 0.123 : layer ? 0.187 : 0.378) *
      (0.87 + 0.21 * random());
    let h = w * (layer ? 0.55 : slim ? 1.41 : 0.8),
      green = Math.round(1 + f * 1.5 + random() * 0.89);
    tuft(...end, w, h, w * 0.89, green);
    let child = [
      end[0] + w * 0.67 * Math.cos(a + 1.38),
      end[1] - h * 0.23,
      end[2] + w * 0.67 * Math.sin(a + 1.38),
    ];
    branch(elbow, child, radius * 0.24, radius * 0.056);
    tuft(...child, w * 0.748, h * 0.8, w * 0.68, green - 1);
    if (i % 2 === 0)
      tuft(
        end[0] - 0.34 * w,
        end[1] + h * 0.54,
        end[2] + 0.12 * w,
        0.69 * w,
        h * 0.62,
        w * 0.62,
        green + 1,
      );
  }
  tuft(
    0,
    height * 0.92,
    0,
    height * (shrub ? 0.411 : 0.139),
    height * 0.138,
    height * (shrub ? 0.43 : 0.13),
    4,
  );
  const b = lines.get(root).get("leaf"),
    ys = b.v.filter((_, i) => i % 3 === 1),
    min = Math.min(...ys),
    max = Math.max(...ys);
  for (let i = 0; i < b.v.length; i++)
    b.v[i] = ((b.v[i] - (i % 3 === 1 ? min : 0)) * height) / (max - min);
  await save("forest-" + style);
}
async function truck() {
  begin("TRUCK_ROOT");
  const ch = node(root, "CHASSIS"),
    ca = node(root, "CAB", 2.681, 1.221, 0);
  cab(ca, 0, 0, 0, 2.025, 1.967, 2.182);
  box(ca, D, 0.816, -0.315, 0, 0.642, 0.649, 2.279, 0.072);
  box(ca, Y, 0.878, -0.136, 0, 0.49, 0.34, 2.304, 0.044);
  box(ca, K, 1.052, 0.038, 0, 0.148, 0.795, 1.53, 0.051);
  for (let i = 0; i < 7; i++)
    box(ca, S, 1.138, -0.262 + i * 0.105, 0, 0.04, 0.034, 1.397);
  box(ca, S, 1.04, -0.567, 0, 0.367, 0.208, 2.416, 0.044);
  box(ca, Y, 1.167, 0.08, 0, 0.072, 0.118, 0.218, 0.011);
  box(ca, D, 0.921, 1.918, 0, 0.412, 0.085, 2.243, 0.032);
  for (let s of [-1, 1]) {
    rail(
      ca,
      K,
      [
        [0.781, 1.62, s * 1.082],
        [0.781, 1.63, s * 1.31],
        [0.641, 1.53, s * 1.31],
        [0.641, 0.838, s * 1.31],
        [0.783, 0.765, s * 1.083],
      ],
      0.029,
    );
    box(ca, D, 0.646, 1.227, s * 1.31, 0.115, 0.409, 0.19, 0.04);
    box(ca, B, 0.582, 1.227, s * 1.31, 0.018, 0.33, 0.152, 0.009);
    box(ca, K, 1.119, -0.206, s * 0.948, 0.085, 0.284, 0.38, 0.038);
    box(ca, W, 1.167, -0.194, s * 0.903, 0.045, 0.146, 0.24, 0.017);
    box(ca, 0xff6a00, 1.166, -0.19, s * 1.069, 0.036, 0.145, 0.066, 0.009);
    box(ca, Y, 0.912, 0.052, s * 0.941, 0.236, 0.178, 0.369, 0.025);
    box(ca, D, 0.07, 0.173, s * 1.094, 0.28, 0.047, 0.049);
    box(ca, D, 0, 0.021, s * 0.957, 1.62, 0.083, 0.477, 0.028);
    box(ch, D, -0.029, 0.877, s * 0.527, 7.035, 0.298, 0.181, 0.033);
    box(ch, S, -0.047, 0.782, s * 0.945, 0.942, 0.639, 0.453, 0.07);
    for (let j of [-1, 1])
      box(ch, K, -0.037 + j * 0.313, 0.791, s * 0.948, 0.063, 0.669, 0.472);
    steps(ch, 1.157, 0.482, s * 1.057, s, 4, 0.655);
    steps(ch, 3.349, 0.641, s * 1.106, s, 3, 0.316);
    box(ch, K, -1.873, 1.24, s * 0.975, 2.906, 0.057, 0.493, 0.022);
    box(ch, K, -3.304, 0.828, s * 0.974, 0.073, 0.784, 0.463, 0.013);
    box(ch, R, -3.571, 0.914, s * 0.948, 0.075, 0.176, 0.386, 0.022);
    box(ch, W, -3.615, 0.904, s * 0.835, 0.022, 0.126, 0.085);
  }
  box(ch, S, -3.504, 0.582, 0, 0.166, 0.156, 2.31, 0.022);
  for (let x of [-3.438, 1.532, 3.294])
    box(ch, D, x, 0.883, 0, 0.18, 0.227, 1.843);
  let tires = [];
  for (let [j, x] of [
    ["F", 2.538],
    ["M", -1.138],
    ["R", -2.617],
  ]) {
    cyl(ch, D, x, 0.582, 0, 0.127, 1.787);
    box(ch, D, x, 0.662, 0, 0.477, 0.386, 0.611, 0.036);
    for (let s of [-1, 1])
      tires.push(
        wheel(
          ch,
          "WHEEL_" + j + (s < 0 ? "L" : "R"),
          x,
          0.586,
          s * 0.936,
          0.465,
        ),
      );
  }
  stack(ch, 1.535, 0.992, -0.82, 1.997, true);
  box(ch, D, 1.536, 0.946, -0.681, 0.225, 0.17, 0.491, 0.022);
  let hinge = joint(root, "BED_HINGE", -3.354, 1.337),
    bed = node(hinge, "DUMP_BED");
  pin(ch, -3.354, 1.337, 0, 2.43, 0.106);
  for (let s of [-1, 1])
    poly(
      ch,
      D,
      [
        [-3.47, 0.912],
        [-3.195, 0.912],
        [-3.269, 1.345],
        [-3.444, 1.345],
      ],
      s * 0.681,
      0.175,
    );
  box(bed, S, 2.155, 0.055, 0, 4.812, 0.11, 2.345, 0.028);
  box(bed, Y, 4.51, 0.856, 0, 0.16, 1.615, 2.366, 0.03);
  box(bed, Y, 4.553, 1.685, 0, 0.455, 0.097, 2.426, 0.021);
  for (let s of [-1, 1]) {
    const z = s * 1.147;
    poly(
      bed,
      Y,
      [
        [-0.203, 0.074],
        [4.576, 0.074],
        [4.576, 1.51],
        [4.19, 1.51],
        [3.985, 1.297],
        [-0.203, 1.297],
      ],
      z,
      0.098,
      0.02,
    );
    box(bed, O, 2.181, 0.179, s * 1.195, 4.77, 0.184, 0.083, 0.018);
    box(bed, H, 1.926, 1.292, s * 1.153, 4.327, 0.108, 0.199, 0.018);
    for (let j = 0; j < 6; j++)
      box(
        bed,
        H,
        0.098 + j * 0.813,
        0.728,
        s * 1.21,
        0.127,
        1.082,
        0.089,
        0.016,
        [0, 0, -0.132],
      );
    for (let j = 0; j < 5; j++)
      box(bed, W, 0.371 + j * 0.871, 0.179, s * 1.242, 0.236, 0.044, 0.016);
  }
  let gate = node(bed, "REAR_GATE", -0.26, 1.257);
  box(gate, Y, -0.069, -0.557, 0, 0.107, 1.169, 2.261, 0.024);
  for (let i = -2; i <= 2; i++)
    box(gate, H, -0.145, -0.544, i * 0.45, 0.08, 1.145, 0.09, 0.018);
  for (let y of [-1.103, -0.028])
    box(gate, O, -0.17, y, 0, 0.086, 0.127, 2.335, 0.018);
  pin(bed, -0.26, 1.257, 0, 2.5, 0.078);
  hydraulic("HYDRAULIC", ch, [1.109, 0.697, 0], bed, [2.59, -0.193, 0], 0.135);
  pin(ch, 1.109, 0.697, 0, 1.162, 0.089);
  pin(bed, 2.59, -0.193, 0, 0.541, 0.08);
  for (let s of [-1, 1])
    box(bed, D, 2.59, -0.119, s * 0.208, 0.309, 0.294, 0.071, 0.022);
  animate(
    "Tip_Return",
    6,
    (t) => {
      hinge.rotation.z = curve(t, [0, 8, 27, 40, 40, 16, 0]);
      gate.rotation.z = curve(t, [0, -6, -39, -74, -73, -20, 0]);
    },
    [hinge, gate],
  );
  roll(tires);
  await save("dump-truck");
}
async function drill() {
  begin("DRILL_ROOT");
  let base = node(root, "BASE");
  tracks(base, 2.39, 3.45);
  box(base, D, -0.024, 1.118, 0, 3.506, 0.267, 2.264, 0.069);
  box(base, Y, -0.373, 1.514, 0.087, 2.647, 0.618, 1.932, 0.083);
  box(base, Y, -1.18, 1.99, 0, 1.076, 0.635, 1.499, 0.089);
  box(base, D, -1.186, 2.303, 0, 1.065, 0.09, 1.55, 0.035);
  for (let s of [-1, 1]) {
    grille(base, -1.187, 2.036, 0.758 * s, 0.876, 0.358, 5, s);
    steps(base, 0.364, 0.57, 1.15 * s, s, 3, 0.64);
    pipe(base, Y, [-0.379, 1.79, s * 0.478], [1.122, 3.77, s * 0.478], 0.105);
    pipe(base, A, [1.112, 3.738, s * 0.478], [1.421, 4.112, s * 0.478], 0.069);
    rail(base, D, [
      [-1.5, 1.257, s * 1.064],
      [-1.5, 2.173, s * 1.064],
      [-0.363, 2.173, s * 1.064],
      [-0.363, 1.267, s * 1.064],
    ]);
  }
  beacon(base, -1.546, 2.385, 0.484);
  stack(base, -1.423, 2.32, -0.374, 0.831);
  let pump = node(base, "GROUT_PUMP", -0.27, 2.032, 0.244);
  box(pump, S, 0.141, 0.021, 0, 0.846, 0.53, 0.865, 0.055);
  cyl(pump, 0x29768a, 0.114, 0.045, 0.478, 0.231, 0.347, "z", 24, "paint");
  cyl(pump, D, 0.114, 0.045, 0.67, 0.166, 0.053);
  bolts(pump, 0.114, 0.045, 0.708, 0.115);
  cyl(pump, Y, 0.152, 0.468, 0, 0.331, 0.513, "y", 24);
  cyl(pump, K, 0.152, 0.716, 0, 0.35, 0.063, "y", 24);
  box(base, D, 0.158, 1.88, -0.858, 0.76, 0.35, 0.325, 0.025);
  for (let i = 0; i < 4; i++)
    cyl(base, i === 0 ? R : W, -0.092 + i * 0.156, 1.898, -1.026, 0.044, 0.057);
  const mast = node(base, "DRILL_MAST", 1.388, 1.226);
  box(mast, Y, 0, 2.614, 0, 0.442, 5.896, 0.846, 0.045);
  for (let s of [-1, 1]) {
    box(mast, D, 0.228, 2.633, s * 0.372, 0.106, 5.811, 0.117);
    cyl(mast, A, 0.32, 2.693, s * 0.341, 0.043, 5.612, "y", 12);
    box(mast, Y, 0, 5.577, s * 0.471, 0.566, 0.395, 0.121, 0.024);
    cyl(mast, D, 0.116, 5.612, s * 0.547, 0.148, 0.072);
    for (let i = 0; i < 15; i++)
      box(mast, S, -0.05, 0.132 + i * 0.36, s * 0.44, 0.295, 0.06, 0.046);
  }
  box(mast, K, 0.204, 2.667, 0, 0.069, 5.616, 0.24);
  for (let i = 0; i < 40; i++)
    box(mast, S, 0.25, i * 0.132, 0, 0.047, 0.053, 0.21);
  box(mast, Y, 0.345, 5.653, 0, 1.234, 0.195, 0.923, 0.036);
  cyl(mast, S, 0.662, 5.816, 0, 0.154, 0.691);
  rail(
    base,
    D,
    [
      [0.043, 2.089, 0.813],
      [0.34, 2.432, 0.901],
      [0.784, 2.536, 0.861],
      [1.068, 2.877, 0.734],
      [1.068, 6.839, 0.734],
      [1.198, 7.119, 0.734],
      [1.962, 7.119, 0.734],
      [2.182, 6.926, 0.734],
    ],
    0.055,
  );
  let lift = node(mast, "LIFT_CARRIAGE", 0.8, 3.96);
  box(lift, D, -0.325, 0, 0, 0.285, 0.801, 0.91, 0.05);
  box(lift, Y, -0.272, 0.093, 0, 0.301, 0.476, 0.948, 0.042);
  box(lift, S, 0, 0.448, 0, 0.59, 0.125, 0.602, 0.022);
  rail(
    lift,
    D,
    [
      [0, 0.447, 0],
      [0, 0.655, 0],
      [0, 0.655, 0.655],
      [0, 0.52, 0.734],
    ],
    0.055,
  );
  let head = node(lift, "DRILL_HEAD");
  cyl(head, 0x287a8c, 0, 0, 0, 0.269, 0.684, "y", 16, "paint");
  for (let y of [-0.348, 0.312]) cyl(head, D, 0, y, 0, 0.297, 0.105, "y", 16);
  box(head, H, 0.255, 0, 0, 0.049, 0.437, 0.078);
  let rod = node(head, "DRILL_ROD", 0, -0.378);
  cyl(rod, A, 0, -1.43, 0, 0.093, 2.86, "y", 16);
  for (let y of [-0.112, -1.344, -2.812])
    cyl(rod, S, 0, y, 0, 0.131, 0.135, "y", 16);
  cyl(rod, D, 0, -2.967, 0, 0.155, 0.208, "y", 12);
  for (let i = 0; i < 4; i++)
    box(
      rod,
      Y,
      0.12 * Math.cos((i * pi) / 2),
      -3.08,
      0.12 * Math.sin((i * pi) / 2),
      0.085,
      0.072,
      0.082,
    );
  let feed = node(mast, "FEED_HOSE", 0.794, 5.7, 0.734);
  cyl(feed, K, 0, -0.5, 0, 0.055, 1, "y", 12);
  const feedTracks = [],
    times = [],
    positions = [],
    scales = [],
    rotation = [];
  for (let i = 0; i <= 144; i++) {
    let t = i / 24,
      u = 3.96 - 0.5 * (1 - Math.cos((t * pi) / 3)) * 1.685;
    times.push(t);
    positions.push(0.8, u, 0);
    scales.push(1, 5.7 - u - 0.52, 1);
    rotation.push(
      ...new T.Quaternion()
        .setFromAxisAngle(V(0, 1, 0), t * tau * 1.5)
        .toArray(),
    );
  }
  feed.scale.set(1, scales[1], 1);
  feedTracks.push(
    new T.VectorKeyframeTrack("LIFT_CARRIAGE.position", times, positions),
    new T.VectorKeyframeTrack("FEED_HOSE.scale", times, scales),
    new T.QuaternionKeyframeTrack("DRILL_HEAD.quaternion", times, rotation),
  );
  clips.push(new T.AnimationClip("Drill_Feed", 6, feedTracks));
  await save("grout-drill");
}
await excavator();
await roller();
await forest("tall", 7.6, 14, 83);
await forest("layered", 5.25, 16, 331);
await forest("slender", 6.75, 13, 97);
await forest("shrub", 1.16, 10, 43);
await truck();
await drill();
