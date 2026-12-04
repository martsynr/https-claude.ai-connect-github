// shots/02_blueprint.js — leaf bend, soil cross-section (growing point), 5 leaves, season timeline, yield loss.
import { E, V, S, registerShot, ease, prog, clamp, lerp, seg, circle, ring, rr, glow, alpha, mix, text, FONTS } from '/engine/core.js';
import * as FX from '/engine/fx2d.js';
import * as UI from '/engine/ui2d.js';
import { soilSection, FROST } from '../sets/frost.js';
import { wt } from './01_field.js';

const bp = () => UI.bpStroke(), gold = () => S().ui.gold, cream = () => S().ui.cream, coral = () => S().ui.accent;
function push(g, t, info, z0 = 1, z1 = 1.06, cy = E.H / 2) { const z = lerp(z0, z1, ease.inOut(t / info.dur)); g.translate(E.W / 2, cy); g.scale(z, z); g.translate(-E.W / 2, -cy); }
function label(g, str, x, y, a = 1, size = V(44, 50), color = cream(), align = 'center') { text(g, str, x, y, { size, color, font: FONTS.ui, weight: 900, spacing: 3, alpha: a, align, glow: 10, glowColor: alpha(color, 0.4) }); }

// s05 — long arched corn leaf, bend zone highlighted
registerShot('s05', { draw(g, t, info) {
  UI.blueprint(g); g.save(); push(g, t, info);
  const tZ = wt('згині', info, 2.6), tD = wt('ділянки', info, 0.96);
  const P = (k) => { const x = lerp(V(80, 90), E.W - V(60, 70), k), y = E.H * 0.58 - Math.sin(Math.min(k, 0.72) / 0.72 * Math.PI / 2) * V(420, 500) + Math.max(0, k - 0.72) * V(900, 1100); return [x, y]; };
  const wAt = (k) => V(70, 80) * Math.sin(Math.PI * Math.min(1, k * 1.05)) + 6;
  const draw = (k0, k1, col, lw) => { g.strokeStyle = col; g.lineWidth = lw; g.beginPath(); for (let i = 0; i <= 60; i++) { const k = lerp(k0, k1, i / 60), [x, y] = P(k); i ? g.lineTo(x, y - wAt(k) / 2) : g.moveTo(x, y - wAt(k) / 2); } for (let i = 60; i >= 0; i--) { const k = lerp(k0, k1, i / 60), [x, y] = P(k); g.lineTo(x, y + wAt(k) / 2); } g.closePath(); g.stroke(); };
  const dr = ease.out(prog(t, 0, 0.8)); draw(0, dr, bp(), 5);
  { g.beginPath(); for (let i = 0; i <= 60; i++) { const [x, y] = P(dr * i / 60); i ? g.lineTo(x, y) : g.moveTo(x, y); } g.strokeStyle = alpha(bp(), 0.6); g.lineWidth = 3; g.stroke(); }
  const h = ease.out(prog(t, tZ - 0.3, tZ + 0.3));
  if (h > 0) { const [bx, by] = P(0.72); glow(g, bx, by, 220 * h, gold(), 0.35); draw(0.64, 0.8, alpha(gold(), h), 8); for (let i = 0; i < 4; i++) circle(g, bx - 30 + i * 22, by - 8 + (i % 2) * 14, 10 * h, alpha(FROST, 0.8 * h)); }
  const sp = ease.out(prog(t, tD - 0.1, tD + 0.5)); for (let i = 0; i < 3; i++) { const [x, y] = P(0.3 + i * 0.12); circle(g, x, y, 12 * sp, alpha(FROST, 0.7 * sp)); }
  const [bx, by] = P(0.72);
  UI.callout(g, t, { at: [bx, by - 40], to: [bx - V(160, 200), by - V(260, 320)], str: 'ЗГИН', color: gold(), start: tZ, size: V(54, 60) });
  label(g, 'ЛИСТОВА ПЛАСТИНКА', E.W / 2, E.H * V(0.16, 0.18), ease.out(prog(t, tD, tD + 0.4)), V(40, 46));
  g.restore();
} });

// s10 — soil section; growing point appears
registerShot('s10', { draw(g, t, info) {
  UI.blueprint(g); g.save(); push(g, t, info, 1.0, 1.08, E.H * 0.5);
  const tP = wt('точка', info, 1.36), gp = ease.outBack(prog(t, tP - 0.2, tP + 0.3));
  const r = soilSection(g, t, { soilY: E.H * 0.5, gpDepth: 110, gpA: clamp(gp), leaves: 3 });
  label(g, 'ҐРУНТ', V(140, 150), E.H * 0.5 + 60, ease.out(prog(t, 0.2, 0.6)), V(36, 40), alpha(cream(), 0.8), 'left');
  UI.callout(g, t, { at: [r.cx + 30, r.gpY], to: [r.cx + V(200, 220), r.gpY - V(240, 300)], str: 'ТОЧКА РОСТУ', color: gold(), start: tP + 0.1, size: V(44, 50) });
  g.restore();
} });

