'use strict';
// Vidéo TikTok n°1 — « À 130 km/h dans l'espace » — rendu déterministe : renderAt(t)
const W = 1080, H = 1920, CX = 540, HZ = 1190, DUR = 20.4, FPS = 30;
const cv = document.getElementById('c');
let g = cv.getContext('2d');

// ---------- utilitaires ----------
const TAU = Math.PI * 2;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, p) => a + (b - a) * p;
const prog = (t, a, b) => clamp((t - a) / (b - a));
const eOut3 = p => 1 - Math.pow(1 - p, 3);
const eIn2 = p => p * p;
const eInOut = p => (p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2);
const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
function rng(seed) {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6D2B79F5) >>> 0;
    let x = Math.imul(s ^ (s >>> 15), 1 | s);
    x ^= x + Math.imul(x ^ (x >>> 7), 61 | x);
    return ((x ^ (x >>> 14)) >>> 0) / 4294967296;
  };
}
const C = h => { const n = parseInt(h.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };
const rgba = (h, a) => { const c = Array.isArray(h) ? h : C(h); return `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a})`; };
const mixc = (h1, h2, p) => { const a = Array.isArray(h1) ? h1 : C(h1), b = Array.isArray(h2) ? h2 : C(h2); return [lerp(a[0], b[0], p), lerp(a[1], b[1], p), lerp(a[2], b[2], p)]; };
function rr(x, y, w, h, r) { g.beginPath(); g.roundRect(x, y, w, h, r); g.fill(); }
function setFont(fam, size, weight) { g.font = `${weight} ${size}px "${fam}"`; }
function fitSize(txt, fam, weight, maxSize, maxW, ls = 0) {
  g.save(); g.letterSpacing = ls + 'px'; setFont(fam, maxSize, weight);
  const w = g.measureText(txt).width; g.restore();
  return w > maxW ? maxSize * maxW / w : maxSize;
}
function text(txt, x, y, o = {}) {
  const { fam = 'Anton', size = 100, weight = 400, fill = '#fff', align = 'center', glow = null, glowBlur = 0, alpha = 1, ls = 0 } = o;
  g.save(); g.globalAlpha *= alpha; g.textAlign = align; g.textBaseline = 'alphabetic';
  g.letterSpacing = ls + 'px'; setFont(fam, size, weight);
  if (glow) { g.shadowColor = glow; g.shadowBlur = glowBlur; }
  g.fillStyle = fill; g.fillText(txt, x, y);
  g.restore();
}
const fmt = n => (n >= 1000 ? Math.floor(n / 1000) + ' ' + String(n % 1000).padStart(3, '0') : '' + n);

// ---------- contenu ----------
const YEL = '#ffd84a', CYAN = '#35e0ff', MAG = '#ff3df0';
const STOPS = [
  { t0: 2.4, dur: 2.4, roll: 1.2, label: 'L’ISS', sub: ['la station spatiale · 400 km'], num: 3, unit: 'HEURES', tag: 'L’espace est tout près', col: '#35e0ff', body: 'iss', peak: 0.5, shake: 10 },
  { t0: 4.8, dur: 2.4, roll: 1.2, label: 'LA LUNE', sub: ['384 400 km'], num: 4, unit: 'MOIS', tag: 'Sans jamais s’arrêter', col: '#b9c6ff', body: 'moon', peak: 0.65, shake: 11 },
  { t0: 7.2, dur: 2.4, roll: 1.2, label: 'MARS', sub: ['au plus près · 55 millions de km'], num: 48, unit: 'ANS', tag: 'Tu arrives à la retraite', col: '#ff7a45', body: 'mars', peak: 0.8, shake: 12 },
  { t0: 9.6, dur: 2.4, roll: 1.2, label: 'LE SOLEIL', sub: ['150 millions de km'], num: 131, unit: 'ANS', tag: 'Plus qu’une vie entière', col: '#ffc233', body: 'sun', peak: 0.95, shake: 13 },
  { t0: 12.0, dur: 2.4, roll: 1.2, label: 'NEPTUNE', sub: ['4,3 milliards de km'], num: 3800, unit: 'ANS', tag: 'Départ sous les pharaons', col: '#5aa2ff', body: 'neptune', peak: 1.05, shake: 14 },
  { t0: 14.4, dur: 3.6, roll: 2.4, label: 'PROXIMA DU CENTAURE', sub: ['l’étoile la plus proche après le Soleil', '40 000 milliards de km'], num: 35, unit: 'MILLIONS D’ANNÉES', tag: 'Avant les premiers humains', col: '#ff4d6d', body: 'star', peak: 1.5, shake: 28 },
];
const HOOK_END = 2.4, OUTRO_T = 18.0, SUNC = '#ffc233';

// ---------- vitesse / « avance rapide » ----------
function warpAt(t) {
  let w = 0.35 * Math.exp(-t / 0.35);
  for (const s of STOPS) {
    const a = s.t0 + 0.1, b = s.t0 + s.roll;
    if (t >= a && t < b) { const p = prog(t, a, b); w = Math.max(w, s.peak * (0.9 * eIn2(p) + 0.1 * p)); }
    else if (t >= b) w = Math.max(w, s.peak * Math.exp(-(t - b) / 0.16));
  }
  return w;
}
const roadSpeedW = w => 2.4 + Math.min(w, 1.2) * 6.5;
const STEP = 1 / 240, NS = Math.ceil(DUR / STEP) + 3;
const TR = new Float64Array(NS), RD = new Float64Array(NS);
for (let i = 1; i < NS; i++) {
  const w = warpAt((i - 0.5) * STEP);
  TR[i] = TR[i - 1] + (26 + 1250 * w) * STEP;
  RD[i] = RD[i - 1] + roadSpeedW(w) * STEP;
}
function lookup(arr, t) { const x = clamp(t, 0, DUR) / STEP, i = Math.floor(x), f = x - i; return arr[i] + (arr[Math.min(i + 1, NS - 1)] - arr[i]) * f; }

function colAt(t) {
  let prev = C(CYAN), cur = C(CYAN), t0 = 0;
  for (const s of STOPS) { if (t >= s.t0) { prev = cur; cur = C(s.col); t0 = s.t0; } }
  if (t >= OUTRO_T) { prev = cur; cur = C(SUNC); t0 = OUTRO_T; }
  return mixc(prev, cur, prog(t, t0, t0 + 0.3));
}
function impacts() { const a = []; for (const s of STOPS) a.push({ t: s.t0 + s.roll, amp: s.shake, col: s.col }); a.push({ t: OUTRO_T + 0.1, amp: 8, col: SUNC }); a.push({ t: OUTRO_T + 1.2, amp: 7, col: SUNC }); return a; }
const IMPACTS = impacts();

// ---------- décor ----------
const R0 = rng(7);
const STARS = [];
for (let i = 0; i < 320; i++) STARS.push({ a: -Math.PI * (0.015 + 0.97 * R0()), r0: R0() * 1500, s: 0.35 + R0() * 0.9, size: 0.8 + R0() * 2.1, tw: R0() * TAU, hue: R0() });

function drawBG(t, col) {
  const bg = g.createLinearGradient(0, 0, 0, HZ);
  bg.addColorStop(0, '#04050d'); bg.addColorStop(0.55, '#0a0d24'); bg.addColorStop(1, '#1a1140');
  g.fillStyle = bg; g.fillRect(-60, -60, W + 120, HZ + 60);
  const nb = g.createRadialGradient(CX, HZ, 40, CX, HZ, 900);
  nb.addColorStop(0, rgba(col, 0.26)); nb.addColorStop(0.5, rgba(col, 0.07)); nb.addColorStop(1, rgba(col, 0));
  g.fillStyle = nb; g.fillRect(-60, -60, W + 120, HZ + 60);
}
function drawStars(t) {
  const trav = lookup(TR, t), w = warpAt(t);
  g.save(); g.beginPath(); g.rect(-60, -60, W + 120, HZ + 60); g.clip(); g.lineCap = 'round';
  for (const st of STARS) {
    const r = (st.r0 + trav * st.s) % 1500;
    const cs = Math.cos(st.a), sn = Math.sin(st.a);
    const x = CX + cs * r, y = HZ + sn * r;
    if (x < -30 || x > W + 30 || y < -30) continue;
    const al = clamp(r / 260) * clamp((1500 - r) / 200) * (0.62 + 0.38 * Math.sin(t * 3 + st.tw));
    const len = (26 + 1250 * w) * st.s / FPS * 1.6 * (0.35 + r / 900);
    const col = st.hue < 0.15 ? '255,214,170' : st.hue < 0.3 ? '170,200,255' : '255,255,255';
    if (len > 3) {
      g.strokeStyle = `rgba(${col},${al * 0.9})`; g.lineWidth = st.size * 1.25;
      g.beginPath(); g.moveTo(CX + cs * (r - len), HZ + sn * (r - len)); g.lineTo(x, y); g.stroke();
    } else {
      g.fillStyle = `rgba(${col},${al})`; g.beginPath(); g.arc(x, y, st.size, 0, TAU); g.fill();
    }
  }
  g.restore();
}
function drawHorizon(col) {
  const hg = g.createLinearGradient(0, HZ - 80, 0, HZ + 100);
  hg.addColorStop(0, rgba(col, 0)); hg.addColorStop(0.44, rgba(col, 0.5)); hg.addColorStop(0.56, rgba(col, 0.42)); hg.addColorStop(1, rgba(col, 0));
  g.fillStyle = hg; g.fillRect(-60, HZ - 80, W + 120, 180);
}
function drawFloor(t, col) {
  const fl = g.createLinearGradient(0, HZ, 0, H);
  fl.addColorStop(0, '#1c0f45'); fl.addColorStop(0.35, '#0d0a26'); fl.addColorStop(1, '#04040c');
  g.fillStyle = fl; g.fillRect(-60, HZ, W + 120, H - HZ + 60);
  g.save(); g.beginPath(); g.rect(-60, HZ, W + 120, H - HZ + 60); g.clip();
  const gc = mixc(MAG, col, 0.45);
  const BOT = H + 60, Cz = BOT - HZ;
  // lignes fuyantes
  const grd = g.createLinearGradient(0, HZ, 0, H);
  grd.addColorStop(0, rgba(gc, 0)); grd.addColorStop(0.12, rgba(gc, 0.3)); grd.addColorStop(1, rgba(gc, 0.55));
  g.strokeStyle = grd; g.lineWidth = 2;
  for (let i = -14; i <= 14; i++) {
    if (Math.abs(i) < 2) continue;
    g.beginPath(); g.moveTo(CX, HZ); g.lineTo(CX + i * 190, BOT); g.stroke();
  }
  // lignes horizontales en perspective
  const ph = lookup(RD, t), fr = ph - Math.floor(ph), v = roadSpeedW(warpAt(t)) / FPS;
  for (let k = 0; k < 48; k++) {
    const z = 1 + (k - fr) * 0.42; if (z < 0.86) continue;
    const y = HZ + Cz / z, y0 = HZ + Cz / (z + v * 0.42);
    const al = clamp(1.9 / z - 0.05) * 0.6;
    if (y - y0 > 3) {
      const gr = g.createLinearGradient(0, y0, 0, y); gr.addColorStop(0, rgba(gc, 0)); gr.addColorStop(1, rgba(gc, al * 0.7));
      g.fillStyle = gr; g.fillRect(-60, y0, W + 120, y - y0);
    }
    g.strokeStyle = rgba(gc, al); g.lineWidth = clamp(3.2 / z, 1, 4);
    g.beginPath(); g.moveTo(-60, y); g.lineTo(W + 60, y); g.stroke();
  }
  // route (3 voies)
  const RW = 345;
  g.fillStyle = 'rgba(4,4,14,0.62)'; g.beginPath(); g.moveTo(CX, HZ); g.lineTo(CX - RW, BOT); g.lineTo(CX + RW, BOT); g.closePath(); g.fill();
  g.save(); g.shadowColor = rgba(col, 0.9); g.shadowBlur = 18; g.strokeStyle = rgba(mixc(col, '#ffffff', 0.35), 0.95); g.lineWidth = 5;
  g.beginPath(); g.moveTo(CX, HZ); g.lineTo(CX - RW, BOT); g.moveTo(CX, HZ); g.lineTo(CX + RW, BOT); g.stroke(); g.restore();
  // pointillés des voies
  g.fillStyle = 'rgba(255,255,255,0.86)';
  for (const side of [-1, 1]) {
    for (let k = 0; k < 26; k++) {
      const z1 = 1 + (k - fr) * 0.84, z2 = z1 + 0.34; if (z1 < 0.8) continue;
      const ya = HZ + Cz / z2, yb = HZ + Cz / z1;
      const xa = CX + side * 116 * (ya - HZ) / Cz, xb = CX + side * 116 * (yb - HZ) / Cz;
      const wa = 1 + 9 * (ya - HZ) / Cz, wb = 1 + 9 * (yb - HZ) / Cz;
      g.globalAlpha = clamp(2.2 / z1);
      g.beginPath(); g.moveTo(xa - wa / 2, ya); g.lineTo(xa + wa / 2, ya); g.lineTo(xb + wb / 2, yb); g.lineTo(xb - wb / 2, yb); g.closePath(); g.fill();
    }
  }
  g.globalAlpha = 1;
  g.restore();
  // ligne d'horizon
  g.fillStyle = 'rgba(255,255,255,0.75)'; g.fillRect(-60, HZ - 1, W + 120, 2);
}
function drawCar(t, w) {
  const sway = Math.sin(t * 1.1) * 14 + Math.sin(t * 2.3 + 1) * 5;
  const bob = Math.sin(t * 19) * 1.3 * (1 + w * 1.6);
  g.save(); g.translate(CX + sway, 1505 + bob); g.scale(1.14, 1.14);
  // lueur sous la voiture
  g.save(); g.translate(0, 86); g.scale(1, 0.2);
  const ug = g.createRadialGradient(0, 0, 10, 0, 0, 270); ug.addColorStop(0, 'rgba(53,224,255,0.6)'); ug.addColorStop(1, 'rgba(53,224,255,0)');
  g.fillStyle = ug; g.beginPath(); g.arc(0, 0, 270, 0, TAU); g.fill(); g.restore();
  // pneus
  g.fillStyle = '#05060c'; rr(-160, 36, 60, 64, 12); rr(100, 36, 60, 64, 12);
  // caisse
  const bd = g.createLinearGradient(0, -24, 0, 76); bd.addColorStop(0, '#2b3566'); bd.addColorStop(0.5, '#151b3a'); bd.addColorStop(1, '#080a16');
  g.fillStyle = bd; g.beginPath(); g.moveTo(-170, 72); g.lineTo(-177, 10); g.quadraticCurveTo(-172, -22, -140, -24); g.lineTo(140, -24);
  g.quadraticCurveTo(172, -22, 177, 10); g.lineTo(170, 72); g.closePath(); g.fill();
  // habitacle
  g.fillStyle = '#10152f'; g.beginPath(); g.moveTo(-130, -22); g.lineTo(-94, -100); g.quadraticCurveTo(0, -112, 94, -100); g.lineTo(130, -22); g.closePath(); g.fill();
  const wg = g.createLinearGradient(0, -98, 0, -28); wg.addColorStop(0, '#4a66cf'); wg.addColorStop(1, '#101a45');
  g.fillStyle = wg; g.beginPath(); g.moveTo(-106, -30); g.lineTo(-80, -90); g.quadraticCurveTo(0, -100, 80, -90); g.lineTo(106, -30); g.closePath(); g.fill();
  g.fillStyle = 'rgba(255,255,255,0.13)'; g.beginPath(); g.moveTo(-70, -88); g.lineTo(-30, -92); g.lineTo(-62, -32); g.lineTo(-98, -32); g.closePath(); g.fill();
  // arête lumineuse
  g.strokeStyle = 'rgba(160,190,255,0.55)'; g.lineWidth = 2.5; g.beginPath(); g.moveTo(-140, -24); g.lineTo(140, -24); g.stroke();
  // feux arrière
  g.save(); g.shadowColor = '#ff2a4d'; g.shadowBlur = 36 + w * 34; g.fillStyle = '#ff2a4d'; rr(-158, -8, 316, 18, 9); rr(-158, -8, 316, 18, 9); g.restore();
  g.fillStyle = '#ffd3da'; rr(-150, -3, 300, 6, 3);
  // pare-chocs + plaque
  g.fillStyle = '#0a0c1a'; rr(-150, 30, 300, 32, 10);
  g.fillStyle = '#eef1ff'; rr(-44, 35, 88, 22, 4);
  text('130', 0, 53.5, { fam: 'Anton', size: 19, fill: '#111633', ls: 2 });
  g.restore();
}

// ---------- astres ----------
function discGlow(cx, cy, r, col, a) {
  const gl = g.createRadialGradient(cx, cy, r * 0.85, cx, cy, r * 1.9);
  gl.addColorStop(0, rgba(col, a)); gl.addColorStop(1, rgba(col, 0));
  g.fillStyle = gl; g.beginPath(); g.arc(cx, cy, r * 1.9, 0, TAU); g.fill();
}
function shade(cx, cy, r, a = 0.78) {
  const lx = cx - r * 0.35, ly = cy - r * 0.78;
  const sh = g.createRadialGradient(lx, ly, r * 0.45, lx, ly, r * 1.85);
  sh.addColorStop(0, 'rgba(0,0,0,0)'); sh.addColorStop(1, `rgba(5,8,25,${a})`);
  g.fillStyle = sh; g.fillRect(cx - r, cy - r, 2 * r, 2 * r);
}
const RM = rng(21);
const MOON_CR = []; for (let i = 0; i < 16; i++) MOON_CR.push({ x: (RM() - 0.5) * 1.7, y: -0.08 - RM() * 0.82, r: 0.04 + RM() * 0.1 });
const MOON_MARE = [{ x: -0.35, y: -0.52, rx: 0.3, ry: 0.2 }, { x: 0.3, y: -0.3, rx: 0.34, ry: 0.22 }, { x: 0.05, y: -0.72, rx: 0.2, ry: 0.12 }];
function drawMoon(cx, cy, r, t, al) {
  g.save(); g.globalAlpha = al;
  discGlow(cx, cy, r, '#cfd8ff', 0.33);
  g.beginPath(); g.arc(cx, cy, r, 0, TAU); g.clip();
  const b = g.createRadialGradient(cx - r * 0.3, cy - r * 0.6, r * 0.1, cx, cy, r * 1.05);
  b.addColorStop(0, '#f6f6fa'); b.addColorStop(0.6, '#c3c6d0'); b.addColorStop(1, '#858999');
  g.fillStyle = b; g.fillRect(cx - r, cy - r, 2 * r, 2 * r);
  g.fillStyle = 'rgba(96,102,122,0.38)';
  for (const m of MOON_MARE) { g.beginPath(); g.ellipse(cx + m.x * r, cy + m.y * r, m.rx * r, m.ry * r, 0.3, 0, TAU); g.fill(); }
  for (const c of MOON_CR) {
    const x = cx + c.x * r, y = cy + c.y * r, cr = c.r * r;
    g.fillStyle = 'rgba(88,93,112,0.5)'; g.beginPath(); g.arc(x, y, cr, 0, TAU); g.fill();
    g.strokeStyle = 'rgba(255,255,255,0.3)'; g.lineWidth = Math.max(1, cr * 0.14); g.beginPath(); g.arc(x, y, cr, Math.PI * 0.15, Math.PI * 1.05); g.stroke();
  }
  shade(cx, cy, r, 0.7);
  g.restore();
}
const MARS_P = [{ x: -0.3, y: -0.5, rx: 0.34, ry: 0.13, a: 0.2 }, { x: 0.35, y: -0.32, rx: 0.3, ry: 0.11, a: -0.25 }, { x: 0.0, y: -0.18, rx: 0.5, ry: 0.08, a: 0.05 }, { x: -0.5, y: -0.25, rx: 0.16, ry: 0.1, a: 0.5 }];
function drawMars(cx, cy, r, t, al) {
  g.save(); g.globalAlpha = al;
  discGlow(cx, cy, r, '#ff7a45', 0.38);
  g.beginPath(); g.arc(cx, cy, r, 0, TAU); g.clip();
  const b = g.createRadialGradient(cx - r * 0.3, cy - r * 0.6, r * 0.1, cx, cy, r * 1.05);
  b.addColorStop(0, '#ffc08f'); b.addColorStop(0.55, '#e0632f'); b.addColorStop(1, '#7e2812');
  g.fillStyle = b; g.fillRect(cx - r, cy - r, 2 * r, 2 * r);
  g.fillStyle = 'rgba(96,30,14,0.42)';
  for (const m of MARS_P) { g.beginPath(); g.ellipse(cx + m.x * r, cy + m.y * r, m.rx * r, m.ry * r, m.a, 0, TAU); g.fill(); }
  g.fillStyle = 'rgba(255,255,255,0.88)'; g.beginPath(); g.ellipse(cx, cy - r * 0.96, r * 0.4, r * 0.12, 0, 0, TAU); g.fill();
  shade(cx, cy, r, 0.72);
  g.restore();
}
function drawSun(cx, cy, r, t, al) {
  g.save(); g.globalAlpha = al;
  const rr2 = r * (1 + 0.012 * Math.sin(t * 5));
  const gl = g.createRadialGradient(cx, cy, rr2 * 0.8, cx, cy, rr2 * 2.9);
  gl.addColorStop(0, 'rgba(255,190,60,0.62)'); gl.addColorStop(0.35, 'rgba(255,130,30,0.2)'); gl.addColorStop(1, 'rgba(255,120,20,0)');
  g.fillStyle = gl; g.beginPath(); g.arc(cx, cy, rr2 * 2.9, 0, TAU); g.fill();
  // rayons
  g.fillStyle = 'rgba(255,200,80,0.32)';
  for (let i = 0; i < 18; i++) {
    const a = -Math.PI * (i + 0.5) / 18 + Math.sin(t * 0.9 + i) * 0.02;
    const L = rr2 * (1.38 + 0.2 * Math.sin(t * 3 + i * 1.7)), wd = 0.045;
    g.beginPath(); g.moveTo(cx + Math.cos(a - wd) * rr2 * 0.98, cy + Math.sin(a - wd) * rr2 * 0.98);
    g.lineTo(cx + Math.cos(a) * L, cy + Math.sin(a) * L);
    g.lineTo(cx + Math.cos(a + wd) * rr2 * 0.98, cy + Math.sin(a + wd) * rr2 * 0.98); g.closePath(); g.fill();
  }
  const b = g.createRadialGradient(cx, cy - rr2 * 0.3, rr2 * 0.1, cx, cy, rr2);
  b.addColorStop(0, '#fffbe2'); b.addColorStop(0.5, '#ffd640'); b.addColorStop(1, '#ff8a00');
  g.fillStyle = b; g.beginPath(); g.arc(cx, cy, rr2, 0, TAU); g.fill();
  g.restore();
}
function drawNeptune(cx, cy, r, t, al) {
  g.save(); g.globalAlpha = al;
  discGlow(cx, cy, r, '#4f8cff', 0.42);
  g.beginPath(); g.arc(cx, cy, r, 0, TAU); g.clip();
  const b = g.createRadialGradient(cx - r * 0.3, cy - r * 0.6, r * 0.1, cx, cy, r * 1.05);
  b.addColorStop(0, '#b4dcff'); b.addColorStop(0.5, '#4a7fe8'); b.addColorStop(1, '#16298a');
  g.fillStyle = b; g.fillRect(cx - r, cy - r, 2 * r, 2 * r);
  for (const [yy, hh, a] of [[-0.78, 0.07, 0.2], [-0.55, 0.05, 0.14], [-0.36, 0.1, 0.16], [-0.14, 0.05, 0.12]]) {
    g.fillStyle = `rgba(210,235,255,${a})`; g.fillRect(cx - r, cy + yy * r, 2 * r, hh * r);
  }
  g.fillStyle = 'rgba(14,30,110,0.5)'; g.beginPath(); g.ellipse(cx - r * 0.28, cy - r * 0.42, r * 0.17, r * 0.085, 0.1, 0, TAU); g.fill();
  shade(cx, cy, r, 0.74);
  g.restore();
}
function drawStar(x, y, s, t, al, colCore, colGlow) {
  if (al <= 0 || s <= 0) return;
  g.save(); g.globalAlpha = al; g.globalCompositeOperation = 'lighter';
  const R = 270 * s, tw = 1 + 0.12 * Math.sin(t * 9) + 0.06 * Math.sin(t * 23 + 1);
  const gl = g.createRadialGradient(x, y, 0, x, y, R);
  gl.addColorStop(0, rgba(colGlow, 0.9)); gl.addColorStop(0.25, rgba(colGlow, 0.34)); gl.addColorStop(1, rgba(colGlow, 0));
  g.fillStyle = gl; g.beginPath(); g.arc(x, y, R, 0, TAU); g.fill();
  for (const [ang, len] of [[0, 430], [Math.PI / 2, 300], [Math.PI / 4, 150], [-Math.PI / 4, 150]]) {
    const L = len * s * tw, dx = Math.cos(ang), dy = Math.sin(ang);
    const grd = g.createLinearGradient(x - dx * L, y - dy * L, x + dx * L, y + dy * L);
    grd.addColorStop(0, rgba(colCore, 0)); grd.addColorStop(0.5, rgba(colCore, 0.95)); grd.addColorStop(1, rgba(colCore, 0));
    g.strokeStyle = grd; g.lineWidth = Math.max(1.5, 5 * s);
    g.beginPath(); g.moveTo(x - dx * L, y - dy * L); g.lineTo(x + dx * L, y + dy * L); g.stroke();
  }
  const cg = g.createRadialGradient(x, y, 0, x, y, 48 * s);
  cg.addColorStop(0, 'rgba(255,255,255,1)'); cg.addColorStop(0.4, rgba(colCore, 0.95)); cg.addColorStop(1, rgba(colCore, 0));
  g.fillStyle = cg; g.beginPath(); g.arc(x, y, 48 * s, 0, TAU); g.fill();
  g.restore();
}
function drawISS(x, y, s, t, al) {
  if (al <= 0 || s <= 0) return;
  g.save(); g.globalAlpha = al; g.translate(x, y + Math.sin(t * 1.6) * 6 * s); g.rotate(-0.12 + Math.sin(t * 0.8) * 0.02); g.scale(s, s);
  const gl = g.createRadialGradient(0, 0, 20, 0, 0, 290); gl.addColorStop(0, 'rgba(170,220,255,0.3)'); gl.addColorStop(1, 'rgba(170,220,255,0)');
  g.fillStyle = gl; g.beginPath(); g.arc(0, 0, 290, 0, TAU); g.fill();
  // poutre
  g.fillStyle = '#c9d1e6'; rr(-200, -5, 400, 10, 3);
  // panneaux solaires
  for (const sx of [-184, -134, 134, 184]) {
    for (const dir of [-1, 1]) {
      const py = dir < 0 ? -121 : 9;
      const pg = g.createLinearGradient(0, py, 0, py + 112); pg.addColorStop(0, '#ffd772'); pg.addColorStop(1, '#b8842b');
      g.fillStyle = pg; g.fillRect(sx - 18, py, 36, 112);
      g.strokeStyle = 'rgba(60,40,10,0.55)'; g.lineWidth = 1.5;
      for (let k = 1; k < 7; k++) { g.beginPath(); g.moveTo(sx - 18, py + k * 16); g.lineTo(sx + 18, py + k * 16); g.stroke(); }
      g.beginPath(); g.moveTo(sx, py); g.lineTo(sx, py + 112); g.stroke();
    }
  }
  // radiateurs
  g.fillStyle = 'rgba(238,242,255,0.92)'; g.fillRect(-84, 9, 22, 62); g.fillRect(62, 9, 22, 62);
  // modules
  const mg = g.createLinearGradient(0, -20, 0, 20); mg.addColorStop(0, '#ffffff'); mg.addColorStop(1, '#9aa4bf');
  g.fillStyle = mg; rr(-56, -17, 112, 34, 15);
  const mv = g.createLinearGradient(-14, 0, 14, 0); mv.addColorStop(0, '#ffffff'); mv.addColorStop(1, '#9aa4bf');
  g.fillStyle = mv; rr(-14, -80, 28, 160, 12);
  g.fillStyle = '#e6ebfb'; rr(-32, 62, 64, 22, 9); rr(-9, -98, 18, 22, 4);
  g.fillStyle = '#7f8bab'; g.beginPath(); g.arc(0, 0, 9, 0, TAU); g.fill();
  // feu clignotant
  if (Math.sin(t * 9) > 0.2) { g.save(); g.shadowColor = '#ff3344'; g.shadowBlur = 16; g.fillStyle = '#ff5566'; g.beginPath(); g.arc(0, 86, 5, 0, TAU); g.fill(); g.restore(); }
  g.restore();
}
const BODY = {
  iss: (sc, t, al) => drawISS(CX, HZ - 94, sc * 0.74, t, al),
  moon: (sc, t, al) => drawMoon(CX, HZ + 14, 198 * sc, t, al),
  mars: (sc, t, al) => drawMars(CX, HZ + 14, 198 * sc, t, al),
  sun: (sc, t, al) => drawSun(CX, HZ + 14, 190 * sc, t, al),
  neptune: (sc, t, al) => drawNeptune(CX, HZ + 14, 198 * sc, t, al),
  star: (sc, t, al) => drawStar(CX, HZ - 112, sc, t, al, '#ffd6c8', '#ff3d55'),
};
function drawBody(t) {
  g.save(); g.beginPath(); g.rect(-60, -60, W + 120, HZ + 60); g.clip();
  if (t < HOOK_END) {
    const out = prog(t, HOOK_END - 0.2, HOOK_END - 0.02);
    const s = lerp(0.34, 0.64, eInOut(prog(t, 0.5, 1.7))) * (1 + 2.5 * eIn2(out));
    drawStar(CX, HZ - 105, s, t, 1 - out, '#d9f1ff', '#35a8ff');
  } else if (t < OUTRO_T) {
    for (const s of STOPS) {
      const u = t - s.t0; if (u < 0 || u >= s.dur) continue;
      const out = prog(u, s.dur - 0.16, s.dur - 0.02);
      const sc = lerp(0.02, 1, eInOut(prog(u, 0.08, s.roll))) * (1 + 3.2 * eIn2(out));
      BODY[s.body](sc, t, (1 - out) * prog(u, 0.05, 0.3));
    }
  } else {
    const u = t - OUTRO_T;
    drawSun(CX, HZ + 14, 150 * (0.2 + 0.8 * eOut3(prog(u, 0.1, 0.9))), t, prog(u, 0.08, 0.4));
  }
  g.restore();
}

// ---------- interface ----------
function drawBacking() {
  g.save(); g.translate(CX, 690); g.scale(1, 0.72);
  const bk = g.createRadialGradient(0, 0, 60, 0, 0, 640); bk.addColorStop(0, 'rgba(3,4,12,0.62)'); bk.addColorStop(1, 'rgba(3,4,12,0)');
  g.fillStyle = bk; g.beginPath(); g.arc(0, 0, 640, 0, TAU); g.fill(); g.restore();
}
function drawProgress(t) {
  const n = STOPS.length, total = 620, gap = 12, sw = (total - gap * (n - 1)) / n, y = 196, x0 = CX - total / 2;
  for (let i = 0; i < n; i++) {
    const s = STOPS[i];
    const f = t >= s.t0 + s.roll ? 1 : t < s.t0 ? 0 : prog(t, s.t0, s.t0 + s.roll);
    g.fillStyle = 'rgba(255,255,255,0.24)'; rr(x0 + i * (sw + gap), y, sw, 8, 4);
    if (f > 0.04) { g.fillStyle = '#ffffff'; rr(x0 + i * (sw + gap), y, sw * f, 8, 4); }
  }
}
function drawChip(t) {
  const label = 'ÉPISODE 1 · 130 km/h non-stop', y = 258, h = 68;
  g.save(); setFont('Space Grotesk', 36, 600); const tw = g.measureText(label).width; g.restore();
  const w = 84 + tw + 34, x = CX - w / 2;
  g.save();
  g.fillStyle = 'rgba(8,10,26,0.62)'; rr(x, y - h / 2, w, h, 34);
  g.strokeStyle = 'rgba(255,255,255,0.34)'; g.lineWidth = 2; g.beginPath(); g.roundRect(x, y - h / 2, w, h, 34); g.stroke();
  const gx = x + 46, gy = y + 9;
  g.strokeStyle = CYAN; g.lineWidth = 5; g.lineCap = 'round'; g.beginPath(); g.arc(gx, gy, 20, Math.PI, TAU); g.stroke();
  const ang = Math.PI * 1.72 + Math.sin(t * 14) * 0.035;
  g.strokeStyle = '#ffffff'; g.lineWidth = 4; g.beginPath(); g.moveTo(gx, gy); g.lineTo(gx + Math.cos(ang) * 17, gy + Math.sin(ang) * 17); g.stroke();
  text(label, x + 84, y + 13, { fam: 'Space Grotesk', weight: 600, size: 36, align: 'left' });
  g.restore();
}
function pill(txt, cx, cy, al) {
  if (al <= 0) return;
  const size = fitSize(txt, 'Space Grotesk', 600, 44, 790);
  g.save(); g.globalAlpha *= al; setFont('Space Grotesk', size, 600);
  const tw = g.measureText(txt).width, w = tw + 68, h = 78;
  g.fillStyle = 'rgba(6,8,22,0.8)'; rr(cx - w / 2, cy - h / 2, w, h, 39);
  g.strokeStyle = 'rgba(255,255,255,0.3)'; g.lineWidth = 2; g.beginPath(); g.roundRect(cx - w / 2, cy - h / 2, w, h, 39); g.stroke();
  text(txt, cx, cy + size * 0.34, { fam: 'Space Grotesk', weight: 600, size, fill: '#ffffff' });
  g.restore();
}
const LABEL_Y = 392, HERO_Y = 760, UNIT_Y = 884, PILL_Y = 949, HERO_S = 260, UNIT_S = 110;
function heroText(str, y, size, fill, glow, blur, sc, al, ls = 0) {
  const ch = size * 0.455; // pivot au milieu des capitales
  g.save(); g.globalAlpha *= al; g.translate(CX, y - ch); g.scale(sc, sc);
  text(str, 0, ch, { fam: 'Anton', size, fill, glow, glowBlur: blur, ls });
  g.restore();
}
function drawStop(s, t) {
  const u = t - s.t0, b = s.roll, t1 = s.dur;
  const out = prog(u, t1 - 0.16, t1 - 0.02), aOut = 1 - out, yOut = -50 * eIn2(out);
  if (aOut <= 0) return;
  // étiquette + distance
  const inL = eOut3(prog(u, 0.02, 0.3));
  g.save(); g.globalAlpha = aOut * inL; g.translate(-(1 - inL) * 60, yOut);
  text(s.label, CX, LABEL_Y, { fam: 'Anton', size: fitSize(s.label, 'Anton', 400, 88, 850, 2), fill: YEL, ls: 2, glow: 'rgba(255,216,74,0.45)', glowBlur: 22 });
  s.sub.forEach((ln, i) => text(ln, CX, 446 + i * 48, { fam: 'Space Grotesk', weight: 600, size: fitSize(ln, 'Space Grotesk', 600, 40, 850), fill: '#dfe6ff' }));
  g.restore();
  // compteur
  const p = prog(u, 0.12, b), hit = u >= b;
  const val = hit ? s.num : Math.floor(s.num * Math.pow(p, 2.0));
  const inH = eOut3(prog(u, 0.1, 0.35));
  const sc = hit ? 1 + 0.18 * Math.exp(-(u - b) / 0.11) : 0.93 + 0.05 * p;
  const fr = Math.floor(t * FPS + 0.5), jit = hit ? 0 : p * 3.2;
  const jx = (hash(fr) - 0.5) * 2 * jit, jy = (hash(fr + 99) - 0.5) * 2 * jit;
  const hs = fitSize(fmt(s.num), 'Anton', 400, HERO_S, 820);
  const flash = hit ? Math.exp(-(u - b) / 0.25) : 0;
  g.save(); g.translate(jx, jy + yOut);
  heroText(fmt(val), HERO_Y, hs, rgba(mixc('#ffffff', s.col, flash * 0.55), 1), rgba(s.col, hit ? 0.85 : 0.45), hit ? 60 : 30, sc, aOut * inH);
  const usc = hit ? 1 + 0.12 * Math.exp(-(u - b) / 0.11) : 1;
  heroText(s.unit, UNIT_Y, fitSize(s.unit, 'Anton', 400, UNIT_S, 850, 3), s.col, rgba(s.col, 0.6), hit ? 34 : 10, usc, aOut * inH * (hit ? 1 : 0.55), 3);
  g.restore();
  const pt = eOut3(prog(u, b, b + 0.14));
  pill(s.tag, CX, PILL_Y + yOut + (1 - pt) * 34, aOut * pt);
}
function drawHook(t) {
  const out = prog(t, HOOK_END - 0.2, HOOK_END - 0.02), aO = 1 - out, yO = -50 * eIn2(out);
  const k = Math.exp(-t / 0.14), lab = 'À 130 KM/H, EN VOITURE', q3 = 'JUSQU’À UNE ÉTOILE ?';
  text(lab, CX, LABEL_Y + yO, { fam: 'Anton', size: fitSize(lab, 'Anton', 400, 84, 850, 2), fill: YEL, ls: 2, glow: 'rgba(255,216,74,0.45)', glowBlur: 22, alpha: aO });
  heroText('COMBIEN', 608 + yO, 200, '#ffffff', rgba(CYAN, 0.8), 48, 1 + 0.07 * k, aO);
  heroText('DE TEMPS', 816 + yO, 200, '#ffffff', rgba(CYAN, 0.8), 48, 1 + 0.07 * k, aO);
  heroText(q3, 947 + yO, fitSize(q3, 'Anton', 400, 104, 850, 2), CYAN, rgba(CYAN, 0.65), 32, 1 + 0.05 * k, aO, 2);
  const pt = eOut3(prog(t, 0.75, 1.0));
  pill('Réponse à la fin', CX, 1012 + yO + (1 - pt) * 30, aO * pt);
}
function drawOutro(t) {
  const u = t - OUTRO_T, q3 = 'DANS LE SOLEIL ?';
  const i0 = eOut3(prog(u, 0.02, 0.25));
  text('PROCHAIN ÉPISODE', CX, LABEL_Y, { fam: 'Anton', size: 84, fill: YEL, ls: 2, glow: 'rgba(255,216,74,0.45)', glowBlur: 22, alpha: i0 });
  if (u >= 0.1) heroText('COMBIEN', 608, 200, '#ffffff', rgba(SUNC, 0.8), 48, 1 + 0.2 * Math.exp(-(u - 0.1) / 0.1), 1);
  if (u >= 0.22) heroText('DE TERRES', 816, 200, '#ffffff', rgba(SUNC, 0.8), 48, 1 + 0.2 * Math.exp(-(u - 0.22) / 0.1), 1);
  if (u >= 0.36) heroText(q3, 947, fitSize(q3, 'Anton', 400, 112, 850, 2), SUNC, rgba(SUNC, 0.65), 32, 1 + 0.16 * Math.exp(-(u - 0.36) / 0.1), 1, 2);
  const pt = eOut3(prog(u, 0.7, 0.95)), bump = u >= 1.2 ? 1 + 0.08 * Math.exp(-(u - 1.2) / 0.12) : 1;
  g.save(); g.translate(CX, 1012); g.scale(bump, bump); g.translate(-CX, -1012);
  pill('Abonne-toi pour la réponse', CX, 1012 + (1 - pt) * 30, pt);
  g.restore();
}
function drawFlash(t) {
  for (const im of IMPACTS) {
    const d = t - im.t; if (d < 0 || d > 0.6) continue;
    const a = (im.amp > 20 ? 0.8 : 0.5) * Math.exp(-d / 0.12);
    const fl = g.createRadialGradient(CX, HZ, 0, CX, HZ, 1500);
    fl.addColorStop(0, rgba(mixc(im.col, '#ffffff', 0.5), a)); fl.addColorStop(0.5, rgba(im.col, a * 0.45)); fl.addColorStop(1, rgba(im.col, 0));
    g.fillStyle = fl; g.fillRect(0, 0, W, H);
    // onde de choc
    const rad = 60 + d * 2600;
    g.strokeStyle = rgba(mixc(im.col, '#ffffff', 0.4), 0.55 * Math.exp(-d / 0.18)); g.lineWidth = 14 * Math.exp(-d / 0.25) + 1;
    g.beginPath(); g.arc(CX, HZ, rad, Math.PI, TAU); g.stroke();
  }
}
function drawVignette() {
  const vg = g.createRadialGradient(CX, 900, 520, CX, 900, 1350);
  vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.6)');
  g.fillStyle = vg; g.fillRect(0, 0, W, H);
}
function shakeAt(t) {
  let x = 0, y = 0; const fr = Math.floor(t * FPS + 0.5);
  for (const im of IMPACTS) { const d = t - im.t; if (d < 0 || d > 0.5) continue; const a = im.amp * Math.exp(-d / 0.12); x += (hash(fr * 3 + 1) - 0.5) * 2 * a; y += (hash(fr * 3 + 2) - 0.5) * 2 * a; }
  return { x, y };
}

