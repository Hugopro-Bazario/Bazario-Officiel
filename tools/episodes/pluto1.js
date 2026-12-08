'use strict';
// Série sans dialogue — Épisode 1 : « Pluton veut être sur la photo de famille ». Rendu déterministe : renderAt(t)
const W = 1080, H = 1920, DUR = 24.0, FPS = 30;
const cv = document.getElementById('c'); let g = cv.getContext('2d');
let ZS = 1;                                    // échelle courante : le flou des ombres ne suit pas la transformation du canevas
const TAU = Math.PI * 2;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, p) => a + (b - a) * p;
const prog = (t, a, b) => clamp((t - a) / (b - a));
const eOut3 = p => 1 - Math.pow(1 - p, 3);
const eIn2 = p => p * p;
const eInOut = p => (p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2);
const eBack = p => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); };
const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
function rng(seed) { let s = seed >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let x = Math.imul(s ^ (s >>> 15), 1 | s); x ^= x + Math.imul(x ^ (x >>> 7), 61 | x); return ((x ^ (x >>> 14)) >>> 0) / 4294967296; }; }
const bump = (t, t0, d) => { const p = (t - t0) / d; return p > 0 && p < 1 ? Math.sin(p * Math.PI) : 0; };
const pop = (t, t0, d = 0.28) => (t < t0 ? 0 : eBack(prog(t, t0, t0 + d)));
function rr(x, y, w, h, r) { g.beginPath(); g.roundRect(x, y, w, h, r); g.fill(); }
function text(txt, x, y, o = {}) {
  const { fam = 'Anton', size = 100, weight = 400, fill = '#fff', align = 'center', glow = null, glowBlur = 0, alpha = 1, ls = 0, outline = null, ow = 0 } = o;
  g.save(); g.globalAlpha *= alpha; g.textAlign = align; g.textBaseline = 'alphabetic'; g.letterSpacing = ls + 'px';
  g.font = `${weight} ${size}px "${fam}"`;
  if (outline) { g.strokeStyle = outline; g.lineWidth = ow; g.lineJoin = 'round'; g.strokeText(txt, x, y); }
  if (glow) { g.shadowColor = glow; g.shadowBlur = glowBlur * ZS; }
  g.fillStyle = fill; g.fillText(txt, x, y); g.restore();
}

// ---------- chronologie (calée sur une grille de 0,25 s : 120 battements par minute) ----------
const T = { pull: 0.5, dash: 2.1, in1: 2.45, bump1: 3.0, land1: 3.75, sad1: 4.5, idea: 5.25, exit1: 5.6, in2: 6.25, pose2: 7.25, slip: 8.5, must: 9.0, flick: 10.25, land2: 11.0,
  sad2: 11.5, spark: 12.75, heart: 13.5, notice: 14.5, boss: 15.25, ok: 16.0, hop: 16.25, in3: 17.25, flash: 19.0, pola: 19.1, nine: 19.5, push: 20.5, strike: 20.75, eight: 21.25, freeze: 22.25, pill: 22.75 };
const COUNT = [[1.0, '3'], [1.5, '2'], [2.0, '1'], [7.5, '3'], [8.0, '2'], [17.5, '3'], [18.0, '2'], [18.5, '1']];
const FR = { x0: 80, y0: 480, x1: 940, y1: 1300 };                    // cadre de la photo
const P0 = [846, 1404], S3 = [606, 1246], S2 = [890, 806];            // positions de Pluton : dehors, au premier rang, à côté de Saturne
const PL = {
  jupiter: { x: 330, y: 730, r: 150 }, saturn: { x: 700, y: 722, r: 116 }, uranus: { x: 190, y: 992, r: 84 }, neptune: { x: 862, y: 988, r: 82 },
  earth: { x: 515, y: 985, r: 74 }, venus: { x: 345, y: 1140, r: 58 }, mars: { x: 694, y: 1126, r: 52 }, mercury: { x: 510, y: 1196, r: 42 },
};
const ORDER = ['jupiter', 'saturn', 'uranus', 'neptune', 'earth', 'venus', 'mars', 'mercury'];
const PR = 36;                                                        // Pluton : plus petit que Mercure