// s11 — below the surface, moist layer
registerShot('s11', { draw(g, t, info) {
  UI.blueprint(g); g.save(); push(g, t, info, 1.08, 1.14, E.H * 0.5);
  const tB = wt('вологому', info, 2.08), m = ease.inOut(prog(t, tB - 0.3, tB + 0.5));
  const r = soilSection(g, t, { soilY: E.H * 0.5, gpDepth: 110, moist: m, leaves: 3 });
  const dA = ease.out(prog(t, 0.2, 0.8));
  if (dA > 0) UI.dimension(g, t, { x1: r.cx - V(120, 140), y1: r.sy, x2: r.cx - V(120, 140), y2: r.gpY, str: '', start: 0.2 });
  label(g, 'НИЖЧЕ ПОВЕРХНІ', E.W / 2, E.H * V(0.16, 0.2), dA, V(44, 50), gold());
  label(g, 'ВОЛОГИЙ ШАР', E.W / 2, r.sy + V(260, 300), m, V(44, 50), '#9fd0ff');
  g.restore();
} });

// s12 — leaves 1..5 counter
registerShot('s12', { draw(g, t, info) {
  UI.blueprint(g); g.save(); push(g, t, info, 1.14, 1.2, E.H * 0.5);
  const n = 1 + 4 * ease.inOut(prog(t, 0.3, info.dur - 0.4));
  soilSection(g, t, { soilY: E.H * 0.56, gpDepth: 100, moist: 1, leaves: n });
  const k = Math.min(5, Math.floor(n + 0.001));
  text(g, String(k), E.W / 2, E.H * V(0.15, 0.17), { size: V(150, 170), color: gold(), font: FONTS.ui, weight: 900, glow: 30, glowColor: alpha(gold(), 0.7) });
  label(g, 'ДО 5 ЛИСТКІВ', E.W / 2, E.H * V(0.15, 0.17) + V(120, 130), ease.out(prog(t, 0.2, 0.6)), V(48, 54));
  g.restore();
} });

// s14 — growing point above the surface: danger
registerShot('s14', { draw(g, t, info) {
  UI.blueprint(g); g.save(); push(g, t, info, 1.0, 1.08, E.H * 0.5);
  const tV = wt('вище', info, 2.36), up = ease.inOut(prog(t, tV - 0.3, tV + 0.6)), danger = ease.out(prog(t, tV, tV + 0.6));
  const r = soilSection(g, t, { soilY: E.H * 0.5, gpDepth: lerp(110, -120, up), gpColor: mix(gold(), coral(), danger), leaves: 3 });
  label(g, 'КОНУС НАРОСТАННЯ', E.W / 2, E.H * V(0.16, 0.18), ease.out(prog(t, 0.6, 1.0)), V(44, 50), gold());
  if (danger > 0) { label(g, 'ВИЩЕ ПОВЕРХНІ', E.W / 2, E.H * V(0.16, 0.18) + V(80, 90), danger, V(48, 54), coral()); FX.rings(g, r.cx, r.gpY, t - tV, { count: 3, r0: 30, r1: 200, speed: 1.2, color: coral(), a: 0.5 }); }
  g.restore();
} });

// s15 — dry, cracked layer
registerShot('s15', { draw(g, t, info) {
  UI.blueprint(g); g.save(); push(g, t, info, 1.08, 1.14, E.H * 0.5);
  const d = ease.inOut(prog(t, 0.1, 0.9));
  const r = soilSection(g, t, { soilY: E.H * 0.5, gpDepth: 110, dry: d, gpColor: mix(gold(), coral(), d), leaves: 3 });
  label(g, 'СУХИЙ ШАР', E.W / 2, r.sy + V(260, 300), d, V(48, 54), '#ffb070');
  if (d > 0.6) FX.rings(g, r.cx, r.gpY, t, { count: 2, r0: 30, r1: 160, speed: 1.4, color: coral(), a: 0.5 });
  g.restore();
} });

