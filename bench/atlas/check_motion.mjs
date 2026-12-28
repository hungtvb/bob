// node check_motion.mjs BOB [HAUL.glb] [BOB_P38]
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {readFileSync} from 'node:fs';
import {AnimationMixer, LoopOnce, Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {validateBytes} from 'gltf-validator';
import {mkdtempSync, rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';

const [, , bob, truck, old = bob] = process.argv;
const folder = mkdtempSync(join(tmpdir(), 'bob-motion-'));
const out = join(folder, 'sample.glb');
function run(input, args = [], exe = bob, error) {
    const r = spawnSync(exe, ['eval', '--scene', '--out', out, ...args, '-'], {input, encoding:'utf8'});
    if (error) {
        assert.notEqual(r.status, 0);
        assert.match(r.stderr + r.stdout, error);
        return;
    }
    assert.equal(r.status, 0, r.stderr);
    return readFileSync(out);
}
async function load(bytes) {
    const {issues} = await validateBytes(bytes);
    assert.equal(issues.numErrors + issues.numWarnings, 0, JSON.stringify(issues.messages.slice(0, 4)));
    const {scene, animations} = await new GLTFLoader().parseAsync(Uint8Array.from(bytes).buffer, '');
    const mixer = new AnimationMixer(scene);
    if (animations.length) {
        const action = mixer.clipAction(animations[0]).setLoop(LoopOnce, 1);
        action.clampWhenFinished = true;
        action.play();
    }
    return (t, name) => {
        mixer.setTime(t);
        scene.updateMatrixWorld(true);
        return scene.getObjectByName(name);
    };
}
function points(obj) {
    return Array.from({length:obj.geometry.attributes.position.count}, (_, i) =>
        obj.localToWorld(obj.getVertexPosition(i, new Vector3())));
}
let worst = 0;
function near(a,b) {
    const error = a.distanceTo(b);
    worst = Math.max(worst, error);
    assert(error < 3e-6, JSON.stringify({a,b,error}));
}
const clip = ['--animate','Test','--frames','5','--fps','4'];
async function check() {
    const base = 'part=box(1,.3,.2,at=(3,1,2))\n';
    for (const [src, msg] of [
        ['motion("missing")', /unknown part/],
        ['motion("part")\nmotion("part")', /duplicate/],
        ['motion("part",pivot=(frame,0,0))', /pivot changed/],
        ['motion("part",scale=(1,0,1))', /positive/],
        ['motion("part",rotate=(1,2))', /must be/],
    ]) run(base+src, clip, bob, msg);

    const hybrid = 'part=box(1+frame*.1,.3,.2,at=(3,1,2))\n' +
        'motion("part",pivot=(2,-1,.5),translate=(frame,2,-1),rotate=(31,22+frame*10,47),scale=(1.2,1+frame*.1,2))';
    const mixed = await load(run(hybrid, clip));
    for (let i=0; i<=4; i++) {
        const still = await load(run(hybrid.replaceAll('frame', String(i))));
        const reference = points(still(0,'part'));
        points(mixed(i/4,'part')).forEach((p,j) => near(p, reference[j]));
    }
    const turn = await load(run(base+'motion("part",pivot=(2,1,2),rotate=(0,0,(350+frame*40)%360))',
        [...clip,'--keys','0,1,2,3=1,4=0']));
    for (const [t,deg] of [[0,-10],[.125,10],[.5,70],[.75,30],[1,-10]]) {
        const p = turn(t,'part').localToWorld(new Vector3(1,0,0));
        const a = deg*Math.PI/180;
        near(p,new Vector3(2+Math.cos(a),2,-1-Math.sin(a)));
    }

    const args = ['--animate','Test','--frames','31','--fps','30'];
    for (const shape of ['box(4,2,.15,at=(2,0,1))','cyl(.6,.4,axis=y,segs=40,at=(0,0,1))']) {
        const prefix = 'part='+shape;
        const before = run(prefix+' | rot(0,frame*3,0,origin=(0,0,1))',args,old);
        const after = run(prefix+'\nmotion("part",pivot=(0,0,1),rotate=(0,frame*3,0))',args);
        const a = await load(before), b = await load(after);
        assert.equal(b(0,'part').morphTargetInfluences, undefined);
        for (let i=0; i<=30; i++) {
            const expected = points(a(i/30,'part'));
            points(b(i/30,'part')).forEach((p,j)=>near(p,expected[j]));
        }
        console.log(shape, before.length, after.length);
    }
    if (truck) {
        const get = await load(readFileSync(truck));
        for (let i=0; i<=150; i++) {
            const t=i/30, x=get(t,'CHASSIS').position.x;
            const bed=get(t,'BED');
            near(bed.position,new Vector3(x-3.05,1.4,0));
            near(bed.localToWorld(new Vector3(3.61,0,0)),get(t,'PISTON').position);
            for (const [j,axle] of [2.47,-1.09,-2.53].entries()) {
                for (const part of ['RUBBER','RIMS','BOLTS']) {
                    const node=get(t,part+'_'+j);
                    near(node.position,new Vector3(x+axle,.6,0));
                    near(node.localToWorld(new Vector3(1,0,0)),
                        new Vector3(x+axle+Math.cos(x/.6),.6-Math.sin(x/.6),0));
                }
            }
        }
    }
    console.log('Maximum error (m)',worst);
}
try { await check(); } finally { rmSync(folder, {recursive:true,force:true}); }