// ---------- Pluton : trajectoire ----------
function arc(a, b, u, h, spin) { return { x: lerp(a[0], b[0], u), y: lerp(a[1], b[1], u) - Math.sin(u * Math.PI) * h, rot: u * TAU * spin, sx: 1, sy: 1 }; }
function squash(t, t0, amt = 0.3, d = 0.28) { const q = 1 - prog(t, t0, t0 + d); return t >= t0 ? { sx: 1 + amt * q, sy: 1 - amt * q } : { sx: 1, sy: 1 }; }
function sob(p, t) { const q = Math.pow(Math.max(0, Math.sin(t * 7.4)), 6); p.y += Math.sin(t * 16) * 0.8 - 3.2 * q; p.sx *= 1 + 0.045 * q; p.sy *= 1 - 0.055 * q; }
const HOPS = [P0, [766, 1344], [686, 1296], S3];
function plutoPose(t) {
  let p = { x: P0[0], y: P0[1], rot: 0, sx: 1, sy: 1 };
  if (t < T.dash) {
    p.y -= bump(t, 0.1, 0.32) * 22 + (bump(t, 1.0, 0.3) + bump(t, 1.5, 0.3)) * 44;
    const a = prog(t, T.dash - 0.14, T.dash); p.sx = 1 + 0.18 * a; p.sy = 1 - 0.16 * a; p.x += 8 * a;
  } else if (t < T.in1) { const u = eOut3(prog(t, T.dash, T.in1)); p = arc(P0, S3, u, 64, 0); const q = Math.sin(u * Math.PI); p.sx = 1 + 0.25 * q; p.sy = 1 - 0.2 * q; }
  else if (t < T.bump1) { p.x = S3[0]; p.y = S3[1] - bump(t, T.in1 + 0.05, 0.3) * 18; Object.assign(p, squash(t, T.in1, 0.24)); }
  else if (t < T.land1) { p = arc(S3, P0, prog(t, T.bump1, T.land1), 330, 2); }
  else if (t < T.exit1) {
    Object.assign(p, squash(t, T.land1, 0.34)); if (t > T.idea) p.y -= bump(t, T.idea, 0.3) * 20;
    const a = prog(t, T.exit1 - 0.12, T.exit1); p.sx *= 1 + 0.16 * a; p.sy *= 1 - 0.14 * a; p.x -= 8 * a;
    if (t >= T.sad1 && t < T.idea) sob(p, t);
  } else if (t < T.in2) { const u = eIn2(prog(t, T.exit1, T.exit1 + 0.32)), k = Math.min(1, u * 3); p.x = lerp(P0[0], 1200, u); p.sx = 1 + 0.3 * k; p.sy = 1 - 0.2 * k; }
  else if (t < T.pose2) { const u = prog(t, T.in2, T.pose2); p.x = lerp(1110, S2[0], eInOut(u)); p.y = S2[1] - Math.abs(Math.sin(u * Math.PI * 4)) * 9 * (1 - u * 0.3); }
  else if (t < T.flick) { p.x = S2[0]; p.y = S2[1]; if (t > T.must + 0.2) p.x += Math.sin(t * 46) * 1.8; }
  else if (t < T.land2) { p = arc(S2, P0, prog(t, T.flick, T.land2), 250, -2.5); }
  else if (t < T.hop) {
    Object.assign(p, squash(t, T.land2, 0.34));
    p.y += 6 * prog(t, T.sad2, T.sad2 + 0.4) * (1 - prog(t, T.heart, T.heart + 0.3)); p.y -= bump(t, T.heart, 0.3) * 12;
    const a = prog(t, T.hop - 0.12, T.hop); p.sx *= 1 + 0.16 * a; p.sy *= 1 - 0.14 * a;
    if (t >= T.sad2 && t < T.spark) sob(p, t);
  } else if (t < T.in3) {
    const seg = (T.in3 - T.hop) / 3, k = Math.min(2, Math.floor((t - T.hop) / seg)), u = prog(t, T.hop + k * seg, T.hop + (k + 1) * seg);
    p = arc(HOPS[k], HOPS[k + 1], u, 72, 0); const q = Math.sin(u * Math.PI); p.sx = 1 - 0.1 * q; p.sy = 1 + 0.14 * q;
  } else { p.x = S3[0]; p.y = S3[1] - Math.abs(Math.sin((t - T.in3) * 7)) * 6 * (1 - prog(t, T.in3 + 0.5, T.in3 + 1.1)); Object.assign(p, squash(t, T.in3, 0.26)); }
  return p;
}
const PBL = [0.36, 1.28, 4.95, 6.9, 12.05, 14.1, 15.7, 17.95, 20.2];
function plutoFace(t, photo) {
  const f = { gx: 0, gy: 0, brow: null, mouth: 'smile', eyeOpen: 1, eyeScale: 1, sparkle: false, dizzy: false, blush: 0.4, big: true, ox: -0.08, oy: -0.1 };
  const look = (x, y) => { f.gx = x; f.gy = y; };
  if (photo === 1) { f.mouth = 'grin'; f.sparkle = true; f.blush = 0.55; return f; }
  if (photo === 2) { f.eyeScale = 1.14; f.brow = -0.9; if (t < 21.95) { look(0.35, 0.85); f.mouth = 'o'; } else { f.mouth = 'wobble'; } return f; }
  if (t < T.dash) { look(-0.75, -0.55); f.mouth = t < 0.95 ? 'smile' : 'o'; f.brow = -0.45; f.sparkle = true; if (t >= T.dash - 0.14) { f.mouth = 'grin'; f.brow = 0.3; } }
  else if (t < T.in1) { look(-0.8, -0.3); f.mouth = 'grin'; f.sparkle = true; }
  else if (t < T.bump1) { f.mouth = 'grin'; f.sparkle = true; f.blush = 0.55; if (t > T.in1 + 0.3) { look(0.85, -0.5); f.mouth = 'o'; f.brow = -0.6; } }
  else if (t < T.land1) { f.mouth = 'o'; f.eyeScale = 1.15; f.brow = -0.8; }
  else if (t < T.sad1) { f.dizzy = true; f.mouth = 'wobble'; }
  else if (t < T.idea) { look(-0.3, 0.7); f.brow = -1; f.mouth = 'frown'; f.eyeOpen = 0.85; }
  else if (t < T.in2) { look(-0.5, -0.5); f.mouth = 'grin'; f.sparkle = true; f.eyeScale = 1.1; f.brow = 0.25; }
  else if (t < T.slip) { look(-0.9, -0.15); f.eyeOpen = 0.6; f.mouth = 'flat'; if (t > T.pose2) look(0, -0.1); if (t > 7.75) look(-0.85, -0.1); }
  else if (t < T.flick) { f.eyeScale = 1.18; if (t < T.must) look(0.2, 0.9); else look(-0.7, -0.2); f.mouth = t > T.must ? 'wobble' : 'o'; f.brow = -0.7; }
  else if (t < T.land2) { f.mouth = 'o'; f.eyeScale = 1.15; f.brow = -0.8; }
  else if (t < T.sad2) { f.dizzy = true; f.mouth = 'wobble'; }
  else if (t < T.spark) { look(0.3, 0.8); f.brow = -1; f.mouth = 'frown'; f.eyeOpen = 0.8; }
  else if (t < T.heart) { look(0.75, 0.75); f.brow = -0.6; f.mouth = 'o'; f.eyeScale = 1.1; }
  else if (t < T.notice) { look(0.6, 0.6); f.brow = -0.4; f.mouth = 'smile'; f.sparkle = true; if (t > T.heart + 0.5) look(-0.6, -0.5); }
  else if (t < T.ok) { look(-0.7, -0.6); f.brow = -0.6; f.mouth = 'o'; f.sparkle = true; }
  else { look(t < T.in3 ? -0.5 : 0, t < T.in3 ? -0.4 : 0); f.mouth = 'grin'; f.sparkle = true; f.eyeScale = 1.08; f.blush = 0.6; }
  if (!f.dizzy) for (const tb of PBL) if (t >= tb && t < tb + 0.11) f.eyeOpen = 0.1;
  return f;
}
function heartState(t, photo) {
  if (photo) return { glow: 0.3, beat: 0 };
  let glow = 0, beat = 0;
  if (t >= T.spark && t < T.heart) glow = (0.15 + 0.6 * Math.max(0, Math.sin((t - T.spark) * 21))) * prog(t, T.spark, T.spark + 0.15);
  else if (t >= T.heart) {
    glow = 1 - 0.4 * prog(t, T.ok, T.in3);
    const ph = (t - T.heart) % 0.5; beat = Math.exp(-ph / 0.09) + (ph > 0.17 ? 0.6 * Math.exp(-(ph - 0.17) / 0.09) : 0);
    beat *= 1 - 0.6 * prog(t, T.notice, T.ok);
  }
  return { glow, beat };
}

