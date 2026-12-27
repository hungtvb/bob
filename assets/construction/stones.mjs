// Companion load for Tip_Return. Use the same local origin and clip time.
import * as T from "three";
import { GLTFExporter } from "three/addons/exporters/GLTFExporter.js";
import fs from "node:fs";
globalThis.FileReader = class {
  readAsArrayBuffer(blob) {
    blob.arrayBuffer().then((b) => {
      this.result = b;
      this.onloadend();
    });
  }
};
const group = new T.Group();
group.name = "STONE_LOAD";
const keys = [],
  geo = new T.DodecahedronGeometry(1, 0),
  materials = [0x756d62, 0x9d9079, 0x645f5a, 0x91877c].map(
    (color) => new T.MeshStandardMaterial({ color, roughness: 0.96 }),
  );
geo.deleteAttribute("uv");
function angle(t) {
  const a = [0, 8, 27, 40, 40, 16, 0],
    i = Math.floor(t),
    u = t - i;
  return T.MathUtils.degToRad(
    T.MathUtils.lerp(a[i], a[i + 1] ?? 0, u * u * (3 - 2 * u)),
  );
}
function onBed(x, y, z, t) {
  return new T.Vector3(x, y, z)
    .applyAxisAngle(new T.Vector3(0, 0, 1), angle(t))
    .add(new T.Vector3(-3.354, 1.337, 0));
}
for (let i = 0; i < 7; i++)
  for (let j = 0; j < 5; j++) {
    const id = i * 5 + j,
      rock = new T.Mesh(geo, materials[(i + 2 * j) % 4]);
    rock.name = "STONE_" + id;
    group.add(rock);
    const r = 0.155 + 0.021 * Math.cos(id * 13),
      x = 0.185 + 0.618 * i,
      z = (j - 2) * 0.419;
    rock.scale.setScalar(r);
    geo.computeBoundingBox();
    const clearance = -geo.boundingBox.min.y * r;
    const start = 2.28 + 0.033 * Math.sin(j * 9),
      exit = start + Math.sqrt((x + 0.25) / 2.45);
    const v = 4.9 * (exit - start),
      a = angle(exit);
    const edge = onBed(-0.25, 0.111 + clearance, z, exit);
    const vy = -v * Math.sin(a),
      vx = -v * Math.cos(a);
    const fall =
      (vy + Math.sqrt(vy * vy + 19.62 * (edge.y - clearance))) / 9.81;
    const times = [],
      positions = [],
      spin = [];
    for (let frame = 0; frame <= 144; frame++) {
      let t = frame / 24,
        d = Math.max(0, t - start),
        s = t - exit;
      let pos = onBed(x - 2.45 * d * d, 0.111 + clearance, z, t),
        theta = angle(t);
      if (s >= 0) {
        const u = Math.min(fall, s);
        pos = edge
          .clone()
          .add(new T.Vector3(u * vx, u * vy - 4.905 * u * u, 0));
        const slide = Math.max(0, Math.min(1, (s - fall) / (0.24 + 0.08 * i)));
        pos.x -= (0.15 + 0.24 * i) * (2 * slide - slide * slide);
        pos.z += z * 0.21 * slide;
        theta = a * (1 - u / fall) + Math.PI * 2 * (u / fall + slide);
        if (s > fall)
          pos.y =
            clearance +
            0.056 * Math.sin(slide * Math.PI * 2) ** 2 * (1 - slide);
      }
      times.push(t);
      positions.push(...pos.toArray());
      spin.push(
        ...new T.Quaternion()
          .setFromAxisAngle(new T.Vector3(0, 0, 1), theta)
          .toArray(),
      );
    }
    rock.position.fromArray(positions);
    keys.push(
      new T.VectorKeyframeTrack(rock.name + ".position", times, positions),
      new T.QuaternionKeyframeTrack(rock.name + ".quaternion", times, spin),
    );
  }
const result = await new GLTFExporter().parseAsync(group, {
  binary: true,
  trs: true,
  animations: [new T.AnimationClip("Unload_6s", 6, keys)],
});
fs.writeFileSync("loads/stone-load.glb", Buffer.from(result));
