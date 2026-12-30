import { bindHydraulics } from './hydraulics.mjs';

// Bob X fourbar.pipe only. Rotation around Bob +Y becomes glTF -Z.
// Call after the animation mixer or an interactive bucket edit.
export function bindFourBar(gltf) {
  const node = name => gltf.scene.getObjectByName(name);
  const rocker = node('ROCKER'), link = node('LINK'), bucket = node('BUCKET');
  if (!rocker || !link || !bucket || link.parent !== bucket || rocker.parent !== bucket.parent)
    throw new Error('Expected the Bob X four-bar excavator');
  const rig = bindHydraulics(gltf);
  function update() {
    const angle = Math.max(-70, Math.min(45, bucket.rotation.z * 180 / Math.PI)) * Math.PI / 180;
    const c = Math.cos(angle), s = Math.sin(angle);
    const dx = .72*c - .28*s + .14, dy = .72*s + .28*c - .59;
    const distance = Math.hypot(dx,dy);
    const projected = (distance**2 + .86**2 - .51**2) / (2*distance);
    const h = Math.sqrt(.86**2 - projected**2);
    const x = (projected*dx - h*dy) / distance;
    const y = (projected*dy + h*dx) / distance;
    rocker.rotation.z = Math.atan2(y,x);
    link.rotation.z = Math.atan2(y-dy,x-dx) - angle;
    link.updateMatrix();
    rig.update();
  }
  return { ...rig, update };
}
