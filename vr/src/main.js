/* =========================================================
   DERNIER BASTION · VR
   Le joueur est l'homme sur le toit du bastion. Il vise et tire lui-même ;
   la nuit, les tours tirent seules ; le jour, une table de commandement
   sert à acheter armes, tours et améliorations.
   Fonctionne dans le navigateur du Meta Quest (WebXR) et à l'ordinateur.
   Source : vr/src/main.js · build : vr/build.sh → vr/jeu-vr.js
   ========================================================= */
import {
  WebGLRenderer, Scene, PerspectiveCamera, Group, Color, FogExp2, HemisphereLight, DirectionalLight, SpotLight, PointLight,
  Mesh, InstancedMesh, BoxGeometry, CylinderGeometry, SphereGeometry, PlaneGeometry, ConeGeometry, CircleGeometry,
  BufferGeometry, BufferAttribute, MeshLambertMaterial, MeshBasicMaterial, PointsMaterial, Points, LineBasicMaterial,
  LineSegments, CanvasTexture, Vector3, Matrix4, Quaternion, Euler, Object3D, AdditiveBlending, BackSide, DoubleSide,
  SRGBColorSpace, MeshPhongMaterial,
} from 'three';
import { M, part, merge, BOX, CYL, CYL6, PLANE, VC, canvasTex, mulberry, buildWorld, buildBastion, bagRing, zombieGeo, ZVAR, texMuzzle, texBlood, texSmoke } from './art.js';

/* ---------- Réglages ---------- */
const ROOF = 3;          // hauteur du toit (m)
const BR = 3.6;          // demi-côté du bastion
const WAVES = 8;
const HEAD_MUL = 2.2, LEG_MUL = 0.7;
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
const rand = Math.random;
const lerp = (a, b, k) => a + (b - a) * k;
const fmt = n => Math.floor(n).toLocaleString('fr-FR');

// trajets (x, z) en mètres ; le bastion est au centre
const PATHS = {
  N: { name: 'Nord', from: 1, pts: [[-2, -48], [-2, -24], [2.5, -14], [0, -BR - 0.5]] },
  S: { name: 'Sud', from: 3, pts: [[3, 48], [3, 22], [-1.5, 12], [0, BR + 0.5]] },
  E: { name: 'Est', from: 5, pts: [[48, -3], [22, -3], [12, 2], [BR + 0.5, 0]] },
};
for (const k in PATHS) {
  const P = PATHS[k]; P.seg = []; let L = 0;
  for (let i = 0; i < P.pts.length - 1; i++) {
    const [x0, z0] = P.pts[i], [x1, z1] = P.pts[i + 1], l = Math.hypot(x1 - x0, z1 - z0);
    P.seg.push({ x0, z0, dx: (x1 - x0) / l, dz: (z1 - z0) / l, l, s0: L }); L += l;
  }
  P.len = L;
}
function pathPos(P, s, lane, out) {
  s = clamp(s, 0, P.len);
  let g = P.seg[P.seg.length - 1];
  for (const q of P.seg) if (s <= q.s0 + q.l) { g = q; break; }
  const u = s - g.s0;
  // la file se resserre en arrivant contre le mur
  const k = Math.min(1, (P.len - s) / 6) * 0.5 + 0.5;
  out.x = g.x0 + g.dx * u - g.dz * lane * k;
  out.z = g.z0 + g.dz * u + g.dx * lane * k;
  out.rot = Math.atan2(-g.dx, -g.dz);
  return out;
}

const ZT = {
  walker: { n: 'Rôdeur', hp: 34, sp: 1.25, dmg: 6, rw: 5, sc: 1, skin: 0x7d8a62, cloth: 0x3d4650, pants: 0x2b2c30, cap: 150, wt: 1 },
  runner: { n: 'Coureur', hp: 24, sp: 2.7, dmg: 5, rw: 6, sc: 0.93, skin: 0xa8ad80, cloth: 0x5b4636, pants: 0x34302a, cap: 60, wt: 1 },
  brute: { n: 'Brute', hp: 650, sp: 0.85, dmg: 24, rw: 40, sc: 1.5, skin: 0x8a4a36, cloth: 0x2e2a26, pants: 0x1f1d1b, cap: 12, wt: 3 },
  boss: { n: 'Abomination', hp: 3200, sp: 0.7, dmg: 45, rw: 200, sc: 2.1, skin: 0x5a3560, cloth: 0x1e1420, pants: 0x140e16, cap: 2, wt: 6 },
};
const WP = {
  pistol: { s: 'Pistolet', n: 'Pistolet 9 mm', kind: 'mag', auto: false, rate: 6, dmg: 14, mag: 17, rel: 1.3, spread: 0.003, pellets: 1, cost: 0, kick: 0.05, hap: 0.35 },
  rifle: { s: "Fusil d'assaut", n: "Fusil d'assaut 5,56 mm", kind: 'mag', auto: true, rate: 10, dmg: 15, mag: 30, rel: 2.1, spread: 0.007, pellets: 1, cost: 350, kick: 0.03, hap: 0.28 },
  shotgun: { s: 'Fusil à pompe', n: 'Fusil à pompe cal. 12', kind: 'tube', auto: false, rate: 1.4, dmg: 10, mag: 6, rel: 2.6, spread: 0.05, pellets: 9, cost: 500, kick: 0.12, hap: 0.85 },
  gl: { s: 'Lance-grenades', n: 'Lance-grenades 40 mm', kind: 'cyl', auto: false, rate: 1.3, dmg: 120, mag: 6, rel: 3.2, gren: true, rad: 3.6, cost: 800, kick: 0.1, hap: 0.7 },
};
const WP_ORDER = ['pistol', 'rifle', 'shotgun', 'gl'];
const TW = {
  mg: { n: 'Mitrailleuse 7,62', cost: 250, dmg: 7, rate: 6, range: 18, belt: 100, change: 4 },
  mortar: { n: 'Mortier', cost: 450, dmg: 75, rad: 3.4, rate: 0.4, range: 36, min: 7 },
};
const SLOTS = [[-5.5, -9], [6, -8.5], [-6, 8.5], [6.5, 9.5], [9.5, -6.5], [9.5, 6], [-9.5, -3.5], [-9, 4]];
const LAMPS = [[-4.5, -17], [5, -29], [6, 15.5], [-2.5, 29], [17, -6.5], [29, 0.5], [-5, 3.5], [5.5, -4]];
const LAMP_R = () => (G.up.lamps ? 6.5 : 5);
const LAMP_HP = () => (G.up.lamps ? 90 : 30);

/* ---------- État ---------- */
let G = null;
function fresh() {
  return {
    mode: 'day', wave: 0, money: 250, hp: 1000, hpMax: 1000, owned: { pistol: true }, wp: 'pistol',
    mag: {}, ch: {}, held: null, pull: null, drops: [], php: 100, phpMax: 100, hurtT: 0, safeT: 0, climbSaid: {}, reloadT: 0, cd: 0, zombies: [], queue: [], wt: 0, total: 0,
    towers: [], lamps: LAMPS.map(([x, z]) => ({ x, z, hp: 30, broken: false })), up: {},
    stress: 0, fat: 0, night: 0, sel: -1, rep: { kills: 0, shots: 0, hits: 0, heads: 0 }, t: 0, torch: true,
  };
}

/* ---------- Rendu ---------- */
const renderer = new WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = SRGBColorSpace;
renderer.xr.enabled = true;
renderer.xr.setReferenceSpaceType('local-floor');
document.getElementById('app').appendChild(renderer.domElement);

const scene = new Scene();
const fog = new FogExp2(0x0b1020, 0.03);
scene.fog = fog;
scene.background = new Color(0x0b1020);
const camera = new PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.05, 260);
const rig = new Group(); rig.position.set(0, ROOF, 0); scene.add(rig);
rig.add(camera); camera.position.set(0, 1.65, 0);

const hemi = new HemisphereLight(0x8fa6d8, 0x2a241c, 0.5); scene.add(hemi);
const moon = new DirectionalLight(0x9fb4e8, 0.6); moon.position.set(-30, 50, -20); scene.add(moon);
const torch = new SpotLight(0xfff1d6, 0, 0, 0.34, 0.45, 1.6); scene.add(torch); scene.add(torch.target);
const flashL = new PointLight(0xffc36a, 0, 0, 2); scene.add(flashL);
const boomL = new PointLight(0xff9a40, 0, 0, 2); scene.add(boomL);
const baseL = new PointLight(0xffd08a, 0, 0, 2); baseL.position.set(0, ROOF + 2.6, 0); scene.add(baseL);

/* ---------- Ciel, sol, routes, ville en ruine, bastion (habillage dans art.js) ---------- */
const W = buildWorld(scene, PATHS, pathPos, ROOF, BR);
const BAS = buildBastion(scene, ROOF, BR);
baseL.position.set(BR - 0.5, ROOF + 2.4, BR - 0.5);