// ---------- dessin des planètes ----------
function sphere(r, c0, c1, c2) { const b = g.createRadialGradient(-r * 0.35, -r * 0.45, r * 0.1, 0, 0, r * 1.05); b.addColorStop(0, c0); b.addColorStop(0.6, c1); b.addColorStop(1, c2); g.fillStyle = b; g.fillRect(-r, -r, 2 * r, 2 * r); }
function heartPath(cx, cy, s) { g.beginPath(); g.moveTo(cx, cy + s * 0.42); g.bezierCurveTo(cx - s * 0.75, cy - s * 0.05, cx - s * 0.42, cy - s * 0.62, cx, cy - s * 0.22); g.bezierCurveTo(cx + s * 0.42, cy - s * 0.62, cx + s * 0.75, cy - s * 0.05, cx, cy + s * 0.42); g.closePath(); }
const RC = rng(5); const CRAT = []; for (let i = 0; i < 7; i++) CRAT.push([(RC() - 0.5) * 1.5, (RC() - 0.5) * 1.5, 0.08 + RC() * 0.12]);
function body(id, r, o = {}) {
  g.save(); g.beginPath(); g.arc(0, 0, r, 0, TAU); g.clip();
  const bands = arr => { for (const [yy, hh, c] of arr) { g.fillStyle = c; g.fillRect(-r, yy * r, 2 * r, hh * r); } };
  if (id === 'jupiter') { sphere(r, '#f8e0ba', '#dba56c', '#8a5a34'); bands([[-0.66, 0.16, 'rgba(150,84,48,0.5)'], [-0.34, 0.1, 'rgba(255,242,220,0.5)'], [0.5, 0.11, 'rgba(255,238,210,0.45)'], [0.7, 0.2, 'rgba(140,78,44,0.5)']]); g.fillStyle = 'rgba(200,72,46,0.85)'; g.beginPath(); g.ellipse(r * 0.5, r * 0.62, r * 0.17, r * 0.09, 0, 0, TAU); g.fill(); }
  else if (id === 'saturn') { sphere(r, '#fdeec4', '#e6c47e', '#9c7a3c'); bands([[-0.74, 0.1, 'rgba(170,130,70,0.35)'], [0.6, 0.14, 'rgba(170,130,70,0.35)']]); }
  else if (id === 'uranus') { sphere(r, '#e2fdff', '#93e0ea', '#3f9aa8'); }
  else if (id === 'neptune') { sphere(r, '#a6caff', '#4a76e4', '#1b2f8f'); bands([[-0.7, 0.1, 'rgba(210,232,255,0.22)']]); g.fillStyle = 'rgba(16,30,110,0.45)'; g.beginPath(); g.ellipse(-r * 0.5, r * 0.6, r * 0.18, r * 0.09, 0.2, 0, TAU); g.fill(); }
  else if (id === 'earth') { sphere(r, '#9ad6ff', '#3585e6', '#123c8c'); g.fillStyle = '#44c773'; for (const [x, y, a, b2, rt] of [[-0.62, -0.5, 0.3, 0.2, 0.5], [0.66, -0.52, 0.26, 0.17, -0.4], [-0.7, 0.5, 0.25, 0.2, 0.2], [0.62, 0.62, 0.32, 0.18, -0.2], [0.05, -0.86, 0.3, 0.1, 0]]) { g.beginPath(); g.ellipse(x * r, y * r, a * r, b2 * r, rt, 0, TAU); g.fill(); } }
  else if (id === 'venus') { sphere(r, '#fff3cf', '#f2c476', '#b07a30'); bands([[-0.62, 0.1, 'rgba(255,255,255,0.25)'], [0.56, 0.12, 'rgba(160,104,40,0.3)']]); }
  else if (id === 'mars') { sphere(r, '#ffb690', '#e45c32', '#8a2a14'); g.fillStyle = 'rgba(110,34,16,0.4)'; g.beginPath(); g.ellipse(-r * 0.55, r * 0.55, r * 0.26, r * 0.14, 0.3, 0, TAU); g.fill(); g.fillStyle = 'rgba(255,255,255,0.85)'; g.beginPath(); g.ellipse(0, -r * 0.95, r * 0.36, r * 0.12, 0, 0, TAU); g.fill(); }
  else if (id === 'mercury') { sphere(r, '#ececf0', '#adafb9', '#6c6f7c'); g.fillStyle = 'rgba(80,84,100,0.35)'; for (const [x, y, s] of CRAT) { g.beginPath(); g.arc(x * r, y * r, s * r, 0, TAU); g.fill(); } }
  else if (id === 'pluto') {
    sphere(r, '#fbeedd', '#dcbd9e', '#8f7358');
    g.fillStyle = 'rgba(120,86,62,0.28)'; g.beginPath(); g.ellipse(-r * 0.5, -r * 0.74, r * 0.4, r * 0.18, 0.5, 0, TAU); g.fill();
    g.fillStyle = 'rgba(120,86,62,0.2)'; g.beginPath(); g.ellipse(-r * 0.74, r * 0.52, r * 0.2, r * 0.13, -0.6, 0, TAU); g.fill();
  }
  const lx = -r * 0.35, ly = -r * 0.78, sh = g.createRadialGradient(lx, ly, r * 0.6, lx, ly, r * 2.0);
  sh.addColorStop(0, 'rgba(0,0,0,0)'); sh.addColorStop(1, 'rgba(8,10,34,0.5)'); g.fillStyle = sh; g.fillRect(-r, -r, 2 * r, 2 * r);
  if (id === 'pluto') {                                               // le cœur de Pluton (il existe vraiment : la plaine Spoutnik)
    const gl = o.glow || 0, hs = r * 0.52 * (1 + 0.16 * (o.beat || 0)), hx = r * 0.44, hy = r * 0.5;
    g.save(); if (gl > 0.02) { g.shadowColor = 'rgba(255,60,130,0.95)'; g.shadowBlur = r * 0.5 * gl * ZS; }
    g.fillStyle = `rgb(255,${Math.round(lerp(243, 84, gl))},${Math.round(lerp(230, 136, gl))})`; heartPath(hx, hy, hs); g.fill(); g.restore();
    if (gl > 0.3) { g.fillStyle = `rgba(255,255,255,${0.6 * gl})`; g.beginPath(); g.ellipse(hx - hs * 0.2, hy - hs * 0.13, hs * 0.1, hs * 0.06, -0.6, 0, TAU); g.fill(); }
  }
  g.restore();
  g.strokeStyle = 'rgba(255,255,255,0.25)'; g.lineWidth = Math.max(2, r * 0.035); g.beginPath(); g.arc(0, 0, r - 1.5, Math.PI * 1.05, Math.PI * 1.6); g.stroke();
}
function ringOf(r, front, col1, col2, tilt, rx = 1.78, ry = 0.44, lw = 0.2) {
  g.save(); g.rotate(tilt); g.lineWidth = r * lw; g.lineCap = 'butt';
  const grd = g.createLinearGradient(-r * rx, 0, r * rx, 0); grd.addColorStop(0, col2); grd.addColorStop(0.5, col1); grd.addColorStop(1, col2); g.strokeStyle = grd;
  g.beginPath(); if (front) g.ellipse(0, 0, r * rx, r * ry, 0, 0.06, Math.PI - 0.06); else g.ellipse(0, 0, r * rx, r * ry, 0, Math.PI + 0.06, TAU - 0.06); g.stroke();
  g.restore();
}
const INK = '#17142e';
function face(r, f) {
  g.save(); g.translate((f.ox || 0) * r, (f.oy || 0) * r);
  const big = f.big, er = r * (big ? 0.27 : 0.165) * (f.eyeScale || 1), ex = r * (big ? 0.37 : 0.33), ey = -r * (big ? 0.1 : 0.14);
  if (f.blush > 0) { g.fillStyle = `rgba(255,120,150,${f.blush})`; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(s * r * 0.6, r * 0.24, r * 0.17, r * 0.1, 0, 0, TAU); g.fill(); } }
  for (const s of [-1, 1]) {
    g.save(); g.translate(s * ex, ey);
    if (f.dizzy) { g.strokeStyle = INK; g.lineWidth = Math.max(3, r * 0.07); g.lineCap = 'round'; g.beginPath(); g.moveTo(-er * 0.7, -er * 0.7); g.lineTo(er * 0.7, er * 0.7); g.moveTo(er * 0.7, -er * 0.7); g.lineTo(-er * 0.7, er * 0.7); g.stroke(); }
    else {
      const open = Math.max(0.1, f.eyeOpen);
      g.fillStyle = '#ffffff'; g.beginPath(); g.ellipse(0, 0, er, er * open, 0, 0, TAU); g.fill();
      g.strokeStyle = 'rgba(23,20,46,0.35)'; g.lineWidth = Math.max(1.2, r * 0.02); g.stroke();
      if (open > 0.3) {
        g.save(); g.beginPath(); g.ellipse(0, 0, er, er * open, 0, 0, TAU); g.clip();
        const px = f.cross ? -s * er * 0.34 : f.gx * er * 0.36, py = f.cross ? er * 0.32 : f.gy * er * 0.36, pr = er * (big ? 0.62 : 0.56);
        if (f.heartEyes) { g.fillStyle = '#ff4d7d'; heartPath(px, py, pr * 1.7); g.fill(); }
        else { g.fillStyle = INK; g.beginPath(); g.arc(px, py, pr, 0, TAU); g.fill(); g.fillStyle = '#ffffff'; g.beginPath(); g.arc(px - pr * 0.36, py - pr * 0.38, pr * 0.3, 0, TAU); g.fill(); if (f.sparkle) { g.beginPath(); g.arc(px + pr * 0.34, py + pr * 0.3, pr * 0.16, 0, TAU); g.fill(); } }
        g.restore();
      }
    }
    g.restore();
    if (f.brow !== null && f.brow !== undefined) { g.save(); g.translate(s * ex, ey - er * 1.32); g.rotate(-s * f.brow * 0.5); g.strokeStyle = INK; g.lineWidth = Math.max(2.6, r * 0.075); g.lineCap = 'round'; g.beginPath(); g.moveTo(-er * 0.85, 0); g.lineTo(er * 0.85, 0); g.stroke(); g.restore(); }
  }
  const my = r * (big ? 0.42 : 0.36), mw = r * (big ? 0.2 : 0.22); g.strokeStyle = INK; g.fillStyle = INK; g.lineWidth = Math.max(2.6, r * 0.065); g.lineCap = 'round';
  g.beginPath();
  if (f.mouth === 'smile') { g.arc(0, my - mw * 0.55, mw, Math.PI * 0.18, Math.PI * 0.82); g.stroke(); }
  else if (f.mouth === 'grin') { g.moveTo(-mw * 1.15, my - mw * 0.25); g.quadraticCurveTo(0, my + mw * 1.5, mw * 1.15, my - mw * 0.25); g.closePath(); g.fillStyle = '#3a0d1e'; g.fill(); g.fillStyle = '#ff7a8a'; g.beginPath(); g.ellipse(0, my + mw * 0.42, mw * 0.5, mw * 0.24, 0, 0, TAU); g.fill(); }
  else if (f.mouth === 'frown') { g.arc(0, my + mw * 0.9, mw, Math.PI * 1.2, Math.PI * 1.8); g.stroke(); }
  else if (f.mouth === 'flat') { g.moveTo(-mw * 0.8, my); g.lineTo(mw * 0.8, my); g.stroke(); }
  else if (f.mouth === 'o') { g.ellipse(0, my, mw * 0.42, mw * 0.55, 0, 0, TAU); g.fillStyle = '#3a0d1e'; g.fill(); }
  else if (f.mouth === 'wobble') { g.moveTo(-mw, my); g.quadraticCurveTo(-mw * 0.5, my - mw * 0.5, 0, my); g.quadraticCurveTo(mw * 0.5, my + mw * 0.5, mw, my); g.stroke(); }
  else if (f.mouth === 'smirk') { g.moveTo(-mw * 0.8, my + mw * 0.1); g.quadraticCurveTo(mw * 0.2, my + mw * 0.5, mw * 0.95, my - mw * 0.35); g.stroke(); }
  g.restore();
}
function moustache(r, f) {
  g.save(); g.translate((f.ox || 0) * r, (f.oy || 0) * r + r * 0.3); g.fillStyle = '#1a1326';
  for (const s of [-1, 1]) { g.beginPath(); g.moveTo(0, -r * 0.06); g.quadraticCurveTo(s * r * 0.3, -r * 0.26, s * r * 0.64, -r * 0.08); g.quadraticCurveTo(s * r * 0.36, r * 0.16, 0, r * 0.04); g.closePath(); g.fill(); }
  g.restore();
}

