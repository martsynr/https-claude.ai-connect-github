// sets/frost.js — young corn with frost / damage / regrowth, the cold field, the leaf macro, soil cross-section.
import { E, V, S, mood, layer, backdrop, rr, seg, circle, ring, poly, linGrad, radGrad, glow, alpha, shade, mix, text, FONTS, ease, prog, clamp, lerp, rng } from '/engine/core.js';
import * as FX from '/engine/fx2d.js';
import { field, cornPlant } from './corn.js';

export const GREEN = '#4f9a48', GREEN_L = '#6ac25e', DEAD = '#2a1d16', FROST = '#e8f2ff';

// one leaf blade from (bx,by). side ±1. frost: 0..1 white tip, bend: 0..1 white patch at the bend, dead: 0..1 droop+dark
export function blade(g, bx, by, side, len, o) {
  const { color, frost = 0, bend = 0, dead = 0, lift = 0.55, rim = null } = o;
  const droop = lerp(lift, -0.3, dead);
  const c1 = [bx + side * len * 0.45, by - len * (0.5 + 0.2 * droop)], tip = [bx + side * len * (1 - 0.25 * dead), by - len * droop * 0.55 + len * 0.15];
  const w = len * 0.11;
  const path = () => { g.beginPath(); g.moveTo(bx, by); g.quadraticCurveTo(c1[0], c1[1] - w * 0.3, tip[0], tip[1]); g.quadraticCurveTo(c1[0] + side * w * 0.3, c1[1] + w * 1.3, bx, by + w * 1.4); g.closePath(); };
  g.fillStyle = color; path(); g.fill();
  if (rim) { g.strokeStyle = alpha(rim, 0.45); g.lineWidth = 2; g.beginPath(); g.moveTo(bx, by); g.quadraticCurveTo(c1[0], c1[1] - w * 0.3, tip[0], tip[1]); g.stroke(); }
  seg(g, [[bx, by + w * 0.3], [lerp(bx, tip[0], 0.85), lerp(by, tip[1], 0.85)]], Math.max(1, w * 0.12), alpha('#000000', 0.18));
  if (frost > 0) { g.save(); path(); g.clip(); const fx = lerp(c1[0], tip[0], 0.75), fy = lerp(c1[1], tip[1], 0.75); glow(g, fx, fy, len * 0.7 * frost, FROST, 0.9); circle(g, tip[0], tip[1], len * 0.42 * frost, alpha(FROST, 0.9)); g.restore(); }
  if (bend > 0) { g.save(); path(); g.clip(); const bx2 = lerp(bx, c1[0], 0.9), by2 = lerp(by, c1[1], 0.75); glow(g, bx2, by2, len * 0.3 * bend, FROST, 0.9); circle(g, bx2, by2, len * 0.11 * bend, alpha(FROST, 0.6)); g.restore(); }
  return { tip, c1 };
}

// young corn plant (sprout). x,y = soil point; s scale; o: {leaves 1..5 (fractional = growing), frost, bend, dead, regrow, rim, sway, color}
export function youngCorn(g, x, y, s, o = {}) {
  const { leaves = 4, frost = 0, bend = 0, dead = 0, regrow = 0, rim = null, sway = 0, color = GREEN, shiver = 0, t = 0 } = o;
  const col = mix(color, DEAD, dead * 0.9), dx = Math.sin(t * 40) * 3 * shiver;
  g.save(); g.translate(x + dx, y); g.scale(s, s);
  const n = Math.ceil(leaves), h = 40 + 34 * leaves, lean = sway + dead * 26;
  const stemTop = [lean, -h * (1 - 0.45 * dead)];
  g.strokeStyle = col; g.lineWidth = 9; g.lineCap = 'round'; g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(lean * 0.2, -h * 0.5, stemTop[0], stemTop[1]); g.stroke();
  const tips = [];
  for (let i = 0; i < n; i++) {
    const k = clamp(leaves - i), f = (i + 1) / (n + 1), bx = lerp(0, stemTop[0], f * f), by = lerp(0, stemTop[1], f), side = i % 2 ? 1 : -1;
    tips.push(blade(g, bx, by, side, (70 + 22 * (n - i)) * k, { color: col, frost, bend, dead, rim, lift: 0.4 + 0.2 * (i % 2) }));
  }
  if (frost > 0) for (let i = 0; i < 4; i++) circle(g, stemTop[0] + (i - 1.5) * 10, stemTop[1] + i * 26, 3, alpha(FROST, 0.6 * frost));
  if (regrow > 0) {                                                 // fresh green shoot from the centre
    const rh = 150 * regrow; g.strokeStyle = GREEN_L; g.lineWidth = 8; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -rh); g.stroke();
    blade(g, 0, -rh * 0.7, -1, 90 * regrow, { color: GREEN_L, lift: 0.9 }); blade(g, 0, -rh * 0.9, 1, 80 * regrow, { color: GREEN_L, lift: 1.0 });
    glow(g, 0, -rh, 90 * regrow, '#c6ff3d', 0.25);
  }
  g.restore();
  return { h: h * s, top: [x + stemTop[0] * s, y + stemTop[1] * s] };
}

