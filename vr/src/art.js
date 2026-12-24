/* =========================================================
   DERNIER BASTION · VR — habillage graphique
   Textures procédurales (aucun fichier image à charger), décor de la ville en ruine,
   bastion, zombies, ciel, brume, feux. Tout reste léger pour le Meta Quest 2 :
   géométries fusionnées, textures de 256 à 1024 px, peu de lumières.
   ========================================================= */
import {
  Group, Color, Mesh, BoxGeometry, CylinderGeometry, SphereGeometry, PlaneGeometry, ConeGeometry, CircleGeometry,
  BufferGeometry, BufferAttribute, MeshLambertMaterial, MeshBasicMaterial, PointsMaterial, Points, CanvasTexture,
  Vector3, Matrix4, Quaternion, Euler, AdditiveBlending, BackSide, DoubleSide, SRGBColorSpace, RepeatWrapping, PointLight,
} from 'three';

export const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
export const rand = Math.random;
export function mulberry(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

/* ---------- Géométrie fusionnée ---------- */
export const M = (x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, sx = 1, sy = 1, sz = 1) =>
  new Matrix4().compose(new Vector3(x, y, z), new Quaternion().setFromEuler(new Euler(rx, ry, rz)), new Vector3(sx, sy, sz));
export function part(geo, color, m, uvs) {
  const g = geo.index ? geo.toNonIndexed() : geo.clone();
  if (m) g.applyMatrix4(m);
  const n = g.attributes.position.count, c = new Float32Array(n * 3), col = new Color(color);
  for (let i = 0; i < n; i++) { c[i * 3] = col.r; c[i * 3 + 1] = col.g; c[i * 3 + 2] = col.b; }
  g.setAttribute('color', new BufferAttribute(c, 3));
  if (uvs && g.attributes.uv) { const u = g.attributes.uv.array; for (let i = 0; i < u.length; i += 2) { u[i] = u[i] * uvs[0] + (uvs[2] || 0); u[i + 1] = u[i + 1] * uvs[1] + (uvs[3] || 0); } }
  return g;
}
export function merge(parts) {
  let n = 0; parts.forEach(g => { n += g.attributes.position.count; });
  const withUV = parts.every(g => g.attributes.uv);
  const P = new Float32Array(n * 3), N = new Float32Array(n * 3), C = new Float32Array(n * 3), U = withUV ? new Float32Array(n * 2) : null; let o = 0;
  parts.forEach(g => {
    P.set(g.attributes.position.array, o * 3); N.set(g.attributes.normal.array, o * 3); C.set(g.attributes.color.array, o * 3);
    if (U) U.set(g.attributes.uv.array, o * 2);
    o += g.attributes.position.count;
  });
  const g = new BufferGeometry();
  g.setAttribute('position', new BufferAttribute(P, 3)); g.setAttribute('normal', new BufferAttribute(N, 3)); g.setAttribute('color', new BufferAttribute(C, 3));
  if (U) g.setAttribute('uv', new BufferAttribute(U, 2));
  g.computeBoundingSphere();
  return g;
}
export const BOX = new BoxGeometry(1, 1, 1), CYL = new CylinderGeometry(0.5, 0.5, 1, 10), CYL6 = new CylinderGeometry(0.5, 0.5, 1, 6);
export const PLANE = new PlaneGeometry(1, 1);
// sac de sable : sphère poussée vers un coussin aplati (superellipse)
const SAND = (() => { const g = new SphereGeometry(1, 12, 6), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const f = (v, e) => Math.sign(v) * Math.pow(Math.abs(v), e); p.setXYZ(i, f(p.getX(i), 0.35), f(p.getY(i), 0.6), f(p.getZ(i), 0.45)); } g.computeVertexNormals(); return g; })();
export const VC = new MeshLambertMaterial({ vertexColors: true });
export function canvasTex(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; const t = new CanvasTexture(c); t.colorSpace = SRGBColorSpace; return { c, x: c.getContext('2d'), t }; }
function repeatTex(t, a) { t.wrapS = t.wrapT = RepeatWrapping; t.anisotropy = a || 4; t.needsUpdate = true; return t; }