// ---------- état des 8 planètes ----------
const BL = {}; ORDER.forEach((id, i) => { const R = rng(40 + i); BL[id] = []; let tt = 0.9 + R() * 2; while (tt < DUR) { BL[id].push(tt); tt += 1.8 + R() * 2.6; } });
function toward(from, to, k = 0.95) { const dx = to[0] - from.x, dy = to[1] - from.y, d = Math.hypot(dx, dy) || 1; return [dx / d * k, dy / d * k]; }
function planetState(id, t, pp, photo) {
  const b = PL[id], i = ORDER.indexOf(id);
  const s = { x: b.x, y: b.y + Math.sin(t * 1.7 + i * 1.3) * 5, r: b.r, rot: 0, sx: 1, sy: 1, ringRot: 0, f: { gx: 0, gy: 0, brow: null, mouth: 'smile', eyeOpen: 1, eyeScale: 1, blush: 0, big: false, ox: 0, oy: id === 'saturn' ? -0.2 : 0 } };
  const f = s.f; let busy = false;
  const lookAt = (pt, k = 0.95) => { const v = toward(b, pt, k); f.gx = v[0]; f.gy = v[1]; busy = true; };
  const lookP = () => lookAt([pp.x, pp.y]);
  s.must = id === 'neptune' && (!!photo || t >= T.must + MUST_FALL);
  if (photo) {
    s.y = b.y + Math.sin(t * 3 + i * 1.1) * 2.6; if (photo === 2) s.x += Math.sin(t * 41 + i * 2) * 0.9; f.mouth = 'grin'; if (id === 'mars') { f.mouth = 'smile'; f.blush = 0.4; } if (id === 'mercury') s.x -= 16;
    if (photo === 2) { lookAt(S3, 0.9); f.mouth = id === 'earth' ? 'wobble' : 'o'; f.brow = -0.6; f.eyeScale = 1.12; }
    return s;
  }
  // tentative 1 : Mars le pousse dehors
  if (t >= T.in1 + 0.08 && t < T.land1) { lookP(); if (t < T.bump1) f.mouth = id === 'mars' ? 'flat' : 'o'; else f.mouth = id === 'earth' ? 'o' : 'smile'; }
  if (id === 'mars') {
    if (t >= T.in1 + 0.12 && t < T.bump1 + 0.25) { f.brow = 1; busy = true; }
    const l = bump(t, T.bump1 - 0.16, 0.36), v = toward(b, S3, 1); s.x += v[0] * 64 * l; s.y += v[1] * 64 * l;
    if (t >= T.bump1 && t < T.sad1 + 0.2) { f.mouth = 'smirk'; f.brow = 0.5; busy = true; }
  }
  if (id === 'earth' && ((t >= T.land1 && t < T.exit1) || (t >= T.land2 && t < T.notice))) { lookAt(P0, 0.9); f.brow = -0.8; f.mouth = t > T.land2 ? 'frown' : 'flat'; }
  // tentative 2 : le déguisement
  if (t >= T.slip && t < T.land2) { lookP(); if (t < T.flick) f.mouth = id === 'saturn' ? 'flat' : (i % 2 ? 'o' : 'smile'); }
  if (id === 'neptune' && t >= T.must + MUST_FALL && t < T.must + MUST_FALL + 0.55) { f.cross = true; f.mouth = 'o'; f.brow = -0.5; busy = true; }
  if (id === 'saturn') {
    if (t >= T.pose2 + 0.15 && t < T.slip) { lookAt(S2, 0.95); f.eyeOpen = 0.55; f.brow = 0.45; f.mouth = 'flat'; }
    if (t >= T.slip && t < T.flick + 0.3) { f.brow = 1; f.eyeOpen = 0.8; f.mouth = 'frown'; busy = true; }
    const q0 = eInOut(prog(t, T.flick - 0.36, T.flick - 0.1)), q1 = eIn2(prog(t, T.flick - 0.1, T.flick)), q2 = eOut3(prog(t, T.flick, T.flick + 0.5));
    s.ringRot = t < T.flick - 0.1 ? -0.35 * q0 : t < T.flick ? lerp(-0.35, 0.62, q1) : 0.62 * (1 - q2); s.rot = s.ringRot * 0.12;
    if (t >= T.flick && t < T.sad2) { f.mouth = 'smirk'; f.brow = 0.4; busy = true; }
  }
  // le cœur : tout le monde fond
  if (t >= T.notice && t < T.boss) { lookP(); f.eyeScale = 1.25; f.mouth = id === 'mars' ? 'wobble' : 'o'; f.brow = -0.5; }
  if (id === 'earth' && t >= T.notice + 0.35 && t < T.hop) { lookP(); f.heartEyes = true; f.blush = 0.5; f.mouth = 'grin'; f.eyeScale = 1.2; f.brow = null; }
  if (t >= T.boss && t < T.hop && id !== 'jupiter' && id !== 'earth') { lookAt([PL.jupiter.x, PL.jupiter.y], 0.9); f.mouth = t < T.ok ? 'o' : 'smile'; f.brow = t < T.ok ? -0.4 : null; f.eyeScale = 1; }
  if (id === 'jupiter') {
    if (t >= T.boss && t < T.hop) { lookP(); const k = prog(t, T.boss + 0.2, T.ok - 0.05); f.brow = k < 0.95 ? lerp(0.8, 0.1, k) : null; f.mouth = t < T.ok ? 'flat' : 'grin'; f.eyeOpen = t < T.ok ? 0.62 : 1; f.eyeScale = 1; }
    s.y += (bump(t, T.ok, 0.2) + bump(t, T.ok + 0.2, 0.2)) * 22;       // il fait oui de la tête
  }
  if (t >= T.hop && t < T.in3 + 0.15) { lookP(); f.mouth = id === 'earth' ? 'grin' : 'smile'; }
  if (id === 'mars' && t >= T.hop) { f.blush = 0.4; busy = true; if (t < T.in3 + 0.15) { f.mouth = 'wobble'; f.brow = -0.5; } }
  if (id === 'mercury') s.x -= 16 * eInOut(prog(t, T.hop + 0.3, T.in3));
  if (t >= T.in3 + 0.15) { f.mouth = id === 'mars' ? 'smile' : 'grin'; busy = true; }
  if (!busy && f.brow === null && f.mouth === 'smile') for (const tb of BL[id]) if (t >= tb && t < tb + 0.13) f.eyeOpen = 0.12;
  return s;
}

