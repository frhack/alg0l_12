
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const stage = document.getElementById('stage');
const statusEl = document.getElementById('status');
export async function start(fallback) {
const renderer = new THREE.WebGLRenderer({ antialias:true, alpha:true });
renderer.domElement.addEventListener('webglcontextlost', fallback);
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
stage.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

// Modello in millimetri, Y in alto, fronte verso +X.
const CENTER = new THREE.Vector3(108, 68, 0);
const camera = new THREE.PerspectiveCamera(32, 1, 5, 5000);
const controls = new OrbitControls(camera, renderer.domElement);
controls.target.copy(CENTER);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.enableZoom = true;
controls.minDistance=260;
controls.maxDistance=1100;
controls.enablePan = false;
controls.autoRotateSpeed = 1.2;
const MIN_D = 260, MAX_D = 1100;

const key = new THREE.DirectionalLight(0xffffff, 1.6);
key.position.set(420, 520, 380);
key.castShadow = true;
key.shadow.mapSize.set(1024, 1024);
Object.assign(key.shadow.camera, { left: -260, right: 260, top: 260, bottom: -260, near: 50, far: 1600 });
key.shadow.bias = -0.0005;
scene.add(key);
scene.add(new THREE.HemisphereLight(0xffffff, 0x6a6890, 0.35));

const floor = new THREE.Mesh(new THREE.CircleGeometry(900, 64), new THREE.ShadowMaterial({ opacity: 0.35 }));
floor.rotation.x = -Math.PI / 2;
floor.position.set(CENTER.x, -3, 0);
floor.receiveShadow = true;
scene.add(floor);

const VIEWS = {
  tq:    [ 0.78,  0.34,  0.52],
  front: [ 1.00,  0.12,  0.00],
  left:  [ 0.00,  0.05, -1.00],
  right: [ 0.00,  0.05,  1.00],
  back:  [-1.00,  0.12,  0.00],
  top:   [ 0.02,  1.00,  0.00]
};
let dist = 490;
let tween = null;
function goTo(name, instant) {
  if (!instant) dist = camera.position.distanceTo(CENTER);
  const d = new THREE.Vector3(...VIEWS[name]).normalize().multiplyScalar(dist).add(CENTER);
  if (instant) { camera.position.copy(d); controls.update(); return; }
  tween = { from: camera.position.clone(), to: d, t0: performance.now(), ms: 650 };
}
goTo('tq', true);

const displays = [];
const skins = [];                       // scocca e mascherina: diventano trasparenti nella vista interna
let screensOn = true;
const offMat = new THREE.MeshStandardMaterial({ color: 0x050506, roughness: 0.12, metalness: 0 });

const gltf = await new GLTFLoader().loadAsync(document.querySelector('#model a[download]').href);
    gltf.scene.traverse((o) => {
      if (!o.isMesh) return;
      const mname = o.material.name || '';
      // The CadQuery exporter stores the palette as sRGB fractions.
      if (!o.material.map) o.material.color.convertSRGBToLinear();
      if (/display/.test(o.name) || /display/.test(mname)) {
        const map = o.material.map;
        map.magFilter = THREE.NearestFilter;
        map.colorSpace = THREE.SRGBColorSpace;
        o.material = new THREE.MeshBasicMaterial({ map, toneMapped: false });
        o.userData.on = o.material;
        displays.push(o);
        return;
      }
      o.castShadow = true;
      o.receiveShadow = true;
      if (mname === 'scocca' || mname === 'mascherina') skins.push(o);
    });
    scene.add(gltf.scene);
    statusEl.remove();

document.getElementById('bar').hidden=false;
const mac = document.getElementById('mac');
mac.onclick = () => {
  const isolate = mac.getAttribute('aria-pressed') !== 'true';
  press(mac, isolate);
  gltf.scene.traverse(o => {
    if (o.isMesh) o.visible = !isolate || o.name === 'macmini';
  });
};
const press = (btn, on) => btn.setAttribute('aria-pressed', String(on));
document.querySelectorAll('#bar [data-view]').forEach((b) => b.addEventListener('click', () => { setSpin(false); goTo(b.dataset.view); }));

const spinBtn = document.getElementById('spin');
function setSpin(on) { controls.autoRotate = on; press(spinBtn, on); }
spinBtn.addEventListener('click', () => setSpin(!controls.autoRotate));

const screenBtn = document.getElementById('screen');
screenBtn.addEventListener('click', () => {
  screensOn = !screensOn;
  press(screenBtn, screensOn);

  displays.forEach((d) => { d.material = screensOn ? d.userData.on : offMat; });
});

const xrayBtn = document.getElementById('xray');
let xray = false;
xrayBtn.addEventListener('click', () => {
  if (mac.getAttribute('aria-pressed') === 'true') mac.click();
  xray = !xray;
  press(xrayBtn, xray);
  skins.forEach((o) => {
    o.material.transparent = xray;
    o.material.opacity = xray ? 0.2 : 1;
    o.material.depthWrite = !xray;
    o.material.needsUpdate = true;
    o.castShadow = !xray;
  });
});

function zoom(f) {
  const v = camera.position.clone().sub(CENTER);
  dist = Math.min(MAX_D, Math.max(MIN_D, v.length() * f));
  tween = { from: camera.position.clone(), to: v.normalize().multiplyScalar(dist).add(CENTER), t0: performance.now(), ms: 250 };
}
document.getElementById('zin').addEventListener('click', () => zoom(0.8));
document.getElementById('zout').addEventListener('click', () => zoom(1.25));
renderer.domElement.addEventListener('pointerdown', () => { tween = null; });

let dirty = true;
controls.addEventListener("change", () => { dirty = true; });
document.getElementById("bar").addEventListener("click", () => { dirty = true; });
function resize() {
  dirty = true;
  const w = stage.clientWidth, h = stage.clientHeight;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.fov = w < h ? 39 : 32;
  camera.updateProjectionMatrix();
}
new ResizeObserver(resize).observe(stage);
resize();

let visible = false;
new IntersectionObserver(([entry]) => { visible = entry.isIntersecting; }).observe(stage);
renderer.setAnimationLoop(() => {
  if (!visible) return;
  if (tween) {
    const k = Math.min(1, (performance.now() - tween.t0) / tween.ms);
    const e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
    const a = tween.from.clone().sub(CENTER), b = tween.to.clone().sub(CENTER);
    const dir = a.clone().normalize().lerp(b.clone().normalize(), e).normalize();
    camera.position.copy(dir.multiplyScalar(a.length() + (b.length() - a.length()) * e).add(CENTER));
    if (k >= 1) tween = null;
  }
  controls.update();
  if (!dirty) return;
  dirty = false;
  renderer.render(scene, camera);
});
}
