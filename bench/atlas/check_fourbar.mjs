// Usage: node check_fourbar.mjs Bob-X-FourBar.glb
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { AnimationMixer, LoopOnce, Vector3 } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { validateBytes } from 'gltf-validator';

const data = new Uint8Array(readFileSync(process.argv[2]));
const { issues } = await validateBytes(data);
assert.equal(issues.numErrors + issues.numWarnings, 0, JSON.stringify(issues.messages.slice(0,3)));
const gltf = await new GLTFLoader().parseAsync(data.buffer, '');
const { scene, animations } = gltf;
const mixer = new AnimationMixer(scene);
const action = mixer.clipAction(animations[0]).setLoop(LoopOnce, 1);
action.clampWhenFinished = true;
action.play();
const pos = (name,x=0,y=0) => scene.getObjectByName(name).localToWorld(new Vector3(x,y,0));
let key = 0, between = 0, min = Infinity, max = 0;
const steps = Math.round(animations[0].duration * 120);
assert.equal(steps, 1008);
for (let i=0; i<=steps; i++) {
  mixer.setTime(i/120);
  const a = pos('ROCKER',.86);
  const length = pos('CURL').distanceTo(pos('CURL_ROD'));
  min = Math.min(min,length);
  max = Math.max(max,length);
  const error = Math.max(
    a.distanceTo(pos('LINK',.51)),
    a.distanceTo(pos('CURL_ROD')),
    a.distanceTo(pos('CURL',0,length)),
    a.distanceTo(pos('KNUCKLE_PIN',6.14,1.45)),
    pos('ROCKER').distanceTo(pos('STICK',.48,-1.91)),
    pos('LINK').distanceTo(pos('BUCKET',.72,.28)),
    pos('CURL').distanceTo(pos('STICK',.66,.32))
  );
  if (i%2 === 0) key = Math.max(key,error);
  else between = Math.max(between,error);
}
console.log({key, between, min, max});
assert(key < 2e-6 && between < .0002);
assert(min > 1.665 && max < 2.95);

// Verify closure during arbitrary edits, including requests past both stops.
const { bindFourBar } = await import('./fourbar.mjs');
const rig = bindFourBar(gltf);
const bucket = scene.getObjectByName('BUCKET');
let worst = 0;
for (let i=-800; i<=550; i++) {
  bucket.rotation.z = i * Math.PI / 1800;
  rig.update();
  const a = pos('ROCKER',.86);
  worst = Math.max(worst, a.distanceTo(pos('LINK',.51)), a.distanceTo(pos('CURL_ROD')));
  assert(Math.abs(bucket.rotation.z*180/Math.PI - Math.min(45,Math.max(-70,i/10))) < 1e-5);
}
console.log({worst});
assert(worst < 2e-6);