// ---------- décor, accessoires ----------
const RS = rng(11); const STARS = []; for (let i = 0; i < 260; i++) STARS.push([RS() * 2600 - 760, RS() * 3200 - 640, 0.8 + RS() * 2.4, RS() * TAU, RS()]);
const RF = rng(23); const FAR = []; for (let i = 0; i < 130; i++) FAR.push([RF() * 1280, RF() * 2120, 0.7 + RF() * 1.9, RF() * TAU, RF()]);
function drawSky() {
  const bg = g.createLinearGradient(0, 0, 0, H); bg.addColorStop(0, '#05061a'); bg.addColorStop(0.5, '#141046'); bg.addColorStop(1, '#2a1056');
  g.fillStyle = bg; g.fillRect(0, 0, W, H);
  const nb = g.createRadialGradient(540, 900, 60, 540, 900, 1000); nb.addColorStop(0, 'rgba(120,90,255,0.26)'); nb.addColorStop(1, 'rgba(120,90,255,0)'); g.fillStyle = nb; g.fillRect(0, 0, W, H);
}
const starCol = (hue, a) => (hue < 0.2 ? `rgba(255,214,170,${a})` : hue < 0.4 ? `rgba(170,205,255,${a})` : `rgba(255,255,255,${a})`);
function drawFar(t, cx, cy, z, dim = 1) {                              // étoiles lointaines : elles glissent peu quand la caméra bouge
  const k = 0.2 * Math.sqrt(z), ox = cx * k, oy = cy * k;
  for (const [bx, by, s, ph, hue] of FAR) { const x = ((bx - ox) % 1280 + 1280) % 1280 - 100, y = ((by - oy) % 2120 + 2120) % 2120 - 100; g.fillStyle = starCol(hue, (0.4 + 0.35 * Math.sin(t * 2 + ph)) * dim); g.beginPath(); g.arc(x, y, s, 0, TAU); g.fill(); }
}
function drawStars(t, z = 1) { const k = Math.pow(z, -0.6); for (const [x, y, s, ph, hue] of STARS) { g.fillStyle = starCol(hue, 0.45 + 0.4 * Math.sin(t * 2.2 + ph)); g.beginPath(); g.arc(x, y, s * k, 0, TAU); g.fill(); } }
function drawFrame(alpha, z) {
  if (alpha <= 0) return; g.save(); g.globalAlpha *= alpha; g.strokeStyle = '#ffffff'; g.lineWidth = 9 * Math.pow(z, -0.6); g.lineCap = 'round'; g.lineJoin = 'round'; const L = 78;
  for (const [x, y, dx, dy] of [[FR.x0, FR.y0, 1, 1], [FR.x1, FR.y0, -1, 1], [FR.x0, FR.y1, 1, -1], [FR.x1, FR.y1, -1, -1]]) { g.beginPath(); g.moveTo(x + dx * L, y); g.lineTo(x, y); g.lineTo(x, y + dy * L); g.stroke(); }
  g.restore();
}
function drawTear(x, y, s, a) { if (a <= 0) return; g.save(); g.globalAlpha *= a; g.fillStyle = '#7fd4ff'; g.beginPath(); g.moveTo(x, y - s * 1.5); g.quadraticCurveTo(x + s, y, x, y + s * 0.9); g.quadraticCurveTo(x - s, y, x, y - s * 1.5); g.fill(); g.fillStyle = 'rgba(255,255,255,0.8)'; g.beginPath(); g.arc(x - s * 0.22, y + s * 0.1, s * 0.2, 0, TAU); g.fill(); g.restore(); }
function star5(x, y, r, rot, fill) { g.save(); g.translate(x, y); g.rotate(rot); g.fillStyle = fill; g.beginPath(); for (let i = 0; i < 10; i++) { const rr2 = i % 2 ? r * 0.45 : r, a = i * Math.PI / 5 - Math.PI / 2; g.lineTo(Math.cos(a) * rr2, Math.sin(a) * rr2); } g.closePath(); g.fill(); g.restore(); }
function star4(x, y, r, a) { if (a <= 0) return; g.save(); g.translate(x, y); g.globalAlpha *= a; g.fillStyle = '#ffffff'; g.shadowColor = 'rgba(255,170,210,0.95)'; g.shadowBlur = 14 * ZS; g.beginPath(); for (let i = 0; i < 8; i++) { const rr2 = i % 2 ? r * 0.18 : r, an = i * Math.PI / 4; g.lineTo(Math.cos(an) * rr2, Math.sin(an) * rr2); } g.closePath(); g.fill(); g.restore(); }
function burst(x, y, t, t0, k = 1) { const d = t - t0; if (d < 0 || d > 0.38) return; const p = d / 0.38; g.save(); g.translate(x, y); g.globalAlpha = 1 - p; g.fillStyle = '#fff6c2'; g.beginPath(); for (let i = 0; i < 16; i++) { const rr2 = (i % 2 ? 30 : 76) * (0.5 + p) * k, a = i * Math.PI / 8; g.lineTo(Math.cos(a) * rr2, Math.sin(a) * rr2); } g.closePath(); g.fill(); g.strokeStyle = '#ff9a3d'; g.lineWidth = 5; g.stroke(); g.restore(); }
function puff(x, y, t, t0) { const d = t - t0; if (d < 0 || d > 0.4) return; const p = d / 0.4; g.fillStyle = `rgba(222,216,255,${0.55 * (1 - p)})`; for (const sx of [-1, 1]) for (let k = 0; k < 2; k++) { g.beginPath(); g.arc(x + sx * (16 + 38 * p + k * 15), y - k * 7 - 9 * p, 8 - 3 * k + 5 * p, 0, TAU); g.fill(); } }
function bulb(x, y, s) { if (s <= 0) return; g.save(); g.translate(x, y); g.scale(s, s); g.shadowColor = 'rgba(255,220,90,0.95)'; g.shadowBlur = 22 * ZS; g.fillStyle = '#ffe066'; g.beginPath(); g.arc(0, -6, 15, 0, TAU); g.fill(); g.shadowBlur = 0; g.fillStyle = '#c9ccd8'; rr(-7, 8, 14, 10, 3); g.strokeStyle = '#ffe066'; g.lineWidth = 3; g.lineCap = 'round'; for (const a of [-2.4, -1.57, -0.74]) { g.beginPath(); g.moveTo(Math.cos(a) * 22, -6 + Math.sin(a) * 22); g.lineTo(Math.cos(a) * 31, -6 + Math.sin(a) * 31); g.stroke(); } g.restore(); }
function mark(x, y, s, ok) {
  if (s <= 0) return; g.save(); g.translate(x, y); g.scale(s, s); g.fillStyle = ok ? '#22c55e' : '#ef4444'; g.shadowColor = ok ? 'rgba(34,197,94,0.8)' : 'rgba(239,68,68,0.8)'; g.shadowBlur = 18 * ZS; g.beginPath(); g.arc(0, 0, 30, 0, TAU); g.fill(); g.shadowBlur = 0;
  g.strokeStyle = '#ffffff'; g.lineWidth = 8; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath();
  if (ok) { g.moveTo(-13, 1); g.lineTo(-3, 11); g.lineTo(14, -9); } else { g.moveTo(-11, -11); g.lineTo(11, 11); g.moveTo(11, -11); g.lineTo(-11, 11); } g.stroke(); g.restore();
}
function miniHeart(x, y, s, a, col = '#ff5c8d') { if (a <= 0) return; g.save(); g.globalAlpha *= a; g.fillStyle = col; g.shadowColor = 'rgba(255,92,141,0.8)'; g.shadowBlur = 8 * ZS; heartPath(x, y, s); g.fill(); g.restore(); }