// the cold early-spring field: storm mood, bare soil, frost band on the ground. o.thaw 0..1 blends to golden
export function coldField(g, t, cam, o = {}) {
  const thaw = o.thaw || 0, md = thaw > 0.5 ? 'golden' : (o.mood || 'storm');
  const { GY, M } = field(g, t, cam, { mood: md, grow: 0 });
  layer(g, cam, 0.92, (g) => {
    g.fillStyle = alpha(FROST, 0.22 * (1 - thaw)); g.fillRect(-E.W, GY - 6, E.W * 3, 50);
    for (let i = 0; i < 5; i++) seg(g, [[-E.W, GY + 70 + i * i * 30], [E.W * 2, GY + 70 + i * i * 30]], 2, alpha(FROST, 0.12 * (1 - thaw)));
  });
  if (thaw > 0 && thaw < 1) { g.save(); g.globalAlpha = thaw > 0.5 ? (1 - thaw) * 2 : thaw * 2; g.fillStyle = alpha('#ffd59a', 0.18); g.fillRect(0, 0, E.W, E.H); g.restore(); }
  return { GY, M };
}

// a row of young plants across the field; fn(i) → per-plant options
export function sproutRow(g, t, GY, M, fn = () => ({}), o = {}) {
  const { n = 6, s = V(1.0, 1.15), y0 = 50, spread = 0.18 } = o;
  for (let i = 0; i < n; i++) youngCorn(g, E.W * (0.04 + i * spread), GY + y0 + (i % 2) * 50, s, { rim: M.rim, sway: Math.sin(t + i) * 4, t: t + i, ...fn(i) });
}

// thermometer that reads below zero: scale +5 .. -5
export function coldThermo(g, x, y, h, val, o = {}) {
  const col = val > 0 ? '#ffb15a' : val > -1.5 ? '#7fc8ff' : '#4fa0ff', top = y - h, k = clamp((val + 5) / 10);
  rr(g, x - 26, top, 52, h, 26); g.fillStyle = 'rgba(230,240,255,.16)'; g.fill(); g.strokeStyle = 'rgba(230,240,255,.75)'; g.lineWidth = 4; g.stroke();
  circle(g, x, y + 20, 48, col); glow(g, x, y + 20, 140, col, 0.45);
  const ly = lerp(y, top + 18, k); rr(g, x - 13, ly, 26, y - ly + 12, 13); g.fillStyle = col; g.fill();
  for (let v = -5; v <= 5; v++) { const ty = lerp(y, top + 18, (v + 5) / 10); seg(g, [[x + 32, ty], [x + (v % 5 ? 48 : 64), ty]], 3, 'rgba(230,240,255,.7)'); if (v % 5 === 0) text(g, (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v) + '°', x + 112, ty, { size: 40, color: v === 0 ? S().ui.gold : 'rgba(230,240,255,.85)', font: FONTS.ui, weight: 900 }); }
}

// ice crystal (6 spokes)
export function crystal(g, x, y, r, rot = 0, a = 1) {
  g.save(); g.translate(x, y); g.rotate(rot); g.globalAlpha *= a;
  for (let i = 0; i < 6; i++) { const an = (i / 6) * Math.PI * 2, ex = Math.cos(an) * r, ey = Math.sin(an) * r; seg(g, [[0, 0], [ex, ey]], Math.max(1.5, r * 0.08), FROST); const mx = ex * 0.6, my = ey * 0.6; seg(g, [[mx, my], [mx + Math.cos(an + 0.7) * r * 0.3, my + Math.sin(an + 0.7) * r * 0.3]], Math.max(1, r * 0.05), FROST); seg(g, [[mx, my], [mx + Math.cos(an - 0.7) * r * 0.3, my + Math.sin(an - 0.7) * r * 0.3]], Math.max(1, r * 0.05), FROST); }
  glow(g, 0, 0, r * 1.4, FROST, 0.25); g.restore();
}

