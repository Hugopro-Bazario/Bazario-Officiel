// Vidéos NBA originales de Hugo (@cosmozoom.tv) : animation canvas pilotée par window.DATA (voir build_recap.py).
// v2 (08/12/2026) : fond animé, impacts (secousse), chiffres qui claquent, pulsations calées sur le tempo (D.bpm, 140 par défaut).
// v3 (09/12/2026, choix de Hugo) : accroche = le nom ou la phrase choc en énorme dès la 1re image (hook.title, voir drawIntro),
// et coupes nettes (petit flash + punch) au lieu du grand balayage jaune.
const W = 1080, H = 1920, FPS = 30;
const D = window.DATA;
const TL = D.timeline;                       // [[nom, t0, t1, type, index], ...]
const DUR = TL[TL.length - 1][2];
const BPM = D.bpm || 140, BEAT = 60 / BPM;
// 1re image = l'accroche déjà à l'écran (rien de vide au début) : l'intro démarre « en avance » de HOOK0 s.
// Garder la même valeur dans audio_recap.py (impact de l'intro).
const HOOK0 = 0.55;
const cv = document.getElementById('c');
const ctx = cv.getContext('2d');
const EMO = "'Noto Color Emoji'";
const YEL = '#FFD60A', WHITE = '#FFFFFF', GREY = '#9AA6C2';

const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const eo = x => 1 - Math.pow(1 - clamp(x, 0, 1), 3);              // ease out cubic
const back = x => { x = clamp(x, 0, 1); const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
const pulse = t => Math.exp(-(((t % BEAT) + BEAT) % BEAT) / BEAT * 5);   // 1 sur chaque temps, puis retombe
const rnd = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

function font(w, px, fam) { return `${w} ${px}px ${fam === 'A' ? "Anton" : "'Space Grotesk'"}, ${EMO}`; }
// texte, avec option de lueur (glow)
function txt(s, x, y, f, col, align = 'left', maxW = 0, alpha = 1, glow = 0, glowCol = null) {
  if (alpha <= 0.002) return;
  ctx.save(); ctx.globalAlpha *= alpha; ctx.font = f; ctx.fillStyle = col; ctx.textAlign = align; ctx.textBaseline = 'alphabetic';
  if (glow > 0) { ctx.shadowColor = glowCol || col; ctx.shadowBlur = glow; }
  if (maxW) { const w = ctx.measureText(s).width; if (w > maxW) { const k = maxW / w; ctx.translate(x, y); ctx.scale(k, k); ctx.fillText(s, 0, 0); ctx.restore(); return; } }
  ctx.fillText(s, x, y); ctx.restore();
}
function rr(x, y, w, h, r, fill, alpha = 1, glow = 0, glowCol = null) {
  if (alpha <= 0.002) return;
  ctx.save(); ctx.globalAlpha *= alpha; ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath();
  if (glow > 0) { ctx.shadowColor = glowCol || fill; ctx.shadowBlur = glow; }
  ctx.fillStyle = fill; ctx.fill(); ctx.restore();
}
function rrStroke(x, y, w, h, r, col, lw, alpha = 1, glow = 0) {
  if (alpha <= 0.002) return;
  ctx.save(); ctx.globalAlpha *= alpha; ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath();
  if (glow > 0) { ctx.shadowColor = col; ctx.shadowBlur = glow; }
  ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.stroke(); ctx.restore();
}
// texte qui « claque » : grossit puis se pose, avec une traînée
function slam(s, x, y, f, col, lt, delay, maxW, glow = 0) {
  const k = clamp((lt - delay) / 0.32, 0, 1);
  if (k <= 0) return;
  const sc = 2.1 - 1.1 * eo(k);
  for (const [g, a] of [[1.16, 0.12], [1.08, 0.22]]) {
    if (k < 1) { ctx.save(); ctx.translate(x, y); ctx.scale(sc * g, sc * g); txt(s, 0, 0, f, col, 'center', maxW, k * a); ctx.restore(); }
  }
  ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc); txt(s, 0, 0, f, col, 'center', maxW, k, glow); ctx.restore();
}

// ---------- scènes, impacts ----------
const sceneAt = t => TL.find(s => t >= s[1] && t < s[2]) || TL[TL.length - 1];
const IMPACTS = [];   // [temps, force]
TL.forEach((s, i) => {
  if (i > 0) IMPACTS.push([s[1], 9]);
  if (s[3] === 'intro') IMPACTS.push([s[1] + 0.7 - (s[1] === 0 ? HOOK0 : 0), 13]);
  if (s[3] === 'game') IMPACTS.push([s[1] + 1.45, 8]);
  if (s[3] === 'star') IMPACTS.push([s[1] + 1.05, 8]);
  if (s[3] === 'fact') IMPACTS.push([s[1] + 0.7, 11]);
  if (s[3] === 'duel') ((D.duels || [])[s[4]] || {rows: []}).rows.forEach((r, j) => IMPACTS.push([s[1] + 0.6 + 0.5 * j, 9]));
});
function shake(t) {
  let x = 0, y = 0;
  for (const [ti, a] of IMPACTS) {
    const d = t - ti;
    if (d >= 0 && d < 0.45) { const e = a * Math.exp(-d / 0.09); x += e * Math.sin(d * 95); y += e * Math.cos(d * 77); }
  }
  return [x, y];
}

