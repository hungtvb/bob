import * as T from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshBVH } from "three-mesh-bvh";
import fs from "node:fs";
import assert from "node:assert/strict";
import validator from "gltf-validator";
const models = {
  excavator:
    "EXCAVATOR_ROOT TRACK_BASE TRACK_L TRACK_R UPPER_BODY BOOM STICK BUCKET",
  roller:
    "ROLLER_ROOT CHASSIS FRONT_FRAME REAR_FRAME FRONT_DRUM REAR_WHEEL_L REAR_WHEEL_R",
  "dump-truck":
    "TRUCK_ROOT CHASSIS CAB BED_HINGE DUMP_BED REAR_GATE HYDRAULIC_CYLINDER HYDRAULIC_ROD WHEEL_FL WHEEL_FR WHEEL_ML WHEEL_MR WHEEL_RL WHEEL_RR",
  "grout-drill":
    "DRILL_ROOT BASE DRILL_MAST DRILL_HEAD DRILL_ROD LIFT_CARRIAGE GROUT_PUMP",
};
const exclusions = {
  excavator: [
    ["TRACK_BASE", "UPPER_BODY"],
    ["TRACK_BASE", "BOOM"],
    ["TRACK_BASE", "BUCKET"],
    ["UPPER_BODY_CABIN", "BOOM"],
    ["UPPER_BODY_CABIN", "LIFT_L_CYLINDER"],
    ["UPPER_BODY_CABIN", "LIFT_L_ROD"],
    ["BOOM", "CURL_R_ROD"],
    ["STICK", "LIFT_L_CYLINDER"],
    ["TRACK_BASE", "STICK"],
    ["BOOM", "BUCKET"],
    ["BOOM", "CURL_L_CYLINDER"],
    ["BOOM", "CURL_R_CYLINDER"],
    ["STICK", "UPPER_BODY"],
  ],
  roller: [
    ["FRONT_FRAME", "REAR_FRAME"],
    ["FRONT_DRUM", "REAR_FRAME"],
    ["FRONT_FRAME", "REAR_FRAME_CABIN"],
    ["FRONT_DRUM", "REAR_FRAME_CABIN"],
    ["REAR_WHEEL_L", "FRONT_FRAME"],
    ["REAR_WHEEL_R", "FRONT_FRAME"],
  ],
  "dump-truck": [
    ["CAB", "DUMP_BED"],
    ["CAB", "HYDRAULIC_CYLINDER"],
    ["HYDRAULIC_CYLINDER", "DUMP_BED"],
    ["REAR_GATE", "CHASSIS"],
    ...["FL", "FR", "ML", "MR", "RL", "RR"].flatMap((k) => [
      ["DUMP_BED", "WHEEL_" + k],
      ["REAR_GATE", "WHEEL_" + k],
      ["CAB", "WHEEL_" + k],
    ]),
  ],
  "grout-drill": [
    ["DRILL_ROD", "BASE"],
    ["DRILL_ROD", "DRILL_MAST"],
    ["DRILL_HEAD", "BASE"],
    ["DRILL_HEAD", "DRILL_MAST"],
    ["LIFT_CARRIAGE", "GROUT_PUMP"],
    ["LIFT_CARRIAGE", "BASE"],
  ],
};
const pos = (g) => g.getWorldPosition(new T.Vector3());
const p3 = (x) => +x.toFixed(5);
function intersects(a, b) {
  for (const x of a.children.filter((o) => o.isMesh))
    for (const y of b.children.filter((o) => o.isMesh)) {
      for (let z of [x, y])
        if (!z.geometry.boundsTree)
          z.geometry.boundsTree = new MeshBVH(z.geometry);
      let relative = x.matrixWorld.clone().invert().multiply(y.matrixWorld);
      if (x.geometry.boundsTree.intersectsGeometry(y.geometry, relative))
        return true;
    }
  return false;
}
const report = {};
let failures = 0;
for (let filename of fs.readdirSync("glb").sort()) {
  const name = filename.slice(0, -4),
    data = fs.readFileSync("glb/" + filename);
  const valid = await validator.validateBytes(data);
  assert.equal(valid.issues.numErrors + valid.issues.numWarnings, 0);
  const json = JSON.parse(data.subarray(20, 20 + data.readUInt32LE(12)));
  assert(!json.buffers.some((b) => b.uri) && !json.images?.some((i) => i.uri));
  assert(json.materials.every((m) => m.pbrMetallicRoughness));
  const { scene, animations } = await new GLTFLoader().parseAsync(
    new Uint8Array(data).buffer,
    "",
  );
  const get = (n) => {
    let o = scene.getObjectByName(n);
    assert(o, n);
    return o;
  };
  const required = models[name]?.split(" ") ?? [
    "FOREST_" + name.slice(7).toUpperCase(),
  ];
  required.forEach(get);
  const bounds = new T.Box3().setFromObject(scene, true);
  assert(Math.abs(bounds.min.y) < 1e-5);
  let meshes = 0,
    spins = [],
    arms = [];
  scene.traverse((g) => {
    if (g.isMesh) meshes++;
    if (g.userData.radius) spins.push(g);
    if (g.userData.target) arms.push(g);
  });
  if (name.startsWith("forest"))
    assert(meshes === 1 && json.materials.length === 1);
  let r = (report[name] = {
    bytes: data.length,
    triangles: valid.info.totalTriangleCount,
    meshes,
    materials: json.materials.length,
    boundsXYZ: bounds.getSize(new T.Vector3()).toArray().map(p3),
    ground: p3(bounds.min.y),
    clips: {},
    pairs: exclusions[name] ?? [],
    issues: valid.issues.numErrors + valid.issues.numWarnings,
    root: scene.children[0].name,
  });
  let hits = new Set(),
    err = 0,
    min = Infinity;
  for (let clip of animations) {
    let mixer = new T.AnimationMixer(scene),
      action = mixer.clipAction(clip);
    action.setLoop(T.LoopOnce, 1);
    action.clampWhenFinished = true;
    action.play();
    const frames = clip.duration * 48;
    for (let i = 0; i <= frames; i++) {
      mixer.setTime(i / 48);
      scene.updateMatrixWorld(true);
      if (i % 2 === 0)
        for (let [a, b] of r.pairs)
          if (intersects(get(a), get(b))) hits.add(a + "/" + b);
      for (let g of arms) {
        const to = get(g.userData.target),
          v = pos(to).sub(pos(g)),
          d = v.length();
        const axis = new T.Vector3(1, 0, 0).transformDirection(g.matrixWorld);
        err = Math.max(err, v.distanceTo(axis.multiplyScalar(d)));
        assert(
          d > Math.max(g.userData.length, to.userData.length) &&
            d < g.userData.length + to.userData.length,
        );
      }
      for (let g of spins) {
        assert(Math.abs(pos(g).y - g.userData.radius) < 1e-5);
        if (clip.name === "Roll_4m") {
          const u = new T.Vector3(1, 0, 0).applyQuaternion(g.quaternion);
          const a = (-2 * (i / 48)) / g.userData.radius;
          assert(
            u.distanceTo(new T.Vector3(Math.cos(a), Math.sin(a), 0)) < 1e-5,
          );
        }
      }
      let key = {
        excavator: "BUCKET",
        "grout-drill": "DRILL_ROD",
        "dump-truck": "REAR_GATE",
      }[name];
      if (key)
        min = Math.min(min, new T.Box3().setFromObject(get(key), true).min.y);
      if (clip.name === "Tip_Return" && i === 144) {
        assert(get("BED_HINGE").rotation.z > 0.69);
        assert(get("REAR_GATE").rotation.z < -1.27);
      }
    }
    r.clips[clip.name] = clip.duration;
    mixer.stopAllAction();
    scene.updateMatrixWorld(true);
  }
  if (arms.length) r.aimErrorMeters = p3(err);
  if (isFinite(min)) r.minMovingPartY = p3(min);
  r.intersections = [...hits];
  console.log(name, "hits", r.intersections, "aim", err, "min", min);
  if (hits.size || err > 0.002 || min < -0.0001) failures++;
}
assert.equal(failures, 0);
// Check the optional load with the truck at the same times.
const load = fs.readFileSync("loads/stone-load.glb"),
  vr = await validator.validateBytes(load);
