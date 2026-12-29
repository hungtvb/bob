// Copy alongside hydraulics.mjs and run with BOB Static.glb Dig.glb.
import assert from 'node:assert/strict';
import { readFileSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { spawnSync } from 'node:child_process';
import { AnimationMixer, LoopOnce, Vector3 } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { validateBytes } from 'gltf-validator';
import { bindHydraulics } from './hydraulics.mjs';
const [, , bob, still, clip] = process.argv;
let worst = 0;
const actuators = ['LIFT', 'ROD', 'EXTEND', 'EXTEND_ROD', 'CURL', 'CURL_ROD'];
function near(a, b) {
  const e = a.distanceTo(b);
  worst = Math.max(worst, e);
  assert(e < 3e-6, JSON.stringify({ a, b, e }));
}
async function load(path) {
  const bytes = readFileSync(path);
  const { issues } = await validateBytes(bytes);
  assert.equal(issues.numErrors + issues.numWarnings, 0, JSON.stringify(issues.messages.slice(0, 3)));
  return new GLTFLoader().parseAsync(Uint8Array.from(bytes).buffer, '');
}
for (const file of [still, clip]) {
  const gltf = await load(file);
  const rig = bindHydraulics(gltf);
  assert.equal(rig.count, 3);
  const obj = (name) => gltf.scene.getObjectByName(name);
  const point = (name, x = 0, y = 0, z = 0) => obj(name).localToWorld(new Vector3(x, y, z));
  const mixer = new AnimationMixer(gltf.scene);
  if (file === clip) {
    const action = mixer.clipAction(gltf.animations[0]).setLoop(LoopOnce, 1);
    action.clampWhenFinished = true;
    action.play();
  }
  for (let i = 0; i <= 360; i++) {
    if (file === clip) mixer.setTime(i / 60);
    else {
      obj('BUCKET').rotation.z = (45 - 115 * i / 360) * Math.PI / 180;
      obj('UPPER_BODY').rotation.y = i * 0.027;
      obj('BOOM').rotation.z = 0.28 + 0.14 * Math.sin(i * 0.09);
      obj('STICK').rotation.z = 0.31 * Math.cos(i * 0.042);
    }
    const before = actuators.map((n) => point(n, 0, 0.7));
    rig.update();
    if (file === clip && i % 2 === 0) {
      actuators.forEach((n, j) => near(before[j], point(n, 0, 0.7)));
    }
    for (const [body, rod, a, b] of [
      ['LIFT', 'ROD', point('UPPER_BODY', 1.48, 0.33), point('BOOM', 1.74, 1.98)],
      ['CURL', 'CURL_ROD', point('STICK', .66, -.10), point('BUCKET', .72, .28)],
      ['EXTEND', 'EXTEND_ROD', point('BOOM', 1.67, 2.51), point('STICK', -0.19, 0.57)],
    ]) {
      const length = a.distanceTo(b);
      near(point(body), a);
      near(point(rod), b);
      near(point(body, 0, length), b);
      near(point(rod, 0, -length), a);
      near(point(body, 0, length, 0.36), point(rod, 0, 0, 0.36));
      if (body === 'CURL') {
        assert(length >= 1.70 && length <= 3.04);
        const tail = length - 1.577;
        assert(tail > .12 && tail < 1.52);
      } else assert(length > 1.56 && length < 1.56 + (body === 'LIFT' ? 1.39 : 1.2));
    }
  }
  if (file === still && obj('BOOM').userData.bobHinge) {
    for (const [name, request, reason, stop] of [
      ['BOOM', 38, 'stroke', 2.74],
      ['STICK', -36, 'stroke', 2.6],
      ['STICK', 36, 'stroke', 2.1],
      ['BUCKET', 60, 'hinge', 45],
      ['BUCKET', -80, 'hinge', -70],
    ]) {
      obj(name).rotation.z = (request * Math.PI) / 180;
      rig.update();
      assert.equal(rig.limits.length, 1);
      assert.equal(rig.limits[0].reason, reason);
      const [barrel, rod] = name === 'BOOM' ? ['LIFT', 'ROD'] : ['EXTEND', 'EXTEND_ROD'];
      const actual =
        reason === 'hinge'
          ? (obj(name).rotation.z * 180) / Math.PI
          : point(barrel).distanceTo(point(rod));
      assert(Math.abs(actual - stop) < 1e-7);
      obj(name).rotation.z = 0;
      rig.update();
      assert.equal(rig.limits.length, 0);
    }
  }
  obj('LIFT').userData.bobHydraulic.rod = -1;
  assert.throws(() => bindHydraulics(gltf), /Invalid/);
}
const dir = mkdtempSync(join(tmpdir(), 'bob-ram-'));
const out = join(dir, 'test.glb');
const source = `framepart=box(1)
arm=box(1)
barrel=cyl(.1,1)
piston=cyl(.05,1)
motion("arm",parent="framepart",pivot=(1,0,0),rotate=(25,15,30),scale=(1,2,1))
hydraulic("barrel","piston",parent="framepart",target="arm",base=(0,0,0),tip=(1,1,2))`;
function run(input, ...args) {
  return spawnSync(bob, ['eval', '--scene', '--out', out, ...args, '-'], { input, encoding: 'utf8' });
}
try {
  const good = run(source);
  assert.equal(good.status, 0, good.stderr);
  const test = await load(out);
  const point = (n, p = new Vector3()) => test.scene.getObjectByName(n).localToWorld(p);
  const end = point('arm', new Vector3(0, 2, -1));
  const check = () => {
    near(point('piston'), end);
    near(point('barrel', new Vector3(0, end.length(), 0)), end);
  };
  check();
  bindHydraulics(test).update();
  check();
  for (const [input, msg] of [
    [source.replace('"barrel","piston"', '"barrel","barrel"'), /distinct/],
    [source.replace('target="arm"', 'target="framepart"'), /direct child/],
    [source.replace('tip=(1,1,2)', 'tip=(1,0,0)').replace('base=(0', 'base=(1'), /coincident/],
    [source.replace('tip=(1,1,2)', 'tip=(1,1,2+frame)'), /binding changed/],
  ]) {
    const bad = run(input, '--animate', 'Test', '--frames', '2');
    assert.notEqual(bad.status, 0);
    assert.match(bad.stderr + bad.stdout, msg);
  }
  // Both endpoints are legal, but a direct drag would pass through a
  // forbidden band near zero. Stop on the original side of the singularity.
  const arc = `root=box(1)
arm=box(1)
barrel=cyl(.1,1)
piston=cyl(.05,1)
motion("arm",parent="root",rotate=(0,0,-70),hinge=("z",-80,80))
hydraulic("barrel","piston",parent="root",target="arm",base=(2,0,0),tip=(1,0,0),stroke=(1.5,2.7))`;
  const sample = run(arc);
  assert.equal(sample.status, 0, sample.stderr);
  const fixture = await load(out);
  const rig = bindHydraulics(fixture);
  const arm = fixture.scene.getObjectByName('arm');
  arm.rotation.y = (70 * Math.PI) / 180;
  rig.update();
  assert.equal(rig.limits[0].reason, 'stroke');
  assert(Math.abs(arm.rotation.y + Math.acos((5 - 1.5 ** 2) / 4)) < 1e-8);
  arm.rotation.y = -1.2;
  rig.update();
  assert.equal(rig.limits.length, 0);
  for (const [input, msg] of [
    [arc.replace('1.5,2.7', '2.7,1.5'), /positive increasing/],
    [arc.replace('1.5,2.7', '0,2.7'), /positive increasing/],
    [arc.replace('1.5,2.7', '1.5,1.6'), /outside stroke/],
    [arc.replace('"z",-80,80', '"q",-80,80'), /hinge axis/],
    [arc.replace('"z",-80,80', '"z",80,-80'), /hinge requires/],
    [arc.replace('0,0,-70', '1,0,-70'), /off-axis/],
    [arc.replace('-70', '-70-11*frame'), /frame 1.*outside hinge/],
    [arc.replace('-70', '-70+45*frame'), /frame 1.*outside stroke/],
    [arc.replace('-80,80', '-80,80+frame'), /hinge limits changed/],
    [arc.replace('1.5,2.7', '1.5,2.7+frame'), /binding changed/],
  ]) {
    const bad = run(input, '--animate', 'Limit', '--frames', '2');
    assert.notEqual(bad.status, 0);
    assert.match(bad.stderr + bad.stdout, msg);
  }
} finally {
  rmSync(dir, { recursive: true, force: true });
}
console.log('361 manual poses and 361 playback samples, maximum error (m)', worst);