// ---------- fond animé ----------
function teamTint(sc) {
  if (sc[3] !== 'game') return null;
  const g = D.games[sc[4]];
  return g ? [g.away.color || '#888', g.home.color || '#888'] : null;
}
function hexA(hex, a) {
  const h = hex.replace('#', ''); const n = parseInt(h.length === 3 ? h.split('').map(c => c + c).join('') : h, 16);
  return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`;
}
function background(t, sc) {
  const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#060A16'); g.addColorStop(.55, '#0E1730'); g.addColorStop(1, '#060A16');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  // lueurs qui bougent
  const glows = [[YEL, 0.10, 0.25 + 0.12 * Math.sin(t * 0.35), 0.30 + 0.06 * Math.cos(t * 0.27), 700],
                 ['#1E5BFF', 0.16, 0.80 + 0.10 * Math.cos(t * 0.31), 0.72 + 0.08 * Math.sin(t * 0.22), 800]];
  const tint = teamTint(sc);
  if (tint) { glows.push([tint[0], 0.22, 0.10, 0.36, 620]); glows.push([tint[1], 0.22, 0.92, 0.50, 620]); }
  for (const [c, a, fx, fy, r] of glows) {
    const rg = ctx.createRadialGradient(fx * W, fy * H, 0, fx * W, fy * H, r);
    rg.addColorStop(0, c.startsWith('#') ? hexA(c, a * (1 + 0.35 * pulse(t))) : c); rg.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = rg; ctx.fillRect(0, 0, W, H);
  }
  // terrain qui dérive
  ctx.save(); ctx.strokeStyle = 'rgba(255,255,255,0.05)'; ctx.lineWidth = 6;
  const dy = (t * 24) % 400;
  ctx.beginPath(); ctx.arc(W / 2, 1660 + dy * .2, 520, Math.PI, 2 * Math.PI); ctx.stroke();
  ctx.beginPath(); ctx.arc(W / 2, 1660 + dy * .2, 180, 0, 2 * Math.PI); ctx.stroke();
  ctx.strokeStyle = 'rgba(255,214,10,0.05)'; ctx.lineWidth = 3;
  for (let i = -2; i < 8; i++) { ctx.beginPath(); ctx.moveTo(-200, i * 400 + dy * 1.6); ctx.lineTo(W + 200, i * 400 + dy * 1.6 - 260); ctx.stroke(); }
  ctx.restore();
  // particules qui montent
  for (let i = 0; i < 48; i++) {
    const sp = 40 + rnd(i + 99) * 150, x = rnd(i) * W + 30 * Math.sin(t * 0.8 + i);
    const y = H + 60 - ((t * sp + rnd(i + 7) * (H + 120)) % (H + 120));
    const r = 1.5 + rnd(i + 3) * 4.5, a = 0.12 + 0.35 * rnd(i + 5);
    ctx.fillStyle = i % 3 ? `rgba(255,255,255,${a})` : `rgba(255,214,10,${a})`;
    ctx.beginPath(); ctx.arc(x, y, r, 0, 2 * Math.PI); ctx.fill();
  }
  // bande de lumière tous les 4 temps
  const ph = (t % (4 * BEAT)) / (4 * BEAT);
  ctx.save(); ctx.translate(-600 + ph * 2400, 0); ctx.rotate(0.35);
  const lg = ctx.createLinearGradient(-120, 0, 120, 0); lg.addColorStop(0, 'rgba(255,255,255,0)'); lg.addColorStop(.5, 'rgba(255,255,255,0.045)'); lg.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = lg; ctx.fillRect(-120, -600, 240, H + 1200); ctx.restore();
  // vignette
  const vg = ctx.createRadialGradient(W / 2, H / 2, 500, W / 2, H / 2, 1250); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.55)');
  ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);
}

// ---------- en-tête et signature ----------
function header(t) {
  rr(60, 196, W - 120, 10, 5, 'rgba(255,255,255,0.15)');
  rr(60, 196, (W - 120) * clamp(t / DUR, 0, 1), 10, 5, YEL, 1, 14, YEL);
  const b = 1 + 0.12 * pulse(t);
  ctx.save(); ctx.translate(76, 250); ctx.scale(b, b); txt('🏀', 0, 0, font(700, 34, 'S'), WHITE, 'center'); ctx.restore();
  txt((D.header || '🏀 LA NUIT NBA').replace(/^🏀\s*/, ''), 104, 262, font(700, 34, 'S'), WHITE, 'left', 560);
  txt(D.date_label, W - 60, 262, font(500, 34, 'S'), GREY, 'right');
}
function signature(t, type) {
  if (!D.signature || type === 'outro') return;
  // voix off (voix.py) : après l'accroche, les sous-titres prennent la place de la signature
  if (D.voix_on && type !== 'intro') return;
  const a = clamp(t / .4, 0, 1) * .92 * (D.voix_on ? clamp((TL[0][2] - t) / .25, 0, 1) : 1);
  ctx.save(); ctx.globalAlpha = a; ctx.font = font(700, 38, 'S');
  const label = '🏀 ' + D.signature, w = ctx.measureText(label).width + 64;
  ctx.restore();
  rr(W / 2 - w / 2, 1418, w, 72, 36, 'rgba(0,0,0,0.42)', a);
  rrStroke(W / 2 - w / 2, 1418, w, 72, 36, 'rgba(255,214,10,0.35)', 2, a);
  txt(label, W / 2, 1467, font(700, 38, 'S'), WHITE, 'center', 0, a);
}

// ---------- transitions ----------
// v3 (09/12/2026, choix de Hugo) : plus de grand balayage jaune plein écran (il cachait tout à ~3 s et ressemblait à une fin).
// Une coupe nette sur le temps : petit flash blanc, secousse et « punch » de la nouvelle scène (renderAt).
function transitionFX(t) {
  for (let i = 1; i < TL.length; i++) {
    const d = t - TL[i][1];
    if (d >= 0 && d < 0.1) { ctx.fillStyle = `rgba(255,255,255,${0.10 * (1 - d / 0.1)})`; ctx.fillRect(0, 0, W, H); }
  }
}

// Coupe : l'ancienne scène reste jusqu'au bout, puis s'efface en XF s pendant que la nouvelle arrive (fondu croisé,
// voir renderAt) : jamais d'image vide entre deux scènes. FADE = opacité de la scène qu'on dessine.
let FADE = 1;
const XF = 0.15;
function sceneAlpha(lt, d) { return FADE * clamp(lt / .05, 0, 1); }
function slideX(lt, from = 1) { return (1 - eo(lt / .38)) * 220 * from; }

// ---------- scènes ----------
// Accroche v3 (09/12/2026, choix de Hugo). Chiffres Buffer du 09/12 : nos vidéos originales étaient regardées 2 à 5 s
// en moyenne : on voyait d'abord un titre de rubrique (« LA NUIT NBA », « LE DÉBAT »), le nom du joueur en petit,
// puis un grand balayage jaune à 3 s. Maintenant, tout est lisible dès la 1re image :
//   hook.title = le nom du joueur ou la phrase choc, en ÉNORME (blanc) ; hook.big = le chiffre fou (jaune) ;
//   hook.small = le contexte ; hook.twist (facultatif) = la relance qui claque vers 1,3 s, sous la carte.
// La rubrique reste en petit dans l'en-tête. Sans hook.title : title1 + title2 (ancien titre), pour ne rien casser.
function titleLines(s) {
  const maxW = 940, meas = (x, px) => { ctx.font = font(400, px, 'A'); return ctx.measureText(x).width; };
  let lines = String(s).toLocaleUpperCase('fr-FR').split('\n').map(x => x.trim()).filter(Boolean);
  ctx.save();
  let px = 124;
  if (lines.length === 1) {
    const w1 = meas(lines[0], 150);
    if (w1 <= maxW * 1.15) px = clamp(150 * maxW / w1, 130, 190);   // 1 ligne : le plus grand possible (190 px au plus)
    else {                                                             // trop long : 2 lignes équilibrées
      const w = lines[0].split(/\s+/);
      let best = null;
      for (let i = 1; i < w.length; i++) {
        const l = [w.slice(0, i).join(' '), w.slice(i).join(' ')], m = Math.max(meas(l[0], 124), meas(l[1], 124));
        if (!best || m < best[0]) best = [m, l];
      }
      if (best) lines = best[1]; else px = 130;
    }
  }
  ctx.restore();
  return [lines.slice(0, 2), px];   // txt() réduit encore une ligne qui dépasse
}

function drawIntro(lt, d, t) {
  const a = sceneAlpha(lt, d), hk = D.hook || {};
  ctx.save(); ctx.globalAlpha = a;
  // 1) le nom ou la phrase choc : le plus gros texte de la vidéo
  const [lines, px] = titleLines(hk.title || `${D.title1 || 'LA NUIT NBA'} ${D.title2 || 'EN 1 MINUTE ⏱️'}`);
  const ys = lines.length === 1 ? [650] : [578, 714];
  lines.forEach((s, j) => slam(s, W / 2, ys[j], font(400, px, 'A'), WHITE, lt, 0.1 * j, 940, 0));
  // 2) le chiffre fou dans sa carte, puis le contexte (lisibles dès la 1re image grâce à HOOK0)
  const k = back((lt - .15) / .45), y0 = (1 - clamp(k, 0, 1)) * 90;
  if (lt > .15) {
    rr(60, 820 + y0, W - 120, 430, 36, 'rgba(255,255,255,0.07)', clamp(k, 0, 1));
    rrStroke(60, 820 + y0, W - 120, 430, 36, YEL, 4, clamp(k, 0, 1) * (0.35 + 0.5 * pulse(t)), 26);
    // gros chiffre qui compte puis claque
    const big = String(hk.big || ''), m = big.match(/^(\d+)(.*)$/);
    let shown = big, sc = 1;
    // "count": false dans l'accroche : le vrai chiffre dès la 1re image (pas de « 19 PTS » qui compte vers 20)
    if (m && hk.count === false) { const q = lt - .7; if (q >= 0 && q < .3) sc = 1 + 0.22 * Math.exp(-q / .07); }
    else if (m) {
      const p = clamp((lt - .25) / .45, 0, 1); shown = Math.round(parseInt(m[1], 10) * eo(p)) + m[2];
      const q = lt - .7; if (q >= 0 && q < .3) sc = 1 + 0.22 * Math.exp(-q / .07);
    }
    ctx.save(); ctx.translate(W / 2, 1060 + y0); ctx.scale(sc, sc);
    txt(shown, 0, 0, font(400, 210, 'A'), YEL, 'center', 900, clamp(k, 0, 1), 36, 'rgba(255,214,10,0.8)');
    ctx.restore();
    if (hk.small) txt(hk.small, W / 2, 1170 + y0, font(700, 52, 'S'), WHITE, 'center', 900, eo((lt - .2) / .3));
  }
  // 3) la relance (facultative) : du nouveau à l'écran vers 1,3 s, qui donne envie de rester
  if (hk.twist && lt > 1.85) {
    const k2 = back((lt - 1.85) / .35);
    ctx.save(); ctx.translate(W / 2, 1338); ctx.scale(clamp(k2, 0, 1.2), clamp(k2, 0, 1.2));
    txt(hk.twist, 0, 0, font(700, 58, 'S'), YEL, 'center', 940, 1, 18, 'rgba(255,214,10,0.6)');
    ctx.restore();
  }
  ctx.restore();
}

function teamRow(tm, y, lt, delay, win, from) {
  const k = eo((lt - delay) / .42), off = (1 - k) * 260 * from;
  const dim = win ? 1 : .55;
  rr(60 + off, y, 880, 200, 30, 'rgba(255,255,255,0.07)', k);
  rr(60 + off, y, 24, 200, 12, tm.color || '#888', k, 22, tm.color || '#888');
  txt(tm.abbr, 110 + off, y + 118, font(400, 96, 'A'), WHITE, 'left', 0, k * dim);
  txt(tm.name, 112 + off, y + 172, font(600, 40, 'S'), GREY, 'left', 380, k * dim);
  const p = eo((lt - delay - .2) / 1.15), n = Math.round(tm.score * p);
  const q = lt - (delay + 1.35); const sc = (q >= 0 && q < .3) ? 1 + 0.25 * Math.exp(-q / .07) : 1;
  ctx.save(); ctx.translate(900 + off, y + 150); ctx.scale(sc, sc);
  txt(String(n), 0, 0, font(400, 150, 'A'), win ? YEL : WHITE, 'right', 0, k * dim, win && q >= 0 ? 30 : 0, 'rgba(255,214,10,0.7)');
  ctx.restore();
  if (win && lt > delay + 1.5) {
    const s = back((lt - delay - 1.5) / .35);
    ctx.save(); ctx.translate(600 + off, y + 104); ctx.scale(s, s); txt('✅', 0, 0, font(400, 70, 'A'), WHITE, 'center'); ctx.restore();
  }
}

function drawGame(lt, d, i, t) {
  const g = D.games[i], a = sceneAlpha(lt, d);
  ctx.save(); ctx.globalAlpha = a;
  const chip = D.games.length > 1 ? `MATCH ${i + 1}/${D.games.length}` : 'LE MATCH';
  const ck = back(lt / .3);
  ctx.save(); ctx.translate(60, 340); ctx.scale(clamp(ck, 0, 1.2), clamp(ck, 0, 1.2));
  ctx.font = font(700, 38, 'S'); const cw = ctx.measureText(chip).width + 40;
  rr(0, 0, cw, 56, 14, YEL, 1); txt(chip, 20, 41, font(700, 38, 'S'), '#111');
  ctx.restore();
  if (g.tag) txt(g.tag, 940, 383, font(600, 38, 'S'), WHITE, 'right', 480, eo(lt / .4));
  const awayWin = g.away.score > g.home.score;
  teamRow(g.away, 430, lt, .12, awayWin, -1);
  teamRow(g.home, 660, lt, .26, !awayWin, 1);
  const k = back((lt - 1.45) / .45), kk = clamp(k, 0, 1), y0 = (1 - kk) * 80;
  if (lt > 1.45) {
    rr(60, 920 + y0, 880, 300, 30, 'rgba(255,214,10,0.13)', kk);
    rrStroke(60, 920 + y0, 880, 300, 30, YEL, 3, kk * (0.4 + 0.5 * pulse(t)), 22);
    // reflet qui traverse la carte
    const sh = clamp((lt - 1.7) / .6, 0, 1);
    if (sh > 0 && sh < 1) {
      ctx.save(); ctx.beginPath(); ctx.rect(60, 920 + y0, 880, 300); ctx.clip();
      const x = 60 + sh * 1100 - 120, lg = ctx.createLinearGradient(x - 90, 0, x + 90, 0);
      lg.addColorStop(0, 'rgba(255,255,255,0)'); lg.addColorStop(.5, 'rgba(255,255,255,0.18)'); lg.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = lg; ctx.fillRect(x - 90, 920 + y0, 180, 300); ctx.restore();
    }
    txt('⭐ ' + g.star.name, 100, 1030 + y0, font(400, 76, 'A'), WHITE, 'left', 800, kk);
    txt(g.star.line, 104, 1110 + y0, font(600, 46, 'S'), YEL, 'left', 800, kk, 14, 'rgba(255,214,10,0.5)');
    if (g.star.extra) txt(g.star.extra, 104, 1175 + y0, font(500, 38, 'S'), GREY, 'left', 800, kk);
  }
  if (g.note && lt > 2.3) {
    const sw = g.note2 && lt > 4.4, k2 = back((lt - (sw ? 4.4 : 2.3)) / .35);
    ctx.save(); ctx.translate(W / 2, 1310); ctx.scale(clamp(k2, 0, 1.2), clamp(k2, 0, 1.2));
    rr(-440, -50, 880, 100, 26, sw ? 'rgba(255,214,10,0.16)' : 'rgba(255,255,255,0.10)', 1);
    txt(sw ? g.note2 : g.note, 0, 15, font(700, 44, 'S'), WHITE, 'center', 820);
    ctx.restore();
  }
  ctx.restore();
}

// le joueur en grand : son nom, ses chiffres qui montent un par un, puis l'émotion
function drawStar(lt, d, t, gi = 0) {
  const g = D.games[gi] || D.games[0], s = g.star, a = sceneAlpha(lt, d);
  ctx.save(); ctx.globalAlpha = a;
  const tp = (D.top || []).find(p => p.name === s.name);
  slam(s.name.toUpperCase(), W / 2, 470, font(400, 118, 'A'), WHITE, lt, 0, 960, 0);
  const [w1, w2] = g.away.score > g.home.score ? [g.away, g.home] : [g.home, g.away];
  // une équipe « Spurs · quart contre Dallas » (top des plus gros matchs, un joueur 2 fois) décrit un autre match : pas sous ce score
  const sub = `${w1.name} ${w1.score}-${w2.score} ${w2.name}` + (tp && tp.team !== w1.name && tp.team !== w2.name && !String(tp.team).includes('·') ? ` · ${tp.team}` : '');
  txt(sub, W / 2, 548, font(600, 40, 'S'), GREY, 'center', 940, eo((lt - .2) / .35));
  const items = String(s.line || '').split(/[·•|,]/).map(x => x.trim()).filter(Boolean).slice(0, 3);
  const tw = 290, gap = 25, x0 = (W - (items.length * tw + (items.length - 1) * gap)) / 2;
  items.forEach((it, j) => {
    const m = it.match(/^(\d+)\s*(.*)$/), x = x0 + j * (tw + gap), y = 620;
    const k = back((lt - .35 - j * .22) / .4), kk = clamp(k, 0, 1);
    ctx.save(); ctx.translate(x + tw / 2, y + 150); ctx.scale(clamp(k, 0, 1.15), clamp(k, 0, 1.15)); ctx.translate(-(x + tw / 2), -(y + 150));
    rr(x, y, tw, 300, 30, j === 0 ? 'rgba(255,214,10,0.13)' : 'rgba(255,255,255,0.07)', kk);
    if (j === 0) rrStroke(x, y, tw, 300, 30, YEL, 3, kk * (0.4 + 0.5 * pulse(t)), 22);
    if (m) {
      const p = eo((lt - .45 - j * .22) / .6), n = Math.round(parseInt(m[1], 10) * p);
      const q = lt - (1.05 + j * .22), sc = (q >= 0 && q < .3) ? 1 + 0.25 * Math.exp(-q / .07) : 1;
      ctx.save(); ctx.translate(x + tw / 2, y + 180); ctx.scale(sc, sc);
      txt(String(n), 0, 0, font(400, 150, 'A'), j === 0 ? YEL : WHITE, 'center', tw - 20, kk, j === 0 && q >= 0 ? 30 : 0, 'rgba(255,214,10,0.7)');
      ctx.restore();
      txt(m[2].toUpperCase(), x + tw / 2, y + 255, font(700, 40, 'S'), j === 0 ? WHITE : GREY, 'center', tw - 20, kk);
    } else {
      txt(it, x + tw / 2, y + 170, font(400, 64, 'A'), WHITE, 'center', tw - 24, kk);
    }
    ctx.restore();
  });
  if (s.extra) txt(s.extra, W / 2, 1010, font(600, 48, 'S'), WHITE, 'center', 940, eo((lt - 1.3) / .4));
  const emo = s.emotion != null ? s.emotion : ((D.star_gi == null || D.star_gi === gi) ? D.emotion : '');
  if (emo) {
    const k = back((lt - 1.8) / .4);
    ctx.save(); ctx.translate(W / 2, 1120); ctx.scale(clamp(k, 0, 1.2), clamp(k, 0, 1.2));
    txt(emo, 0, 0, font(700, 54, 'S'), YEL, 'center', 960, 1, 18, 'rgba(255,214,10,0.6)');
    ctx.restore();
  }
  ctx.restore();
}

function drawTop(lt, d, t) {
  const a = sceneAlpha(lt, d);
  ctx.save(); ctx.globalAlpha = a;
  slam(D.top_title || '🔥 LE TOP DE LA NUIT', W / 2, 420, font(400, 96, 'A'), WHITE, lt, 0, 960, 0);
  const mx = Math.max(...D.top.map(p => p.pts));
  // 4 lignes : plus serrées, sinon la 4e passe sous la signature (y 1418) et la note dans la zone de la légende TikTok
  const n = D.top.length, y0 = n >= 4 ? 485 : 520, step = n >= 4 ? 205 : 250;
  D.top.forEach((p, j) => {
    const y = y0 + j * step, k = eo((lt - .3 - j * .3) / .45), off = (1 - k) * 200;
    const rk = back((lt - .3 - j * .3) / .35);
    ctx.save(); ctx.translate(100, y + 40); ctx.scale(clamp(rk, 0, 1.2), clamp(rk, 0, 1.2));
    rr(-40, -40, 80, 80, 40, j === 0 ? YEL : 'rgba(255,255,255,0.14)', 1, j === 0 ? 20 : 0);
    txt(String(j + 1), 0, 22, font(400, 60, 'A'), j === 0 ? '#111' : WHITE, 'center');
    ctx.restore();
    txt(p.name, 160 + off, y + 62, font(400, 64, 'A'), WHITE, 'left', 760, k);
    txt(p.team, 162 + off, y + 108, font(600, 36, 'S'), GREY, 'left', 0, k);
    const pr = eo((lt - .5 - j * .3) / .9), bw = 560 * (p.pts / mx) * pr;
    rr(60, y + 130, Math.max(bw, 1), 70, 20, p.color || YEL, k, j === 0 ? 24 : 0);
    if (pr > 0 && pr < 1) rr(60 + Math.max(bw, 1) - 40, y + 130, 40, 70, 20, 'rgba(255,255,255,0.35)', k);
    txt(`${Math.round(p.pts * pr)} ${D.top_unit || 'pts'}`, 80 + Math.max(bw, 1), y + 186, font(400, 64, 'A'), YEL, 'left', 0, k, j === 0 ? 20 : 0);
  });
  if (D.top_note && lt > 2.6) {
    const sm = n >= 4, ph = sm ? 84 : 110;   // 4 lignes : note plus petite, entre la 4e barre et la signature
    const k3 = back((lt - 2.6) / .35), y3 = sm ? y0 + (n - 1) * step + 200 + 12 + ph / 2 : 520 + n * 250 + 90;
    ctx.save(); ctx.translate(W / 2, y3); ctx.scale(clamp(k3, 0, 1.2), clamp(k3, 0, 1.2));
    rr(-440, -ph / 2, 880, ph, 26, 'rgba(255,214,10,0.14)', 1); txt(D.top_note, 0, sm ? 13 : 17, font(700, sm ? 38 : 46, 'S'), WHITE, 'center', 820);
    ctx.restore();
  }
  ctx.restore();
}

function drawFrench(lt, d, t) {
  const a = sceneAlpha(lt, d);
  ctx.save(); ctx.globalAlpha = a;
  slam('🇫🇷 LES FRANÇAIS', W / 2, 420, font(400, 104, 'A'), WHITE, lt, 0, 960, 0);
  D.french.forEach((p, j) => {
    const y = 500 + j * 190, k = eo((lt - .3 - j * .25) / .4), off = (1 - k) * 260 * (j % 2 ? 1 : -1);
    rr(60 + off, y, 880, 160, 28, j === 0 ? 'rgba(255,214,10,0.12)' : 'rgba(255,255,255,0.07)', k);
    if (j === 0) rrStroke(60 + off, y, 880, 160, 28, YEL, 3, k * (0.4 + 0.5 * pulse(t)), 20);
    rr(60 + off, y, 14, 160, 7, '#0055A4', k); rr(74 + off, y, 14, 160, 0, '#FFFFFF', k); rr(88 + off, y, 14, 160, 7, '#EF4135', k);
    ctx.font = font(700, 46, 'S'); const lw = Math.min(360, ctx.measureText(p.line).width);   // le nom ne touche jamais les stats
    txt(p.name, 126 + off, y + 72, font(400, 62, 'A'), WHITE, 'left', Math.min(480, 900 - lw - 40 - 126), k);
    txt(p.team, 128 + off, y + 126, font(600, 34, 'S'), GREY, 'left', 0, k);
    txt(p.line, 900 + off, y + 100, font(700, 46, 'S'), YEL, 'right', 360, k, j === 0 ? 16 : 0, 'rgba(255,214,10,0.6)');
  });
  if (D.french_note && lt > 1.6) {   // petite phrase de fierté sous la liste (facultative)
    const k3 = back((lt - 1.6) / .35), y3 = 500 + D.french.length * 190 + 90;
    ctx.save(); ctx.translate(W / 2, y3); ctx.scale(clamp(k3, 0, 1.2), clamp(k3, 0, 1.2));
    rr(-440, -55, 880, 110, 26, 'rgba(255,214,10,0.14)', 1); txt(D.french_note, 0, 17, font(700, 46, 'S'), WHITE, 'center', 820);
    ctx.restore();
  }
  if (D.french_note2 && lt > 4.0) {  // 2e phrase en dessous (facultative) : du nouveau à l'écran quand il y a peu de Français
    const k5 = back((lt - 4.0) / .35), y5 = 500 + D.french.length * 190 + 90 + 140;
    ctx.save(); ctx.translate(W / 2, y5); ctx.scale(clamp(k5, 0, 1.2), clamp(k5, 0, 1.2));
    rr(-440, -55, 880, 110, 26, 'rgba(255,255,255,0.10)', 1); rrStroke(-440, -55, 880, 110, 26, YEL, 3, 0.4 + 0.5 * pulse(t), 18);
    txt(D.french_note2, 0, 17, font(700, 46, 'S'), WHITE, 'center', 820);
    ctx.restore();
  }
  ctx.restore();
}

function drawTonight(lt, d, t) {
  const T = D.tonight, a = sceneAlpha(lt, d);
  ctx.save(); ctx.globalAlpha = a;
  slam(T.label || '⏰ CE SOIR', W / 2, 420, font(400, 120, 'A'), WHITE, lt, 0, 960, 0);
  if (T.title) txt(T.title, W / 2, 500, font(700, 46, 'S'), YEL, 'center', 900, eo((lt - .25) / .4), 14, 'rgba(255,214,10,0.5)');
  T.games.forEach((g, j) => {
    const y = 560 + j * 230, k = eo((lt - .35 - j * .28) / .42), off = (1 - k) * 260 * (j % 2 ? 1 : -1);
    rr(60 + off, y, 880, 200, 30, 'rgba(255,255,255,0.07)', k);
    ctx.font = font(700, 40, 'S'); const tw = ctx.measureText(g.time).width + 32;
    rr(96 + off, y + 30, tw, 58, 14, YEL, k); txt(g.time, 112 + off, y + 72, font(700, 40, 'S'), '#111', 'left', 0, k);
    const vs = 1 + 0.14 * pulse(t);
    txt(g.away, 100 + off, y + 160, font(400, 66, 'A'), WHITE, 'left', 330, k);
    ctx.save(); ctx.translate(W / 2 + off, y + 145); ctx.scale(vs, vs); txt('🆚', 0, 0, font(400, 56, 'A'), WHITE, 'center', 0, k); ctx.restore();
    txt(g.home, 900 + off, y + 160, font(400, 66, 'A'), WHITE, 'right', 330, k);
    if (g.fav) txt(g.fav, 900 + off, y + 72, font(700, 38, 'S'), YEL, 'right', 480, k);
  });
  (T.notes || []).forEach((s, j) => {
    const tj = 2.2 + j * 2.4;
    if (lt <= tj) return;
    const k4 = back((lt - tj) / .35), y4 = 560 + T.games.length * 230 + 110 + j * 140;
    ctx.save(); ctx.translate(W / 2, y4); ctx.scale(clamp(k4, 0, 1.2), clamp(k4, 0, 1.2));
    rr(-440, -55, 880, 110, 26, j === 0 ? 'rgba(255,214,10,0.16)' : 'rgba(255,255,255,0.10)', 1);
    if (j === 0) rrStroke(-440, -55, 880, 110, 26, YEL, 3, 0.4 + 0.5 * pulse(t), 18);
    txt(s, 0, 17, font(700, 46, 'S'), WHITE, 'center', 820);
    ctx.restore();
  });
  ctx.restore();
}

// un fait fort, en grand (clé "facts") : titre, gros chiffre qui compte puis claque, 2 lignes qui arrivent l'une après l'autre
function drawFact(lt, d, t, i) {
  const f = (D.facts || [])[i] || {}, a = sceneAlpha(lt, d);
  ctx.save(); ctx.globalAlpha = a;
  slam(f.label || '🤯 LE CHIFFRE FOU', W / 2, 440, font(400, 104, 'A'), WHITE, lt, 0, 960, 0);
  const k = back((lt - .15) / .45), kk = clamp(k, 0, 1), y0 = (1 - kk) * 90;
  if (lt > .15) {
    rr(60, 560 + y0, W - 120, 640, 36, 'rgba(255,255,255,0.07)', kk);
    rrStroke(60, 560 + y0, W - 120, 640, 36, YEL, 4, kk * (0.35 + 0.5 * pulse(t)), 26);
    const big = String(f.big || ''), m = big.match(/^(\d+)(.*)$/);
    let shown = big, sc = 1;
    if (m && f.count !== false) { const p = clamp((lt - .25) / .45, 0, 1); shown = Math.round(parseInt(m[1], 10) * eo(p)) + m[2]; }
    const q = lt - .7; if (q >= 0 && q < .3) sc = 1 + 0.22 * Math.exp(-q / .07);
    ctx.save(); ctx.translate(W / 2, 850 + y0); ctx.scale(sc, sc);
    txt(shown, 0, 0, font(400, 220, 'A'), YEL, 'center', 900, kk, 36, 'rgba(255,214,10,0.8)');
    ctx.restore();
    if (f.small) txt(f.small, W / 2, 990 + y0, font(600, 52, 'S'), WHITE, 'center', 900, eo((lt - .5) / .4));
    if (f.small2) {
      const k2 = back((lt - 1.6) / .4);
      ctx.save(); ctx.translate(W / 2, 1100 + y0); ctx.scale(clamp(k2, 0, 1.15), clamp(k2, 0, 1.15));
      txt(f.small2, 0, 0, font(700, 54, 'S'), YEL, 'center', 920, 1, 18, 'rgba(255,214,10,0.6)');
      ctx.restore();
    }
  }
  ctx.restore();
}

// deux joueurs face à face (clé "duels", format « special ») : lignes de stats qui claquent une par une,
// le meilleur chiffre de chaque ligne en jaune, puis la question du débat
function drawDuel(lt, d, t, i) {
  const f = (D.duels || [])[i] || {}, a = sceneAlpha(lt, d), A = f.a || {}, B = f.b || {}, rows = f.rows || [];
  ctx.save(); ctx.globalAlpha = a;
  slam(f.label || '🔥 LE DUEL', W / 2, 420, font(400, 104, 'A'), WHITE, lt, 0, 960, 0);
  const kn = eo((lt - .2) / .4), vs = 1 + 0.16 * pulse(t);
  [[A, W / 4, -1], [B, 3 * W / 4, 1]].forEach(([P, x, side]) => {
    const off = (1 - kn) * 240 * side;
    txt(String(P.name || '').toUpperCase(), x + off, 560, font(400, 70, 'A'), WHITE, 'center', 450, kn);
    txt(P.team || '', x + off, 610, font(600, 34, 'S'), GREY, 'center', 450, kn);
    rr(x - 150 + off, 632, 300, 10, 5, P.color || YEL, kn, 12, P.color || YEL);
  });
  ctx.save(); ctx.translate(W / 2, 560); ctx.scale(vs, vs); txt('🆚', 0, 0, font(400, 64, 'A'), WHITE, 'center', 0, kn); ctx.restore();
  const num = v => parseFloat(String(v).replace(',', '.').replace(/[^\d.\-]/g, ''));
  rows.forEach((r, j) => {
    const [lab, va, vb] = r, tj = .45 + j * .5, k = back((lt - tj) / .35), kk = clamp(k, 0, 1), y = 760 + j * 150;
    if (lt < tj) return;
    const na = num(va), nb = num(vb), low = !!(f.low || [])[j];
    const win = (isNaN(na) || isNaN(nb) || na === nb) ? 0 : ((na > nb) !== low ? -1 : 1);
    rr(60, y - 70, W - 120, 124, 26, 'rgba(255,255,255,0.06)', kk);
    txt(String(lab).toUpperCase(), W / 2, y + 12, font(700, 32, 'S'), GREY, 'center', 300, kk);
    const q = lt - (tj + .15), sc = (q >= 0 && q < .3) ? 1 + 0.22 * Math.exp(-q / .07) : 1;
    [[va, W / 4, -1], [vb, 3 * W / 4, 1]].forEach(([v, x, side]) => {
      const best = win === side;
      ctx.save(); ctx.translate(x, y + 30); ctx.scale(best ? sc : 1, best ? sc : 1);
      txt(String(v), 0, 0, font(400, 96, 'A'), best ? YEL : WHITE, 'center', 380, best || !win ? kk : kk * 0.55, best ? 26 : 0, 'rgba(255,214,10,0.75)');
      ctx.restore();
    });
  });
  if (f.question) {
    const tq = .45 + rows.length * .5 + .4;
    if (lt > tq) {
      const k3 = back((lt - tq) / .35), y3 = 760 + rows.length * 150 + 40;
      ctx.save(); ctx.translate(W / 2, y3); ctx.scale(clamp(k3, 0, 1.2), clamp(k3, 0, 1.2));
      rr(-440, -60, 880, 120, 30, 'rgba(255,214,10,0.16)', 1); rrStroke(-440, -60, 880, 120, 30, YEL, 3, 0.4 + 0.5 * pulse(t), 22);
      txt(f.question, 0, 18, font(700, 50, 'S'), WHITE, 'center', 820);
      ctx.restore();
    }
  }
  ctx.restore();
}

function drawOutro(lt, d, t) {
  const a = clamp(lt / .2, 0, 1), s = back(lt / .45) * (1 + 0.06 * pulse(t));
  ctx.save(); ctx.globalAlpha = a;
  ctx.save(); ctx.translate(W / 2, 760); ctx.scale(s, s); txt('ABONNE-TOI', -50, 0, font(400, 150, 'A'), YEL, 'center', 820, 1, 30, 'rgba(255,214,10,0.7)'); ctx.restore();
  const wig = Math.sin(lt * 18) * 0.35 * Math.exp(-((lt % 1.2) / 0.5));
  ctx.save(); ctx.translate(W / 2 + 380, 720); ctx.rotate(wig); txt('🔔', 0, 40, font(400, 120, 'A'), WHITE, 'center'); ctx.restore();
  txt(D.outro, W / 2, 880, font(600, 50, 'S'), WHITE, 'center', 940, eo((lt - .35) / .4));
  if (D.signature) {
    const k = back((lt - .55) / .4), kk = clamp(k, 0, 1);
    ctx.save(); ctx.translate(W / 2, 1025); ctx.scale(clamp(k, 0, 1.2), clamp(k, 0, 1.2));
    rr(-330, -65, 660, 130, 65, 'rgba(255,214,10,0.16)', 1); rrStroke(-330, -65, 660, 130, 65, YEL, 3, 0.4 + 0.5 * pulse(t), 24);
    txt(D.signature, 0, 25, font(400, 84, 'A'), WHITE, 'center', 600, kk);
    ctx.restore();
  }
  ctx.restore();
}

function drawScene(sc, lt, d, t) {
  const type = sc[3];
  if (type === 'intro') { const h = sc[1] === 0 ? HOOK0 : 0; drawIntro(lt + h, d + h, t); }
  else if (type === 'game') drawGame(lt, d, sc[4], t);
  else if (type === 'star') drawStar(lt, d, t, sc[4] >= 0 ? sc[4] : 0);
  else if (type === 'top') drawTop(lt, d, t);
  else if (type === 'french') drawFrench(lt, d, t);
  else if (type === 'tonight') drawTonight(lt, d, t);
  else if (type === 'fact') drawFact(lt, d, t, sc[4]);
  else if (type === 'duel') drawDuel(lt, d, t, sc[4]);
  else if (type === 'outro') drawOutro(lt, d, t);
}

window.renderAt = function (t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  const sc = sceneAt(t);
  const lt = t - sc[1], d = sc[2] - sc[1], type = sc[3];
  background(t, sc);
  // léger battement sur la musique + lente avancée de caméra pendant toute la scène (rien n'est jamais figé)
  const [sx, sy] = shake(t), push = type === 'outro' ? 1 : 1 + 0.045 * clamp(lt / d, 0, 1);
  // « punch » à chaque nouvelle scène (remplace le balayage jaune) : la scène arrive avec un petit zoom qui se pose
  const punch = sc[1] > 0 && lt < 0.3 ? 1 + 0.04 * Math.exp(-lt / 0.07) : 1;
  const z = (1 + 0.006 * pulse(t)) * push * punch;
  ctx.save(); ctx.translate(W / 2 + sx, 820 + sy); ctx.scale(z, z); ctx.translate(-W / 2, -820);
  const i = TL.indexOf(sc);
  if (i > 0 && lt < XF) {   // fondu croisé : la scène d'avant (figée à sa fin) s'efface pendant que la nouvelle arrive
    const p = TL[i - 1], pd = p[2] - p[1];
    FADE = 1 - lt / XF; drawScene(p, pd - 0.04, pd, t); FADE = 1;
  }
  drawScene(sc, lt, d, t);
  ctx.restore();
  header(t);
  signature(t, type);
  transitionFX(t);
};
window.frameJPEG = function (t) { window.renderAt(t); return cv.toDataURL('image/jpeg', 0.92).slice(23); };
window.META = { W, H, DUR, FPS, BPM, scenes: TL.map(s => [s[0], s[1], s[2]]) };
window.renderAt(0);