/* ---------- Lampadaires : cassables, ils dessinent des flaques et des cônes de lumière ---------- */
const poolTex = (() => { const t = canvasTex(128, 128), g = t.x; const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,214,150,0.9)'); gr.addColorStop(0.5, 'rgba(255,190,110,0.35)'); gr.addColorStop(1, 'rgba(255,170,90,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); t.t.needsUpdate = true; return t.t; })();
const coneTex = (() => { const t = canvasTex(64, 128), g = t.x, gr = g.createLinearGradient(0, 0, 0, 128); gr.addColorStop(0, 'rgba(255,220,160,0.55)'); gr.addColorStop(1, 'rgba(255,200,130,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 128); t.t.needsUpdate = true; return t.t; })();
scene.add(new Mesh(merge(LAMPS.flatMap(([x, z]) => [
  part(CYL, 0x2a2b2d, M(x, 1.7, z, 0, 0, 0, 0.12, 3.4, 0.12)), part(CYL, 0x2a2b2d, M(x, 0.15, z, 0, 0, 0, 0.26, 0.3, 0.26)),
  part(BOX, 0x2a2b2d, M(x, 3.4, z + 0.3, 0, 0, 0, 0.18, 0.12, 0.8)), part(BOX, 0x3a3b3d, M(x, 3.36, z + 0.6, 0, 0, 0, 0.34, 0.08, 0.46)),
])), VC));
const lampObjs = LAMPS.map(([x, z]) => {
  const grp = new Group(); grp.position.set(x, 0, z);
  const bulb = new Mesh(new BoxGeometry(0.26, 0.04, 0.38), new MeshBasicMaterial({ color: 0xffe2a8 })); bulb.position.set(0, 3.31, 0.6);
  const pool = new Mesh(new CircleGeometry(1, 24), new MeshBasicMaterial({ map: poolTex, transparent: true, blending: AdditiveBlending, depthWrite: false, opacity: 0.6 }));
  pool.rotation.x = -Math.PI / 2; pool.position.set(0, 0.04, 0.6);
  const cone = new Mesh(new ConeGeometry(1, 3.3, 20, 1, true), new MeshBasicMaterial({ map: coneTex, transparent: true, blending: AdditiveBlending, depthWrite: false, side: DoubleSide, opacity: 0.3, fog: true }));
  cone.position.set(0, 1.62, 0.6);
  grp.add(bulb, pool, cone); scene.add(grp);
  return { grp, bulb, pool, cone };
});

/* ---------- Zombies : maillages instanciés par variante (corps, jambes, yeux) ---------- */
const ZM = {};
const eyeMat = new MeshBasicMaterial({ vertexColors: true, fog: false });
for (const k in ZT) {
  const T = ZT[k], vars = ZVAR[k], cap = Math.ceil(T.cap / vars.length) + 4;
  const mk = (geo, mat) => { const m = new InstancedMesh(geo, mat, cap); m.frustumCulled = false; m.count = 0; for (let i = 0; i < cap; i++) m.setColorAt(i, new Color(1, 1, 1)); scene.add(m); return m; };
  ZM[k] = vars.map(V => { const g = zombieGeo(k, V); return { body: mk(g.body, VC), legL: mk(g.legL, VC), legR: mk(g.legR, VC), eyes: mk(g.eyes, eyeMat), cap }; });
}
const _m = new Matrix4(), _base = new Matrix4(), _t = new Matrix4(), _r = new Matrix4(), _q = new Quaternion(), _e = new Euler(), _v = new Vector3(), _s = new Vector3(), _c = new Color();
const HIP_UP = new Matrix4().makeTranslation(0, 0.82, 0), HIP_DOWN = new Matrix4().makeTranslation(0, -0.82, 0);
function drawZombies() {
  const n = {}; for (const k in ZT) n[k] = ZM[k].map(() => 0);
  for (const z of G.zombies) {
    const T = ZT[z.type], v = z.var || 0, meshes = ZM[z.type][v], i = n[z.type][v];
    if (i >= meshes.cap) continue;
    n[z.type][v]++;
    const sc = T.sc;
    _e.set(z.fall, z.rot, 0, 'YXZ'); _q.setFromEuler(_e);
    _base.compose(_v.set(z.x, z.y, z.z), _q, _s.set(sc, sc, sc));
    const moving = z.state === 'walk' || (z.state === 'roof' && !z.ratk);
    const bob = moving ? Math.abs(Math.sin(z.ph)) * 0.05 : 0;
    // buste : penché en avant, roulis de démarche, coups pendant l'attaque, collé au mur pendant l'escalade
    const hitting = z.state === 'atk' || (z.state === 'roof' && z.ratk);
    const lean = z.state === 'climb' ? -0.75 + Math.sin(z.ph) * 0.15 : -0.2 - (hitting ? 0.25 + Math.sin(z.ph * 2.2) * 0.2 : 0);
    _r.makeRotationFromEuler(_e.set(lean, 0, Math.sin(z.ph * 0.5) * 0.07, 'XYZ'));
    _m.multiplyMatrices(_base, HIP_UP).multiply(_r).multiply(HIP_DOWN).multiply(_t.makeTranslation(0, bob, 0));
    z.mb = z.mb || new Matrix4(); z.mb.copy(_m);
    meshes.body.setMatrixAt(i, _m); meshes.eyes.setMatrixAt(i, _m);
    const sw = moving || z.state === 'climb' || z.state === 'over' ? Math.sin(z.ph) * (z.state === 'climb' ? 0.8 : 0.55) : 0;
    _m.multiplyMatrices(_base, _t.makeTranslation(-0.11, 0.82 + bob, 0)).multiply(_r.makeRotationX(sw)); meshes.legL.setMatrixAt(i, _m);
    _m.multiplyMatrices(_base, _t.makeTranslation(0.11, 0.82 + bob, 0)).multiply(_r.makeRotationX(-sw)); meshes.legR.setMatrixAt(i, _m);
    const f = (z.hitT > 0 ? 2.4 : z.state === 'die' ? 0.6 : 1) * (z.tint || 1);
    _c.setRGB(f, f * (z.tintG || 1), f);
    meshes.body.setColorAt(i, _c);
    meshes.eyes.setColorAt(i, z.state === 'die' ? _c.setRGB(0.05, 0.05, 0.05) : _c.setRGB(1, 1, 1));
  }
  for (const k in ZT) ZM[k].forEach((m, v) => {
    for (const im of [m.body, m.legL, m.legR, m.eyes]) { im.count = n[k][v]; im.instanceMatrix.needsUpdate = true; if (im.instanceColor) im.instanceColor.needsUpdate = true; }
  });
}

/* ---------- Effets : particules, traçantes, explosions ---------- */
const PN = 500, pPos = new Float32Array(PN * 3), pCol = new Float32Array(PN * 3), pVel = new Float32Array(PN * 3), pLife = new Float32Array(PN);
const pGeo = new BufferGeometry(); pGeo.setAttribute('position', new BufferAttribute(pPos, 3)); pGeo.setAttribute('color', new BufferAttribute(pCol, 3));
const parts = new Points(pGeo, new PointsMaterial({ size: 0.09, vertexColors: true, transparent: true, depthWrite: false }));
parts.frustumCulled = false; scene.add(parts);
for (let i = 0; i < PN; i++) pPos[i * 3 + 1] = -100;
let pNext = 0;
function burst(x, y, z, n, col, spd, up) {
  const c = new Color(col);
  for (let k = 0; k < n; k++) {
    const i = pNext; pNext = (pNext + 1) % PN;
    pPos[i * 3] = x; pPos[i * 3 + 1] = y; pPos[i * 3 + 2] = z;
    pVel[i * 3] = (rand() - 0.5) * spd; pVel[i * 3 + 1] = rand() * spd * (up || 0.6); pVel[i * 3 + 2] = (rand() - 0.5) * spd;
    pCol[i * 3] = c.r; pCol[i * 3 + 1] = c.g; pCol[i * 3 + 2] = c.b; pLife[i] = 0.5 + rand() * 0.6;
  }
}
// douille éjectée à droite de l'arme
const BRASS = new Color(0xd8a840);
function casing(p, right, up) {
  const i = pNext; pNext = (pNext + 1) % PN;
  pPos[i * 3] = p.x; pPos[i * 3 + 1] = p.y; pPos[i * 3 + 2] = p.z;
  pVel[i * 3] = right.x * 1.8 + up.x * 1.2 + (rand() - 0.5) * 0.4; pVel[i * 3 + 1] = right.y * 1.8 + up.y * 1.8 + rand() * 0.5; pVel[i * 3 + 2] = right.z * 1.8 + up.z * 1.2 + (rand() - 0.5) * 0.4;
  pCol[i * 3] = BRASS.r; pCol[i * 3 + 1] = BRASS.g; pCol[i * 3 + 2] = BRASS.b; pLife[i] = 2.5;
}
// flaques de sang au sol, en anneau de 120
const DN = 120, decals = new InstancedMesh(PLANE, new MeshLambertMaterial({ map: texBlood(), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }), DN);
decals.frustumCulled = false; decals.count = 0; decals.renderOrder = 1; scene.add(decals);
let dNext = 0;
function decal(x, y, z, size) {
  _m.compose(_v.set(x, y + 0.025, z), _q.setFromEuler(_e.set(-Math.PI / 2, 0, rand() * 6.28, 'XYZ')), _s.set(size, size, 1));
  decals.setMatrixAt(dNext, _m); dNext = (dNext + 1) % DN; decals.count = Math.min(DN, decals.count + 1); decals.instanceMatrix.needsUpdate = true;
}
// fumée : panneaux toujours tournés vers la caméra
const SMOKE_TEX = texSmoke(), smokes = [];
for (let i = 0; i < 26; i++) { const m = new Mesh(PLANE, new MeshBasicMaterial({ map: SMOKE_TEX, transparent: true, depthWrite: false, opacity: 0, color: 0x9a9690 })); m.visible = false; scene.add(m); smokes.push({ m, t: 1, life: 1 }); }
let sNext = 0;
function smoke(x, y, z, size, life, rise, col) {
  const p = smokes[sNext]; sNext = (sNext + 1) % smokes.length;
  p.t = 0; p.life = life; p.size = size; p.rise = rise || 0.6; p.m.position.set(x, y, z); p.m.visible = true; p.m.material.color.setHex(col || 0x9a9690); p.vx = (rand() - 0.5) * 0.3; p.vz = (rand() - 0.5) * 0.3;
}
const _cp = new Vector3();
function updateSmokes(dt) {
  camera.getWorldPosition(_cp);
  for (const p of smokes) {
    if (p.t >= p.life) continue;
    p.t += dt; const k = p.t / p.life;
    p.m.position.x += p.vx * dt; p.m.position.z += p.vz * dt; p.m.position.y += p.rise * dt;
    p.m.scale.setScalar(p.size * (0.6 + k * 1.6)); p.m.material.opacity = 0.55 * Math.sin(Math.PI * Math.min(1, k * 1.3)) * (1 - k);
    p.m.lookAt(_cp);
    if (p.t >= p.life) p.m.visible = false;
  }
}
// feux : flammes qui vacillent, fumée qui monte
function updateFires(dt, night) {
  for (const f of W.fires) {
    f.ph += dt;
    f.planes.forEach((p, k) => { const w = 0.85 + 0.25 * Math.sin(f.ph * (7 + k * 2.3) + k) + 0.1 * Math.sin(f.ph * 17 + k); p.scale.y = (f.small ? 1.3 : 2.4) * w; p.scale.x = (f.small ? 0.8 : 1.6) * (1.1 - w * 0.2); p.position.y = p.scale.y / 2; });
    if ((f.smT = (f.smT || 0) - dt) < 0) { f.smT = f.small ? 1.4 : 0.7; smoke(f.x + (rand() - 0.5) * 0.4, f.y + 1.2, f.z + (rand() - 0.5) * 0.4, f.small ? 1.2 : 2.4, 5, 1.2, 0x3a3836); }
  }
  if (W.fires[0]) W.fireLight.intensity = night * (35 + 14 * Math.sin(G.t * 11) + 9 * Math.sin(G.t * 23 + 1));
}
function updateParts(dt) {
  for (let i = 0; i < PN; i++) {
    if (pLife[i] <= 0) continue;
    pLife[i] -= dt;
    if (pLife[i] <= 0) { pPos[i * 3 + 1] = -100; continue; }
    pVel[i * 3 + 1] -= 9 * dt;
    pPos[i * 3] += pVel[i * 3] * dt; pPos[i * 3 + 1] += pVel[i * 3 + 1] * dt; pPos[i * 3 + 2] += pVel[i * 3 + 2] * dt;
    const onRoof = Math.abs(pPos[i * 3]) < BR && Math.abs(pPos[i * 3 + 2]) < BR && pPos[i * 3 + 1] > ROOF - 0.4, fl = onRoof ? ROOF + 0.02 : 0.02;
    if (pPos[i * 3 + 1] < fl) { pPos[i * 3 + 1] = fl; pVel[i * 3] *= 0.3; pVel[i * 3 + 2] *= 0.3; pVel[i * 3 + 1] = pVel[i * 3 + 1] < -1.5 ? -pVel[i * 3 + 1] * 0.3 : 0; }
  }
  pGeo.attributes.position.needsUpdate = true; pGeo.attributes.color.needsUpdate = true;
}
const TN = 48, tPos = new Float32Array(TN * 6), tLife = new Float32Array(TN);
const tGeo = new BufferGeometry(); tGeo.setAttribute('position', new BufferAttribute(tPos, 3));
const tracers = new LineSegments(tGeo, new LineBasicMaterial({ color: 0xffd98a, transparent: true, opacity: 0.85, fog: false }));
tracers.frustumCulled = false; scene.add(tracers);
let tNext = 0;
function tracer(a, b) { const i = tNext; tNext = (tNext + 1) % TN; tPos.set([a.x, a.y, a.z, b.x, b.y, b.z], i * 6); tLife[i] = 0.05; }
function updateTracers(dt) { for (let i = 0; i < TN; i++) if (tLife[i] > 0) { tLife[i] -= dt; if (tLife[i] <= 0) tPos.fill(0, i * 6, i * 6 + 6); } tGeo.attributes.position.needsUpdate = true; }
const booms = [];
for (let i = 0; i < 5; i++) { const m = new Mesh(new SphereGeometry(1, 12, 8), new MeshBasicMaterial({ color: 0xffa54a, transparent: true, blending: AdditiveBlending, depthWrite: false, fog: false })); m.visible = false; scene.add(m); booms.push({ m, t: 1, life: 0.5, r: 1 }); }
function boom(x, y, z, r) {
  const b = booms.find(q => q.t >= q.life) || booms[0];
  b.t = 0; b.r = r; b.m.position.set(x, y, z); b.m.visible = true;
  boomL.position.set(x, y + 1.5, z); boomL.intensity = 400;
  burst(x, y + 0.2, z, 26, 0xffb35a, 9, 1); burst(x, y + 0.2, z, 14, 0x3a3530, 5, 1.4);
  for (let k = 0; k < 4; k++) smoke(x + (rand() - 0.5) * r * 0.6, y + 0.5 + k * 0.3, z + (rand() - 0.5) * r * 0.6, r * 0.8, 2.4, 0.9, 0x4a4642);
  snd.boom(x, z);
}
function updateBooms(dt) {
  for (const b of booms) { if (b.t >= b.life) continue; b.t += dt; const k = b.t / b.life; b.m.scale.setScalar(b.r * (0.3 + 0.8 * k)); b.m.material.opacity = 0.8 * (1 - k); if (b.t >= b.life) b.m.visible = false; }
  boomL.intensity *= Math.pow(0.002, dt);
}

/* ---------- Armes ---------- */
// matériaux brillants (Phong) : les arêtes accrochent la lumière de la lampe et des lampadaires
const gunMat = new MeshPhongMaterial({ color: 0x2c2e31, specular: 0x444a50, shininess: 55, emissive: 0x0b0c0d });
const gunMat2 = new MeshPhongMaterial({ color: 0x4a4436, specular: 0x222018, shininess: 20, emissive: 0x100e0b });
const gunPoly = new MeshPhongMaterial({ color: 0x232426, specular: 0x202224, shininess: 18, emissive: 0x0a0a0b });
const gunDark = new MeshPhongMaterial({ color: 0x111214, specular: 0x111111, shininess: 10 });
const gunSteel = new MeshPhongMaterial({ color: 0x4a4e54, specular: 0x9aa0a8, shininess: 90, emissive: 0x0c0d0e });
const gunWood = new MeshPhongMaterial({ color: 0x6a4428, specular: 0x2a1a10, shininess: 25, emissive: 0x120a05 });
const gunBrass = new MeshPhongMaterial({ color: 0xc8a040, specular: 0xffe090, shininess: 80 });
const lensMat = new MeshBasicMaterial({ color: 0xfff6dc });
const MARK_GEO = new SphereGeometry(0.016, 10, 8);
const SPH_HALF = new SphereGeometry(1, 10, 5, 0, Math.PI * 2, 0, Math.PI / 2);
const MUZZLE_TEX = texMuzzle();
const markMat = new MeshBasicMaterial({ color: 0xe6cf8a, transparent: true, opacity: 0.9, depthTest: false, fog: false });
function gunModel(id) {
  const g = new Group(); let muzzle = -0.2;
  const add = (geo, mat, x, y, z, rx = 0, sx = 1, sy = 1, sz = 1) => { const m = new Mesh(geo, mat); m.position.set(x, y, z); m.rotation.x = rx; m.scale.set(sx, sy, sz); g.add(m); return m; };
  const cyl = (mat, x, y, z, r, l, rx = Math.PI / 2) => add(CYL, mat, x, y, z, rx, r * 2, l, r * 2);
  if (id === 'pistol') {
    // culasse striée, carcasse, pontet, poignée inclinée, organes de visée
    g.userData.slide = add(BOX, gunMat, 0, 0.03, -0.06, 0, 0.032, 0.036, 0.19);
    for (let k = 0; k < 4; k++) add(BOX, gunDark, 0, 0.03, 0.005 + k * 0.007, 0, 0.034, 0.03, 0.003);
    add(BOX, gunPoly, 0, 0.004, -0.07, 0, 0.03, 0.018, 0.15);
    add(BOX, gunPoly, 0, -0.012, -0.075, 0, 0.012, 0.006, 0.05); add(BOX, gunPoly, 0, -0.026, -0.1, 0.5, 0.012, 0.03, 0.006);
    add(BOX, gunSteel, 0, -0.01, -0.07, 0.3, 0.005, 0.022, 0.006);
    add(BOX, gunPoly, 0, -0.035, 0.0, 0.25, 0.03, 0.11, 0.045);
    for (let k = 0; k < 5; k++) add(BOX, gunDark, 0, -0.06 + k * 0.016, 0.022 - k * 0.004, 0.25, 0.031, 0.003, 0.03);
    add(BOX, gunSteel, 0, 0.051, -0.145, 0, 0.004, 0.006, 0.006); add(BOX, gunSteel, 0, 0.051, 0.025, 0, 0.018, 0.006, 0.006);
    cyl(gunSteel, 0, 0.03, -0.157, 0.008, 0.01);
    g.userData.magMesh = add(BOX, gunPoly, 0, -0.088, 0.016, 0.25, 0.032, 0.012, 0.05); muzzle = -0.16;
  } else if (id === 'rifle') {
    // carcasse supérieure et inférieure, garde-main à rails, frein de bouche, viseur point rouge, crosse
    add(BOX, gunMat, 0, 0.035, -0.08, 0, 0.05, 0.05, 0.26);
    add(BOX, gunMat, 0, 0.0, -0.07, 0, 0.046, 0.04, 0.2);
    add(BOX, gunDark, 0.026, 0.035, -0.08, 0, 0.004, 0.02, 0.06);
    add(CYL6, gunPoly, 0, 0.035, -0.33, Math.PI / 2, 0.06, 0.26, 0.06);
    for (let k = 0; k < 6; k++) add(BOX, gunDark, 0, 0.068, -0.23 - k * 0.04, 0, 0.022, 0.006, 0.02);
    cyl(gunSteel, 0, 0.035, -0.5, 0.011, 0.12); cyl(gunSteel, 0, 0.035, -0.57, 0.016, 0.05);
    for (let k = 0; k < 3; k++) add(BOX, gunDark, 0.016, 0.035, -0.555 - k * 0.012, 0, 0.004, 0.012, 0.004);
    add(BOX, gunMat, 0, 0.09, -0.06, 0, 0.036, 0.03, 0.07); cyl(gunMat, 0, 0.1, -0.1, 0.018, 0.03); cyl(gunMat, 0, 0.1, -0.02, 0.018, 0.03);
    const lens = new Mesh(new CircleGeometry(0.014, 12), new MeshBasicMaterial({ color: 0x3a6a58 })); lens.position.set(0, 0.1, -0.025); g.add(lens);
    const dot = new Mesh(new CircleGeometry(0.0025, 8), new MeshBasicMaterial({ color: 0xff3020, fog: false })); dot.position.set(0, 0.1, -0.026); g.add(dot);
    g.userData.magMesh = add(BOX, gunMat, 0, -0.045, -0.12, 0.22, 0.034, 0.13, 0.055);
    add(BOX, gunPoly, 0, -0.035, 0.0, 0.3, 0.03, 0.1, 0.04);
    add(BOX, gunPoly, 0, -0.02, -0.03, 0, 0.012, 0.006, 0.05);
    cyl(gunMat, 0, 0.025, 0.12, 0.015, 0.16);
    add(BOX, gunPoly, 0, 0.005, 0.22, 0, 0.042, 0.075, 0.12);
    g.userData.slide = add(BOX, gunSteel, 0, 0.065, 0.05, 0, 0.03, 0.012, 0.03); muzzle = -0.6;
  } else if (id === 'shotgun') {
    // carcasse, canon et magasin tubulaire, pompe striée, crosse en bois, guidon
    add(BOX, gunMat, 0, 0.03, -0.08, 0, 0.05, 0.065, 0.22);
    add(BOX, gunDark, 0.026, 0.035, -0.08, 0, 0.004, 0.025, 0.08);
    cyl(gunSteel, 0, 0.045, -0.42, 0.013, 0.5); cyl(gunMat, 0, 0.013, -0.37, 0.011, 0.42);
    g.userData.pump = add(BOX, gunWood, 0, 0.012, -0.36, 0, 0.048, 0.05, 0.15);
    for (let k = 0; k < 6; k++) add(BOX, gunDark, 0, -0.014, -0.42 + k * 0.022, 0, 0.05, 0.004, 0.008);
    add(BOX, gunWood, 0, 0.0, 0.17, -0.08, 0.044, 0.075, 0.26);
    add(BOX, gunWood, 0, -0.035, 0.03, 0.3, 0.03, 0.1, 0.04);
    add(BOX, gunDark, 0, -0.005, 0.3, -0.08, 0.046, 0.085, 0.012);
    cyl(gunBrass, 0, 0.062, -0.66, 0.004, 0.006, 0); muzzle = -0.67;
  } else {
    // lance-grenades à barillet : six chambres, canon court, poignée avant, crosse repliable
    cyl(gunMat, 0, 0.045, -0.17, 0.03, 0.28);
    add(CYL6, gunMat, 0, 0.01, -0.02, Math.PI / 2, 0.15, 0.14, 0.15);
    for (let k = 0; k < 6; k++) { const a = k / 6 * Math.PI * 2; cyl(gunDark, Math.cos(a) * 0.045, 0.01 + Math.sin(a) * 0.045, 0.052, 0.02, 0.006); }
    add(BOX, gunPoly, 0, -0.04, -0.2, 0.1, 0.03, 0.08, 0.04);
    add(BOX, gunPoly, 0, -0.06, 0.06, 0.25, 0.03, 0.11, 0.045);
    add(BOX, gunMat, 0, 0.0, 0.17, 0, 0.03, 0.05, 0.2); add(BOX, gunPoly, 0, -0.01, 0.28, 0, 0.04, 0.09, 0.03);
    add(BOX, gunSteel, 0, 0.09, -0.12, 0, 0.012, 0.03, 0.05); muzzle = -0.32;
  }
  const mz = new Object3D(); mz.position.set(0, 0.035, muzzle); g.add(mz); g.userData.muzzle = mz;
  // pièces mobiles et points où amener la main gauche (repère de l'arme : -Z vers l'avant)
  const P = {
    pistol: { well: [0, -0.095, 0.016], charge: [0, 0.035, 0.03], lamp: [0, -0.012, -0.12] },
    rifle: { well: [0, -0.045, -0.125], charge: [0, 0.075, 0.05], lamp: [0.032, 0.03, -0.36] },
    shotgun: { port: [0, -0.02, -0.07], charge: [0, 0.012, -0.36], lamp: [0.03, 0.045, -0.52] },
    gl: { port: [0, 0.075, 0.03], lamp: [0.05, 0.04, -0.22] },
  }[id];
  g.userData.pts = {};
  for (const k of ['well', 'charge', 'port']) {
    if (!P[k]) continue;
    const o = new Mesh(MARK_GEO, markMat); o.position.set(...P[k]); o.visible = false; o.renderOrder = 25; g.add(o); g.userData.pts[k] = o;
  }
  // lampe sous le canon : elle éclaire là où l'on vise
  const lp = new Group(); lp.position.set(...P.lamp); g.add(lp);
  const body = new Mesh(CYL, gunMat); body.rotation.x = Math.PI / 2; body.scale.set(0.026, 0.07, 0.026); lp.add(body);
  const ln = new Mesh(new CircleGeometry(0.014, 10), lensMat); ln.position.z = -0.036; ln.rotation.y = Math.PI; lp.add(ln);
  const lt = new Object3D(); lt.position.z = -0.04; lp.add(lt); g.userData.lightPt = lt;
  const fl = new Group(); fl.position.copy(mz.position); fl.position.z -= 0.04; fl.visible = false; g.add(fl); g.userData.flash = fl;
  const fm = new MeshBasicMaterial({ map: MUZZLE_TEX, transparent: true, blending: AdditiveBlending, depthWrite: false, side: DoubleSide, fog: false });
  const f1 = new Mesh(PLANE, fm); f1.scale.setScalar(id === 'shotgun' || id === 'gl' ? 0.22 : 0.16); fl.add(f1);
  const f2 = new Mesh(PLANE, fm); f2.rotation.y = Math.PI / 2; f2.scale.set(0.09, id === 'shotgun' ? 0.2 : 0.14, 1); f2.position.z = -0.04; fl.add(f2);
  const f3 = new Mesh(PLANE, fm); f3.rotation.x = Math.PI / 2; f3.scale.set(0.09, 0.14, 1); f3.position.z = -0.04; fl.add(f3);
  // compteur de munitions sur l'arme
  const ct = canvasTex(128, 64), cm = new Mesh(new PlaneGeometry(0.06, 0.03), new MeshBasicMaterial({ map: ct.t, transparent: true, fog: false }));
  cm.position.set(0, 0.085, 0.02); cm.rotation.x = -0.5; g.add(cm); g.userData.counter = ct; g.userData.ctxt = '';
  return g;
}
let FLASH_TEX = null;
function flashTex() {
  if (FLASH_TEX) return FLASH_TEX;
  const t = canvasTex(64, 64), g = t.x, gr = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  gr.addColorStop(0, 'rgba(255,250,220,1)'); gr.addColorStop(0.35, 'rgba(255,190,90,0.8)'); gr.addColorStop(1, 'rgba(255,140,40,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 64, 64); t.t.needsUpdate = true; return FLASH_TEX = t.t;
}
const guns = {}; WP_ORDER.forEach(id => { guns[id] = gunModel(id); guns[id].visible = false; });
const gunHolder = new Group(); WP_ORDER.forEach(id => gunHolder.add(guns[id]));
const swayHolder = new Group(); swayHolder.add(gunHolder);
// objets que la main gauche prend à la ceinture
const ITEM = {
  mag_pistol: () => { const m = new Mesh(BOX, gunMat); m.scale.set(0.028, 0.11, 0.04); return m; },
  mag_rifle: () => { const m = new Mesh(BOX, gunMat); m.scale.set(0.03, 0.15, 0.06); m.rotation.x = 0.25; return m; },
  shell: () => { const m = new Mesh(CYL, new MeshLambertMaterial({ color: 0xb0281e, emissive: 0x200805 })); m.scale.set(0.022, 0.07, 0.022); return m; },
  gren: () => { const m = new Mesh(CYL, new MeshLambertMaterial({ color: 0x6b6a3a, emissive: 0x141408 })); m.scale.set(0.04, 0.1, 0.04); return m; },
};
const itemKey = id => id === 'pistol' ? 'mag_pistol' : id === 'rifle' ? 'mag_rifle' : id === 'shotgun' ? 'shell' : 'gren';
const handItem = new Group(); handItem.position.set(0, -0.03, 0.05);
let handMesh = null;
function showHeld(key) { if (handMesh) handItem.remove(handMesh); handMesh = key ? ITEM[key]() : null; if (handMesh) handItem.add(handMesh); }

/* ---------- Mains : manettes WebXR ou caméra à l'ordinateur ---------- */
const hands = { right: null, left: null };
const laserGeo = new BufferGeometry().setFromPoints([new Vector3(0, 0, 0), new Vector3(0, 0, -1)]);
for (let i = 0; i < 2; i++) {
  const ray = renderer.xr.getController(i), grip = renderer.xr.getControllerGrip(i);
  rig.add(ray); rig.add(grip);
  const laser = new LineSegments(laserGeo, new LineBasicMaterial({ color: 0xd6b85c, transparent: true, opacity: 0.8, fog: false }));
  laser.visible = false; ray.add(laser);
  ray.addEventListener('connected', ev => {
    const src = ev.data, side = src.handedness === 'left' ? 'left' : 'right';
    hands[side] = { ray, grip, src, laser, prev: [] };
    // l'arme et la lampe sont alignées sur le rayon de visée de la manette (celui du laser) :
    // l'espace de préhension du Quest fait pointer le canon vers le ciel
    if (side === 'right') { ray.add(swayHolder); swayHolder.position.set(0, -0.03, 0.07); swayHolder.rotation.x = aimTilt * Math.PI / 180; }
    else { ray.add(wrist.mesh); ray.add(handItem); }
  });
  ray.addEventListener('disconnected', ev => {
    for (const s of ['left', 'right']) if (hands[s] && hands[s].ray === ray) hands[s] = null;
  });
}
const inXR = () => renderer.xr.isPresenting;
let aimTilt = 0, rmode = 'geste';
try { rmode = localStorage.getItem('dernierBastion.vr.reload') === 'bouton' ? 'bouton' : 'geste'; } catch (e) { /* stockage indisponible */ }
try { aimTilt = +(localStorage.getItem('dernierBastion.vr.tilt') || 0) || 0; } catch (e) { /* stockage indisponible */ }
function applyTilt() { swayHolder.rotation.x = inXR() ? aimTilt * Math.PI / 180 : 0; }
function desktopAttach() {
  // à l'ordinateur : arme en bas à droite de la vue, lampe portée par la caméra
  camera.add(swayHolder); swayHolder.position.set(0.16, -0.17, -0.32);
}

/* ---------- Panneaux : table de commandement, poignet, bandeau, vignette ---------- */
const CW = 1300, CH = 800;
const con = canvasTex(CW, CH);
const consoleMesh = new Mesh(new PlaneGeometry(1.3, 0.8), new MeshBasicMaterial({ map: con.t, fog: false }));
const consoleGrp = new Group(); consoleGrp.add(consoleMesh);
const consoleBack = new Mesh(new BoxGeometry(1.36, 0.86, 0.04), new MeshLambertMaterial({ color: 0x3a3428 })); consoleBack.position.z = -0.025; consoleGrp.add(consoleBack);
scene.add(consoleGrp);
let BTN = [];
const wrist = (() => { const t = canvasTex(320, 160); const m = new Mesh(new PlaneGeometry(0.13, 0.065), new MeshBasicMaterial({ map: t.t, transparent: true, fog: false })); m.position.set(0, -0.045, 0.16); m.rotation.x = -0.9; return { ...t, mesh: m, txt: '' }; })();
const ban = (() => { const t = canvasTex(1024, 256); const m = new Mesh(new PlaneGeometry(1.3, 0.325), new MeshBasicMaterial({ map: t.t, transparent: true, depthTest: false, fog: false })); m.renderOrder = 20; m.position.set(0, -0.1, -2); m.visible = false; camera.add(m); return { ...t, mesh: m, t0: 0 }; })();
const hurtVig = (() => {
  const t = canvasTex(256, 256), g = t.x, gr = g.createRadialGradient(128, 128, 30, 128, 128, 128);
  gr.addColorStop(0, 'rgba(150,0,0,0)'); gr.addColorStop(0.6, 'rgba(160,10,5,0.35)'); gr.addColorStop(1, 'rgba(170,10,5,0.95)');
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256); t.t.needsUpdate = true;
  const m = new Mesh(new PlaneGeometry(0.7, 0.7), new MeshBasicMaterial({ map: t.t, transparent: true, depthTest: false, depthWrite: false, opacity: 0, fog: false }));
  m.renderOrder = 31; m.position.z = -0.19; camera.add(m); return m;
})();
const vig = (() => {
  const t = canvasTex(256, 256), g = t.x, gr = g.createRadialGradient(128, 128, 40, 128, 128, 128);
  gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(0.55, 'rgba(10,0,0,0.25)'); gr.addColorStop(1, 'rgba(12,0,0,0.95)');
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256); t.t.needsUpdate = true;
  const m = new Mesh(new PlaneGeometry(0.7, 0.7), new MeshBasicMaterial({ map: t.t, transparent: true, depthTest: false, depthWrite: false, opacity: 0, fog: false }));
  m.renderOrder = 30; m.position.z = -0.2; camera.add(m); return m;
})();
function banner(title, sub) {
  const g = ban.x; g.clearRect(0, 0, 1024, 256);
  g.fillStyle = 'rgba(10,11,12,0.82)'; roundRect(g, 112, 40, 800, 176, 26); g.fill();
  g.strokeStyle = '#a8935a'; g.lineWidth = 3; g.stroke();
  g.textAlign = 'center'; g.fillStyle = '#e6cf8a'; g.font = '700 64px system-ui, sans-serif'; g.fillText(title, 512, 126);
  g.fillStyle = '#e6e2d6'; g.font = '400 34px system-ui, sans-serif'; g.fillText(sub || '', 512, 182);
  ban.t.needsUpdate = true; ban.mesh.visible = true; ban.t0 = 3;
}
function roundRect(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
function btn(g, x, y, w, h, label, sub, act, kind) {
  const on = kind !== 'off';
  g.fillStyle = kind === 'gold' ? '#c8b273' : kind === 'ok' ? '#2a3a22' : kind === 'sel' ? '#3a3420' : on ? '#262b2e' : '#1a1d1f';
  roundRect(g, x, y, w, h, 14); g.fill();
  g.strokeStyle = kind === 'gold' ? '#e3cf8e' : kind === 'ok' ? '#5f8a44' : kind === 'sel' ? '#c8b273' : '#3a4044'; g.lineWidth = 2; g.stroke();
  g.save(); g.beginPath(); g.rect(x + 4, y, w - 8, h); g.clip();
  g.textAlign = 'left'; g.fillStyle = kind === 'gold' ? '#1b170c' : on ? '#e6e2d6' : '#6b6f68';
  g.font = `700 ${sub ? (w < 320 ? 25 : 29) : 34}px system-ui, sans-serif`; g.fillText(label, x + 18, y + (sub ? h / 2 - 2 : h / 2 + 12));
  if (sub) { g.font = '400 23px system-ui, sans-serif'; g.fillStyle = kind === 'gold' ? '#3a3018' : on ? '#c8b273' : '#5d615b'; g.fillText(sub, x + 18, y + h / 2 + 27); }
  g.restore();
  if (act && on) BTN.push({ x, y, w, h, act });
}
function drawConsole() {
  const g = con.x; BTN = [];
  g.fillStyle = '#15181a'; g.fillRect(0, 0, CW, CH);
  g.strokeStyle = '#a8935a'; g.lineWidth = 4; g.strokeRect(2, 2, CW - 4, CH - 4);
  // carte miniature : 70 m de côté
  const mx = 30, my = 90, ms = 640, sc = ms / 70, X = x => mx + ms / 2 + x * sc, Z = z => my + ms / 2 + z * sc;
  g.fillStyle = '#2b2721'; g.fillRect(mx, my, ms, ms);
  g.save(); g.beginPath(); g.rect(mx, my, ms, ms); g.clip();
  for (const k in PATHS) {
    const P = PATHS[k], open = G.wave + 1 >= P.from;
    g.strokeStyle = open ? '#4a4d57' : '#33353b'; g.lineWidth = 4.4 * sc; g.lineCap = 'round';
    g.beginPath(); P.pts.forEach(([x, z], i) => i ? g.lineTo(X(x), Z(z)) : g.moveTo(X(x), Z(z))); g.stroke();
    if (open) { g.strokeStyle = 'rgba(224,112,79,0.75)'; g.lineWidth = 3; g.setLineDash([12, 10]); g.beginPath(); P.pts.forEach(([x, z], i) => i ? g.lineTo(X(x), Z(z)) : g.moveTo(X(x), Z(z))); g.stroke(); g.setLineDash([]); }
  }
  G.lamps.forEach(l => { g.fillStyle = l.broken ? '#6b2a20' : '#e8c87a'; g.beginPath(); g.arc(X(l.x), Z(l.z), 6, 0, Math.PI * 2); g.fill(); });
  g.restore();
  g.fillStyle = '#8c8e87'; g.fillRect(X(-BR), Z(-BR), BR * 2 * sc, BR * 2 * sc);
  g.font = '700 22px system-ui, sans-serif'; g.textAlign = 'center';
  for (const k in PATHS) {
    const P = PATHS[k], [x, z] = P.pts[0], open = G.wave + 1 >= P.from;
    const lx = clamp(X(x * 0.62), mx + 50, mx + ms - 50), lz = clamp(Z(z * 0.62), my + 24, my + ms - 12);
    g.fillStyle = open ? '#ef8a6c' : '#8f978f'; g.fillText(open ? P.name.toUpperCase() : `${P.name} · vague ${P.from}`, lx, lz);
  }
  SLOTS.forEach(([x, z], i) => {
    const t = G.towers.find(q => q.slot === i), sel = G.sel === i;
    g.fillStyle = t ? (t.type === 'mg' ? '#c8b273' : '#d08a3a') : 'rgba(214,184,92,0.18)';
    g.strokeStyle = sel ? '#ffffff' : '#d6b85c'; g.lineWidth = sel ? 5 : 2.5;
    g.beginPath(); g.arc(X(x), Z(z), 22, 0, Math.PI * 2); g.fill(); g.stroke();
    g.fillStyle = t ? '#16140c' : '#e6e2d6'; g.font = '700 20px system-ui, sans-serif'; g.fillText(t ? (t.type === 'mg' ? 'MG' : 'MO') : String(i + 1), X(x), Z(z) + 7);
    if (G.mode === 'day') BTN.push({ x: X(x) - 28, y: Z(z) - 28, w: 56, h: 56, act: 'slot:' + i });
  });
  // en-tête
  g.textAlign = 'left'; g.fillStyle = '#e6cf8a'; g.font = '700 40px system-ui, sans-serif';
  const title = G.mode === 'over' ? (G.dead ? 'Vous êtes tombé' : 'Le bastion est tombé') : G.mode === 'won' ? 'Le bastion a tenu' : `Jour · prochaine vague ${G.wave + 1}/${WAVES}`;
  g.fillText(title, 30, 58);
  g.textAlign = 'right'; g.fillStyle = '#c8b273'; g.fillText(`${fmt(G.money)} €`, CW - 30, 58);
  // colonne de droite
  const x0 = 700, w = 570; let y = 90;
  g.textAlign = 'left'; g.font = '700 22px system-ui, sans-serif'; g.fillStyle = '#8f978f';
  g.fillText(`BASTION ${Math.ceil(G.hp)} / ${G.hpMax}`, x0, y + 18);
  g.fillStyle = '#2a1714'; g.fillRect(x0 + 300, y + 4, w - 300, 16); g.fillStyle = '#c0492f'; g.fillRect(x0 + 300, y + 4, (w - 300) * G.hp / G.hpMax, 16);
  y += 40;
  if (G.mode === 'over' || G.mode === 'won') {
    g.fillStyle = '#e6e2d6'; g.font = '400 28px system-ui, sans-serif';
    g.fillText(G.mode === 'won' ? `${WAVES} nuits tenues · ${G.rep.kills} zombies abattus` : `Tombé à la vague ${G.wave} · ${G.rep.kills} zombies abattus`, x0, y + 30);
    g.fillText(`Tirs à la tête : ${G.rep.hits ? Math.round(G.rep.heads / G.rep.hits * 100) : 0} %`, x0, y + 70);
    btn(g, x0, CH - 140, w, 100, 'Recommencer', null, 'restart', 'gold');
  } else {
    g.fillStyle = '#8f978f'; g.font = '700 22px system-ui, sans-serif'; g.fillText('ARMES', x0, y + 18); y += 30;
    WP_ORDER.forEach((id, k) => {
      const W2 = WP[id], own = G.owned[id], cur = G.wp === id, cx = x0 + (k % 2) * (w / 2 + 5), cy = y + Math.floor(k / 2) * 92;
      btn(g, cx, cy, w / 2 - 5, 84, W2.s, cur ? 'en main' : own ? 'possédée · prendre' : `acheter · ${W2.cost} €`, cur ? null : 'wp:' + id, cur ? 'ok' : own ? '' : G.money >= W2.cost ? '' : 'off');
    });
    y += 192;
    g.fillStyle = '#8f978f'; g.font = '700 22px system-ui, sans-serif'; g.fillText('TOURS', x0, y + 18); y += 30;
    if (G.sel < 0) { g.fillStyle = '#cfc9b8'; g.font = '400 26px system-ui, sans-serif'; g.fillText('Touchez un emplacement sur la carte.', x0, y + 40); }
    else {
      const t = G.towers.find(q => q.slot === G.sel);
      if (t) btn(g, x0, y, w, 76, `${TW[t.type].n} · emplacement ${G.sel + 1}`, `revendre · +${Math.round(TW[t.type].cost / 2)} €`, 'sell', '');
      else ['mg', 'mortar'].forEach((k, j) => btn(g, x0 + j * (w / 2 + 5), y, w / 2 - 5, 76, TW[k].n, `${TW[k].cost} €`, 'tw:' + k, G.money >= TW[k].cost ? '' : 'off'));
    }
    y += 90;
    btn(g, x0, y, w / 2 - 5, 76, 'Lampes renforcées', G.up.lamps ? 'acquis' : '250 €', G.up.lamps ? null : 'lamps', G.up.lamps ? 'ok' : G.money >= 250 ? '' : 'off');
    btn(g, x0 + w / 2 + 5, y, w / 2 - 5, 76, 'Réparer +150 PV', '100 €', 'repair', G.hp < G.hpMax && G.money >= 100 ? '' : 'off');
    y += 88;
    btn(g, x0, y, 135, 68, 'Arme −5°', `angle ${aimTilt > 0 ? '+' : ''}${aimTilt}°`, 'tilt:-5', '');
    btn(g, x0 + 140, y, 135, 68, 'Arme +5°', 'plus haut', 'tilt:5', '');
    btn(g, x0 + 280, y, 290, 68, 'Rechargement', rmode === 'geste' ? 'gestes réels' : 'bouton A', 'rmode', '');
    btn(g, x0, CH - 140, w, 100, `Lancer la nuit · vague ${G.wave + 1}`, null, 'wave', 'gold');
  }
  g.fillStyle = '#6b6f68'; g.font = '400 20px system-ui, sans-serif'; g.textAlign = 'left';
  g.fillText(inXR() ? (rmode === 'geste' ? 'A : lâcher le chargeur · main gauche serrée à la ceinture : prendre · B : arme · sticks : marcher, pivoter · gâchette gauche : lampe' : 'Gâchette : tirer · A : recharger · B : arme · stick gauche : marcher · stick droit : pivoter · gâchette gauche : lampe') : 'Clic : tirer ou choisir · R : recharger · 1 à 4 : armes · ZQSD : marcher · F : lampe', 30, CH - 18);
  con.t.needsUpdate = true;
}
function placeConsole() {
  const cp = new Vector3(), fw = new Vector3();
  camera.getWorldPosition(cp); camera.getWorldDirection(fw); fw.y = 0;
  if (fw.lengthSq() < 1e-4) fw.set(0, 0, -1); fw.normalize();
  const y = Math.max(ROOF + 0.9, cp.y - 0.4);
  consoleGrp.position.set(cp.x + fw.x * 0.85, y, cp.z + fw.z * 0.85);
  consoleGrp.lookAt(cp.x, y, cp.z);
  consoleGrp.rotateX(-0.45);
}
function drawWrist() {
  const left = G.queue.length + G.zombies.filter(z => z.state !== 'die').length;
  const hint = reloadHint();
  const txt = `${G.mode}|${G.wave}|${left}|${Math.ceil(G.hp)}|${Math.ceil(G.php)}|${Math.floor(G.money)}|${Math.round(G.stress * 10)}|${hint}`;
  if (txt === wrist.txt) return; wrist.txt = txt;
  const g = wrist.x; g.clearRect(0, 0, 320, 160);
  g.fillStyle = 'rgba(12,13,14,0.85)'; roundRect(g, 4, 4, 312, 152, 18); g.fill(); g.strokeStyle = '#a8935a'; g.lineWidth = 3; g.stroke();
  g.fillStyle = '#e6cf8a'; g.font = '700 30px system-ui, sans-serif'; g.textAlign = 'left';
  g.fillText(G.mode === 'wave' ? `Vague ${G.wave} · ${left}` : `Jour · ${G.wave}/${WAVES}`, 18, 40);
  g.textAlign = 'right'; g.fillStyle = '#e6e2d6'; g.font = '400 24px system-ui, sans-serif'; g.fillText(`${fmt(G.money)} €`, 302, 40);
  g.textAlign = 'left'; g.font = '700 18px system-ui, sans-serif'; g.fillStyle = '#8f978f';
  g.fillText('BASTION', 18, 70); g.fillText('VOUS', 18, 100);
  g.fillStyle = '#2a1714'; g.fillRect(110, 56, 192, 16); g.fillStyle = '#c0492f'; g.fillRect(110, 56, 192 * G.hp / G.hpMax, 16);
  g.fillStyle = '#1a2614'; g.fillRect(110, 86, 192, 16); g.fillStyle = G.php < 35 ? '#e0402f' : '#7fb04a'; g.fillRect(110, 86, 192 * clamp(G.php / G.phpMax, 0, 1), 16);
  g.font = '700 21px system-ui, sans-serif';
  if (hint) { g.fillStyle = '#e0a040'; g.fillText(hint, 18, 140); }
  else if (G.stress > 0.5) { g.fillStyle = G.stress > 0.8 ? '#e0402f' : '#e0a040'; g.fillText('stress', 18, 140); }
  wrist.t.needsUpdate = true;
}
function drawCounter() {
  const gun = guns[G.wp], ct = gun.userData.counter, W2 = WP[G.wp];
  const id = G.wp, n = rounds(id);
  const st = G.reloadT > 0 ? '' : W2.kind === 'mag' && G.mag[id] < 0 ? 'CHARGEUR' : needCharge(id) ? 'ARMER' : '';
  const txt = G.reloadT > 0 ? '...' : `${n}`;
  if (txt + st === gun.userData.ctxt) return; gun.userData.ctxt = txt + st;
  const g = ct.x; g.clearRect(0, 0, 128, 64);
  g.fillStyle = 'rgba(0,0,0,0.6)'; g.fillRect(0, 0, 128, 64);
  g.fillStyle = G.reloadT > 0 || st ? '#e0a040' : n <= Math.ceil(W2.mag * 0.25) ? '#ef6a4c' : '#9be07a';
  g.textAlign = 'center';
  if (st) { g.font = '700 34px monospace'; g.fillText(txt, 64, 32); g.font = '700 17px system-ui, sans-serif'; g.fillText(st, 64, 56); }
  else { g.font = '700 44px monospace'; g.fillText(txt, 64, 48); }
  ct.t.needsUpdate = true;
  const h = document.getElementById('hudAmmo'); if (h) h.textContent = `${W2.n} · ${txt}${st ? ' · ' + st.toLowerCase() : ''}`;
}

/* ---------- Tours ---------- */
const towerObjs = [];
function buildTowerObj(t) {
  const [x, z] = SLOTS[t.slot], grp = new Group(); grp.position.set(x, 0, z);
  grp.add(bagRing(1.1, 3, BAS.burlap));
  const head = new Group(); head.position.y = 0.9; grp.add(head);
  let muzzle;
  if (t.type === 'mg') {
    // trépied, mitrailleuse à manchon, caisse de bande, tireur casqué qui pivote avec l'arme
    grp.add(new Mesh(merge([
      part(CYL, 0x23262a, M(0, 0.45, 0, 0, 0, 0, 0.05, 0.9, 0.05)),
      part(CYL, 0x23262a, M(0.25, 0.2, 0.2, 0.5, 0, -0.6, 0.04, 0.6, 0.04)), part(CYL, 0x23262a, M(-0.25, 0.2, 0.2, 0.5, 0, 0.6, 0.04, 0.6, 0.04)),
      part(BOX, 0x4a5a2a, M(0.35, 0.18, -0.2, 0, 0.3, 0, 0.3, 0.2, 0.16)),
    ]), VC));
    head.add(new Mesh(merge([
      part(BOX, 0x23262a, M(0, 0, 0, 0, 0, 0, 0.14, 0.16, 0.5)), part(CYL, 0x2e3236, M(0, 0.02, -0.45, Math.PI / 2, 0, 0, 0.08, 0.4, 0.08)),
      part(CYL, 0x15171a, M(0, 0.02, -0.8, Math.PI / 2, 0, 0, 0.04, 0.4, 0.04)), part(CYL, 0x2e3236, M(0, 0.02, -1.0, Math.PI / 2, 0, 0, 0.06, 0.06, 0.06)),
      part(BOX, 0x23262a, M(0, -0.04, 0.32, 0, 0, 0, 0.1, 0.12, 0.2)), part(BOX, 0x3a4429, M(0.12, -0.05, 0.05, 0, 0, 0, 0.1, 0.12, 0.16)),
      part(BOX, 0xc8a040, M(0.1, 0.0, -0.04, 0, 0, 0.6, 0.02, 0.18, 0.02)),
      // tireur : buste, bras, tête, casque
      part(BOX, 0x4f5d3a, M(0, -0.05, 0.65, 0.2, 0, 0, 0.38, 0.5, 0.26)), part(BOX, 0x45512f, M(-0.17, 0.0, 0.42, -1.1, 0, 0, 0.1, 0.36, 0.1)), part(BOX, 0x45512f, M(0.17, 0.0, 0.42, -1.1, 0, 0, 0.1, 0.36, 0.1)),
      part(BOX, 0xc69f7c, M(0, 0.32, 0.6, 0, 0, 0, 0.17, 0.19, 0.17)), part(SPH_HALF, 0x4a5733, M(0, 0.4, 0.6, 0, 0, 0, 0.14, 0.12, 0.15)),
    ]), VC));
    muzzle = new Object3D(); muzzle.position.set(0, 0.02, -1.04); head.add(muzzle);
  } else {
    head.position.y = 0.3;
    // mortier : plaque de base, tube incliné, bipied, obus en réserve, servant agenouillé
    head.add(new Mesh(merge([
      part(CYL, 0x3a3f42, M(0, 0.4, -0.15, -0.9, 0, 0, 0.11, 1.0, 0.11)), part(CYL, 0x23262a, M(0, 0.72, -0.4, -0.9, 0, 0, 0.13, 0.08, 0.13)),
      part(CYL, 0x2b2d2c, M(0, 0, 0, 0, 0, 0, 0.42, 0.06, 0.42)),
      part(CYL, 0x23262a, M(0.15, 0.2, -0.45, 0.25, 0, -0.35, 0.035, 0.55, 0.035)), part(CYL, 0x23262a, M(-0.15, 0.2, -0.45, 0.25, 0, 0.35, 0.035, 0.55, 0.035)),
      part(BOX, 0x4f5d3a, M(0.45, 0.25, 0.25, 0.3, 0, 0, 0.34, 0.4, 0.26)), part(BOX, 0xc69f7c, M(0.45, 0.55, 0.22, 0, 0, 0, 0.17, 0.19, 0.17)), part(SPH_HALF, 0x4a5733, M(0.45, 0.63, 0.22, 0, 0, 0, 0.14, 0.12, 0.15)),
    ]), VC));
    grp.add(new Mesh(merge([0, 1, 2, 3].map(k => part(CYL, 0x5a5a3a, M(-0.5 + k * 0.1, 0.18, 0.45, 0, 0, 0, 0.08, 0.3, 0.08)))), VC));
    muzzle = new Object3D(); muzzle.position.set(0, 0.78, -0.48); head.add(muzzle);
  }
  const fl = new Mesh(PLANE, new MeshBasicMaterial({ map: MUZZLE_TEX, transparent: true, blending: AdditiveBlending, depthWrite: false, side: DoubleSide, fog: false }));
  fl.scale.setScalar(0.45); fl.visible = false; muzzle.add(fl);
  scene.add(grp);
  return { grp, head, muzzle, fl };
}
function syncTowers() {
  towerObjs.splice(0).forEach(o => scene.remove(o.grp));
  G.towers.forEach(t => { t.obj = buildTowerObj(t); towerObjs.push(t.obj); });
}

/* ---------- Lumière (pour le tir des tours) ---------- */
function lit(x, z) {
  if (Math.hypot(x, z) < 9) return 1;
  for (const l of G.lamps) if (!l.broken && Math.hypot(x - l.x, z - l.z) < LAMP_R()) return 0.85;
  if (G.torch && G.night > 0.5) { const tp = new Vector3(); torch.getWorldPosition(tp); const d = new Vector3(x - tp.x, 1 - tp.y, z - tp.z); const L = d.length(); d.normalize(); const td = new Vector3().subVectors(torch.target.position, tp).normalize(); if (L < 32 && d.dot(td) > Math.cos(0.34)) return 0.9; }
  return 0;
}

/* ---------- Vagues ---------- */
function buildWave(w) {
  const hpM = 1 + 0.18 * (w - 1) + 0.02 * (w - 1) * (w - 1);
  const n = Math.round(14 + 7 * w + 0.9 * w * w);
  const list = [];
  for (let k = 0; k < n; k++) list.push(w >= 2 && rand() < 0.2 + w * 0.02 ? 'runner' : 'walker');
  if (w >= 4) for (let k = 0; k < w - 3; k++) list.splice(Math.floor(list.length * (0.2 + 0.7 * k / (w - 3))), 0, 'brute');
  if (w === WAVES) list.push('boss');
  const open = Object.keys(PATHS).filter(k => w >= PATHS[k].from);
  const q = []; let t = 2, e = 0, k = 0;
  const gap = Math.max(2, 5.5 - 0.45 * w);
  while (k < list.length) {
    const size = 5 + Math.floor(rand() * 6), p = open[e++ % open.length];
    // l'Abomination ne suit pas la courbe des autres : elle a sa propre résistance
    for (let j = 0; j < size && k < list.length; j++, k++) q.push({ t: t + j * 0.7, type: list[k], p, hpM: list[k] === 'boss' ? 1.4 : hpM });
    t += gap + size * 0.7;
  }
  return q;
}
// variante la moins représentée : aucune ne dépasse la capacité de son maillage
function pickVar(type) {
  const n = ZVAR[type].map(() => 0);
  for (const z of G.zombies) if (z.type === type) n[z.var || 0]++;
  let best = 0; for (let v = 1; v < n.length; v++) if (n[v] < n[best] || (n[v] === n[best] && rand() < 0.5)) best = v;
  return best;
}
function spawn(ev) {
  const T = ZT[ev.type];
  if (G.zombies.filter(z => z.type === ev.type).length >= T.cap) return false;
  const o = { x: 0, z: 0, rot: 0 }, lane = (rand() - 0.5) * 3.2;
  pathPos(PATHS[ev.p], 0, lane, o);
  G.zombies.push({ type: ev.type, p: ev.p, s: 0, lane, x: o.x, y: 0, z: o.z, rot: o.rot, hp: T.hp * ev.hpM, maxHp: T.hp * ev.hpM,
    state: 'walk', ph: rand() * 6, hitT: 0, fall: 0, dieT: 0, sp: T.sp * (0.85 + rand() * 0.3), groanT: 2 + rand() * 8,
    var: pickVar(ev.type), tint: 0.82 + rand() * 0.3, tintG: 0.92 + rand() * 0.16 });
  return true;
}
function startWave() {
  if (G.mode !== 'day') return;
  G.wave++; G.mode = 'wave'; G.wt = 0; G.queue = buildWave(G.wave); G.total = G.queue.length; G.sel = -1;
  consoleGrp.visible = false;
  const nw = Object.keys(PATHS).find(k => PATHS[k].from === G.wave && G.wave > 1);
  banner('La nuit tombe', nw ? `Nouvelle route : ${PATHS[nw].name}` : `Vague ${G.wave} · ${G.total} zombies`);
  snd.horn();
}
function endWave() {
  G.mode = 'day';
  const bonus = 60 + 20 * G.wave; G.money += bonus;
  G.lamps.forEach(l => { l.broken = false; l.hp = LAMP_HP(); });
  G.stress = 0; G.fat *= 0.3;
  for (const id in G.owned) loadFull(id); G.reloadT = 0; G.pull = null;
  G.php = G.phpMax; G.climbSaid = {};
  if (G.wave >= WAVES) { G.mode = 'won'; banner('Le bastion a tenu', `${WAVES} nuits · ${G.rep.kills} zombies abattus`); }
  else banner('Le jour se lève', `Prime +${bonus} €`);
  placeConsole(); consoleGrp.visible = true; drawConsole();
}
function lose(you) {
  G.mode = 'over'; G.queue = []; G.dead = !!you;
  banner(you ? 'Vous êtes tombé' : 'Le bastion est tombé', `Vague ${G.wave}`);
  placeConsole(); consoleGrp.visible = true; drawConsole();
}

/* ---------- Mise à jour ---------- */
const _o = { x: 0, z: 0, rot: 0 };
// chaque route aboutit à une face du bastion ; normale sortante de la face
const FACE = { N: [0, -1], S: [0, 1], E: [1, 0] };
const CLIMB_MASS = 4;
function hurtPlayer(d) {
  G.php -= d; G.hurtT = Math.min(0.6, G.hurtT + d * 0.03); G.safeT = 0;
  haptic('left', 0.6, 60); haptic('right', 0.6, 60); snd.hit();
}
function updateZombies(dt) {
  let threat = 0;
  const mass = { N: 0, S: 0, E: 0 };
  for (const z of G.zombies) if (z.state === 'atk') mass[z.p] += ZT[z.type].wt;
  camera.getWorldPosition(_hd);
  for (const z of G.zombies) {
    const T = ZT[z.type];
    z.hitT -= dt;
    if (z.state === 'die') {
      z.dieT += dt; z.fall = Math.min(Math.PI / 2, z.fall + dt * 4);
      if (z.roofed) continue;                                   // sur le toit : il reste allongé
      if (z.y > 0.01) z.y = Math.max(0, z.y - dt * 6);          // décroché du mur : il tombe
      else if (z.dieT > 1.4) z.y -= dt * 0.6;
      continue;
    }
    const [nx, nz] = FACE[z.p];
    if (z.state === 'walk') {
      z.s += z.sp * dt; z.ph += dt * z.sp * 3.4;
      pathPos(PATHS[z.p], z.s, z.lane, _o); z.x = _o.x; z.z = _o.z; z.rot = _o.rot;
      if (z.s >= PATHS[z.p].len) {
        // quand la masse est trop grande au pied du mur, les suivants grimpent sur les autres
        if (z.type !== 'brute' && z.type !== 'boss' && mass[z.p] >= CLIMB_MASS) {
          z.state = 'climb'; z.ct = 0;
          const lat = clamp(nx ? z.z : z.x, -(BR - 0.7), BR - 0.7);
          z.cx = nx ? nx * (BR + 0.32) : lat; z.cz = nx ? lat : nz * (BR + 0.32);
          if (!G.climbSaid[z.p]) { G.climbSaid[z.p] = true; banner('Ils escaladent !', `Mur ${PATHS[z.p].name.toLowerCase()} : penchez-vous et tirez`); }
        } else { z.state = 'atk'; mass[z.p] += T.wt; }
      }
    } else if (z.state === 'atk') {
      z.ph += dt * 3;
      G.hp -= T.dmg * dt; G.stress = Math.min(1, G.stress + 0.012 * dt * T.wt);
      if ((z.thudT = (z.thudT || 0) - dt) < 0) { z.thudT = 1 + rand(); snd.thud(z.x, z.z); }
    } else if (z.state === 'climb') {
      // collé au mur, il monte sur les corps de ceux qui frappent
      z.ct += dt; z.ph += dt * 5;
      z.x += (z.cx - z.x) * Math.min(1, dt * 4); z.z += (z.cz - z.z) * Math.min(1, dt * 4);
      z.rot = Math.atan2(nx, nz);
      z.y = Math.min(ROOF, z.y + dt * (0.75 + 0.1 * rand()));
      if ((z.scrT = (z.scrT || 0) - dt) < 0) { z.scrT = 0.8 + rand() * 0.6; snd.scrape(z.x, z.z); }
      if (z.y >= ROOF) { z.state = 'over'; z.ct = 0; z.ox = z.x; z.oz = z.z; z.ix = z.x - nx * 1.0; z.iz = z.z - nz * 1.0; z.roofed = true; }
    } else if (z.state === 'over') {
      // il enjambe les sacs de sable
      z.ct += dt; const k = Math.min(1, z.ct / 0.8);
      z.x = lerp(z.ox, z.ix, k); z.z = lerp(z.oz, z.iz, k); z.y = ROOF + Math.sin(Math.PI * k) * 0.6;
      if (k >= 1) { z.state = 'roof'; z.y = ROOF; }
    } else if (z.state === 'roof') {
      // sur le toit : il marche vers le joueur et le frappe
      const dx = _hd.x - z.x, dz = _hd.z - z.z, d = Math.hypot(dx, dz);
      z.rot = Math.atan2(-dx, -dz);
      if (d > 0.75) {
        const v = z.sp * 0.9 * dt / d; z.x += dx * v; z.z += dz * v; z.ph += dt * z.sp * 3.4; z.ratk = false;
        const lim = BR - 0.45; z.x = clamp(z.x, -lim, lim); z.z = clamp(z.z, -lim, lim);
      } else {
        z.ratk = true; z.ph += dt * 3;
        if ((z.biteT = (z.biteT || 0) - dt) < 0) { z.biteT = 1.0; hurtPlayer(T.dmg * 0.8); }
      }
      threat += 4;
    }
    if (z.state === 'climb' || z.state === 'over') threat += 3;
    // les zombies cassent les lampadaires qu'ils frôlent
    for (const l of G.lamps) {
      if (l.broken) continue;
      if (Math.hypot(z.x - l.x, z.z - l.z) < 1.3 * T.sc) {
        l.hp -= (z.type === 'brute' || z.type === 'boss' ? 80 : T.dmg * 0.5) * dt;
        if (l.hp <= 0) { l.broken = true; burst(l.x, 3.3, l.z + 0.45, 18, 0xfff0b0, 4, 0.2); snd.glass(l.x, l.z); }
      }
    }
    const d = Math.hypot(z.x, z.z);
    if (d < 12) threat += T.wt * (z.state === 'atk' ? 2 : 1);
    if ((z.groanT -= dt) < 0) { z.groanT = 5 + rand() * 10; if (d < 30) snd.groan(z.x, z.z, z.type); }
  }
  G.zombies = G.zombies.filter(z => !(z.state === 'die' && z.dieT > 3));
  // les zombies du toit s'écartent les uns des autres
  const roof = G.zombies.filter(z => z.state === 'roof');
  for (let i = 0; i < roof.length; i++) for (let j = i + 1; j < roof.length; j++) {
    const a = roof[i], b = roof[j], dx = b.x - a.x, dz = b.z - a.z, d = Math.hypot(dx, dz);
    if (d > 0.01 && d < 0.6) { const p = (0.6 - d) / 2 / d; a.x -= dx * p; a.z -= dz * p; b.x += dx * p; b.z += dz * p; }
  }
  // le joueur reprend des forces quand plus rien ne le frappe
  G.safeT += dt; G.hurtT = Math.max(0, G.hurtT - dt);
  if (G.safeT > 3) G.php = Math.min(G.phpMax, G.php + 4 * dt);
  // stress de l'équipe du bastion : la menace proche, le noir
  const target = Math.min(1, threat / 14);
  G.stress += (target - G.stress) * Math.min(1, dt * (target > G.stress ? 0.8 : 0.25));
  G.fat = Math.min(1, G.fat + dt * 0.0025);
}
function hurt(z, dmg, where) {
  if (z.state === 'die') return;
  z.hp -= dmg; z.hitT = 0.07;
  const hy = where === 'head' ? 1.6 : where === 'leg' ? 0.5 : 1.1;
  burst(z.x, hy * ZT[z.type].sc, z.z, where === 'head' ? 10 : 5, 0x6a120e, 2.5, 0.8);
  if (z.hp <= 0) {
    z.state = 'die'; z.dieT = 0; G.money += ZT[z.type].rw; G.rep.kills++;
    decal(z.x, z.roofed ? ROOF : 0, z.z, 0.9 + ZT[z.type].sc * 0.5);
    snd.die(z.x, z.z);
  }
}
// rayon contre zombies : tête (sphère), buste (capsule), jambes (capsule)
const _a = new Vector3(), _b = new Vector3(), _h = new Vector3();
function raySphere(o, d, c, r) { const vx = c.x - o.x, vy = c.y - o.y, vz = c.z - o.z, t = vx * d.x + vy * d.y + vz * d.z; if (t < 0) return -1; const d2 = vx * vx + vy * vy + vz * vz - t * t; return d2 < r * r ? t - Math.sqrt(r * r - d2) : -1; }
function raySeg(o, d, a, b, r) {
  const ux = b.x - a.x, uy = b.y - a.y, uz = b.z - a.z, wx = o.x - a.x, wy = o.y - a.y, wz = o.z - a.z;
  const A = d.x * d.x + d.y * d.y + d.z * d.z, B = d.x * ux + d.y * uy + d.z * uz, C = ux * ux + uy * uy + uz * uz, D = d.x * wx + d.y * wy + d.z * wz, E = ux * wx + uy * wy + uz * wz;
  const den = A * C - B * B; let s = den > 1e-8 ? (B * E - C * D) / den : 0, t = den > 1e-8 ? (A * E - B * D) / den : 0;
  t = clamp(t, 0, 1); s = Math.max(0, (B * t - D) / A);
  const px = o.x + d.x * s - (a.x + ux * t), py = o.y + d.y * s - (a.y + uy * t), pz = o.z + d.z * s - (a.z + uz * t);
  return px * px + py * py + pz * pz < r * r ? s : -1;
}
function rayHit(o, d, maxT) {
  let best = null, bt = maxT, where = '';
  for (const z of G.zombies) {
    if (z.state === 'die' || !z.mb) continue;
    const sc = ZT[z.type].sc;
    if (Math.abs((z.x - o.x) * d.z - (z.z - o.z) * d.x) > 1.5 * sc && Math.hypot(z.x - o.x, z.z - o.z) > 2) continue;
    _h.set(0, 1.6, -0.06).applyMatrix4(z.mb);
    let t = raySphere(o, d, _h, 0.17 * sc); if (t >= 0 && t < bt) { bt = t; best = z; where = 'head'; }
    _a.set(0, 0.88, 0).applyMatrix4(z.mb); _b.set(0, 1.38, 0).applyMatrix4(z.mb);
    t = raySeg(o, d, _a, _b, 0.27 * sc); if (t >= 0 && t < bt) { bt = t; best = z; where = 'body'; }
    _a.set(0, z.y + 0.1, 0); _a.x = z.x; _a.z = z.z; _b.set(z.x, z.y + 0.85 * sc, z.z);
    t = raySeg(o, d, _a, _b, 0.2 * sc); if (t >= 0 && t < bt) { bt = t; best = z; where = 'leg'; }
  }
  return best ? { z: best, t: bt, where } : null;
}

/* ---------- Tir du joueur ---------- */
const swayV = { x: 0, y: 0 }, recoil = { z: 0, rx: 0 };
const _mp = new Vector3(), _mo = new Vector3(), _md = new Vector3(), _mq = new Quaternion(), _sp = new Vector3(), _end = new Vector3();
function aimRay(out0, outD) {
  if (inXR()) {
    const mz = guns[G.wp].userData.muzzle;
    mz.getWorldPosition(out0); mz.getWorldQuaternion(_mq);
    outD.set(0, 0, -1).applyQuaternion(_mq).normalize();
  } else {
    // à l'ordinateur, on tire au réticule ; le tremblement de stress dévie la visée
    camera.getWorldPosition(out0); camera.getWorldQuaternion(_mq);
    outD.set(swayV.x, -swayV.y, -1).applyQuaternion(_mq).normalize();
  }
}
// munitions : chargeur (-1 = pas de chargeur) et cartouche chambrée ; le lance-grenades a un barillet
function loadFull(id) { G.mag[id] = WP[id].mag; G.ch[id] = WP[id].kind === 'cyl' ? 0 : 1; }
const rounds = id => Math.max(0, G.mag[id]) + (G.ch[id] || 0);
const gestures = () => inXR() && rmode === 'geste';
const needCharge = id => WP[id].kind !== 'cyl' && !G.ch[id] && G.mag[id] > 0;
function fire() {
  const W2 = WP[G.wp], id = G.wp;
  if (G.reloadT > 0 || G.cd > 0) return;
  const ready = W2.kind === 'cyl' ? G.mag[id] > 0 : G.ch[id] > 0;
  if (!ready) {
    if (!G.dryT || G.t - G.dryT > 0.3) { G.dryT = G.t; snd.click(); haptic('right', 0.1, 15); }
    if (!gestures()) startReload();
    return;
  }
  // la culasse renvoie la cartouche suivante du chargeur (le fusil à pompe est réarmé tout seul entre deux tirs)
  if (W2.kind === 'cyl') G.mag[id]--;
  else { G.ch[id] = 0; if (G.mag[id] > 0) { G.mag[id]--; G.ch[id] = 1; } }
  G.cd = 1 / W2.rate; G.rep.shots++;
  G.fat = Math.min(1, G.fat + 0.0008);
  aimRay(_mo, _md);
  guns[G.wp].userData.muzzle.getWorldPosition(_mp);
  if (W2.gren) {
    G.grens.push({ p: _mp.clone(), p0: _mp.clone(), v: _md.clone().multiplyScalar(34), t: 0 });
  } else {
    for (let k = 0; k < W2.pellets; k++) {
      _sp.copy(_md);
      _sp.x += (rand() - 0.5) * 2 * W2.spread; _sp.y += (rand() - 0.5) * 2 * W2.spread; _sp.z += (rand() - 0.5) * 2 * W2.spread; _sp.normalize();
      const h = rayHit(_mo, _sp, 90);
      if (h) {
        G.rep.hits++; if (h.where === 'head') G.rep.heads++;
        const fall = W2.pellets > 1 ? clamp(1.25 - h.t / 25, 0.35, 1) : 1;
        hurt(h.z, W2.dmg * fall * (h.where === 'head' ? HEAD_MUL : h.where === 'leg' ? LEG_MUL : 1), h.where);
        _end.copy(_sp).multiplyScalar(h.t).add(_mo);
      } else if (_sp.y < -0.01) {
        const t = -_mo.y / _sp.y; _end.copy(_sp).multiplyScalar(t).add(_mo);
        burst(_end.x, 0.05, _end.z, 3, 0x6a5a40, 1.5, 1);
      } else _end.copy(_sp).multiplyScalar(60).add(_mo);
      if (k < 3) tracer(_mp, _end);
    }
  }
  const gun = guns[G.wp];
  gun.userData.flash.visible = true; gun.userData.flash.rotation.z = rand() * 3; gun.userData.flashT = 0.05;
  if (!W2.gren) {
    gun.getWorldQuaternion(_mq); _sp.set(1, 0, 0).applyQuaternion(_mq); _end.set(0, 1, 0).applyQuaternion(_mq);
    if (G.wp !== 'shotgun') casing(_mp.clone().addScaledVector(_md, -0.12), _sp, _end);
    if (rand() < 0.5) smoke(_mp.x, _mp.y, _mp.z, 0.18, 0.9, 0.25);
  } else smoke(_mp.x, _mp.y, _mp.z, 0.35, 1.2, 0.3);
  flashL.position.copy(_mp); flashL.intensity = 18;
  recoil.z += W2.kick; recoil.rx += W2.kick * 2.2;
  if (gun.userData.pump) gun.userData.pumpT = 0.35;
  haptic('right', W2.hap, 40);
  snd.shot(G.wp);
}
function startReload() {
  const id = G.wp, W2 = WP[id];
  if (G.reloadT > 0 || (G.mag[id] >= W2.mag && (W2.kind === 'cyl' || G.ch[id]))) return;
  G.reloadT = W2.rel * (1 + 0.6 * G.fat); G.reloadFor = id;
  snd.reload();
}
/* ---------- Rechargement par gestes (VR) ----------
   A : lâcher le chargeur. Main gauche serrée à hauteur de ceinture : prendre un chargeur,
   une cartouche ou une grenade. L'approcher du repère de l'arme : il se met en place.
   Serrer la main gauche sur la culasse (ou la pompe) et tirer vers soi : la cartouche est chambrée. */
const _lh = new Vector3(), _hd = new Vector3(), _tp = new Vector3(), _ll = new Vector3();
function handPoint(h, out) { return handItem.getWorldPosition(out); }
function ejectMag() {
  const id = G.wp, gun = guns[id];
  if (WP[id].kind !== 'mag' || G.mag[id] < 0) return;
  G.mag[id] = -1;
  gun.userData.pts.well.getWorldPosition(_tp); dropItem(itemKey(id), _tp);
  snd.click(); haptic('right', 0.35, 30);
}
function dropItem(key, pos) {
  const m = ITEM[key](); m.position.copy(pos); scene.add(m);
  G.drops.push({ m, v: new Vector3((rand() - 0.5) * 0.4, -0.2, (rand() - 0.5) * 0.4), t: 0, spin: (rand() - 0.5) * 8 });
  if (G.drops.length > 8) { const d = G.drops.shift(); scene.remove(d.m); }
}
function updateDrops(dt) {
  for (const d of G.drops) {
    d.t += dt; d.v.y -= 9.8 * dt; d.m.position.addScaledVector(d.v, dt); d.m.rotation.x += d.spin * dt;
    const onRoof = Math.abs(d.m.position.x) < BR && Math.abs(d.m.position.z) < BR, floor = onRoof ? ROOF + 0.03 : 0.03;
    if (d.m.position.y < floor) { d.m.position.y = floor; d.v.set(0, 0, 0); d.spin = 0; }
  }
  G.drops = G.drops.filter(d => { if (d.t > 5) { scene.remove(d.m); return false; } return true; });
}
function chargeDone(id) {
  if (needCharge(id)) { G.mag[id]--; G.ch[id] = 1; }
  guns[id].userData.slideT = 0.25; snd.rack(); haptic('left', 0.5, 40); haptic('right', 0.3, 30);
}
function gestureTick(h, sq, sqEdge) {
  const id = G.wp, W2 = WP[id], gun = guns[id], pts = gun.userData.pts;
  handPoint(h, _lh);
  // tirer la culasse / la pompe
  if (G.pull) {
    if (!sq || G.pull.id !== id) G.pull = null;
    else { _ll.copy(_lh); gun.worldToLocal(_ll); if (_ll.z - G.pull.z0 > 0.05) { chargeDone(id); G.pull = null; } }
    return;
  }
  // tenir un objet : l'amener au repère de l'arme
  if (G.held) {
    if (!sq) { dropItem(G.held, _lh); G.held = null; showHeld(null); return; }
    const target = W2.kind === 'mag' ? pts.well : pts.port;
    if (G.held !== itemKey(id) || !target) return;
    target.getWorldPosition(_tp);
    if (_tp.distanceTo(_lh) < 0.1) {
      if (W2.kind === 'mag') { if (G.mag[id] >= 0) return; G.mag[id] = W2.mag; }
      else { if (G.mag[id] >= W2.mag) return; G.mag[id]++; }
      G.held = null; showHeld(null); snd.click(); haptic('left', 0.45, 30); haptic('right', 0.25, 20);
    }
    return;
  }
  if (!sqEdge) return;
  // saisir la culasse si elle doit être tirée
  if (pts.charge && needCharge(id)) {
    pts.charge.getWorldPosition(_tp);
    if (_tp.distanceTo(_lh) < 0.11) { _ll.copy(_lh); gun.worldToLocal(_ll); G.pull = { id, z0: _ll.z }; haptic('left', 0.3, 20); return; }
  }
  // prendre à la ceinture : main gauche nettement sous la tête et loin de l'arme
  camera.getWorldPosition(_hd); gun.getWorldPosition(_tp);
  if (_lh.y < _hd.y - 0.5 && _lh.distanceTo(_tp) > 0.2) { G.held = itemKey(id); showHeld(G.held); snd.pouch(); haptic('left', 0.3, 25); }
}
function updateMarkers() {
  for (const k of WP_ORDER) for (const p in guns[k].userData.pts) guns[k].userData.pts[p].visible = false;
  if (!gestures() || G.reloadT > 0) return;
  const id = G.wp, W2 = WP[id], pts = guns[id].userData.pts, pulse = 0.6 + 0.4 * Math.sin(G.t * 8);
  markMat.opacity = pulse;
  if (W2.kind === 'mag' && G.mag[id] < 0 && pts.well) pts.well.visible = true;
  if (W2.kind !== 'mag' && G.held && pts.port) pts.port.visible = true;
  if (needCharge(id) && pts.charge && !G.held) pts.charge.visible = true;
}
function reloadHint() {
  if (!gestures()) return '';
  const id = G.wp, W2 = WP[id];
  if (G.pull) return 'tirez vers vous';
  if (G.held) return W2.kind === 'mag' ? 'au puits de chargeur' : 'à la fenêtre de chargement';
  if (W2.kind === 'mag' && G.mag[id] < 0) return 'chargeur : main gauche à la ceinture';
  if (W2.kind !== 'mag' && G.mag[id] < W2.mag && rounds(id) <= 1) return 'cartouches : main gauche à la ceinture';
  if (needCharge(id)) return 'armez : saisir la culasse et tirer';
  return '';
}
function switchWeapon(id) {
  if (!G.owned[id]) return;
  if (G.held && G.held !== itemKey(id)) { G.held = null; showHeld(null); }
  G.pull = null;
  G.wp = id; G.reloadT = 0; G.cd = 0.25;
  WP_ORDER.forEach(k => { guns[k].visible = k === id; });
  guns[id].userData.ctxt = '';
  haptic('right', 0.2, 30);
}
function nextWeapon() { const own = WP_ORDER.filter(k => G.owned[k]); switchWeapon(own[(own.indexOf(G.wp) + 1) % own.length]); }
function updateGrenades(dt) {
  for (const g of G.grens) {
    g.t += dt; g.v.y -= 9.8 * dt; g.p.addScaledVector(g.v, dt);
    let hit = g.p.y <= 0.05 || g.t > 6;
    if (!hit) for (const z of G.zombies) if (z.state !== 'die' && Math.hypot(z.x - g.p.x, z.z - g.p.z) < 0.45 * ZT[z.type].sc && g.p.y < 1.8 * ZT[z.type].sc) { hit = true; break; }
    if (hit) {
      g.done = true;
      // comme une vraie grenade de 40 mm, elle ne s'arme qu'après une distance de sécurité
      if (g.p.distanceTo(g.p0) < 8) { burst(g.p.x, Math.max(0.05, g.p.y), g.p.z, 6, 0x6a5a40, 2, 1); snd.thud(g.p.x, g.p.z); continue; }
      boom(g.p.x, Math.max(0, g.p.y), g.p.z, WP.gl.rad);
      for (const z of G.zombies) { const d = Math.hypot(z.x - g.p.x, z.z - g.p.z); if (d < WP.gl.rad) hurt(z, WP.gl.dmg * (1 - 0.6 * d / WP.gl.rad), 'body'); }
      camera.getWorldPosition(_hd); const dp = _hd.distanceTo(g.p);
      if (dp < WP.gl.rad) hurtPlayer(60 * (1 - dp / WP.gl.rad));
    }
  }
  G.grens = G.grens.filter(g => !g.done);
  grenMesh.count = Math.min(8, G.grens.length);
  G.grens.slice(0, 8).forEach((g, i) => { _m.makeTranslation(g.p.x, g.p.y, g.p.z); grenMesh.setMatrixAt(i, _m); });
  grenMesh.instanceMatrix.needsUpdate = true;
}
const grenMesh = new InstancedMesh(new SphereGeometry(0.04, 8, 6), new MeshBasicMaterial({ color: 0x3a3f2a }), 8); grenMesh.frustumCulled = false; grenMesh.count = 0; scene.add(grenMesh);

/* ---------- Tir des tours ---------- */
function updateTowers(dt) {
  for (const t of G.towers) {
    const T = TW[t.type], [x, z] = SLOTS[t.slot], o = t.obj;
    t.cd -= dt; t.flashT = (t.flashT || 0) - dt; if (o) o.fl.visible = t.flashT > 0;
    if (t.changeT > 0) { t.changeT -= dt; if (t.changeT <= 0) t.belt = T.belt; continue; }
    let best = null, bs = 1e9;
    for (const q of G.zombies) {
      if (q.state === 'die' || q.roofed || q.state === 'climb') continue;
      const d = Math.hypot(q.x - x, q.z - z);
      if (d > T.range || (T.min && d < T.min)) continue;
      const s = Math.hypot(q.x, q.z);
      if (s < bs) { bs = s; best = q; }
    }
    if (!best) continue;
    const ang = Math.atan2(-(best.x - x), -(best.z - z));
    if (o) o.head.rotation.y += Math.atan2(Math.sin(ang - o.head.rotation.y), Math.cos(ang - o.head.rotation.y)) * Math.min(1, dt * 8);
    if (t.cd > 0) continue;
    t.cd = 1 / T.rate; t.flashT = 0.05;
    if (t.type === 'mg') {
      t.belt = (t.belt == null ? T.belt : t.belt) - 1;
      if (t.belt <= 0) t.changeT = T.change;
      // la nuit, une tour rate davantage ce qu'elle voit mal
      const miss = 0.06 + 0.25 * (1 - lit(best.x, best.z)) * G.night;
      if (o) o.muzzle.getWorldPosition(_a);
      _b.set(best.x + (rand() - 0.5) * 0.3, 1.1 * ZT[best.type].sc, best.z);
      if (rand() >= miss) hurt(best, T.dmg, 'body'); else { _b.x += (rand() - 0.5) * 2; _b.z += (rand() - 0.5) * 2; }
      if (rand() < 0.5) tracer(_a, _b);
      snd.towerShot(x, z);
    } else {
      G.shells.push({ sx: x, sz: z, tx: best.x + (rand() - 0.5) * 2 * (1 - lit(best.x, best.z)), tz: best.z + (rand() - 0.5) * 2 * (1 - lit(best.x, best.z)), t: 0, dur: 1.2 });
      snd.mortar(x, z);
    }
  }
  for (const s of G.shells) {
    s.t += dt;
    if (s.t >= s.dur) {
      s.done = true; boom(s.tx, 0, s.tz, TW.mortar.rad);
      for (const z of G.zombies) { const d = Math.hypot(z.x - s.tx, z.z - s.tz); if (d < TW.mortar.rad) hurt(z, TW.mortar.dmg * (1 - 0.5 * d / TW.mortar.rad), 'body'); }
    }
  }
  G.shells = G.shells.filter(s => !s.done);
}

/* ---------- Entrées ---------- */
function haptic(side, v, ms) {
  const h = hands[side]; if (!h || !h.src.gamepad) return;
  const gp = h.src.gamepad, a = gp.hapticActuators && gp.hapticActuators[0];
  try { if (a && a.pulse) a.pulse(v, ms); else if (gp.vibrationActuator) gp.vibrationActuator.playEffect('dual-rumble', { duration: ms, strongMagnitude: v, weakMagnitude: v }); } catch (e) { /* ignoré */ }
}
let hbT = 0;
const _ro = new Vector3(), _rd = new Vector3(), _rq = new Quaternion();
function consoleHit(o, d) {
  if (!consoleGrp.visible) return null;
  consoleMesh.updateMatrixWorld();
  const inv = new Matrix4().copy(consoleMesh.matrixWorld).invert();
  const lo = o.clone().applyMatrix4(inv), ld = d.clone().transformDirection(inv);
  if (Math.abs(ld.z) < 1e-6) return null;
  const t = -lo.z / ld.z; if (t < 0 || t > 4) return null;
  const px = lo.x + ld.x * t, py = lo.y + ld.y * t;
  if (Math.abs(px) > 0.65 || Math.abs(py) > 0.4) return null;
  const wt = new Vector3().copy(d).multiplyScalar(t).add(o);
  return { u: (px + 0.65) / 1.3 * CW, v: (0.4 - py) / 0.8 * CH, t, p: wt };
}
function clickConsole(u, v) {
  const b = BTN.find(q => u >= q.x && u <= q.x + q.w && v >= q.y && v <= q.y + q.h);
  if (!b) return false;
  act(b.act); snd.ui(); haptic('right', 0.25, 25);
  return true;
}
function act(a) {
  if (a === 'wave') startWave();
  else if (a === 'restart') restart();
  else if (a === 'rmode') {
    rmode = rmode === 'geste' ? 'bouton' : 'geste'; G.held = null; G.pull = null; showHeld(null);
    try { localStorage.setItem('dernierBastion.vr.reload', rmode); } catch (e) { /* ignoré */ }
  }
  else if (a.startsWith('tilt:')) {
    aimTilt = clamp(aimTilt + +a.slice(5), -60, 60); applyTilt();
    try { localStorage.setItem('dernierBastion.vr.tilt', String(aimTilt)); } catch (e) { /* ignoré */ }
  }
  else if (a.startsWith('slot:')) G.sel = +a.slice(5);
  else if (a.startsWith('wp:')) {
    const id = a.slice(3);
    if (!G.owned[id]) { if (G.money < WP[id].cost) return; G.money -= WP[id].cost; G.owned[id] = true; loadFull(id); }
    switchWeapon(id);
  } else if (a.startsWith('tw:')) {
    const k = a.slice(3); if (G.sel < 0 || G.money < TW[k].cost || G.towers.some(q => q.slot === G.sel)) return;
    G.money -= TW[k].cost; G.towers.push({ slot: G.sel, type: k, cd: 0, belt: TW[k].belt, changeT: 0 }); syncTowers();
  } else if (a === 'sell') {
    const t = G.towers.find(q => q.slot === G.sel); if (!t) return;
    G.money += Math.round(TW[t.type].cost / 2); G.towers = G.towers.filter(q => q !== t); syncTowers();
  } else if (a === 'lamps') { if (G.money >= 250 && !G.up.lamps) { G.money -= 250; G.up.lamps = true; G.lamps.forEach(l => { l.hp = LAMP_HP(); }); } }
  else if (a === 'repair') { if (G.money >= 100 && G.hp < G.hpMax) { G.money -= 100; G.hp = Math.min(G.hpMax, G.hp + 150); } }
  drawConsole();
}
function pollXR(dt) {
  for (const side of ['left', 'right']) {
    const h = hands[side]; if (!h || !h.src.gamepad) continue;
    const gp = h.src.gamepad, b = i => !!(gp.buttons[i] && gp.buttons[i].pressed), was = i => !!h.prev[i];
    const trig = b(0);
    if (side === 'right') {
      h.ray.getWorldPosition(_ro); h.ray.getWorldQuaternion(_rq); _rd.set(0, 0, -1).applyQuaternion(_rq);
      const hit = consoleHit(_ro, _rd);
      h.laser.visible = !!hit || (G.mode !== 'wave' && consoleGrp.visible);
      h.laser.scale.z = hit ? hit.t : 1.5;
      if (hit) { if (trig && !was(0)) clickConsole(hit.u, hit.v); }
      else if (trig && (WP[G.wp].auto || !was(0))) fire();
      if (b(4) && !was(4)) { if (gestures()) ejectMag(); else startReload(); }
      if (b(5) && !was(5)) nextWeapon();
    } else {
      if (trig && !was(0)) { G.torch = !G.torch; haptic('left', 0.2, 20); }
      if (gestures()) gestureTick(h, b(1), b(1) && !was(1));
    }
    const ax = gp.axes.length >= 4 ? gp.axes[2] : gp.axes[0] || 0, ay = gp.axes.length >= 4 ? gp.axes[3] : gp.axes[1] || 0;
    if (side === 'left') {
      // stick gauche : marcher sur le toit, dans la direction du regard
      if (Math.hypot(ax, ay) > 0.15) walk(ax, -ay, dt);
    } else {
      // stick droit : pivot par crans de 45°
      if (Math.abs(ax) > 0.7 && !h.turnLatch) { h.turnLatch = true; snapTurn(ax > 0 ? -Math.PI / 4 : Math.PI / 4); }
      if (Math.abs(ax) < 0.3) h.turnLatch = false;
    }
    h.prev = gp.buttons.map(x => x.pressed);
  }
}
const WALK = 1.6, ROOF_LIM = BR - 0.55;
const _wf = new Vector3(), _wc = new Vector3();
function walk(sx, sy, dt) {
  camera.getWorldDirection(_wf); _wf.y = 0;
  if (_wf.lengthSq() < 1e-4) return; _wf.normalize();
  // droite = avant × haut
  const rx = -_wf.z, rz = _wf.x, k = Math.min(1, Math.hypot(sx, sy)) * WALK * dt / (Math.hypot(sx, sy) || 1);
  rig.position.x += (rx * sx + _wf.x * sy) * k;
  rig.position.z += (rz * sx + _wf.z * sy) * k;
  keepOnRoof();
}
// le toit est la seule zone praticable : la tête ne sort jamais du parapet, même en marchant pour de vrai
function keepOnRoof() {
  rig.updateMatrixWorld(true); camera.getWorldPosition(_wc);
  if (_wc.x > ROOF_LIM) rig.position.x -= _wc.x - ROOF_LIM; else if (_wc.x < -ROOF_LIM) rig.position.x -= _wc.x + ROOF_LIM;
  if (_wc.z > ROOF_LIM) rig.position.z -= _wc.z - ROOF_LIM; else if (_wc.z < -ROOF_LIM) rig.position.z -= _wc.z + ROOF_LIM;
}
function snapTurn(a) {
  const c0 = new Vector3(); camera.getWorldPosition(c0);
  rig.rotation.y += a; rig.updateMatrixWorld(true);
  const c1 = new Vector3(); camera.getWorldPosition(c1);
  rig.position.x += c0.x - c1.x; rig.position.z += c0.z - c1.z;
}
// ordinateur : souris et clavier
const keys = {}; let mouseDown = false, yaw = 0, pitch = 0, prevDown = false;
const cvs = renderer.domElement;
function lockPointer() { try { const p = cvs.requestPointerLock && cvs.requestPointerLock(); if (p && p.catch) p.catch(() => {}); } catch (e) { /* ignoré */ } }
cvs.addEventListener('mousedown', e => { if (e.button === 0) mouseDown = true; if (document.pointerLockElement !== cvs && started && !inXR()) lockPointer(); });
window.addEventListener('mouseup', e => { if (e.button === 0) mouseDown = false; });
window.addEventListener('mousemove', e => { if (document.pointerLockElement === cvs) { yaw -= e.movementX * 0.0022; pitch = clamp(pitch - e.movementY * 0.0022, -1.3, 1.3); } });
window.addEventListener('keydown', e => {
  keys[e.key] = true;
  if (!started || inXR()) return;
  if (e.key === 'r' || e.key === 'R') startReload();
  if (e.key === 'f' || e.key === 'F') G.torch = !G.torch;
  const n = +e.key; if (n >= 1 && n <= 4 && G.owned[WP_ORDER[n - 1]]) switchWeapon(WP_ORDER[n - 1]);
});
window.addEventListener('keyup', e => { keys[e.key] = false; });
window.addEventListener('wheel', e => { if (started && !inXR() && G) nextWeapon(); });
function pollDesktop(dt) {
  camera.rotation.set(pitch, yaw, 0, 'YXZ');
  // ZQSD ou WASD, flèches
  const f = (keys.z || keys.w || keys.Z || keys.W || keys.ArrowUp ? 1 : 0) - (keys.s || keys.S || keys.ArrowDown ? 1 : 0);
  const r = (keys.d || keys.D || keys.ArrowRight ? 1 : 0) - (keys.q || keys.a || keys.Q || keys.A || keys.ArrowLeft ? 1 : 0);
  if (f || r) walk(r, f, dt);
  camera.getWorldPosition(_ro); camera.getWorldDirection(_rd);
  const hit = consoleHit(_ro, _rd);
  const ch = document.getElementById('cross'); if (ch) ch.classList.toggle('ui', !!hit);
  if (hit) { if (mouseDown && !prevDown) clickConsole(hit.u, hit.v); }
  else if (mouseDown && (WP[G.wp].auto || !prevDown)) fire();
  prevDown = mouseDown;
}

/* ---------- Son (synthétisé) ---------- */
let ac = null, master = null, NOISE = null;
function initAudio() {
  if (ac) { if (ac.state === 'suspended') ac.resume(); return; }
  try {
    ac = new (window.AudioContext || window.webkitAudioContext)();
    master = ac.createGain(); master.gain.value = 0.7; master.connect(ac.destination);
    NOISE = ac.createBuffer(1, ac.sampleRate * 1.5, ac.sampleRate); const d = NOISE.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = rand() * 2 - 1;
  } catch (e) { ac = null; }
}
function spatial(x, z, y) {
  if (!ac) return null;
  const p = ac.createPanner(); p.panningModel = 'equalpower'; p.distanceModel = 'inverse'; p.refDistance = 4; p.rolloffFactor = 1.2;
  if (p.positionX) { p.positionX.value = x; p.positionY.value = y || 1; p.positionZ.value = z; } else p.setPosition(x, y || 1, z);
  p.connect(master); return p;
}
function noise(dest, dur, f0, f1, gain, type) {
  const t = ac.currentTime, s = ac.createBufferSource(); s.buffer = NOISE;
  const f = ac.createBiquadFilter(); f.type = type || 'lowpass'; f.frequency.setValueAtTime(f0, t); f.frequency.exponentialRampToValueAtTime(Math.max(40, f1), t + dur);
  const g = ac.createGain(); g.gain.setValueAtTime(gain, t); g.gain.exponentialRampToValueAtTime(0.001, t + dur);
  s.connect(f); f.connect(g); g.connect(dest); s.start(t, rand() * 0.5); s.stop(t + dur + 0.05);
}
function tone(dest, dur, f0, f1, gain, type) {
  const t = ac.currentTime, o = ac.createOscillator(); o.type = type || 'sine'; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t + dur);
  const g = ac.createGain(); g.gain.setValueAtTime(gain, t); g.gain.exponentialRampToValueAtTime(0.001, t + dur);
  o.connect(g); g.connect(dest); o.start(t); o.stop(t + dur + 0.05);
}
const snd = {
  shot(id) { if (!ac) return; const k = { pistol: [0.16, 3200, 0.5], rifle: [0.13, 3800, 0.45], shotgun: [0.38, 2200, 0.85], gl: [0.25, 900, 0.6] }[id]; noise(master, k[0], k[1], 200, k[2]); tone(master, k[0] * 0.8, id === 'shotgun' ? 90 : 140, 40, k[2] * 0.7); },
  towerShot(x, z) { if (!ac) return; const p = spatial(x, z); noise(p, 0.1, 3000, 300, 0.35); },
  mortar(x, z) { if (!ac) return; const p = spatial(x, z); tone(p, 0.3, 120, 50, 0.6); },
  boom(x, z) { if (!ac) return; const p = spatial(x, z); noise(p, 1.1, 900, 60, 1.2); tone(p, 0.8, 70, 30, 0.9); },
  click() { if (!ac) return; noise(master, 0.03, 6000, 3000, 0.3, 'highpass'); },
  reload() { if (!ac) return; noise(master, 0.05, 5000, 2000, 0.3, 'highpass'); setTimeout(() => ac && noise(master, 0.06, 4000, 1500, 0.35, 'highpass'), 300); },
  ui() { if (!ac) return; tone(master, 0.06, 900, 1200, 0.15, 'square'); },
  groan(x, z, type) { if (!ac) return; const p = spatial(x, z, 1.5), t = ac.currentTime, o = ac.createOscillator(), f = ac.createBiquadFilter(), g = ac.createGain(), base = type === 'brute' || type === 'boss' ? 55 : 95 + rand() * 40;
    o.type = 'sawtooth'; o.frequency.setValueAtTime(base, t); o.frequency.linearRampToValueAtTime(base * 0.7, t + 1.1); f.type = 'lowpass'; f.frequency.value = 500;
    g.gain.setValueAtTime(0.001, t); g.gain.linearRampToValueAtTime(0.25, t + 0.2); g.gain.exponentialRampToValueAtTime(0.001, t + 1.2); o.connect(f); f.connect(g); g.connect(p); o.start(t); o.stop(t + 1.3); },
  thud(x, z) { if (!ac) return; const p = spatial(x, z, 1); tone(p, 0.15, 90, 50, 0.5); noise(p, 0.08, 800, 200, 0.3); },
  die(x, z) { if (!ac) return; const p = spatial(x, z); noise(p, 0.2, 700, 150, 0.3); },
  glass(x, z) { if (!ac) return; const p = spatial(x, z, 3); noise(p, 0.25, 8000, 3000, 0.4, 'highpass'); },
  horn() { if (!ac) return; tone(master, 1.4, 180, 160, 0.25, 'sawtooth'); },
  rack() { if (!ac) return; noise(master, 0.05, 3000, 1200, 0.45, 'bandpass'); setTimeout(() => ac && noise(master, 0.06, 4500, 2000, 0.5, 'highpass'), 120); },
  pouch() { if (!ac) return; noise(master, 0.08, 1500, 600, 0.25, 'bandpass'); },
  scrape(x, z) { if (!ac) return; const p = spatial(x, z, 2); noise(p, 0.35, 1200, 400, 0.25, 'bandpass'); },
  hit() { if (!ac) return; tone(master, 0.18, 110, 55, 0.6); noise(master, 0.12, 900, 200, 0.4); },
  heart() { if (!ac) return; tone(master, 0.09, 60, 40, 0.5); setTimeout(() => ac && tone(master, 0.09, 55, 38, 0.35), 160); },
};
const _lp = new Vector3(), _lf = new Vector3(), _lu = new Vector3();
function updateListener() {
  if (!ac) return; const L = ac.listener;
  camera.getWorldPosition(_lp); camera.getWorldDirection(_lf); _lu.set(0, 1, 0).applyQuaternion(camera.getWorldQuaternion(_rq));
  if (L.positionX) { L.positionX.value = _lp.x; L.positionY.value = _lp.y; L.positionZ.value = _lp.z; L.forwardX.value = _lf.x; L.forwardY.value = _lf.y; L.forwardZ.value = _lf.z; L.upX.value = _lu.x; L.upY.value = _lu.y; L.upZ.value = _lu.z; }
  else { L.setPosition(_lp.x, _lp.y, _lp.z); L.setOrientation(_lf.x, _lf.y, _lf.z, _lu.x, _lu.y, _lu.z); }
}

/* ---------- Jour et nuit ---------- */
const DAY = { fog: new Color(0x7b8494), hemi: 1.5, moon: 2.2, moonC: new Color(0xffe8c8), dens: 0.012 };
const NIGHT = { fog: new Color(0x0d1324), hemi: 0.55, moon: 0.7, moonC: new Color(0x9fb4e8), dens: 0.026 };
function applyLight(dt) {
  const target = G.mode === 'wave' ? 1 : 0;
  G.night += (target - G.night) * Math.min(1, dt * 0.6);
  const k = G.night;
  fog.color.copy(DAY.fog).lerp(NIGHT.fog, k); scene.background.copy(fog.color); fog.density = lerp(DAY.dens, NIGHT.dens, k);
  hemi.intensity = lerp(DAY.hemi, NIGHT.hemi, k); moon.intensity = lerp(DAY.moon, NIGHT.moon, k); moon.color.copy(DAY.moonC).lerp(NIGHT.moonC, k);
  W.sky.material.color.setRGB(lerp(1.6, 0.35, k), lerp(1.6, 0.38, k), lerp(1.7, 0.5, k));
  W.stars.material.opacity = 0.85 * k;
  W.moonParts[0].opacity = 0.15 + 0.85 * k; W.moonParts[1].opacity = 0.25 + 0.75 * k;
  W.mist.material.opacity = 0.55 * k; W.mist.material.map.offset.x = G.t * 0.004; W.mist.material.map.offset.y = G.t * 0.002;
  W.facadeMat.emissiveIntensity = 0.9 * k;
  baseL.intensity = 60 * k;
  // lampe montée sous le canon de l'arme en main
  const lt = guns[G.wp].userData.lightPt;
  lt.getWorldPosition(torch.position); lt.getWorldQuaternion(_rq);
  _a.set(0, 0, -10).applyQuaternion(_rq).add(torch.position); torch.target.position.copy(_a); torch.target.updateMatrixWorld();
  torch.intensity = G.torch ? lerp(20, inXR() ? 220 : 150, k) : 0;
  lensMat.color.setHex(G.torch ? 0xfff6dc : 0x333333);
  G.lamps.forEach((l, i) => {
    const o = lampObjs[i];
    o.bulb.material.color.setHex(l.broken ? 0x2a2a2a : k > 0.3 ? 0xffe2a8 : 0x8a8a80);
    o.pool.visible = !l.broken && k > 0.05; o.pool.material.opacity = 0.65 * k; o.pool.scale.setScalar(LAMP_R());
    o.cone.visible = o.pool.visible; o.cone.material.opacity = 0.22 * k; o.cone.scale.set(LAMP_R() * 0.55, 1, LAMP_R() * 0.55);
  });
}

/* ---------- Boucle ---------- */
let started = false, lastT = 0;
let frames = 0;
function tick() {
  frames++;
  const now = performance.now();
  const dt = lastT ? Math.min(0.05, Math.max(0, (now - lastT) / 1000)) : 0.016; lastT = now;
  if (started && G) {
    if (inXR()) pollXR(dt); else pollDesktop(dt);
    keepOnRoof();
    step(dt);
    if (inXR()) heartbeat(dt);
  }
  renderer.render(scene, camera);
}
function heartbeat(dt) {
  if (G.mode !== 'wave' || G.stress < 0.4) return;
  hbT -= dt;
  if (hbT <= 0) { hbT = 1.15 - 0.55 * G.stress; haptic('left', 0.25 + 0.4 * G.stress, 60); setTimeout(() => haptic('left', 0.2 + 0.3 * G.stress, 50), 160); }
}
function step(dt) {
  G.t += dt;
  if (G.mode === 'wave') {
    G.wt += dt;
    while (G.queue.length && G.queue[0].t <= G.wt) { if (!spawn(G.queue[0])) { G.queue[0].t += 1; break; } G.queue.shift(); }
    updateZombies(dt);
    updateTowers(dt);
    if (G.php <= 0) { G.php = 0; lose(true); }
    else if (G.hp <= 0) { G.hp = 0; lose(); }
    else if (!G.queue.length && !G.zombies.some(z => z.state !== 'die')) endWave();
  } else if (G.mode !== 'wave') {
    for (const z of G.zombies) { z.dieT += dt; if (z.state === 'die') z.y -= dt * 0.6; }
    G.zombies = G.zombies.filter(z => z.state === 'die' && z.dieT < 3);
  }
  updateGrenades(dt);
  if (G.mode !== 'wave') { G.shells = []; }
  // armes : cadence, rechargement, recul, tremblement de stress
  G.cd -= dt;
  if (G.reloadT > 0) { G.reloadT -= dt; if (G.reloadT <= 0) { G.reloadT = 0; loadFull(G.reloadFor); snd.click(); haptic('right', 0.3, 30); } }
  const gun = guns[G.wp];
  updateDrops(dt); updateMarkers();
  if (gun.userData.magMesh) gun.userData.magMesh.visible = G.mag[G.wp] >= 0;
  if (gun.userData.slide) {
    // culasse : bloquée en arrière quand l'arme est vide, aller-retour quand on arme
    gun.userData.slideT = Math.max(0, (gun.userData.slideT || 0) - dt);
    const base = G.wp === 'pistol' ? -0.06 : 0.05, back = !G.ch[G.wp] && WP[G.wp].kind === 'mag' ? 0.025 : 0;
    gun.userData.slide.position.z = base + Math.max(back, Math.sin(Math.min(1, gun.userData.slideT / 0.25) * Math.PI) * 0.03);
  }
  hurtVig.material.opacity = Math.min(0.75, G.hurtT * 1.6);
  if (gun.userData.flashT > 0) { gun.userData.flashT -= dt; if (gun.userData.flashT <= 0) gun.userData.flash.visible = false; }
  if (gun.userData.pump) { gun.userData.pumpT = Math.max(0, (gun.userData.pumpT || 0) - dt); gun.userData.pump.position.z = -0.36 + Math.sin(Math.min(1, gun.userData.pumpT / 0.35) * Math.PI) * 0.08; }
  flashL.intensity *= Math.pow(0.0001, dt);
  recoil.z *= Math.pow(0.0005, dt); recoil.rx *= Math.pow(0.0005, dt);
  const amp = 0.003 + 0.03 * G.stress + 0.01 * G.fat, tt = G.t;
  swayV.x = (Math.sin(tt * 1.7) * 0.6 + Math.sin(tt * 4.3 + 1) * 0.4) * amp;
  swayV.y = (Math.sin(tt * 2.1 + 2) * 0.6 + Math.sin(tt * 5.1) * 0.4) * amp;
  const relDip = G.reloadT > 0 ? 0.7 : 0;
  gunHolder.position.set(0, -relDip * 0.04, recoil.z);
  gunHolder.rotation.set(recoil.rx + swayV.y - relDip, swayV.x, 0);
  vig.material.opacity = G.mode === 'wave' ? clamp((G.stress - 0.3) * 1.1, 0, 0.75) : 0;
  if (!inXR() && G.mode === 'wave' && G.stress > 0.4 && (hbT -= dt) <= 0) { hbT = 1.15 - 0.55 * G.stress; snd.heart(); }
  updateParts(dt); updateTracers(dt); updateBooms(dt); updateSmokes(dt); updateFires(dt, G.night);
  applyLight(dt);
  drawZombies();
  for (const t of G.towers) if (t.obj) t.obj.fl.rotation.z = rand() * 3;
  if (ban.t0 > 0) { ban.t0 -= dt; ban.mesh.material.opacity = clamp(ban.t0, 0, 1); if (ban.t0 <= 0) ban.mesh.visible = false; }
  drawWrist(); drawCounter(); updateListener();
  const hud = document.getElementById('hudTop');
  if (hud && !inXR()) hud.textContent = G.mode === 'wave' ? `Vague ${G.wave}/${WAVES} · ${G.queue.length + G.zombies.filter(z => z.state !== 'die').length} zombies · Bastion ${Math.ceil(G.hp)} · Vous ${Math.ceil(G.php)} · ${fmt(G.money)} €` : `Jour · ${fmt(G.money)} € · Bastion ${Math.ceil(G.hp)}`;
}
function restart() {
  G = fresh(); G.grens = []; G.shells = []; loadFull('pistol'); showHeld(null);
  WP_ORDER.forEach(k => { guns[k].visible = k === 'pistol'; guns[k].userData.ctxt = ''; });
  syncTowers(); placeConsole(); consoleGrp.visible = true; drawConsole();
  banner('Dernier Bastion', 'Préparez la nuit à la table de commandement');
}
G = fresh(); G.grens = []; G.shells = []; loadFull('pistol');
guns.pistol.visible = true;
desktopAttach();
placeConsole(); drawConsole();
renderer.setAnimationLoop(tick);
window.addEventListener('resize', () => { if (inXR()) return; camera.aspect = window.innerWidth / window.innerHeight; camera.updateProjectionMatrix(); renderer.setSize(window.innerWidth, window.innerHeight); });

/* ---------- Démarrage : VR ou ordinateur ---------- */
const xrBtn = document.getElementById('bVR'), pcBtn = document.getElementById('bPC'), note = document.getElementById('xrNote');
function begin() { started = true; initAudio(); document.getElementById('start').style.display = 'none'; restart(); }
if (navigator.xr && navigator.xr.isSessionSupported) {
  navigator.xr.isSessionSupported('immersive-vr').then(ok => {
    if (ok) { xrBtn.disabled = false; note.textContent = 'Casque détecté.'; }
    else note.textContent = 'Pas de casque VR détecté : jouez à l\'ordinateur, ou ouvrez cette page dans le navigateur du Quest.';
  }).catch(() => { note.textContent = 'VR indisponible sur cet appareil.'; });
} else note.textContent = 'Ce navigateur ne gère pas la VR : jouez à l\'ordinateur, ou ouvrez cette page dans le navigateur du Quest.';
xrBtn.addEventListener('click', async () => {
  try {
    const session = await navigator.xr.requestSession('immersive-vr', { optionalFeatures: ['local-floor', 'bounded-floor'] });
    // retirer l'arme et la lampe de la caméra : elles iront dans les mains
    camera.remove(swayHolder); swayHolder.position.set(0, 0, 0);
    camera.position.set(0, 0, 0); camera.rotation.set(0, 0, 0);
    await renderer.xr.setSession(session);
    if (renderer.xr.setFoveation) renderer.xr.setFoveation(1);
    session.addEventListener('end', () => { location.reload(); });
    const hudEl = document.getElementById('hud'); if (hudEl) hudEl.style.display = 'none';
    begin();
    setTimeout(() => { placeConsole(); drawConsole(); }, 600);
  } catch (e) { note.textContent = 'Impossible de lancer la VR : ' + (e.message || e); }
});
pcBtn.addEventListener('click', () => { begin(); lockPointer(); });

// accès pour les tests automatiques
window.__VR = {
  get G() { return G; }, step, startWave, act, fire, rayHit, switchWeapon, aim(yw, pt) { yaw = yw; pitch = pt; camera.rotation.set(pitch, yaw, 0, 'YXZ'); camera.updateMatrixWorld(true); },
  begin, drawConsole, BTN: () => BTN, clickConsole, consoleHit, camera, PATHS, scene, renderer,
  hands, rig, consoleMesh, guns, gestureTick, ejectMag, rounds, get rmode() { return rmode; }, get aimTilt() { return aimTilt; }, get frames() { return frames; }, get started() { return started; },
};