// s18 — season timeline stretches by 2–3 weeks
registerShot('s18', { draw(g, t, info) {
  UI.blueprint(g); g.save(); push(g, t, info, 1.0, 1.05);
  const t2 = wt('23', info, 3.09), ext = ease.inOut(prog(t, t2 - 0.6, t2 + 0.4));
  const x0 = V(120, 90), wN = E.W - V(420, 330), wX = V(220, 200), y = E.H * 0.42, h = V(70, 80);
  label(g, 'ВЕГЕТАЦІЯ', E.W / 2, y - V(150, 170), ease.out(prog(t, 0.1, 0.5)), V(52, 60));
  const fill = ease.inOut(prog(t, 0.2, 1.6));
  rr(g, x0, y - h / 2, wN, h, h / 2); g.fillStyle = alpha(bp(), 0.12); g.fill();
  rr(g, x0, y - h / 2, Math.max(h, wN * fill), h, h / 2); g.fillStyle = alpha(bp(), 0.7); g.fill();
  if (ext > 0) { rr(g, x0 + wN - h, y - h / 2, h + wX * ext, h, h / 2); g.fillStyle = coral(); g.fill(); glow(g, x0 + wN + wX * ext, y, 160, coral(), 0.35); }
  for (let i = 0; i <= 8; i++) { const xx = x0 + (wN * i) / 8; seg(g, [[xx, y + h / 2 + 12], [xx, y + h / 2 + 30]], 3, alpha(bp(), 0.7)); }
  label(g, 'СХОДИ', x0, y + V(110, 120), ease.out(prog(t, 0.2, 0.6)), V(32, 36), alpha(cream(), 0.8), 'left');
  label(g, 'ДОСТИГАННЯ', x0 + wN + wX * ext, y + V(110, 120), ease.out(prog(t, 1.0, 1.4)), V(32, 36), alpha(cream(), 0.8), 'right');
  const p = ease.outBack(prog(t, t2 - 0.1, t2 + 0.3));
  if (p > 0) { g.save(); g.translate(E.W / 2, y + V(300, 340)); g.scale(p, p); text(g, '+2–3 ТИЖНІ', 0, 0, { size: V(100, 110), color: coral(), font: FONTS.ui, weight: 900, glow: 26, glowColor: alpha(coral(), 0.7) }); g.restore(); }
  g.restore();
} });

// a corn cob icon
function cob(g, x, y, s, a = 1, ghost = 0) {
  g.save(); g.translate(x, y); g.scale(s, s);
  g.save(); g.globalAlpha *= a * (1 - ghost); g.fillStyle = '#f2c21a'; g.beginPath(); g.ellipse(0, 0, 34, 90, 0, 0, 7); g.fill(); for (let r = -3; r <= 3; r++) for (let c = -1; c <= 1; c++) circle(g, c * 18, r * 24, 7, '#ffdf6a');
  g.fillStyle = '#5fae6a'; for (const d of [-1, 1]) { g.beginPath(); g.moveTo(0, 90); g.quadraticCurveTo(d * 60, 20, d * 40, -50); g.quadraticCurveTo(d * 30, 40, 0, 96); g.fill(); } g.restore();
  if (ghost > 0) { g.globalAlpha *= a * ghost; g.strokeStyle = alpha(S().ui.accent, 0.9); g.lineWidth = 4; g.setLineDash([10, 8]); g.beginPath(); g.ellipse(0, 0, 34, 90, 0, 0, 7); g.stroke(); g.setLineDash([]); }
  g.restore();
}

// s19 — yield: 10 cobs, 1–2 vanish; −10–20 %
registerShot('s19', { draw(g, t, info) {
  UI.blueprint(g); g.save(); push(g, t, info, 1.0, 1.06);
  const tP = wt('1020', info, 1.68), loss = ease.inOut(prog(t, tP - 0.3, tP + 0.8));
  label(g, 'ВРОЖАЙ', E.W / 2, E.H * V(0.16, 0.17), ease.out(prog(t, 0.1, 0.5)), V(56, 64));
  for (let i = 0; i < 10; i++) { const r = Math.floor(i / 5), c = i % 5, k = ease.outBack(prog(t, 0.1 + i * 0.06, 0.5 + i * 0.06)); cob(g, E.W / 2 + (c - 2) * V(170, 190), E.H * 0.33 + r * V(250, 270), V(0.95, 1.05) * k, clamp(k), i >= 8 ? (i === 8 ? loss : clamp(loss * 1.6 - 0.3)) : 0); }
  const p = ease.outBack(prog(t, tP - 0.1, tP + 0.3));
  if (p > 0) { g.save(); g.translate(E.W / 2, E.H * 0.63); g.scale(p, p); text(g, '−10–20 %', 0, 0, { size: V(130, 150), color: coral(), font: FONTS.ui, weight: 900, glow: 30, glowColor: alpha(coral(), 0.7) }); g.restore(); }
  g.restore();
} });