// ---------- Pluton ----------
const SPR = document.createElement('canvas'); SPR.width = SPR.height = 512; const SG = SPR.getContext('2d');
function drawTrail(t) {
  for (const [a, b] of [[T.dash, T.in1], [T.bump1, T.land1], [T.exit1, T.exit1 + 0.32], [T.flick, T.land2]]) {
    if (t <= a || t >= b + 0.06) continue;
    for (let k = 3; k >= 1; k--) { const tk = t - k * 0.035; if (tk < a) continue; const q = plutoPose(Math.min(tk, b - 0.001)); g.fillStyle = `rgba(236,210,182,${0.3 / k})`; g.beginPath(); g.arc(q.x, q.y, PR * (1 - 0.13 * k), 0, TAU); g.fill(); }
  }
}
function drawPlutoGhost(t) {                                           // sur la photo : il s'efface
  const r = PR, k = prog(t, T.eight, T.freeze), on = t >= T.eight, fl = Math.sin(t * 38) > 0.2 ? 1 : 0.78, a = on ? lerp(1, 0.72, k) * fl : 1;
  const main = g, zs = ZS; g = SG; ZS = 4; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, 512, 512); g.translate(256, 256); g.scale(4, 4);
  body('pluto', r, { glow: 0.3 * (1 - k), beat: 0 }); face(r, plutoFace(t, 2)); g = main; ZS = zs;
  const jx = on ? (hash(Math.floor(t * 15)) - 0.5) * 5 * k : 0;
  g.save(); g.globalAlpha = a; g.drawImage(SPR, S3[0] - 64 + jx, S3[1] - 64, 128, 128); g.restore();
  g.save(); g.translate(S3[0], S3[1]); g.rotate(t * 1.6); g.strokeStyle = `rgba(255,60,90,${0.95 * prog(t, T.eight, T.eight + 0.25)})`; g.lineWidth = 3.2; g.setLineDash([9, 7]); g.beginPath(); g.arc(0, 0, r * 1.5, 0, TAU); g.stroke(); g.restore();
  for (let i = 0; i < 9; i++) { const ph = (t * 0.9 + i / 9) % 1, x = S3[0] + (hash(i * 7 + 3) - 0.5) * r * 2.2 + Math.sin(t * 3 + i) * 3, y = S3[1] + r * 0.2 - ph * r * 2.6; g.fillStyle = `rgba(250,232,212,${(1 - ph) * 0.9 * k})`; g.beginPath(); g.arc(x, y, 1.6 + 1.6 * hash(i + 11), 0, TAU); g.fill(); }
}
function drawPluto(t, pp, photo) {
  const r = PR;
  if (photo === 2) { drawPlutoGhost(t); return; }
  const f = plutoFace(t, photo), hs = heartState(t, photo);
  const disg = !photo && t >= T.in2 && t < T.land2, ringOn = disg && t < T.slip, mustOn = disg && t < T.must;
  if (!photo && hs.glow > 0.05) { const R = r * (2.6 + 0.5 * hs.beat), gl = g.createRadialGradient(pp.x, pp.y, r * 0.5, pp.x, pp.y, R); gl.addColorStop(0, `rgba(255,96,160,${0.42 * hs.glow})`); gl.addColorStop(1, 'rgba(255,96,160,0)'); g.fillStyle = gl; g.beginPath(); g.arc(pp.x, pp.y, R, 0, TAU); g.fill(); }
  g.save(); g.translate(pp.x, pp.y); g.rotate(pp.rot); g.scale(pp.sx, pp.sy);
  if (ringOn) ringOf(r, false, '#c9a36a', '#8c6a3c', -0.22, 1.7, 0.4, 0.22);
  body('pluto', r, hs); face(r, f);
  if (ringOn) ringOf(r, true, '#d9b47a', '#9c7848', -0.22, 1.7, 0.4, 0.22);
  if (mustOn) moustache(r, f);
  g.restore();
  if (photo) return;
  // le faux anneau et la fausse moustache tombent
  if (disg && t >= T.slip) { const d = t - T.slip, y = pp.y + 4 + 900 * d * d; if (y < 2100) { g.save(); g.translate(S2[0] + 26 * d, y); g.rotate(-0.22 + d * 2.4); ringOf(r, false, '#c9a36a', '#8c6a3c', 0, 1.7, 0.4, 0.22); ringOf(r, true, '#d9b47a', '#9c7848', 0, 1.7, 0.4, 0.22); g.restore(); } }
  if (t >= T.must && t < T.must + MUST_FALL) { const u = (t - T.must) / MUST_FALL, nb = PL.neptune, ny = nb.y + Math.sin(t * 1.7 + 3 * 1.3) * 5, k = lerp(1, 1.25, u); g.save(); g.translate(lerp(S2[0] - 3, nb.x, u), lerp(S2[1] + r * 0.2, ny + nb.r * NM, u * u)); g.rotate(Math.sin(u * 9) * 0.6 * (1 - u)); g.scale(k, k); moustache(r, { ox: 0, oy: -0.3 }); g.restore(); }
  // étoiles du vertige
  for (const [a, b] of [[T.land1, T.sad1], [T.land2, T.sad2]]) if (t >= a && t < b) for (let k = 0; k < 3; k++) { const an = t * 7 + k * TAU / 3; star5(pp.x + Math.cos(an) * r * 1.15, pp.y - r * 1.25 + Math.sin(an) * r * 0.3, 8.5, an, '#ffe066'); }
  // larmes
  for (const [t0, side] of [[4.72, 1], [11.75, -1]]) { const d = t - t0; if (d > 0 && d < 0.6) drawTear(pp.x + (side > 0 ? 0.29 : -0.45) * r, pp.y + r * 0.12 + d * d * 210, 6.5, 1 - prog(d, 0.4, 0.6)); }
  { const d = (t - 12.25) / 0.5; if (d > 0 && d < 1) { const e = eIn2(d); drawTear(pp.x + lerp(0.29, 0.44, e) * r, pp.y + lerp(0.12, 0.44, e) * r, 6.5, 1); } }
  // la larme touche le cœur : étincelle
  { const d = t - T.spark; if (d >= 0 && d < 0.45) star4(pp.x + r * 0.44, pp.y + r * 0.48, r * (0.35 + 0.95 * eOut3(d / 0.45)), 0.95 * (1 - d / 0.45)); }
  if (t >= T.idea && t < T.exit1 + 0.1) bulb(pp.x + 2, pp.y - r * 1.95, pop(t, T.idea, 0.22));
  if (t >= T.must + 0.25 && t < T.flick) { const d = (t - T.must - 0.25) % 0.7; drawTear(pp.x + r * 0.95, pp.y - r * 0.6 + d * 28, 6, 1 - prog(d, 0.45, 0.7)); }
  for (const [t0, dx] of [[13.6, -18], [13.85, 22], [14.1, -4], [14.35, 26], [14.7, -22], [15.05, 12]]) { const d = t - t0; if (d > 0 && d < 1.0) miniHeart(pp.x + dx + Math.sin(d * 6) * 6, pp.y - r * 1.25 - d * 80, 15 + 8 * d, 1 - prog(d, 0.6, 1.0)); }
  // étiquette du nom
  const na = 1 - prog(t, 0.68, 0.84);
  if (na > 0) { const by = pp.y - r - 15; g.save(); g.globalAlpha = na; g.fillStyle = 'rgba(8,10,28,0.88)'; rr(pp.x - 52, by - 32, 104, 32, 16); g.beginPath(); g.moveTo(pp.x - 8, by - 1); g.lineTo(pp.x + 8, by - 1); g.lineTo(pp.x, by + 10); g.closePath(); g.fill(); text('PLUTO', pp.x + 1.2, by - 7.5, { size: 21, fill: '#ffd84a', ls: 2.4 }); g.restore(); }
}
function drawPlanet(id, s) {
  g.save(); g.translate(s.x, s.y); g.rotate(s.rot); g.scale(s.sx, s.sy); const rt = -0.2 + s.ringRot;
  if (id === 'saturn') ringOf(s.r, false, '#f1dca6', '#a8894e', rt);
  if (id === 'uranus') ringOf(s.r, false, '#d6f6fa', '#7fc6d0', 1.25, 1.5, 0.3, 0.07);
  body(id, s.r); face(s.r, s.f);
  if (id === 'saturn') ringOf(s.r, true, '#fbeab8', '#b3945a', rt);
  if (id === 'uranus') ringOf(s.r, true, '#e4fbfd', '#8ad0da', 1.25, 1.5, 0.3, 0.07);
  if (s.must) { g.save(); g.translate(0, s.r * NM); g.scale(1.25, 1.25); moustache(PR, { ox: 0, oy: -0.3 }); g.restore(); }
  g.restore();
}
function drawWorld(t, photo) {
  const pp = photo ? { x: S3[0], y: S3[1] + Math.sin(t * 3.2 + 2) * 2.6, rot: 0, sx: 1, sy: 1 } : plutoPose(t);
  for (const id of ORDER) drawPlanet(id, planetState(id, t, pp, photo));
  if (!photo) {
    if (t >= T.ok && t < T.hop + 0.5) mark(PL.jupiter.x + 150, PL.jupiter.y - 150, pop(t, T.ok + 0.05) * (1 - prog(t, T.hop + 0.2, T.hop + 0.5)), true);
    drawTrail(t); puff(P0[0], P0[1] + PR, t, T.land1); puff(P0[0], P0[1] + PR, t, T.land2); puff(S3[0], S3[1] + PR, t, T.in1); puff(S3[0], S3[1] + PR, t, T.in3);
  }
  drawPluto(t, pp, photo);
  if (!photo) { burst(S3[0] + 30, S3[1] - 40, t, T.bump1); burst(S2[0] - 34, S2[1] - 4, t, T.flick, 1.1); }
}

