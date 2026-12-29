// node check_static.mjs BOB P310 bench/atlas/excavator.pipe Dig.glb [prior.pipe]
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {mkdtempSync, readFileSync, rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {AnimationMixer, LoopOnce, Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {validateBytes} from 'gltf-validator';

const [, , bob, prior, source, clip, priorSource = source] = process.argv;
const folder = mkdtempSync(join(tmpdir(), 'bob-static-'));
const file = name => join(folder, name);
const read = name => readFileSync(file(name));
const previous = readFileSync(priorSource, "utf8");
const pipe = readFileSync(source, 'utf8');
function run(exe, input, ...args) {
    execFileSync(exe, ['eval', '-q', ...args, '-'], {input});
}
async function load(bytes, count) {
    const {issues} = await validateBytes(bytes);
    assert.equal(issues.numErrors + issues.numWarnings, 0, JSON.stringify(issues.messages.slice(0,4)));
    const result = await new GLTFLoader().parseAsync(Uint8Array.from(bytes).buffer, '');
    assert.equal(result.animations.length, count);
    result.scene.updateMatrixWorld(true);
    return result;
}
let worst = 0;
function compare(a,b) {
    const delta = a.distanceTo(b);
    worst = Math.max(worst, delta);
    assert(delta < 3e-6, JSON.stringify({a,b,delta}));
}
function vertices(a,b) {
    const n = a.geometry.attributes.position.count;
    assert.equal(n,b.geometry.attributes.position.count);
    const p = new Vector3(), q = new Vector3();
    for (let i=0; i<n; i++) {
        compare(a.getVertexPosition(i,p).applyMatrix4(a.matrixWorld),
                b.getVertexPosition(i,q).applyMatrix4(b.matrixWorld));
    }
}
async function check() {
    const {scene,animations} = await load(readFileSync(clip),1);
    const mixer = new AnimationMixer(scene);
    const action = mixer.clipAction(animations[0]).setLoop(LoopOnce,1);
    action.clampWhenFinished = true;
    action.play();
    const names = [];
    scene.traverse(obj => { if (obj.isMesh) names.push(obj.name); });
    assert.equal(names.length,37);
    assert(pipe.includes('(t-a)'));
    for (const frame of [0,16,45,60,90,111,136,165,180]) {
        const input = pipe.replace('(t-a)', '('+frame+'/30-a)');
        run(bob,input,'--scene','--out',file('static.glb'));
        run(prior,previous.replace('(t-a)', '('+frame+'/30-a)'),'--scene','--out',file('baked.glb'));
        const {scene: rig} = await load(read('static.glb'),0);
        const {scene: baked} = await load(read('baked.glb'),0);
        mixer.setTime(frame/30);
        scene.updateMatrixWorld(true);
        assert.deepEqual(rig.children.filter(o=>o.isMesh).map(o=>o.name),['EXCAVATOR_ROOT']);
        for (const name of names) {
            const mesh = rig.getObjectByName(name);
            const animated = scene.getObjectByName(name);
            assert.equal(mesh.parent.name,animated.parent.name);
            compare(mesh.getWorldPosition(new Vector3()),animated.getWorldPosition(new Vector3()));
            vertices(mesh,animated);
            const reference = baked.getObjectByName(name);
            if (reference) vertices(mesh,reference);
            else assert(name === 'CURL' || name.startsWith('CURL_'));
        }
        // Edit a static joint directly. Its own origin stays fixed, the
        // bucket follows, and the independent tracks stay put.
        const pos = name=>rig.getObjectByName(name).getWorldPosition(new Vector3());
        const start = pos('BOOM'), tip = pos('BUCKET'), fixed = pos('TREAD_L');
        rig.getObjectByName('BOOM').rotateZ(.3);
        rig.updateMatrixWorld(true);
        compare(start,pos('BOOM'));
        compare(fixed,pos('TREAD_L'));
        assert(tip.distanceTo(pos('BUCKET')) > .3);
    }
    const custom = `child=box(.5,at=(3,0,1))
parent=box(1,at=(1,0,1))
motion("child",parent="parent",pivot=(2,0,1),rotate=(15,25,0))
motion("parent",pivot=(1,0,1),translate=(1,2,0),rotate=(0,28,41),scale=(2,1,1.5))`;
    for (const [exe,prefix] of [[prior,'old'],[bob,'new']]) {
        run(exe,custom,'--scene','--out',file(prefix+'.obj'),'--out',file(prefix+'.glb'),
            '--out',file(prefix+'.stl'),'--out',file(prefix+'2.GLB'),
            '--render',file(prefix+'.png'),'--size','128','--spp','2');
        run(exe,custom,'--out',file(prefix+'Last.glb'));
    }
    for (const ext of ['.png','.stl','.obj','Last.glb']) assert.deepEqual(read('new'+ext),read('old'+ext));
    assert.deepEqual(read('new.glb'),read('new2.GLB'));
    const {scene: result} = await load(read('new.glb'),0);
    const {scene: old} = await load(read('old.glb'),0);
    assert.equal(result.getObjectByName('child').parent.name,'parent');
    vertices(result.getObjectByName('child'),old.getObjectByName('child'));
    console.log('9 poses x 37 meshes, mixed formats and direct edits passed. Max error (m)',worst);
}
try { await check(); } finally { rmSync(folder,{recursive:true,force:true}); }
