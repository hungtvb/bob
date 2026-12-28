const rad = Math.PI / 180;
const interval = (a) => Array.isArray(a) && a.length === 2 && a.every(Number.isFinite) && a[0] < a[1];

function twist(obj, axis) {
  const q = obj.quaternion;
  const a = 2 * Math.atan2(q[axis], q.w);
  return a > Math.PI ? a - 2 * Math.PI : a < -Math.PI ? a + 2 * Math.PI : a;
}

// Squared pin distance is c + a*cos(angle) + b*sin(angle). Split the
// requested arc at its extrema so a large drag cannot jump over a stop.
function stopAt(link, axis, start, goal) {
  const { target, tip, base, stroke, v, w, cross } = link;
  v.copy(tip).multiply(target.scale);
  w.copy(target.position).sub(base);
  const axial = v.dot(axis) * w.dot(axis);
  const c = v.lengthSq() + w.lengthSq() + 2 * axial;
  const a = 2 * (w.dot(v) - axial),
    b = 2 * w.dot(cross.crossVectors(axis, v));
  const min = stroke[0] ** 2,
    max = stroke[1] ** 2;
  function distance(t) {
    return c + a * Math.cos(t) + b * Math.sin(t);
  }
  const d = distance(start);
  if (!Number.isFinite(d) || d < min - 1e-7 || d > max + 1e-7)
    throw new RangeError('Invalid starting stroke on ' + target.name);
  const phase = Math.atan2(b, a),
    dir = goal >= start ? 1 : -1;
  let next = phase + dir * Math.PI * (Math.floor((dir * (start - phase)) / Math.PI) + 1);
  let lo = start;
  while (true) {
    let hi = dir * (goal - next) > 0 ? next : goal;
    const end = distance(hi);
    if (end < min - 1e-9 || end > max + 1e-9) {
      for (let i = 0; i < 42; i++) {
        const mid = (lo + hi) / 2,
          length = distance(mid);
        if (length < min || length > max) hi = mid;
        else lo = mid;
      }
      return lo;
    }
    if (hi === goal) return goal;
    lo = hi;
    next += dir * Math.PI;
  }
}

// Bind once after GLTFLoader.parse/load. Call update after editing joints or
// advancing AnimationMixer and before rendering. No dependency on mesh names.
export function bindHydraulics(gltf) {
  const nodes = new Map();
  gltf.scene.traverse((object) => {
    const index = gltf.parser.associations.get(object)?.nodes;
    if (index !== undefined) nodes.set(index, object);
  });
  const hinges = new Map();
  for (const obj of nodes.values()) {
    const h = obj.userData.bobHinge;
    if (h === undefined) continue;
    if (
      !['x', 'y', 'z'].includes(h?.axis) ||
      !interval(h.degrees) ||
      h.degrees[0] < -180 ||
      h.degrees[1] > 180
    )
      throw new Error('Invalid Bob hinge on ' + obj.name);
    const unit = obj.position.clone().set(0, 0, 0);
    unit[h.axis] = 1;
    hinges.set(obj, {
      unit,
      axis: h.axis,
      low: h.degrees[0] * rad,
      high: h.degrees[1] * rad,
      last: twist(obj, h.axis),
      stops: [],
    });
  }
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
      (h.stroke !== undefined && (!interval(h.stroke) || h.stroke[0] <= 0 || !hinges.has(target))) ||
      claimed.has(body) ||
      claimed.has(rod)
    ) {
      throw new Error('Invalid Bob hydraulic binding on ' + body.name);
    }
    claimed.add(body);
    claimed.add(rod);
    const link = {
      body,
      rod,
      target,
      base: body.position.clone().fromArray(h.base),
      tip: body.position.clone().fromArray(h.tip),
      end: body.position.clone(),
      stroke: h.stroke,
    };
    if (h.stroke) {
      link.v = body.position.clone();
      link.w = body.position.clone();
      link.cross = body.position.clone();
      hinges.get(target).stops.push(link);
    }
    links.push(link);
  }
  if (links.some((link) => claimed.has(link.target))) throw new Error('Dependent Bob actuators');
  const limits = [];
  function update() {
    limits.length = 0;
    for (const [obj, h] of hinges) {
      const desired = twist(obj, h.axis);
      if (!Number.isFinite(desired)) throw new RangeError('Invalid angle on ' + obj.name);
      let angle = Math.min(h.high, Math.max(h.low, desired));
      let reason = 'hinge';
      for (const link of h.stops) {
        const safe = stopAt(link, h.unit, h.last, angle);
        if (safe !== angle) reason = 'stroke';
        angle = safe;
      }
      if (Math.abs(desired - angle) > 1e-7) limits.push({ object: obj, reason, degrees: angle / rad });
      h.last = angle;
      obj.quaternion.setFromAxisAngle(h.unit, angle);
      obj.updateMatrix();
    }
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
  return { count: links.length, update, limits };
}