// ---------- caméra ----------
const CP = [846, 1386.6, 4.6], CS = [775, 775, 2.1], CA = [640, 1150, 1.45], CW = [540, 940, 1];
const MUST_FALL = 0.6, NM = 0.14;                                    // la fausse moustache tombe… sur Neptune
const CP2 = [846, 1386.6, 5.0], CP3 = [846, 1386.6, 5.3];
const CAM = [[0, ...CP], [T.pull, ...CP], [0.92, ...CW], [1.95, ...CW], [2.3, ...CA], [3.72, ...CA], [4.1, ...CP], [5.55, ...CP2], [6.1, ...CS], [10.2, ...CS], [10.55, ...CW], [11.0, ...CW], [11.4, ...CP], [14.4, ...CP3], [14.8, ...CW], [24, ...CW]];
function camAt(t) { for (let i = 1; i < CAM.length; i++) if (t <= CAM[i][0]) { const a = CAM[i - 1], b = CAM[i], lin = a[1] === b[1] && a[2] === b[2] && a[3] !== b[3], p = lin ? prog(t, a[0], b[0]) : eInOut(prog(t, a[0], b[0])), z = Math.exp(lerp(Math.log(a[3]), Math.log(b[3]), p)); const q = a[3] === b[3] ? p : (1 / a[3] - 1 / z) / (1 / a[3] - 1 / b[3]); return [lerp(a[1], b[1], q), lerp(a[2], b[2], q), z]; } return [CW[0], CW[1], 1]; }
const SHAKES = [[T.bump1, 14], [T.flick, 16], [T.land1, 9], [T.land2, 9], [T.in3, 5]];

// ---------- habillage ----------
function drawChip() {
  const y = 230, h = 68, w = 300, x = 540 - w / 2; g.save();
  g.fillStyle = 'rgba(8,10,26,0.66)'; rr(x, y - h / 2, w, h, 34); g.strokeStyle = 'rgba(255,255,255,0.34)'; g.lineWidth = 2; g.beginPath(); g.roundRect(x, y - h / 2, w, h, 34); g.stroke();
  g.save(); g.translate(x + 44, y); body('pluto', 20, { glow: 0.9, beat: 0 }); g.restore();
  text('PLUTO · EP. 1', x + 76, y + 13, { fam: 'Space Grotesk', weight: 700, size: 32, align: 'left' }); g.restore();
}
function drawTitle(t) {                                                // les mots-clés à l'écran dès la 1re image
  const o = prog(t, 1.82, 2.02); if (o >= 1) return; const up = -34 * eIn2(o);
  g.save(); g.globalAlpha = 1 - o;
  text('THE SOLAR SYSTEM', 543, 346 + up, { fam: 'Space Grotesk', weight: 700, size: 52, fill: '#9fe8ff', ls: 6 });
  text('FAMILY PHOTO', 540, 470 + up, { size: 124, fill: '#ffffff', glow: 'rgba(130,100,255,0.95)', glowBlur: 34 });
  g.restore();
}
function cameraIcon(x, y, a) { g.save(); g.globalAlpha *= a; g.translate(x, y); g.fillStyle = '#ffffff'; g.shadowColor = 'rgba(53,224,255,0.9)'; g.shadowBlur = 22; rr(-38, -22, 76, 52, 11); rr(-15, -33, 30, 16, 5); g.shadowBlur = 0; g.fillStyle = '#12143a'; g.beginPath(); g.arc(0, 4, 16, 0, TAU); g.fill(); g.fillStyle = '#35e0ff'; g.beginPath(); g.arc(0, 4, 8.5, 0, TAU); g.fill(); g.restore(); }
function drawCount(t) {
  for (const [t0, ch] of COUNT) { const d = t - t0; if (d < 0 || d > 0.46) continue; const s = 1 + 0.45 * Math.exp(-d / 0.07), a = 1 - prog(d, 0.36, 0.46);
    g.save(); g.translate(502, 548); g.scale(0.8, 0.8); cameraIcon(0, 0, a); g.restore(); g.save(); g.translate(584, 548); g.scale(s, s); text(ch, 0, 45.5, { size: 100, fill: '#ffffff', glow: 'rgba(53,224,255,0.9)', glowBlur: 30, alpha: a, outline: 'rgba(6,8,30,0.85)', ow: 9 }); g.restore(); }
}
function tallyPop(t, t0) { if (t < t0) return 0; const d = t - t0; return 1 + 1.7 * Math.exp(-d / 0.09) * Math.cos(d * 9); }
function drawTally(t) { mark(126, 396, tallyPop(t, T.bump1 + 0.25), false); mark(202, 396, tallyPop(t, T.flick + 0.25), false); mark(278, 396, tallyPop(t, T.ok + 0.1), true); }
function flashA(t) { const d = t - T.flash; return d < 0 ? 0 : 1 - prog(d, 0.04, 0.42); }
function vignette(extra = 0) { const vg = g.createRadialGradient(540, 930, 520, 540, 930, 1380); vg.addColorStop(0, `rgba(0,0,0,${extra})`); vg.addColorStop(1, `rgba(0,0,0,${0.6 + extra * 0.4})`); g.fillStyle = vg; g.fillRect(0, 0, W, H); }

