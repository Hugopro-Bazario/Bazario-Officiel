// « La nuit NBA en 1 minute » : animation canvas pilotée par window.DATA (voir build_recap.py).
const W = 1080, H = 1920, FPS = 30;
const D = window.DATA;
const TL = D.timeline;                       // [[nom, t0, t1, type, index], ...]
const DUR = TL[TL.length - 1][2];
const cv = document.getElementById('c');
const ctx = cv.getContext('2d');
const EMO = "'Noto Color Emoji'";
const YEL = '#FFD60A', WHITE = '#FFFFFF', GREY = '#9AA6C2';

const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const eo = x => 1 - Math.pow(1 - clamp(x, 0, 1), 3);              // ease out cubic
const eio = x => { x = clamp(x, 0, 1); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const back = x => { x = clamp(x, 0, 1); const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };

function font(w, px, fam) { return `${w} ${px}px ${fam === 'A' ? "Anton" : "'Space Grotesk'"}, ${EMO}`; }
function txt(s, x, y, f, col, align = 'left', maxW = 0, alpha = 1) {
  ctx.save(); ctx.globalAlpha *= alpha; ctx.font = f; ctx.fillStyle = col; ctx.textAlign = align; ctx.textBaseline = 'alphabetic';
  if (maxW) { const w = ctx.measureText(s).width; if (w > maxW) { const k = maxW / w; ctx.translate(x, y); ctx.scale(k, k); ctx.fillText(s, align === 'center' ? 0 : 0, 0); ctx.restore(); return; } }
  ctx.fillText(s, x, y); ctx.restore();
}
function rr(x, y, w, h, r, fill, alpha = 1) {
  ctx.save(); ctx.globalAlpha *= alpha; ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); ctx.fillStyle = fill; ctx.fill(); ctx.restore();
}

function background(t) {
  const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#070B18'); g.addColorStop(.55, '#0E1730'); g.addColorStop(1, '#070B18');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  // lignes de terrain qui dérivent doucement
  ctx.save(); ctx.strokeStyle = 'rgba(255,255,255,0.05)'; ctx.lineWidth = 6;
  const dy = (t * 18) % 400;
  ctx.beginPath(); ctx.arc(W / 2, 1650 + dy * .2, 520, Math.PI, 2 * Math.PI); ctx.stroke();
  ctx.beginPath(); ctx.arc(W / 2, 1650 + dy * .2, 180, 0, 2 * Math.PI); ctx.stroke();
  ctx.strokeStyle = 'rgba(255,214,10,0.05)'; ctx.lineWidth = 3;
  for (let i = -2; i < 8; i++) { ctx.beginPath(); ctx.moveTo(-200, i * 400 + dy); ctx.lineTo(W + 200, i * 400 + dy - 260); ctx.stroke(); }
  ctx.restore();
}

function header(t) {
  // barre de progression (retient le spectateur jusqu'au bout)
  rr(60, 196, W - 120, 10, 5, 'rgba(255,255,255,0.15)');
  rr(60, 196, (W - 120) * clamp(t / DUR, 0, 1), 10, 5, YEL);
  txt(D.header || '🏀 LA NUIT NBA', 60, 262, font(700, 34, 'S'), WHITE, 'left', 600);
  txt(D.date_label, W - 60, 262, font(500, 34, 'S'), GREY, 'right');
}

function sceneAlpha(lt, d) { return clamp(lt / .25, 0, 1) * clamp((d - lt) / .2, 0, 1); }
function slide(lt) { return (1 - eo(lt / .4)) * 140; }

function drawIntro(lt, d) {
  const a = sceneAlpha(lt, d);
  const s1 = back(lt / .5), s2 = back((lt - .25) / .5);
  ctx.save(); ctx.globalAlpha = a;
  ctx.save(); ctx.translate(W / 2, 560); ctx.scale(s1, s1); txt(D.title1 || 'LA NUIT NBA', 0, 0, font(400, 160, 'A'), WHITE, 'center', 960); ctx.restore();
  ctx.save(); ctx.translate(W / 2, 700); ctx.scale(s2, s2); txt(D.title2 || 'EN 1 MINUTE ⏱️', 0, 0, font(400, 112, 'A'), YEL, 'center', 960); ctx.restore();
  const k = eo((lt - .7) / .5);
  rr(60, 820 + (1 - k) * 80, W - 120, 430, 36, 'rgba(255,255,255,0.07)', k);
  txt(D.hook.big, W / 2, 1060 + (1 - k) * 80, font(400, 210, 'A'), YEL, 'center', 900, k);
  txt(D.hook.small, W / 2, 1170 + (1 - k) * 80, font(600, 50, 'S'), WHITE, 'center', 900, k);
  ctx.restore();
}

