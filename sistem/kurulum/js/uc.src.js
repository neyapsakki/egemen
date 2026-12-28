// Bilgin Depo 2.1 — 3 boyutlu dosya izleyicisi (.glb / .stl). three.js (MIT) ile. Derleme: kurulum/js/DERLE.md
import { AmbientLight, Box3, Color, DirectionalLight, GridHelper, HemisphereLight, Mesh, MeshStandardMaterial, PCFSoftShadowMap, PMREMGenerator, PerspectiveCamera, PlaneGeometry, Scene, ShadowMaterial, Vector3, WebGLRenderer } from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { STLLoader } from 'three/examples/jsm/loaders/STLLoader.js';

export async function ac(kap, adres, ad, bitti) {
  const c = new WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
  c.setPixelRatio(Math.min(devicePixelRatio, 2)); c.shadowMap.enabled = true; c.shadowMap.type = PCFSoftShadowMap;
  c.domElement.style.cssText = 'width:100%;height:100%;display:block;touch-action:none'; kap.appendChild(c.domElement);
  const s = new Scene(); s.environment = new PMREMGenerator(c).fromScene(new RoomEnvironment(), 0.04).texture; s.environmentIntensity = 0.55;
  s.add(new HemisphereLight(0xffffff, 0x8894a8, 0.6), new AmbientLight(0xffffff, 0.15));
  const isik = new DirectionalLight(0xffffff, 1.9); isik.castShadow = true; isik.shadow.mapSize.set(1024, 1024); isik.shadow.bias = -0.0005; s.add(isik, isik.target);
  const kam = new PerspectiveCamera(40, 1, 0.01, 1000), kon = new OrbitControls(kam, c.domElement); kon.enableDamping = true; kon.dampingFactor = 0.08;
  let durdu = false, ciz = 3; const iste = () => { ciz = 3; };
  kon.addEventListener('change', iste);
  const boy = () => { const g = kap.clientWidth || 1, y = kap.clientHeight || 1; c.setSize(g, y, false); kam.aspect = g / y; kam.updateProjectionMatrix(); iste(); };
  const goz = new ResizeObserver(boy); goz.observe(kap);
  const y = await fetch(adres, { credentials: 'same-origin' }); if (!y.ok) throw new Error('Dosya okunamadı (' + y.status + ')');
  const veri = await y.arrayBuffer(), stl = /\.stl$/i.test(ad); let m;
  if (stl) { const g = new STLLoader().parse(veri); if (!g.hasAttribute('normal')) g.computeVertexNormals(); m = new Mesh(g, new MeshStandardMaterial({ color: 0x6f9fd8, roughness: 0.6, metalness: 0.05 })); m.rotation.x = -Math.PI / 2; }
  else { m = (await new GLTFLoader().parseAsync(veri, '')).scene; }
  m.updateMatrixWorld(true); const k = new Box3().setFromObject(m), b = k.getSize(new Vector3()), en = Math.max(b.x, b.y, b.z) || 1, o = 2 / en;
  m.scale.multiplyScalar(o); m.position.multiplyScalar(o); m.updateMatrixWorld(true);      // her model aynı boyda görünür; ölçü yazıda kalır
  const k2 = new Box3().setFromObject(m), orta = k2.getCenter(new Vector3()); m.position.sub(new Vector3(orta.x, k2.min.y, orta.z)); m.updateMatrixWorld(true);
  let ucgen = 0; m.traverse((x) => { if (x.isMesh) { x.castShadow = x.receiveShadow = true; ucgen += (x.geometry.index ? x.geometry.index.count : x.geometry.attributes.position.count) / 3; } });
  s.add(m);
  const yer = new Mesh(new PlaneGeometry(12, 12), new ShadowMaterial({ opacity: 0.22 })); yer.rotation.x = -Math.PI / 2; yer.receiveShadow = true; s.add(yer);
  const izg = new GridHelper(6, 24, new Color(0x8894a8), new Color(0x8894a8)); izg.material.transparent = true; izg.material.opacity = 0.18; izg.position.y = -0.001; s.add(izg);
  const h2 = b.y * o; isik.position.set(2.2, h2 + 3, 2.6); isik.target.position.set(0, h2 / 2, 0); Object.assign(isik.shadow.camera, { left: -2.4, right: 2.4, top: 2.4, bottom: -2.4, far: 12 }); isik.shadow.camera.updateProjectionMatrix();
  const bas = () => { const r = Math.hypot(b.x, b.y, b.z) * o / 2, dar = Math.min(1, kam.aspect), u = r / Math.sin((40 * Math.PI / 180) / 2) / dar * 1.05; kon.target.set(0, h2 / 2, 0); kam.position.set(u * 0.62, h2 / 2 + u * 0.38, u * 0.69); kon.minDistance = r * 0.4; kon.maxDistance = u * 4; kon.update(); iste(); };
  boy(); bas();
  c.setAnimationLoop(() => { if (durdu) return; kon.update(); if (ciz > 0 || kon.autoRotate) { ciz--; c.render(s, kam); } });      // hareket yokken çizmez: pil yemez
  const mm = (x) => (x >= 100 ? Math.round(x) : Math.round(x * 10) / 10).toLocaleString('tr-TR');
  const kat = stl ? 1 : 1000;      // STL mm; glTF metre
  const r = { olcu: [stl ? b.x : b.x, stl ? b.z : b.z, b.y].map((x) => mm(x * kat)).join(' × ') + ' mm', ucgen: Math.round(ucgen), bas, dondur: () => { kon.autoRotate = !kon.autoRotate; iste(); return kon.autoRotate; },
    kapat: () => { durdu = true; c.setAnimationLoop(null); goz.disconnect(); kon.dispose(); c.dispose(); c.forceContextLoss(); } };
  if (bitti) bitti(r); return r;
}
