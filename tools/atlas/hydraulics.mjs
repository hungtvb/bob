// Bind once after GLTFLoader.parse/load. Call update after editing joints or
// advancing AnimationMixer and before rendering. No dependency on mesh names.
export function bindHydraulics(gltf) {
  const nodes = new Map();
  gltf.scene.traverse((object) => {
    const index = gltf.parser.associations.get(object)?.nodes;
    if (index !== undefined) nodes.set(index, object);
  });
  const claimed = new Set();
  const links = [];
  const vector = (a) => Array.isArray(a) && a.length === 3 && a.every(Number.isFinite);
  for (const body of nodes.values()) {
    const h = body.userData.bobHydraulic;
    if (h === undefined) continue;
    const rod = nodes.get(h?.rod);
    const target = nodes.get(h?.target);
    if (
      h?.version !== 1 ||
      !rod ||
      !target ||
      rod === body ||
      target === body ||
      target === rod ||
      body.parent !== rod.parent ||
      body.parent !== target.parent ||
      !vector(h.base) ||
      !vector(h.tip) ||
      claimed.has(body) ||
      claimed.has(rod)
    ) {
      throw new Error('Invalid Bob hydraulic binding on ' + body.name);
    }
    claimed.add(body);
    claimed.add(rod);
    links.push({
      body,
      rod,
      target,
      base: body.position.clone().fromArray(h.base),
      tip: body.position.clone().fromArray(h.tip),
      end: body.position.clone(),
    });
  }
  if (links.some((link) => claimed.has(link.target))) throw new Error('Dependent Bob actuators');
  function update() {
    for (const { body, rod, target, base, tip, end } of links) {
      if (target.matrixAutoUpdate) target.updateMatrix();
      end.copy(tip).applyMatrix4(target.matrix);
      const x = end.x - base.x,
        y = end.y - base.y,
        z = end.z - base.z;
      const length = Math.hypot(x, y, z);
      if (!Number.isFinite(length) || length < 1e-9) {
        throw new RangeError('Invalid pin distance on ' + body.name);
      }
      // Convert Bob XYZ angles into Three.js Y-up. Keep both rods of
      // a paired cylinder on the same side when the boom swings.
      body.position.copy(base);
      rod.position.copy(end);
      body.rotation.set(Math.atan2(z, Math.hypot(x, y)), 0, -Math.atan2(x, y), 'ZXY');
      rod.quaternion.copy(body.quaternion);
      body.updateMatrix();
      rod.updateMatrix();
    }
  }
  return { count: links.length, update };
}