window.renderAt = function (t) {
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
  g.fillStyle = '#04050d'; g.fillRect(0, 0, W, H);
  const col = colAt(t), w = warpAt(t), sh = shakeAt(t);
  g.save(); g.translate(sh.x, sh.y);
  drawBG(t, col); drawStars(t); drawBody(t); drawHorizon(col); drawFloor(t, col); drawCar(t, w);
  drawBacking(); drawProgress(t); drawChip(t);
  if (t < HOOK_END) drawHook(t);
  else if (t >= OUTRO_T) drawOutro(t);
  else for (const s of STOPS) if (t >= s.t0 && t < s.t0 + s.dur) drawStop(s, t);
  g.restore();
  drawFlash(t); drawVignette();
  return true;
};
window.frameJPEG = function (t) { window.renderAt(t); return cv.toDataURL('image/jpeg', 0.92).slice(23); };
const SCENES = [['s0_hook', 0, HOOK_END]].concat(STOPS.map((s, i) => ['s' + (i + 1) + '_' + s.body, s.t0, s.t0 + s.dur]), [['s7_outro', OUTRO_T, DUR]]);
window.META = { W, H, DUR, FPS, scenes: SCENES };
// Photo de profil 1080x1080 : soleil levant au bout de la route (lisible en tout petit)
window.avatarPNG = function () {
  const c2 = document.createElement('canvas'); c2.width = 1080; c2.height = 1080;
  const main = g; g = c2.getContext('2d');
  const col = C(SUNC), t = 3.3, OFF = 560;
  g.fillStyle = '#04050d'; g.fillRect(0, 0, 1080, 1080);
  g.save(); g.translate(0, -OFF);
  drawBG(t, col);
  g.save(); g.beginPath(); g.rect(-60, -60, W + 120, HZ + 60); g.clip();
  const R = rng(99);
  for (let i = 0; i < 70; i++) { const x = R() * W, y = OFF + R() * (HZ - OFF - 40), r = 1.5 + R() * 3.2; g.fillStyle = `rgba(255,255,255,${0.5 + R() * 0.5})`; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill(); }
  drawSun(CX, HZ + 20, 300, t, 1);
  g.restore();
  drawHorizon(col); drawFloor(t, col);
  g.restore();
  const vg = g.createRadialGradient(540, 540, 380, 540, 540, 780); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.55)');
  g.fillStyle = vg; g.fillRect(0, 0, 1080, 1080);
  g = main;
  return c2.toDataURL('image/png').slice(22);
};