// ---------- la photo ----------
const PC = [510, 925], PROT = -0.045, PZ = [600, 1215], PB = [540, 960];
function drawCounter(t) {                                              // « ♥ 9 » puis « 8 »
  const y = FR.y1 + 71, s = pop(t, T.nine, 0.3); if (s <= 0) return; const dead = t >= T.eight, k = prog(t, T.strike, T.eight);
  const sh = (t >= T.strike && !dead) ? Math.sin(t * 70) * 3 : 0, p8 = dead ? 1 + 0.6 * Math.exp(-(t - T.eight) / 0.08) : 1;
  g.save(); g.translate(600, y); g.scale(s, s);
  g.save(); g.fillStyle = dead ? '#b9a9b4' : '#ff4d7d'; heartPath(-52, 2, 62); g.fill();
  if (dead) { g.strokeStyle = '#fbf8f0'; g.lineWidth = 5; g.lineJoin = 'miter'; g.beginPath(); g.moveTo(-50, -20); g.lineTo(-60, -6); g.lineTo(-46, 4); g.lineTo(-56, 30); g.stroke(); } g.restore();
  g.save(); g.translate(34 + sh, 0); g.scale(p8, p8); text(dead ? '8' : '9', 0, 36, { size: 80, fill: dead ? '#e11d48' : '#2a1c3a' }); g.restore();
  if (!dead && k > 0) { g.strokeStyle = '#e11d48'; g.lineWidth = 9; g.lineCap = 'round'; g.beginPath(); g.moveTo(4, 38); g.lineTo(lerp(4, 66, eOut3(k)), lerp(38, -40, eOut3(k))); g.stroke(); }
  g.restore();
}
function drawPhotoScene(t) {
  const d = t - T.pola, pin = eBack(prog(d, 0, 0.42)), p = eInOut(prog(t, T.push, T.eight));
  const s = lerp(1.3, 0.88, pin) * lerp(1, 1.7 / 0.88, p) * (1 + 0.035 * prog(t, T.eight, DUR));
  drawFar(T.flash, 540, 960, 1, 0.7); g.fillStyle = `rgba(2,2,10,${0.5 + 0.2 * p})`; g.fillRect(0, 0, W, H);
  g.save(); g.translate(lerp(PC[0], PB[0], p), lerp(PC[1], PB[1], p)); g.rotate(PROT * prog(d, 0, 0.42) + 0.013 * Math.sin(t * 2.6) * (1 - p)); g.scale(s, s); g.translate(-lerp(PC[0], PZ[0], p), -lerp(PC[1], PZ[1], p)); ZS = s;
  g.save(); g.shadowColor = 'rgba(0,0,0,0.6)'; g.shadowBlur = 50 * ZS; g.shadowOffsetY = 22 * ZS; g.fillStyle = '#fbf8f0'; rr(FR.x0 - 30, FR.y0 - 30, FR.x1 - FR.x0 + 60, FR.y1 - FR.y0 + 172, 14); g.restore();
  g.save(); g.beginPath(); g.rect(FR.x0, FR.y0, FR.x1 - FR.x0, FR.y1 - FR.y0); g.clip();
  const bg = g.createLinearGradient(0, FR.y0, 0, FR.y1); bg.addColorStop(0, '#0a0b2a'); bg.addColorStop(1, '#2a1056'); g.fillStyle = bg; g.fillRect(FR.x0, FR.y0, FR.x1 - FR.x0, FR.y1 - FR.y0);
  drawStars(T.flash, 1); drawWorld(t, t >= T.eight ? 2 : 1);
  if (t >= T.eight) { g.fillStyle = `rgba(255,30,70,${0.1 * prog(t, T.eight, T.freeze)})`; g.fillRect(FR.x0, FR.y0, FR.x1 - FR.x0, FR.y1 - FR.y0); }
  g.restore();
  drawCounter(t);
  g.restore(); ZS = 1;
  if (p < 1) for (const [i, x, y, r] of [[0, 96, 520, 34], [1, 968, 610, 26], [2, 84, 1290, 24], [3, 972, 1330, 32], [4, 560, 446, 22], [5, 300, 1450, 20]]) star4(x, y, r, Math.max(0, Math.sin((t - T.pola) * 5.2 + i * 1.9)) * (1 - p) * prog(d, 0.15, 0.4));
}
function drawEnd(t) {
  if (t < T.freeze) return;
  const dq = t - T.freeze, s = pop(t, T.freeze, 0.26), wob = Math.sin(dq * 9) * 0.07 * Math.exp(-dq / 0.7);
  g.save(); g.translate(548, 912); g.rotate(-0.06 + wob); g.scale(s, s); text('?', 0, 0, { size: 210, fill: '#ffffff', glow: 'rgba(255,50,90,0.95)', glowBlur: 44, outline: '#2a0614', ow: 16 }); g.restore();
  const s2 = pop(t, T.pill, 0.3), pul = 1 + 0.07 * Math.sin(t * 9);
  if (s2 > 0) { g.save(); g.translate(540, 1436); g.scale(s2, s2); g.fillStyle = 'rgba(8,10,26,0.92)'; rr(-250, -58, 500, 116, 58); g.strokeStyle = 'rgba(255,255,255,0.5)'; g.lineWidth = 3; g.beginPath(); g.roundRect(-250, -58, 500, 116, 58); g.stroke();
    text('EP. 2', -168, 26, { size: 76, fill: '#ffd84a', align: 'left', ls: 2 });
    g.strokeStyle = '#ffffff'; g.lineWidth = 10; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(22, 0); g.lineTo(84, 0); g.moveTo(62, -22); g.lineTo(86, 0); g.lineTo(62, 22); g.stroke();
    g.save(); g.translate(172, 0); g.scale(pul, pul); g.fillStyle = '#ff2d55'; g.shadowColor = 'rgba(255,45,85,0.9)'; g.shadowBlur = 24; g.beginPath(); g.arc(0, 0, 40, 0, TAU); g.fill(); g.shadowBlur = 0; g.strokeStyle = '#fff'; g.lineWidth = 9; g.beginPath(); g.moveTo(-17, 0); g.lineTo(17, 0); g.moveTo(0, -17); g.lineTo(0, 17); g.stroke(); g.restore();
    g.restore(); }
}

window.renderAt = function (t) {
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; ZS = 1;
  drawSky();
  if (t < T.pola) {
    const [cx, cy, z] = camAt(t), fr = Math.floor(t * FPS + 0.5); let shx = 0, shy = 0;
    for (const [t0, amp] of SHAKES) { const d = t - t0; if (d >= 0 && d < 0.35) { const a = amp * Math.exp(-d / 0.1); shx += (hash(fr * 3 + 1) - 0.5) * 2 * a; shy += (hash(fr * 3 + 2) - 0.5) * 2 * a; } }
    drawFar(t, cx, cy, z);
    g.save(); g.translate(W / 2 + shx, H / 2 + shy); g.scale(z, z); g.translate(-cx, -cy); ZS = z;
    drawStars(t, z); drawFrame(lerp(0.9, 0, prog(z, 1.6, 3.2)), z); drawWorld(t, 0);
    g.restore(); ZS = 1;
    vignette(); drawChip(); drawTitle(t); drawTally(t); drawCount(t);
  } else { drawPhotoScene(t); vignette(0.1 * prog(t, T.eight, T.freeze)); drawChip(); drawEnd(t); }
  const fa = flashA(t); if (fa > 0) { g.fillStyle = `rgba(255,255,255,${fa})`; g.fillRect(0, 0, W, H); }
  return true;
};
window.frameJPEG = function (t) { window.renderAt(t); return cv.toDataURL('image/jpeg', 0.92).slice(23); };
const SCENES = []; for (let i = 0; i < 8; i++) SCENES.push(['p' + i, i * 3, Math.min(DUR, (i + 1) * 3)]);
window.META = { W, H, DUR, FPS, scenes: SCENES };
// Photo de profil : Pluton en gros plan, son cœur allumé
window.avatarPNG = function () {
  const c2 = document.createElement('canvas'); c2.width = 1080; c2.height = 1080; const main = g; g = c2.getContext('2d'); ZS = 1;
  const bg = g.createRadialGradient(540, 470, 60, 540, 540, 820); bg.addColorStop(0, '#3a2a9a'); bg.addColorStop(0.55, '#191250'); bg.addColorStop(1, '#070722'); g.fillStyle = bg; g.fillRect(0, 0, 1080, 1080);
  const R = rng(3); for (let i = 0; i < 60; i++) { g.fillStyle = `rgba(255,255,255,${0.4 + R() * 0.6})`; g.beginPath(); g.arc(R() * 1080, R() * 1080, 1.5 + R() * 4, 0, TAU); g.fill(); }
  g.save(); g.translate(540, 560); const r = 320;
  const gl = g.createRadialGradient(0, 0, r * 0.8, 0, 0, r * 1.55); gl.addColorStop(0, 'rgba(255,110,160,0.42)'); gl.addColorStop(1, 'rgba(255,110,160,0)'); g.fillStyle = gl; g.beginPath(); g.arc(0, 0, r * 1.55, 0, TAU); g.fill();
  body('pluto', r, { glow: 1, beat: 0 });
  face(r, { gx: 0.1, gy: -0.2, brow: null, mouth: 'grin', eyeOpen: 1, eyeScale: 1.05, sparkle: true, blush: 0.55, big: true, ox: -0.08, oy: -0.1 });
  g.restore(); g = main; return c2.toDataURL('image/png').slice(22);
};