/* ---------- Textures ---------- */
function speckle(g, w, h, n, cols, r0, r1, R) {
  for (let i = 0; i < n; i++) { g.fillStyle = cols[(R() * cols.length) | 0]; const r = r0 + R() * (r1 - r0); g.beginPath(); g.arc(R() * w, R() * h, r, 0, Math.PI * 2); g.fill(); }
}
// sol : terre sèche, herbe morte, gravats, fissures (12 m de côté)
export function texGround() {
  const T = canvasTex(1024, 1024), g = T.x, R = mulberry(11), S = 1024;
  g.fillStyle = '#4a3f30'; g.fillRect(0, 0, S, S);
  for (let pass = 0; pass < 3; pass++) speckle(g, S, S, 260, ['rgba(30,24,17,0.22)', 'rgba(96,82,60,0.2)', 'rgba(70,64,44,0.25)'], 20 + pass * 30, 60 + pass * 60, R);
  // herbe morte en touffes
  for (let i = 0; i < 2600; i++) {
    const x = R() * S, y = R() * S, l = 4 + R() * 10, a = -Math.PI / 2 + (R() - 0.5) * 1.2;
    g.strokeStyle = R() < 0.5 ? 'rgba(120,112,62,0.55)' : 'rgba(84,90,48,0.5)'; g.lineWidth = 1 + R();
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke();
  }
  // cailloux
  for (let i = 0; i < 1600; i++) { const v = 60 + R() * 70 | 0; g.fillStyle = `rgba(${v},${v - 6},${v - 14},0.8)`; const r = 1 + R() * 3; g.beginPath(); g.ellipse(R() * S, R() * S, r, r * 0.7, R() * 3, 0, Math.PI * 2); g.fill(); }
  // fissures
  g.strokeStyle = 'rgba(18,14,10,0.45)';
  for (let i = 0; i < 40; i++) { let x = R() * S, y = R() * S; g.lineWidth = 1 + R() * 1.5; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 8; k++) { x += (R() - 0.5) * 50; y += (R() - 0.5) * 50; g.lineTo(x, y); } g.stroke(); }
  return repeatTex(T.t, 8);
}
// asphalte : 4,4 m de large, 8 m de long ; ligne centrale usée, nids-de-poule
export function texAsphalt() {
  const T = canvasTex(256, 512), g = T.x, R = mulberry(23);
  g.fillStyle = '#2c2d31'; g.fillRect(0, 0, 256, 512);
  speckle(g, 256, 512, 2600, ['rgba(70,72,78,0.5)', 'rgba(14,14,16,0.5)', 'rgba(95,95,100,0.35)'], 0.5, 1.8, R);
  speckle(g, 256, 512, 30, ['rgba(16,16,18,0.35)', 'rgba(60,58,56,0.25)'], 12, 40, R);
  // ligne centrale en tirets et bords
  for (let k = 0; k < 2; k++) { g.fillStyle = `rgba(214,200,150,${0.55 + R() * 0.2})`; g.fillRect(124, 40 + k * 256, 8, 128); }
  g.fillStyle = 'rgba(214,200,150,0.35)'; g.fillRect(10, 0, 5, 512); g.fillRect(241, 0, 5, 512);
  // usure de la peinture
  speckle(g, 256, 512, 300, ['rgba(44,45,49,0.9)'], 1, 3, R);
  // nids-de-poule et fissures
  for (let i = 0; i < 3; i++) { const x = 30 + R() * 190, y = R() * 512; g.fillStyle = 'rgba(12,12,13,0.85)'; g.beginPath(); g.ellipse(x, y, 10 + R() * 14, 7 + R() * 9, R() * 3, 0, Math.PI * 2); g.fill(); g.fillStyle = 'rgba(70,80,96,0.35)'; g.beginPath(); g.ellipse(x - 2, y - 2, 6, 4, 0, 0, Math.PI * 2); g.fill(); }
  g.strokeStyle = 'rgba(10,10,12,0.6)'; g.lineWidth = 1.2;
  for (let i = 0; i < 14; i++) { let x = R() * 256, y = R() * 512; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 6; k++) { x += (R() - 0.5) * 30; y += (R() - 0.5) * 30; g.lineTo(x, y); } g.stroke(); }
  return repeatTex(T.t, 8);
}
// béton banché : planches, coulures, impacts, inscription au pochoir
export function texConcrete(stencil, floor) {
  const T = canvasTex(512, 512), g = T.x, R = mulberry(5);
  g.fillStyle = '#8b8a83'; g.fillRect(0, 0, 512, 512);
  speckle(g, 512, 512, 3000, ['rgba(60,60,58,0.25)', 'rgba(170,168,160,0.2)'], 0.5, 2, R);
  for (let y = 0; y < 512; y += 64) { g.fillStyle = 'rgba(40,40,38,0.18)'; g.fillRect(0, y, 512, 2); for (let x = 0; x < 512; x += 128) { g.fillStyle = `rgba(${R() < 0.5 ? '60,60,56' : '150,148,140'},0.08)`; g.fillRect(x + (y / 64 % 2) * 64, y, 128, 64); } }
  if (floor) { g.strokeStyle = 'rgba(40,40,38,0.35)'; g.lineWidth = 2; for (let k = 0; k <= 512; k += 128) { g.beginPath(); g.moveTo(k, 0); g.lineTo(k, 512); g.stroke(); g.beginPath(); g.moveTo(0, k); g.lineTo(512, k); g.stroke(); } speckle(g, 512, 512, 60, ['rgba(50,46,40,0.07)', 'rgba(200,196,186,0.06)'], 6, 26, R); return repeatTex(T.t, 4); }
  for (let i = 0; i < 30; i++) { const x = R() * 512, w = 4 + R() * 12, gr = g.createLinearGradient(0, 0, 0, 512); gr.addColorStop(0, 'rgba(40,36,30,0.35)'); gr.addColorStop(1, 'rgba(40,36,30,0)'); g.fillStyle = gr; g.fillRect(x, R() * 100, w, 200 + R() * 300); }
  for (let i = 0; i < 26; i++) { const x = R() * 512, y = R() * 512, r = 2 + R() * 5; g.fillStyle = 'rgba(30,30,28,0.8)'; g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill(); g.strokeStyle = 'rgba(190,188,180,0.5)'; g.lineWidth = 1; g.beginPath(); g.arc(x, y, r + 2, 0, Math.PI * 2); g.stroke(); }
  if (stencil) { g.save(); g.globalAlpha = 0.55; g.fillStyle = '#d6c070'; g.font = '700 64px Impact, Arial Black, sans-serif'; g.textAlign = 'center'; g.fillText(stencil, 256, 300); g.restore(); }
  return repeatTex(T.t, 4);
}
// façades : 12 m × 6 m, deux étages, six fenêtres par étage (vitre, brisée, murée, éclairée)
export function texFacade() {
  const T = canvasTex(1024, 512), E = canvasTex(1024, 512), g = T.x, e = E.x, R = mulberry(41);
  g.fillStyle = '#7c776c'; g.fillRect(0, 0, 1024, 512);
  speckle(g, 1024, 512, 5000, ['rgba(50,48,44,0.25)', 'rgba(160,154,140,0.2)'], 0.5, 2.2, R);
  e.fillStyle = '#000'; e.fillRect(0, 0, 1024, 512);
  for (let f = 0; f < 2; f++) {
    const y0 = f * 256; g.fillStyle = 'rgba(40,38,34,0.35)'; g.fillRect(0, y0 + 248, 1024, 8);
    for (let k = 0; k < 6; k++) {
      const x = k * 170 + 42, y = y0 + 50, w = 86, h = 130, t = R();
      g.fillStyle = '#4a463e'; g.fillRect(x - 6, y - 6, w + 12, h + 16);   // encadrement
      if (t < 0.18) {   // éclairée
        const gr = g.createLinearGradient(0, y, 0, y + h); gr.addColorStop(0, '#d8a860'); gr.addColorStop(1, '#8a5a2a'); g.fillStyle = gr; g.fillRect(x, y, w, h);
        g.fillStyle = 'rgba(40,24,10,0.6)'; g.fillRect(x + w / 2 - 2, y, 4, h); g.fillRect(x, y + h / 2 - 2, w, 4);
        const ge = e.createLinearGradient(0, y, 0, y + h); ge.addColorStop(0, '#ffcf80'); ge.addColorStop(1, '#a06a30'); e.fillStyle = ge; e.fillRect(x, y, w, h);
        e.fillStyle = '#000'; e.fillRect(x + w / 2 - 2, y, 4, h); e.fillRect(x, y + h / 2 - 2, w, 4);
      } else if (t < 0.45) {   // brisée
        g.fillStyle = '#0d0e10'; g.fillRect(x, y, w, h);
        g.fillStyle = 'rgba(120,140,160,0.45)';
        for (let s = 0; s < 4; s++) { g.beginPath(); const cx = x + R() * w, cy = y + (s % 2 ? h : 0); g.moveTo(cx - 14, cy); g.lineTo(cx + 14, cy); g.lineTo(cx + (R() - 0.5) * 20, y + h / 2 + (R() - 0.5) * 40); g.fill(); }
      } else if (t < 0.62) {   // murée de planches
        for (let p = 0; p < 6; p++) { g.fillStyle = ['#6a5034', '#5a4430', '#755a3a'][p % 3]; g.fillRect(x - 4, y + p * 22, w + 8, 18); g.fillStyle = 'rgba(20,14,8,0.6)'; g.fillRect(x + 4, y + p * 22 + 7, 3, 3); g.fillRect(x + w - 8, y + p * 22 + 7, 3, 3); }
      } else {   // vitre sale
        const gr = g.createLinearGradient(x, y, x + w, y + h); gr.addColorStop(0, '#2a3440'); gr.addColorStop(0.5, '#3e4a56'); gr.addColorStop(1, '#1a2028'); g.fillStyle = gr; g.fillRect(x, y, w, h);
        g.fillStyle = 'rgba(20,20,22,0.8)'; g.fillRect(x + w / 2 - 2, y, 4, h); g.fillRect(x, y + h / 2 - 2, w, 4);
      }
      // coulures sous la fenêtre
      const gr2 = g.createLinearGradient(0, y + h, 0, y + h + 90); gr2.addColorStop(0, 'rgba(30,26,22,0.4)'); gr2.addColorStop(1, 'rgba(30,26,22,0)'); g.fillStyle = gr2; g.fillRect(x + 8, y + h + 10, w - 16, 90);
    }
  }
  // traces noires d'incendie
  for (let i = 0; i < 5; i++) { const x = R() * 1024, gr = g.createRadialGradient(x, 0, 0, x, 0, 200); gr.addColorStop(0, 'rgba(10,8,6,0.55)'); gr.addColorStop(1, 'rgba(10,8,6,0)'); g.fillStyle = gr; g.fillRect(x - 200, 0, 400, 260); }
  return { map: repeatTex(T.t, 8), emit: repeatTex(E.t, 8) };
}
// toile de jute des sacs de sable
export function texBurlap() {
  const T = canvasTex(128, 128), g = T.x, R = mulberry(3);
  g.fillStyle = '#8c7d58'; g.fillRect(0, 0, 128, 128);
  for (let i = 0; i < 128; i += 4) { g.fillStyle = 'rgba(80,64,36,0.35)'; g.fillRect(i, 0, 2, 128); g.fillStyle = 'rgba(190,170,120,0.25)'; g.fillRect(0, i, 128, 2); }
  speckle(g, 128, 128, 200, ['rgba(60,48,30,0.3)', 'rgba(200,180,130,0.2)'], 1, 5, R);
  return repeatTex(T.t, 2);
}
// bois de caisse militaire
export function texWood() {
  const T = canvasTex(256, 256), g = T.x, R = mulberry(9);
  g.fillStyle = '#5a5a34'; g.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 256; y += 64) { g.fillStyle = 'rgba(20,20,10,0.5)'; g.fillRect(0, y, 256, 3); for (let k = 0; k < 30; k++) { g.strokeStyle = 'rgba(40,40,20,0.25)'; g.lineWidth = 1; g.beginPath(); const yy = y + 4 + R() * 58; g.moveTo(0, yy); g.bezierCurveTo(80, yy + (R() - 0.5) * 6, 170, yy + (R() - 0.5) * 6, 256, yy); g.stroke(); } }
  g.fillStyle = 'rgba(220,210,170,0.6)'; g.font = '700 30px monospace'; g.fillText('7.62 MM', 60, 150);
  return repeatTex(T.t, 2);
}
function radial(size, stops) { const T = canvasTex(size, size), g = T.x, gr = g.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2); stops.forEach(([k, c]) => gr.addColorStop(k, c)); g.fillStyle = gr; g.fillRect(0, 0, size, size); T.t.needsUpdate = true; return T.t; }
export const texGlow = () => radial(128, [[0, 'rgba(255,230,190,1)'], [0.3, 'rgba(255,200,130,0.5)'], [1, 'rgba(255,170,90,0)']]);
export const texSmoke = () => {
  const T = canvasTex(128, 128), g = T.x, R = mulberry(17);
  for (let i = 0; i < 14; i++) { const x = 34 + R() * 60, y = 34 + R() * 60, r = 22 + R() * 30, gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, 'rgba(70,68,66,0.35)'); gr.addColorStop(1, 'rgba(70,68,66,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); }
  T.t.needsUpdate = true; return T.t;
};
export const texFlame = () => {
  const T = canvasTex(64, 128), g = T.x, gr = g.createRadialGradient(32, 96, 2, 32, 80, 60);
  gr.addColorStop(0, 'rgba(255,250,210,1)'); gr.addColorStop(0.25, 'rgba(255,190,80,0.95)'); gr.addColorStop(0.6, 'rgba(230,90,20,0.6)'); gr.addColorStop(1, 'rgba(120,20,0,0)');
  g.fillStyle = gr; g.beginPath(); g.moveTo(32, 2); g.bezierCurveTo(62, 60, 60, 120, 32, 126); g.bezierCurveTo(4, 120, 2, 60, 32, 2); g.fill();
  T.t.needsUpdate = true; return T.t;
};
export const texMuzzle = () => {
  const T = canvasTex(128, 128), g = T.x;
  g.translate(64, 64);
  for (let k = 0; k < 6; k++) { g.rotate(Math.PI / 3); const gr = g.createLinearGradient(0, 0, 60, 0); gr.addColorStop(0, 'rgba(255,245,200,1)'); gr.addColorStop(1, 'rgba(255,150,40,0)'); g.fillStyle = gr; g.beginPath(); g.moveTo(0, -6); g.lineTo(62, 0); g.lineTo(0, 6); g.fill(); }
  const gr = g.createRadialGradient(0, 0, 0, 0, 0, 34); gr.addColorStop(0, 'rgba(255,255,230,1)'); gr.addColorStop(0.4, 'rgba(255,200,90,0.8)'); gr.addColorStop(1, 'rgba(255,140,40,0)');
  g.fillStyle = gr; g.beginPath(); g.arc(0, 0, 34, 0, Math.PI * 2); g.fill();
  T.t.needsUpdate = true; return T.t;
};
export const texBlood = () => {
  const T = canvasTex(128, 128), g = T.x, R = mulberry(31);
  for (let i = 0; i < 9; i++) { const x = 64 + (R() - 0.5) * 60, y = 64 + (R() - 0.5) * 60, r = 8 + R() * 26; g.fillStyle = `rgba(${70 + R() * 30 | 0},8,6,0.85)`; g.beginPath(); g.ellipse(x, y, r, r * (0.6 + R() * 0.4), R() * 3, 0, Math.PI * 2); g.fill(); }
  for (let i = 0; i < 20; i++) { g.fillStyle = 'rgba(80,8,6,0.8)'; g.beginPath(); g.arc(R() * 128, R() * 128, 1 + R() * 3, 0, Math.PI * 2); g.fill(); }
  T.t.needsUpdate = true; return T.t;
};
const texMist = () => {
  const T = canvasTex(256, 256), g = T.x, R = mulberry(51);
  for (let i = 0; i < 40; i++) { const x = R() * 256, y = R() * 256, r = 30 + R() * 70, gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, 'rgba(170,185,210,0.22)'); gr.addColorStop(1, 'rgba(170,185,210,0)'); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); }
  return repeatTex(T.t, 1);
};