function teamRow(tm, y, lt, delay, win) {
  const k = eo((lt - delay) / .45), off = (1 - k) * 160;
  const dim = win ? 1 : .55;
  rr(60 + off, y, 880, 200, 30, 'rgba(255,255,255,0.06)', k);
  rr(60 + off, y, 24, 200, 12, tm.color || '#888', k);
  txt(tm.abbr, 110 + off, y + 118, font(400, 96, 'A'), WHITE, 'left', 0, k * dim);
  txt(tm.name, 112 + off, y + 172, font(600, 40, 'S'), GREY, 'left', 380, k * dim);
  const n = Math.round(tm.score * eo((lt - delay - .2) / 1.2));
  txt(String(n), 900 + off, y + 150, font(400, 150, 'A'), win ? YEL : WHITE, 'right', 0, k * dim);
  if (win && lt > delay + 1.5) txt('✅', 560 + off, y + 128, font(400, 70, 'A'), WHITE, 'left', 0, eo((lt - delay - 1.5) / .3));
}

function drawGame(lt, d, i) {
  const g = D.games[i], a = sceneAlpha(lt, d);
  ctx.save(); ctx.globalAlpha = a; ctx.translate(slide(lt), 0);
  txt(D.games.length > 1 ? `MATCH ${i + 1}/${D.games.length}` : 'LE MATCH', 60, 380, font(700, 40, 'S'), YEL);
  if (g.tag) txt(g.tag, 940, 380, font(600, 38, 'S'), WHITE, 'right', 520);
  const awayWin = g.away.score > g.home.score;
  teamRow(g.away, 430, lt, .15, awayWin);
  teamRow(g.home, 660, lt, .3, !awayWin);
  const k = eo((lt - 1.4) / .5);
  rr(60, 920 + (1 - k) * 60, 880, 300, 30, 'rgba(255,214,10,0.12)', k);
  txt('⭐ ' + g.star.name, 100, 1030 + (1 - k) * 60, font(400, 76, 'A'), WHITE, 'left', 800, k);
  txt(g.star.line, 104, 1110 + (1 - k) * 60, font(600, 46, 'S'), YEL, 'left', 800, k);
  if (g.star.extra) txt(g.star.extra, 104, 1175 + (1 - k) * 60, font(500, 38, 'S'), GREY, 'left', 800, k);
  if (g.note) { const k2 = eo((lt - 2.3) / .4); rr(60, 1260, 880, 100, 26, 'rgba(255,255,255,0.08)', k2); txt(g.note, W / 2 - 50, 1325, font(700, 44, 'S'), WHITE, 'center', 820, k2); }
  ctx.restore();
}

function drawTop(lt, d) {
  const a = sceneAlpha(lt, d);
  ctx.save(); ctx.globalAlpha = a; ctx.translate(slide(lt), 0);
  txt('🔥 LE TOP DE LA NUIT', 60, 420, font(400, 96, 'A'), WHITE, 'left', 880);
  const mx = Math.max(...D.top.map(p => p.pts));
  D.top.forEach((p, j) => {
    const y = 520 + j * 250, k = eo((lt - .3 - j * .35) / .5);
    txt(`${j + 1}. ${p.name}`, 60, y + 60, font(400, 64, 'A'), WHITE, 'left', 860, k);
    txt(p.team, 62, y + 108, font(600, 36, 'S'), GREY, 'left', 0, k);
    const bw = 560 * (p.pts / mx) * eo((lt - .5 - j * .35) / 1.0);
    rr(60, y + 130, Math.max(bw, 1), 70, 20, p.color || YEL, k);
    txt(`${Math.round(p.pts * eo((lt - .5 - j * .35) / 1.0))} pts`, 80 + Math.max(bw, 1), y + 186, font(400, 64, 'A'), YEL, 'left', 0, k);
  });
  ctx.restore();
}

