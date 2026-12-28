import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import * as THREE from "three";
import fs from "node:fs";
import validator from "gltf-validator";
const data = new Uint8Array(fs.readFileSync(process.argv[2] || "Blink.glb"));
const report = await validator.validateBytes(data, { maxIssues: 12 });
console.log(
  report.issues.numErrors,
  report.issues.numWarnings,
  report.issues.messages.slice(0, 3),
);
if (report.issues.numErrors || report.issues.numWarnings)
  throw Error("glTF validation failed");
const gltf = await new GLTFLoader().parseAsync(data.buffer, "");
const clip = gltf.animations[0],
  mixer = new THREE.AnimationMixer(gltf.scene);
mixer.clipAction(clip).play();
let meshes = [];
gltf.scene.traverse((o) => {
  if (o.morphTargetInfluences) meshes.push(o);
});
console.log(clip.name, clip.duration, meshes.length);
if (
  clip.name !== "Blink" ||
  meshes.length !== 8 ||
  Math.abs(clip.duration - 2.6) > 1e-5
)
  throw Error("unexpected clip");
for (let i = 0; i < 156; i++) {
  mixer.setTime(i / 60);
  for (const mesh of meshes) {
    const w = mesh.morphTargetInfluences;
    if (!w.every(Number.isFinite) || w.reduce((a, b) => a + b, 0) > 1.00001)
      throw Error(mesh.name);
    if (
      [0, 42, 55, 114, 127].includes(i) &&
      Math.abs(w[3] - Number([42, 114].includes(i))) > 0.00001
    )
      throw Error(mesh.name + i);
  }
}
console.log("156 frames OK");
const v = new THREE.Vector3();
let min = Infinity,
  max = 0;
for (let i = 0; i < 156; i++) {
  mixer.setTime(i / 60);
  for (const side of ["", "_other"]) {
    const upper = gltf.scene.getObjectByName("upper" + side),
      lower = gltf.scene.getObjectByName("lower" + side);
    const row = (m) => {
      let pts = [];
      for (let k = 0; k < 48; k++) {
        let a = [];
        for (let n = 0; n < 6; n++)
          a.push(m.getVertexPosition(k * 204 + 192 + n, new THREE.Vector3()));
        a.sort((p, q) => p.x - q.x || p.z - q.z);
        pts.push(a[0], a[5]);
      }
      return pts;
    };
    const a = row(upper),
      b = row(lower);
    for (let t = 0; t < a.length; t++) {
      const gap = a[t].y - b[t].y;
      if (gap < -1e-7) throw Error("crossing");
      if ([42, 43, 44, 114, 115, 116].includes(i))
        max = Math.max(max, a[t].distanceTo(b[t]));
    }
    for (const m of [upper, lower]) {
      for (let j = 0; j < m.geometry.attributes.position.count; j++) {
        m.getVertexPosition(j, v);
        min = Math.min(
          min,
          Math.hypot(
            (Math.abs(v.x) - 0.02931) / 0.0175,
            (v.y - 0.1676) / 0.0155,
            (v.z - 0.1204) / 0.0165,
          ),
        );
      }
    }
  }
}
console.log(
  "Minimum normalized lid radius",
  min,
  "maximum seam gap at closure (mm)",
  max * 1000,
);
if (min <= 1 || max > 1e-7) throw Error("clearance");
