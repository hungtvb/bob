// Bundle with esbuild and an embedded static excavator GLB. See HYDRAULICS.md.
import * as T from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { bindHydraulics } from './hydraulics.mjs';
import { bindFourBar } from './fourbar.mjs';

const $ = (id) => document.getElementById(id);
async function start() {
  const bytes = Uint8Array.from(atob(MODEL_BASE64), (c) => c.charCodeAt(0));
  const gltf = await new GLTFLoader().parseAsync(bytes.buffer, '');
  const rig = gltf.scene.getObjectByName('ROCKER') ? bindFourBar(gltf) : bindHydraulics(gltf);
  if (rig.count !== 3) throw Error('Cần ba cụm thủy lực');
  const renderer = new T.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = T.PCFSoftShadowMap;
  renderer.toneMapping = T.ACESFilmicToneMapping;
  $('stage').append(renderer.domElement);
  const scene = new T.Scene();
  const env = new RoomEnvironment();
  const pmrem = new T.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(env).texture;
  scene.environmentIntensity = 0.82;
  env.dispose();
  pmrem.dispose();
  gltf.scene.traverse((o) => {
    if (o.isMesh) o.castShadow = o.receiveShadow = true;
    if (o.isLight) o.visible = false;
  });
  scene.add(gltf.scene);
  const sun = new T.DirectionalLight(0xfff3dc, 2.35);
  sun.position.set(5, 9, 4);
  sun.castShadow = true;
  Object.assign(sun.shadow.camera, { left: -9, right: 9, top: 9, bottom: -9, near: 0.1, far: 30 });
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.normalBias = 0.012;
  scene.add(sun);
  const floor = new T.Mesh(new T.PlaneGeometry(100, 100), new T.ShadowMaterial({ opacity: 0.28 }));
  floor.rotation.x = -Math.PI / 2;
  floor.receiveShadow = true;
  scene.add(floor);
  const camera = new T.PerspectiveCamera(32, 1, 0.1, 140);
  const orbit = new OrbitControls(camera, renderer.domElement);
  orbit.maxPolarAngle = Math.PI * 0.49;
  orbit.maxDistance = 40;
  orbit.minDistance = 2;
  const node = (name) => gltf.scene.getObjectByName(name);
  const settings = [
    ['BOOM', 'Cần chính', 'z', 9, 38, 16],
    ['STICK', 'Cần phụ', 'z', -36, 36, -7],
    ['BUCKET', 'Gầu', 'z', -80, 60, 18],
    ['UPPER_BODY', 'Xoay thân', 'y', -40, 40, 0],
  ];
  let playing = false,
    startTime = 0;
  const fields = settings.map(([name, label, axis, min, max, value]) => {
    const row = document.createElement('label');
    row.innerHTML =
      '<span>' +
      label +
      '</span><output></output><input type="range" min="' +
      min +
      '" max="' +
      max +
      '" value="' +
      value +
      '" step="0.1">';
    $('controls').append(row);
    const input = row.querySelector('input');
    input.oninput = () => {
      pause();
      draw();
    };
    return { input, axis, obj: node(name), output: row.querySelector('output'), value };
  });
  function draw() {
    for (const f of fields) {
      f.obj.rotation[f.axis] = T.MathUtils.degToRad(+f.input.value);
    }
    rig.update();
    const warnings = [];
    for (const f of fields) {
      const stop = rig.limits.find((x) => x.object === f.obj);
      const angle = stop ? +stop.degrees.toFixed(1) : +f.input.value;
      f.output.value = angle + '°';
      f.output.style.color = stop ? '#ae4100' : '';
      if (stop) warnings.push(stop.reason === 'stroke' ? 'Hết hành trình' : 'Chạm giới hạn góc');
    }
    $('status').textContent = warnings[0] || '3 cụm thủy lực';
    $('status').style.color = warnings.length ? '#ffbf37' : '';
    for (const [a, b] of [
      ['LIFT', 'ROD'],
      ['EXTEND', 'EXTEND_ROD'],
      ['CURL', 'CURL_ROD'],
    ]) {
      $(a).textContent =
        node(a).position.distanceTo(node(b).position).toFixed(3).replace('.', ',') + ' m';
    }
    renderer.render(scene, camera);
  }
  function home() {
    const w = $('stage').clientWidth,
      h = $('stage').clientHeight;
    renderer.setSize(w, h);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    orbit.target.set(1.7, 2.22, 0);
    camera.position
      .set(6, 4, 16)
      .normalize()
      .multiplyScalar(Math.max(14.6, 19.5 / camera.aspect))
      .add(orbit.target);
    orbit.update();
    draw();
  }
  function pause() {
    playing = false;
    $('play').textContent = 'Chạy thử';
    renderer.setAnimationLoop(null);
  }
  $('play').onclick = () => {
    if (playing) return pause();
    playing = true;
    $('play').textContent = 'Ⅱ Tạm dừng';
    startTime = performance.now();
    const starts = fields.map((f) => +f.input.value);
    renderer.setAnimationLoop((now) => {
      const t = Math.max(0, now - startTime) / 1000;
      const blend = Math.min(1, t * 1.5);
      const values = [
        17 - 7 * Math.cos(t * 1.3),
        14 * Math.sin(t * 1.3),
        36 * Math.sin(t * 1.3 + 0.7),
        28 * Math.sin(t * 0.75),
      ];
      fields.forEach((f, i) => {
        f.input.value = starts[i] * (1 - blend) + blend * values[i];
      });
      draw();
    });
  };
  $('reset').onclick = () => {
    pause();
    fields.forEach((f) => {
      f.input.value = f.value;
    });
    home();
  };
  orbit.addEventListener('change', draw);
  window.addEventListener('resize', home);
  home();
  $('status').textContent = '3 cụm thủy lực';
}
start().catch((e) => {
  $('status').textContent = 'Lỗi · ' + e.message;
  console.error(e);
});