function drawFrench(lt, d) {
  const a = sceneAlpha(lt, d);
  ctx.save(); ctx.globalAlpha = a; ctx.translate(slide(lt), 0);
  txt('🇫🇷 LES FRANÇAIS', 60, 420, font(400, 104, 'A'), WHITE, 'left', 880);
  D.french.forEach((p, j) => {
    const y = 500 + j * 190, k = eo((lt - .3 - j * .3) / .45);
    rr(60, y, 880, 160, 28, 'rgba(255,255,255,0.07)', k);
    txt(p.name, 100, y + 72, font(400, 62, 'A'), WHITE, 'left', 520, k);
    txt(p.team, 102, y + 126, font(600, 34, 'S'), GREY, 'left', 0, k);
    txt(p.line, 900, y + 100, font(700, 46, 'S'), YEL, 'right', 380, k);
  });
  ctx.restore();
}

function drawTonight(lt, d) {
  const T = D.tonight, a = sceneAlpha(lt, d);
  ctx.save(); ctx.globalAlpha = a; ctx.translate(slide(lt), 0);
  txt('⏰ CE SOIR', 60, 420, font(400, 120, 'A'), WHITE, 'left', 880);
  if (T.title) txt(T.title, 62, 500, font(700, 46, 'S'), YEL, 'left', 880);
  T.games.forEach((g, j) => {
    const y = 560 + j * 230, k = eo((lt - .3 - j * .3) / .45);
    rr(60, y, 880, 200, 30, 'rgba(255,255,255,0.07)', k);
    txt(g.time, 100, y + 78, font(700, 44, 'S'), GREY, 'left', 0, k);
    txt(`${g.away}  🆚  ${g.home}`, 100, y + 150, font(400, 72, 'A'), WHITE, 'left', 800, k);
    if (g.fav) txt(g.fav, 900, y + 78, font(700, 40, 'S'), YEL, 'right', 520, k);
  });
  ctx.restore();
}

function drawOutro(lt, d) {
  const a = clamp(lt / .25, 0, 1), s = back(lt / .5);
  ctx.save(); ctx.globalAlpha = a;
  ctx.save(); ctx.translate(W / 2, 760); ctx.scale(s, s); txt('ABONNE-TOI 🔔', 0, 0, font(400, 150, 'A'), YEL, 'center', 960); ctx.restore();
  txt(D.outro, W / 2, 880, font(600, 50, 'S'), WHITE, 'center', 940, eo((lt - .4) / .4));
  if (D.signature) {
    const k = eo((lt - .6) / .4);
    rr(W / 2 - 330, 960 + (1 - k) * 40, 660, 130, 65, 'rgba(255,214,10,0.14)', k);
    txt(D.signature, W / 2, 1050 + (1 - k) * 40, font(400, 84, 'A'), WHITE, 'center', 600, k);
  }
  ctx.restore();
}

// Signature de Hugo sur toutes les images (sauf la fin, où elle est en grand)
function signature(t, type) {
  if (!D.signature || type === 'outro') return;
  const a = clamp(t / .4, 0, 1) * .92;
  ctx.save(); ctx.globalAlpha = a; ctx.font = font(700, 38, 'S');
  const label = '🏀 ' + D.signature, w = ctx.measureText(label).width + 64;
  rr(W / 2 - w / 2, 1418, w, 72, 36, 'rgba(0,0,0,0.38)');
  ctx.restore();
  txt(label, W / 2, 1467, font(700, 38, 'S'), WHITE, 'center', 0, a);
}

window.renderAt = function (t) {
  background(t);
  const sc = TL.find(s => t >= s[1] && t < s[2]) || TL[TL.length - 1];
  const lt = t - sc[1], d = sc[2] - sc[1];
  const type = sc[3];
  if (type === 'intro') drawIntro(lt, d);
  else if (type === 'game') drawGame(lt, d, sc[4]);
  else if (type === 'top') drawTop(lt, d);
  else if (type === 'french') drawFrench(lt, d);
  else if (type === 'tonight') drawTonight(lt, d);
  else if (type === 'outro') drawOutro(lt, d);
  header(t);
  signature(t, type);
};
window.frameJPEG = function (t) { window.renderAt(t); return cv.toDataURL('image/jpeg', 0.92).slice(23); };
window.META = { W, H, DUR, FPS, scenes: TL.map(s => [s[0], s[1], s[2]]) };
window.renderAt(0);