// blueprint soil cross-section. o: {soilY, moist 0..1, dry 0..1, gpDepth (+ below, − above surface, px), gpColor, leaves, plantDead, cx, a}
export function soilSection(g, t, o = {}) {
  const ui = S().ui, bp = ui.blueprint, cx = o.cx ?? E.W / 2, sy = o.soilY ?? E.H * 0.5, W = E.W * 1.2;
  const moist = o.moist || 0, dry = o.dry || 0;
  // soil body
  g.fillStyle = alpha(bp, 0.06); g.fillRect(-100, sy, W + 200, E.H);
  for (let i = 0; i < 40; i++) { const r = rng(i + 3), px = r() * E.W, py = sy + 40 + r() * 600; circle(g, px, py, 3 + r() * 6, alpha(bp, 0.25)); }
  if (moist > 0) { g.fillStyle = linGrad(g, 0, sy, 0, sy + 320, [alpha('#4fa0ff', 0.32 * moist), alpha('#4fa0ff', 0.08 * moist)]); g.fillRect(-100, sy, W + 200, 320); for (let i = 0; i < 14; i++) { const r = rng(i + 50), dx = r() * E.W, dy = sy + 40 + r() * 240 + Math.sin(t * 2 + i) * 4; g.fillStyle = alpha('#9fd0ff', 0.6 * moist); g.beginPath(); g.ellipse(dx, dy, 6, 9, 0, 0, 7); g.fill(); } }
  if (dry > 0) {
    g.fillStyle = alpha('#e08a3a', 0.28 * dry); g.fillRect(-100, sy, W + 200, 260);
    for (let i = 0; i < 9; i++) { const r = rng(i + 90), x0 = r() * E.W, pts = [[x0, sy]]; for (let k = 1; k < 5; k++) pts.push([x0 + (r() - 0.5) * 60, sy + k * 50 * dry]); g.strokeStyle = alpha('#ffb070', 0.8 * dry); g.lineWidth = 3; g.beginPath(); g.moveTo(...pts[0]); pts.slice(1).forEach(p => g.lineTo(...p)); g.stroke(); }
  }
  // surface line
  seg(g, [[-100, sy], [E.W + 100, sy]], 5, bp);
  // plant: stem from seed (deep) up through the surface
  const seedY = sy + 300, gpY = sy + (o.gpDepth ?? 110), dead = o.plantDead || 0, col = mix(bp, '#7a5a4a', dead);
  seg(g, [[cx, seedY], [cx, sy - 180]], 6, col);
  for (let i = 0; i < 6; i++) { const a = -0.6 + i * 0.24; seg(g, [[cx, seedY], [cx + Math.sin(a) * 160, seedY + Math.cos(a) * 140]], 3, alpha(bp, 0.6)); }
  circle(g, cx, seedY, 18, alpha(ui.cream, 0.7));
  const nl = o.leaves ?? 3;
  for (let i = 0; i < Math.ceil(nl); i++) { const k = clamp(nl - i), side = i % 2 ? 1 : -1, by = sy - 40 - i * 34, len = (140 + 20 * (3 - i)) * k, droop = dead * 0.9; g.strokeStyle = col; g.lineWidth = 5; g.beginPath(); g.moveTo(cx, by); g.quadraticCurveTo(cx + side * len * 0.5, by - len * (0.5 - droop), cx + side * len, by - len * (0.25 - droop * 1.2)); g.stroke(); }
  // growing point
  const gpc = o.gpColor || ui.gold, pulse = 1 + 0.12 * Math.sin(t * 6), ga = o.gpA ?? 1;
  if (ga > 0) { glow(g, cx, gpY, 90 * pulse, gpc, 0.55 * ga); circle(g, cx, gpY, 20 * pulse, alpha(gpc, ga)); ring(g, cx, gpY, 30 * pulse, 3, alpha(gpc, 0.8 * ga)); }
  return { cx, sy, gpY, seedY };
}

// the leaf macro: one large leaf crossing the frame on a dark cold backdrop
export function leafMacro(g, t, cam, o = {}) {
  const M = mood(o.mood || 'storm');
  layer(g, cam, 0.2, (g) => { backdrop(g, [shade(M.sky[0], -0.2), shade(M.sky[1], -0.3)]); for (let i = 0; i < 8; i++) glow(g, (i * 271) % E.W, (i * 433) % E.H, 140, M.rim, 0.07); });
  return { M };
}