assert.equal(vr.issues.numErrors + vr.issues.numWarnings, 0);
const read = (buf) =>
  new GLTFLoader().parseAsync(new Uint8Array(buf).buffer, "");
const cargo = await read(load),
  truck = await read(fs.readFileSync("glb/dump-truck.glb"));
const truckMixer = new T.AnimationMixer(truck.scene),
  cargoMixer = new T.AnimationMixer(cargo.scene);
truckMixer
  .clipAction(truck.animations.find((c) => c.name === "Tip_Return"))
  .play();
cargoMixer.clipAction(cargo.animations[0]).play();
let gate = truck.scene.getObjectByName("REAR_GATE"),
  rocks = cargo.scene.getObjectByName("STONE_LOAD");
for (let i = 0; i < 144; i++) {
  truckMixer.setTime(i / 24);
  cargoMixer.setTime(i / 24);
  truck.scene.updateMatrixWorld(true);
  cargo.scene.updateMatrixWorld(true);
  assert(!intersects(gate, rocks), "stone meets tailgate " + i);
}
assert.equal(rocks.children.length, 35);
assert(rocks.children.every((m) => m.position.x < -3.9));
report["stone-load"] = {
  bytes: load.length,
  triangles: vr.info.totalTriangleCount,
  issues: 0,
  stones: 35,
  clip: "Unload_6s",
};
fs.writeFileSync("qa.json", JSON.stringify(report, null, 2) + "\n");
const { instanceForest } = await import("./instance-forest.mjs");
for (let key of Object.keys(report).filter((k) => k.startsWith("forest-"))) {
  const tree = await read(fs.readFileSync("glb/" + key + ".glb"));
  const instances = instanceForest(
    tree,
    Array.from({ length: 250 }, (_, i) =>
      new T.Matrix4().makeTranslation((i % 25) * 9, 0, Math.floor(i / 25) * 9),
    ),
  );
  assert.equal(instances.count, 250);
  assert(Math.abs(instances.boundingBox.min.y) < 1e-5);
}