/* ---------- Monde : ciel, sol, routes, ville en ruine, épaves, feux ---------- */
export function buildWorld(scene, PATHS, pathPos, ROOF, BR) {
  const W = { fires: [], smokes: [] };
  const R = mulberry(77);
  // ciel : dégradé, lueur d'incendie à l'horizon nord-est
  const sky = new SphereGeometry(200, 32, 16), pos = sky.attributes.position, cols = new Float32Array(pos.count * 3);
  const top = new Color(0x15234a), hor = new Color(0x4d5874), fire = new Color(0x8a4a2a);
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i), k = clamp(y / 200, 0, 1);
    const c = hor.clone().lerp(top, Math.pow(k, 0.55));
    const az = Math.atan2(z, x), glow = Math.max(0, Math.cos(az + 0.9)) * Math.max(0, 1 - k * 5);
    c.lerp(fire, glow * 0.7);
    cols[i * 3] = c.r; cols[i * 3 + 1] = c.g; cols[i * 3 + 2] = c.b;
  }
  sky.setAttribute('color', new BufferAttribute(cols, 3));
  W.sky = new Mesh(sky, new MeshBasicMaterial({ vertexColors: true, side: BackSide, fog: false, depthWrite: false }));
  W.sky.renderOrder = -10; scene.add(W.sky);
  const sp = new Float32Array(900 * 3);
  for (let i = 0; i < 900; i++) { const a = R() * Math.PI * 2, e = 0.12 + R() * 1.35, r = 190; sp[i * 3] = Math.cos(a) * Math.cos(e) * r; sp[i * 3 + 1] = Math.sin(e) * r; sp[i * 3 + 2] = Math.sin(a) * Math.cos(e) * r; }
  const sg = new BufferGeometry(); sg.setAttribute('position', new BufferAttribute(sp, 3));
  W.stars = new Points(sg, new PointsMaterial({ color: 0xffffff, size: 1.3, sizeAttenuation: false, fog: false, transparent: true, opacity: 0.8 }));
  scene.add(W.stars);
  // lune et son halo
  const moon = new Group(); moon.position.set(-90, 95, -110); moon.lookAt(0, 0, 0);
  const halo = new Mesh(PLANE, new MeshBasicMaterial({ map: radial(128, [[0, 'rgba(210,225,255,0.55)'], [0.25, 'rgba(160,180,230,0.18)'], [1, 'rgba(120,140,200,0)']]), transparent: true, blending: AdditiveBlending, depthWrite: false, fog: false }));
  halo.scale.setScalar(70); moon.add(halo);
  const disc = new Mesh(new CircleGeometry(5.5, 32), new MeshBasicMaterial({ color: 0xe8ecf4, fog: false, transparent: true }));
  disc.position.z = 0.5; moon.add(disc);
  scene.add(moon); W.moon = moon; W.moonParts = [halo.material, disc.material];
  // sol
  const ground = new Mesh(new PlaneGeometry(240, 240), new MeshLambertMaterial({ map: texGround() }));
  ground.material.map.repeat.set(20, 20); ground.rotation.x = -Math.PI / 2; scene.add(ground);
  // routes : asphalte texturé, bordures de trottoir
  const asph = texAsphalt(), roads = [], curbs = [];
  for (const k in PATHS) for (const q of PATHS[k].seg) {
    const L = q.l + 4.4, mx = q.x0 + q.dx * q.l / 2, mz = q.z0 + q.dz * q.l / 2, a = Math.atan2(q.dx, q.dz);
    for (const s of [-1, 1]) curbs.push(part(BOX, 0x77756d, M(mx + Math.cos(a) * 2.35 * s, 0.07, mz - Math.sin(a) * 2.35 * s, 0, a, 0, 0.3, 0.14, L)));
  }
  // le plan est dans XY : on le couche, puis on l'oriente le long de la route
  for (const k in PATHS) for (const q of PATHS[k].seg) {
    const L = q.l + 4.4, mx = q.x0 + q.dx * q.l / 2, mz = q.z0 + q.dz * q.l / 2, a = Math.atan2(q.dx, q.dz);
    const m = new Matrix4().makeTranslation(mx, 0.012, mz).multiply(new Matrix4().makeRotationY(a)).multiply(new Matrix4().makeRotationX(-Math.PI / 2)).multiply(new Matrix4().makeScale(4.4, L, 1));
    roads.push(part(PLANE, 0xffffff, m, [1, L / 8]));
  }
  scene.add(new Mesh(merge(roads), new MeshLambertMaterial({ map: asph, vertexColors: true })));
  scene.add(new Mesh(merge(curbs), VC));
  // dalle du bastion
  const slab = new Mesh(new PlaneGeometry(11, 11), new MeshLambertMaterial({ map: texConcrete(null, true) }));
  slab.material.map.repeat.set(3, 3);
  slab.rotation.x = -Math.PI / 2; slab.position.y = 0.02; scene.add(slab);
  // ville en ruine : façades texturées, toits, gravats
  const fac = texFacade();
  W.facadeMat = new MeshLambertMaterial({ map: fac.map, emissiveMap: fac.emit, emissive: new Color(0xffc070), emissiveIntensity: 0, vertexColors: true });
  const walls = [], roofs = [], misc = [];
  const roofTex = texConcrete(); roofTex.repeat.set(1, 1);
  const nearPath = (x, z, m) => { for (const k in PATHS) for (const q of PATHS[k].seg) { const u = clamp((x - q.x0) * q.dx + (z - q.z0) * q.dz, 0, q.l); if (Math.hypot(q.x0 + q.dx * u - x, q.z0 + q.dz * u - z) < m) return true; } return Math.hypot(x, z) < 14; };
  const tints = [0xffffff, 0xe6ddd0, 0xd8d0c4, 0xf0e2cc, 0xc8c4bc, 0xe0d4c0];
  let placed = 0;
  for (let i = 0; i < 160 && placed < 46; i++) {
    const a = R() * Math.PI * 2, d = 17 + R() * 62, x = Math.cos(a) * d, z = Math.sin(a) * d;
    const w = 5 + R() * 8, dd = 5 + R() * 8;
    if (nearPath(x, z, 3.6 + Math.max(w, dd) / 2)) continue;
    placed++;
    const floors = d > 42 ? 2 + (R() * 3 | 0) : 1 + (R() * 2 | 0), h = floors * 3 + (R() < 0.3 ? 0.6 : 0);
    const ry = (R() - 0.5) * 0.5, tint = tints[(R() * tints.length) | 0], u0 = R();
    const base = new Matrix4().makeTranslation(x, 0, z).multiply(new Matrix4().makeRotationY(ry));
    const wall = (wx, wz, rot, width) => {
      const m = base.clone().multiply(new Matrix4().makeTranslation(wx, h / 2, wz)).multiply(new Matrix4().makeRotationY(rot)).multiply(new Matrix4().makeScale(width, h, 1));
      walls.push(part(PLANE, tint, m, [width / 12, h / 6, u0, 0]));
    };
    wall(0, dd / 2, 0, w); wall(0, -dd / 2, Math.PI, w); wall(w / 2, 0, Math.PI / 2, dd); wall(-w / 2, 0, -Math.PI / 2, dd);
    const rm = base.clone().multiply(new Matrix4().makeTranslation(0, h, 0)).multiply(new Matrix4().makeRotationX(-Math.PI / 2)).multiply(new Matrix4().makeScale(w, dd, 1));
    roofs.push(part(PLANE, 0x9a968c, rm, [w / 6, dd / 6]));
    // corniche, débris sur le toit, pans de mur effondrés
    misc.push(part(BOX, 0x5c5850, base.clone().multiply(M(0, h + 0.15, 0, 0, 0, 0, w + 0.3, 0.3, dd + 0.3))));
    if (R() < 0.6) for (let k = 0; k < 3; k++) misc.push(part(BOX, [0x4a4640, 0x6a645a][k % 2], base.clone().multiply(M((R() - 0.5) * w * 0.7, h + 0.4 + R() * 0.6, (R() - 0.5) * dd * 0.7, R(), R() * 3, R(), 0.6 + R() * 1.4, 0.4 + R() * 0.8, 0.6 + R() * 1.2))));
    if (R() < 0.35) misc.push(part(BOX, 0x3a3733, base.clone().multiply(M(w / 2 + 0.8, 0.5, (R() - 0.5) * dd, 0.3, R(), 0.4, 1.8, 1, 2.4))));
    // poteaux, enseigne
    if (R() < 0.25) { misc.push(part(BOX, 0x8a2a20, base.clone().multiply(M(0, 3.2, dd / 2 + 0.12, 0, 0, 0, w * 0.5, 0.7, 0.08)))); }
  }
  scene.add(new Mesh(merge(walls), W.facadeMat));
  scene.add(new Mesh(merge(roofs), new MeshLambertMaterial({ map: roofTex, vertexColors: true })));
  // épaves de voitures, barils, gravats le long des routes
  for (let i = 0; i < 12; i++) {
    const k = ['N', 'S', 'E'][i % 3], P = PATHS[k], s = 5 + R() * (P.len - 12), o = { x: 0, z: 0, rot: 0 };
    pathPos(P, s, (R() < 0.5 ? -1 : 1) * (3.4 + R() * 1.6), o);
    const c = [0x6a3a22, 0x3f5a5f, 0x5a5a52, 0x6b6b3a, 0x2a3442][i % 5], ry = o.rot + 0.4 + R() * 0.8, burned = R() < 0.4;
    const cb = new Matrix4().makeTranslation(o.x, 0, o.z).multiply(new Matrix4().makeRotationY(ry)).multiply(new Matrix4().makeRotationZ((R() - 0.5) * 0.15));
    const body = burned ? 0x2a2622 : c;
    misc.push(part(BOX, body, cb.clone().multiply(M(0, 0.55, 0, 0, 0, 0, 1.8, 0.6, 4.2))));
    misc.push(part(BOX, body, cb.clone().multiply(M(0, 1.05, -0.2, 0, 0, 0, 1.6, 0.5, 2.1))));
    misc.push(part(BOX, 0x111317, cb.clone().multiply(M(0, 1.06, -0.2, 0, 0, 0, 1.62, 0.36, 1.9))));
    for (const [wx, wz] of [[-0.9, 1.3], [0.9, 1.3], [-0.9, -1.3], [0.9, -1.3]]) misc.push(part(CYL, 0x141414, cb.clone().multiply(M(wx, 0.32, wz, 0, 0, Math.PI / 2, 0.62, 0.22, 0.62))));
    if (!burned) misc.push(part(BOX, 0xd8c890, cb.clone().multiply(M(0, 0.6, 2.11, 0, 0, 0, 1.2, 0.12, 0.02))));
    if (burned && W.fires.length < 3) W.fires.push({ x: o.x, z: o.z, y: 1.2 });
  }
  for (let i = 0; i < 90; i++) {
    const a = R() * Math.PI * 2, d = 6 + R() * 40, x = Math.cos(a) * d, z = Math.sin(a) * d;
    if (Math.hypot(x, z) < 5.5) continue;
    const s = 0.15 + R() * 0.5;
    misc.push(part(BOX, [0x5a544a, 0x6a6052, 0x3e3a34, 0x7a3a2a][i % 4], M(x, s * 0.3, z, R(), R() * 3, R(), s * 1.6, s * 0.7, s)));
  }
  for (let i = 0; i < 10; i++) {
    const a = R() * Math.PI * 2, d = 7 + R() * 18, x = Math.cos(a) * d, z = Math.sin(a) * d;
    if (Math.hypot(x, z) < 6) continue;
    misc.push(part(CYL, [0x3a4a2a, 0x6a2a1e, 0x2a3a4a][i % 3], M(x, 0.45, z, 0, R() * 3, 0, 0.6, 0.9, 0.6)));
    misc.push(part(CYL, 0x1a1a1a, M(x, 0.75, z, 0, 0, 0, 0.62, 0.05, 0.62)));
    if (i < 2 && W.fires.length < 4) W.fires.push({ x, z, y: 1.0, small: true });
  }
  scene.add(new Mesh(merge(misc), VC));
  // feux : flammes en panneaux croisés, braises, une lumière vacillante sur le plus grand
  const flameMat = new MeshBasicMaterial({ map: texFlame(), transparent: true, blending: AdditiveBlending, depthWrite: false, side: DoubleSide, fog: false });
  for (const f of W.fires) {
    const grp = new Group(); grp.position.set(f.x, f.y - 0.6, f.z);
    f.planes = [];
    for (let k = 0; k < 3; k++) { const p = new Mesh(PLANE, flameMat); p.rotation.y = k * Math.PI / 3; p.position.y = 0.6; p.scale.set(f.small ? 0.8 : 1.6, f.small ? 1.3 : 2.4, 1); grp.add(p); f.planes.push(p); }
    scene.add(grp); f.grp = grp; f.ph = R() * 10;
  }
  W.fireLight = new PointLight(0xff8a3a, 0, 0, 2);
  if (W.fires[0]) W.fireLight.position.set(W.fires[0].x, 2, W.fires[0].z);
  scene.add(W.fireLight);
  // fumée : panneaux orientés vers la caméra, réutilisés
  const smokeMat = texSmoke();
  W.smokeTex = smokeMat;
  // brume au ras du sol, la nuit
  const mt = texMist(); mt.repeat.set(6, 6);
  W.mist = new Mesh(new PlaneGeometry(160, 160), new MeshBasicMaterial({ map: mt, transparent: true, depthWrite: false, opacity: 0, fog: true }));
  W.mist.rotation.x = -Math.PI / 2; W.mist.position.y = 0.6; scene.add(W.mist);
  return W;
}

/* ---------- Bastion : béton texturé, sacs de sable arrondis, caisses ---------- */
export function buildBastion(scene, ROOF, BR) {
  const conc = new MeshLambertMaterial({ map: texConcrete('BASTION'), vertexColors: true });
  conc.map.repeat.set(1, 0.5);
  const walls = [];
  const wall = (x, z, rot) => { const m = new Matrix4().makeTranslation(x, ROOF / 2, z).multiply(new Matrix4().makeRotationY(rot)).multiply(new Matrix4().makeScale(BR * 2, ROOF, 1)); walls.push(part(PLANE, 0xffffff, m, [1, 1])); };
  wall(0, BR, 0); wall(0, -BR, Math.PI); wall(BR, 0, Math.PI / 2); wall(-BR, 0, -Math.PI / 2);
  scene.add(new Mesh(merge(walls), conc));
  const top = new Mesh(new PlaneGeometry(BR * 2, BR * 2), new MeshLambertMaterial({ map: texConcrete(null, true) }));
  top.material.map.repeat.set(2, 2);
  top.rotation.x = -Math.PI / 2; top.position.y = ROOF; scene.add(top);
  const b = [];
  // meurtrières et rebord
  for (let s = -1; s <= 1; s += 2) {
    b.push(part(BOX, 0x0e0e0e, M(0, 1.6, s * (BR + 0.02), 0, 0, 0, 3, 0.25, 0.04)));
    b.push(part(BOX, 0x0e0e0e, M(s * (BR + 0.02), 1.6, 0, 0, 0, 0, 0.04, 0.25, 3)));
    b.push(part(BOX, 0x6a6a64, M(0, ROOF - 0.04, s * BR, 0, 0, 0, BR * 2 + 0.2, 0.12, 0.2)));
    b.push(part(BOX, 0x6a6a64, M(s * BR, ROOF - 0.04, 0, 0, 0, 0, 0.2, 0.12, BR * 2 + 0.2)));
  }
  // caisses de munitions, jerricans, radio, sacs empilés sur le toit
  const crates = [], wood = new MeshLambertMaterial({ map: texWood(), vertexColors: true });
  for (const [x, z, r, h] of [[-2.6, 2.5, 0.2, 0], [-2.0, 2.65, -0.1, 0], [-2.35, 2.55, 0.05, 0.42]]) crates.push(part(BOX, 0xffffff, M(x, ROOF + 0.21 + h, z, 0, r, 0, 0.6, 0.42, 0.38)));
  scene.add(new Mesh(merge(crates), wood));
  b.push(part(BOX, 0x4a5a2a, M(2.6, ROOF + 0.25, -2.6, 0, 0.3, 0, 0.2, 0.5, 0.36)));
  b.push(part(BOX, 0x8a2a1e, M(2.35, ROOF + 0.25, -2.7, 0, 0.1, 0, 0.2, 0.5, 0.36)));
  b.push(part(BOX, 0x2e3424, M(-2.7, ROOF + 0.18, -2.4, 0, 0.4, 0, 0.45, 0.36, 0.3)));
  b.push(part(CYL, 0x1a1a1a, M(-2.8, ROOF + 0.8, -2.45, 0, 0, 0, 0.015, 1.0, 0.015)));
  b.push(part(CYL, 0x2a2b2d, M(BR - 0.5, ROOF + 1.3, BR - 0.5, 0, 0, 0, 0.08, 2.6, 0.08)));
  b.push(part(BOX, 0x2a2b2d, M(BR - 0.5, ROOF + 2.6, BR - 0.5, 0, 0, 0, 0.4, 0.15, 0.3)));
  scene.add(new Mesh(merge(b), VC));
  // sacs de sable : coussins arrondis, toile de jute
  const bags = [], tints = [0xffffff, 0xe8e0cc, 0xd8ccb0, 0xf2e8d4];
  const bag = (x, y, z, ry, i) => bags.push(part(SAND, tints[i % 4], M(x, y, z, 0, ry, (i % 3 - 1) * 0.04, 0.27, 0.12, 0.17), [2, 1]));
  let i = 0;
  for (let row = 0; row < 2; row++) for (let k = -6; k <= 6; k++) {
    const u = k * 0.55 + (row % 2) * 0.27, y = ROOF + 0.12 + row * 0.22;
    if (Math.abs(u) > BR - 0.2) continue;
    bag(u, y, -BR + 0.25, 0, i++); bag(u, y, BR - 0.25, 0, i++); bag(-BR + 0.25, y, u, Math.PI / 2, i++); bag(BR - 0.25, y, u, Math.PI / 2, i++);
  }
  const burlap = new MeshLambertMaterial({ map: texBurlap(), vertexColors: true });
  scene.add(new Mesh(merge(bags), burlap));
  const bulb = new Mesh(new BoxGeometry(0.3, 0.06, 0.2), new MeshBasicMaterial({ color: 0xffe2a8 }));
  bulb.position.set(BR - 0.5, ROOF + 2.52, BR - 0.5); scene.add(bulb);
  return { burlap, wood };
}
// anneau de sacs pour les tours
export function bagRing(radius, rows, burlap) {
  const bags = [], tints = [0xffffff, 0xe8e0cc, 0xd8ccb0, 0xf2e8d4];
  let i = 0;
  for (let row = 0; row < rows; row++) {
    const n = Math.round(radius * 2 * Math.PI / 0.5);
    for (let k = 0; k < n; k++) { const a = (k + row * 0.5) / n * Math.PI * 2; bags.push(part(SAND, tints[i++ % 4], M(Math.cos(a) * radius, 0.12 + row * 0.22, Math.sin(a) * radius, 0, -a + Math.PI / 2, 0, 0.27, 0.12, 0.17), [2, 1])); }
  }
  return new Mesh(merge(bags), burlap);
}

/* ---------- Zombies : silhouettes plus riches, variantes de vêtements ---------- */
// palettes : peau, vêtement haut, bas, détail
export const ZVAR = {
  walker: [
    { skin: 0x6a7658, top: 0xb8b4a4, bot: 0x2b2c30, extra: 'tie' },      // chemise de bureau
    { skin: 0x707a74, top: 0x4a5058, bot: 0x3a3a44, extra: 'hood' },     // sweat à capuche
    { skin: 0x8a8c70, top: 0x8eaab8, bot: 0x8eaab8, extra: 'gown' },     // blouse d'hôpital
  ],
  runner: [
    { skin: 0x8f9670, top: 0x9a2a24, bot: 0x22242a, extra: 'num' },      // maillot de sport
    { skin: 0x76826a, top: 0x6a6a5a, bot: 0x3a4a5a, extra: '' },         // débardeur
  ],
  brute: [{ skin: 0x8a4a36, top: 0x3a4a6a, bot: 0x3a4a6a, extra: 'overall' }],
  boss: [{ skin: 0x5a3560, top: 0x2a1a2e, bot: 0x1e1420, extra: 'spikes' }],
};
export function zombieGeo(kind, V) {
  const wide = kind === 'brute' ? 1.35 : kind === 'boss' ? 1.5 : 1, B = 0x5a0e0a, dark = 0x1a0c0a;
  const body = [
    // bassin, ventre, poitrine voûtée
    part(BOX, V.bot, M(0, 0.9, 0, 0, 0, 0, 0.4 * wide, 0.18, 0.24 * wide)),
    part(BOX, V.top, M(0, 1.06, 0.01, 0.08, 0, 0, 0.4 * wide, 0.24, 0.24 * wide)),
    part(BOX, V.top, M(0, 1.3, -0.03, -0.18, 0, 0, 0.46 * wide, 0.3, 0.27 * wide)),
    // épaules
    part(BOX, V.top, M(-0.25 * wide, 1.4, -0.04, 0, 0, 0.3, 0.14, 0.12, 0.2)),
    part(BOX, V.top, M(0.25 * wide, 1.4, -0.04, 0, 0, -0.3, 0.14, 0.12, 0.2)),
    // cou, tête, mâchoire ouverte, orbites, cheveux épars
    part(BOX, V.skin, M(0, 1.5, -0.06, 0, 0, 0, 0.11, 0.1, 0.11)),
    part(BOX, V.skin, M(0, 1.63, -0.09, 0.15, 0, 0.08, 0.23, 0.22, 0.24)),
    part(BOX, V.skin, M(0, 1.5, -0.17, 0.45, 0, 0, 0.17, 0.06, 0.12)),
    part(BOX, dark, M(0, 1.54, -0.2, 0.2, 0, 0, 0.13, 0.05, 0.03)),
    part(BOX, 0xd8d0b0, M(0, 1.565, -0.212, 0.2, 0, 0, 0.11, 0.015, 0.012)),
    part(BOX, 0xd8d0b0, M(0, 1.52, -0.2, 0.45, 0, 0, 0.1, 0.015, 0.012)),
    part(BOX, B, M(0.04, 1.49, -0.22, 0.4, 0, 0, 0.06, 0.05, 0.02)),
    part(BOX, 0x4a5240, M(-0.08, 1.7, -0.2, 0, 0, 0.3, 0.06, 0.06, 0.012)),
    part(BOX, dark, M(-0.055, 1.66, -0.21, 0, 0, 0, 0.07, 0.05, 0.02)),
    part(BOX, dark, M(0.055, 1.66, -0.21, 0, 0, 0, 0.07, 0.05, 0.02)),
    part(BOX, 0x2a2420, M(0.03, 1.76, -0.07, 0.1, 0, 0.1, 0.18, 0.04, 0.16)),
    // bras tendus : épaule, avant-bras, main, doigts
    part(BOX, V.top, M(-0.29 * wide, 1.34, -0.2, -1.25, 0, 0, 0.1, 0.3, 0.1)),
    part(BOX, V.top, M(0.29 * wide, 1.34, -0.2, -1.35, 0, 0.05, 0.1, 0.3, 0.1)),
    part(BOX, V.skin, M(-0.3 * wide, 1.3, -0.47, -1.5, 0, 0, 0.085, 0.28, 0.085)),
    part(BOX, V.skin, M(0.3 * wide, 1.28, -0.47, -1.6, 0, 0, 0.085, 0.28, 0.085)),
    part(BOX, V.skin, M(-0.3 * wide, 1.29, -0.64, 0.2, 0, 0, 0.09, 0.05, 0.1)),
    part(BOX, V.skin, M(0.3 * wide, 1.27, -0.64, 0.25, 0, 0, 0.09, 0.05, 0.1)),
    part(BOX, V.skin, M(-0.3 * wide, 1.26, -0.71, 0.6, 0, 0, 0.08, 0.02, 0.07)),
    part(BOX, V.skin, M(0.3 * wide, 1.24, -0.71, 0.6, 0, 0, 0.08, 0.02, 0.07)),
    // déchirures et sang
    part(BOX, V.skin, M(0.1, 1.06, -0.13, 0, 0, 0, 0.12, 0.1, 0.02)),
    part(BOX, B, M(-0.08, 1.28, -0.18, 0, 0, 0.3, 0.14, 0.12, 0.02)),
    part(BOX, B, M(0.02, 1.49, -0.15, 0, 0, 0, 0.12, 0.08, 0.02)),
    part(BOX, B, M(0.12, 0.98, -0.13, 0, 0, 0, 0.08, 0.14, 0.02)),
  ];
  if (V.extra === 'tie') body.push(part(BOX, 0x6a1a1a, M(0, 1.3, -0.18, -0.15, 0, 0.05, 0.05, 0.28, 0.02)));
  if (V.extra === 'hood') body.push(part(BOX, V.top, M(0, 1.6, 0.05, 0.3, 0, 0, 0.3, 0.2, 0.14)));
  if (V.extra === 'gown') body.push(part(BOX, V.top, M(0, 0.72, 0, 0, 0, 0, 0.42, 0.22, 0.25)));
  if (V.extra === 'num') body.push(part(BOX, 0xe8e0d0, M(0, 1.3, 0.12, 0.18, 0, 0, 0.16, 0.14, 0.02)));
  if (V.extra === 'overall') { body.push(part(BOX, V.top, M(-0.14, 1.32, -0.16, -0.18, 0, 0, 0.06, 0.32, 0.02))); body.push(part(BOX, V.top, M(0.14, 1.32, -0.16, -0.18, 0, 0, 0.06, 0.32, 0.02))); body.push(part(BOX, V.skin, M(0, 1.42, 0.05, 0, 0, 0, 0.7, 0.22, 0.3))); }
  if (V.extra === 'spikes') { for (let i = 0; i < 7; i++) body.push(part(new ConeGeometry(0.07, 0.4, 5), 0x9a7a9e, M(-0.33 + i * 0.11, 1.32 + (i % 2) * 0.12, 0.18, 0.7, 0, (i - 3) * 0.15))); body.push(part(BOX, 0x7a3a6a, M(0.2, 1.1, -0.1, 0, 0, 0, 0.3, 0.3, 0.3))); }
  // jambe (pivot à la hanche) : cuisse, genou, tibia, chaussure ; une jambe de pantalon déchirée
  const leg = (torn) => merge([
    part(BOX, V.bot, M(0, -0.2, 0, 0, 0, 0, 0.15, 0.4, 0.17)),
    part(BOX, torn ? V.skin : V.bot, M(0, -0.58, 0.01, 0.06, 0, 0, 0.13, 0.38, 0.15)),
    part(BOX, 0x1a1a1a, M(0, -0.8, -0.05, 0, 0, 0, 0.15, 0.08, 0.26)),
  ]);
  const eyes = merge([part(BOX, 0xffe08a, M(-0.055, 1.66, -0.215, 0, 0, 0, 0.035, 0.025, 0.01)), part(BOX, 0xffe08a, M(0.055, 1.66, -0.215, 0, 0, 0, 0.035, 0.025, 0.01))]);
  return { body: merge(body), legL: leg(false), legR: leg(V.extra === 'gown' || V.extra === 'overall'), eyes };
}
