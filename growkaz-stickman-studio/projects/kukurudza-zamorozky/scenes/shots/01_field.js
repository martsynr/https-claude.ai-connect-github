// shots/01_field.js — the cold field, the leaf macro, thaw, hard frost, regrowth, death, slower growth.
import { E, V, S, registerShot, mood, layer, blurLayer, veil, backdrop, ease, prog, clamp, lerp, shake, wordTime, seg, circle, ring, rr, glow, alpha, shade, mix, text, FONTS } from '/engine/core.js';
import { drawFigure, POSES, posesAt, breathe, bigFace } from '/engine/rig2d.js';
import * as FX from '/engine/fx2d.js';
import * as UI from '/engine/ui2d.js';
import { field, cornPlant } from '../sets/corn.js';
import { coldField, sproutRow, youngCorn, coldThermo, crystal, blade, leafMacro, GREEN, FROST } from '../sets/frost.js';
import { FARMER } from '../cast.js';

export const wt = (w, info, fb) => { const v = wordTime(w, info.shot.start); return (v != null && v < info.shot.end + 0.2 ? v : info.shot.start + fb) - info.shot.start; };
const SF = () => V(1.3, 1.75);
const pushCam = (t, info, z0, z1, extra = {}) => ({ z: lerp(z0, z1, ease.inOut(t / info.dur)), ...extra });

// s01 — frosty dawn field, young sprouts, snow
registerShot('s01', { draw(g, t, info) {
  const cam = pushCam(t, info, 1.0, 1.07, { y: V(-30, -60) });
  const { GY, M } = coldField(g, t, cam);
  layer(g, cam, 1, (g) => sproutRow(g, t, GY, M, () => ({ leaves: 3.5, frost: 1 }), { n: 6, s: V(1.1, 1.25) }));
  FX.snow(g, t, { count: 120, speed: 50 }); FX.fog(g, GY - 160, 320, '#9fb4e8', 0.25);
} });

// s02 — "ЗАМОРОЗКИ?"
registerShot('s02', { draw(g, t, info) {
  blurLayer(g, 12, (g) => coldField(g, t, { z: 1.15 + 0.05 * t, y: -60 })); veil(g, '#060a18', 0.45);
  const tZ = wt('заморозки', info, 0.6), a = ease.outBack(prog(t, tZ - 0.15, tZ + 0.25)), sc = 0.8 + 0.2 * a;
  for (let i = 0; i < 6; i++) crystal(g, E.W * (0.15 + 0.14 * i), E.H * (0.3 + 0.08 * Math.sin(i * 2.3)), 26 + (i % 3) * 10, t * 0.4 + i, 0.5 * clamp(a));
  g.save(); g.translate(E.W / 2, E.H * 0.42); g.scale(sc, sc); text(g, 'ЗАМОРОЗКИ?', 0, 0, { size: V(150, 128), color: '#cfe6ff', glow: 40, glowColor: 'rgba(110,170,255,.85)', alpha: clamp(a), spacing: 4 }); g.restore();
  if (t > tZ) FX.rings(g, E.W / 2, E.H * 0.42, t - tZ, { count: 2, r0: 80, r1: 520, speed: 1.1, color: FROST, a: 0.35 });
  FX.snow(g, t, { count: 80, speed: 40 });
} });

// s03 — thermometer slides to −1
registerShot('s03', { draw(g, t, info) {
  const cam = pushCam(t, info, 1.2, 1.27);
  const { GY, M } = coldField(g, t, cam);
  const t0 = wt('0', info, 2.07), t1 = wt('1', info, 2.55);
  const val = lerp(3, 0, ease.inOut(prog(t, 0.3, t0 + 0.2))) - ease.inOut(prog(t, t1, t1 + 0.7));
  layer(g, cam, 1, (g) => {
    coldThermo(g, E.W / 2 - V(170, 190), GY - V(40, 80), V(560, 600), val);
    youngCorn(g, E.W / 2 + V(200, 210), GY + 60, V(1.5, 1.7), { leaves: 4, frost: 0.6 * prog(t, t1, info.dur), rim: M.rim, sway: Math.sin(t) * 4, t });
  });
  UI.readout(g, { value: '0 … −1 °C', x: E.W / 2, y: E.H * V(0.16, 0.13), align: 'center', size: V(90, 100), color: '#9fd0ff', a: ease.out(prog(t, t1 - 0.1, t1 + 0.3)) });
  FX.snow(g, t, { count: 100, speed: 50 });
} });

// s04 — macro: leaf tip goes white
registerShot('s04', { draw(g, t, info) {
  const cam = pushCam(t, info, 1.0, 1.1, { r: 0.01 });
  const { M } = leafMacro(g, t, cam);
  const tK = wt('кінчики', info, 1.09), fr = ease.inOut(prog(t, tK - 0.3, tK + 0.9));
  layer(g, cam, 1, (g) => {
    g.save(); g.translate(V(-80, -60), E.H * V(0.75, 0.72)); g.rotate(-0.15);
    const b = blade(g, 0, 0, 1, V(1300, 980), { color: shade(GREEN, -0.15), frost: fr * 1.1, rim: M.rim, lift: 0.75 });
    for (let i = 0; i < 7; i++) crystal(g, b.tip[0] - 40 - i * 55, b.tip[1] + Math.sin(i * 1.7) * 40 + 30, 10 + (i % 3) * 6, t * 0.5 + i, fr * (1 - i / 9));
    g.restore();
  });
  for (let i = 0; i < 5; i++) FX.sparkle(g, E.W * (0.55 + 0.08 * i), E.H * (0.2 + 0.05 * (i % 3)), 18, FROST, fr * (0.5 + 0.5 * Math.sin(t * 5 + i)));
  FX.snow(g, t, { count: 60, speed: 30 });
} });

// s06 — FARMER crouches by a frosted sprout
registerShot('s06', { draw(g, t, info) {
  const cam = pushCam(t, info, 1.3, 1.36, { x: -20 });
  const { GY, M } = coldField(g, t, cam);
  const tB = wt('білясте', info, 2.55), s = SF(), sx = E.W / 2 + V(150, 170);
  let leafPt = [0, 0];
  layer(g, cam, 1, (g) => {
    drawFigure(g, { x: E.W / 2 - V(180, 200), y: GY + 40, s, facing: 1, outfit: FARMER, pose: breathe(POSES.crouch, t), expr: t > tB ? 'worried' : 'thinking', look: [0.8, 0.3], blink: (t % 3.1) > 3.0, rim: { color: M.rim, dir: [0.5, -1] } });
    const r = youngCorn(g, sx, GY + 60, V(1.7, 1.9), { leaves: 4, frost: 0.55, bend: ease.out(prog(t, tB - 0.4, tB + 0.6)), rim: M.rim, sway: Math.sin(t) * 3, t });
    leafPt = r.top;
  });
  UI.callout(g, t, { at: [sx + V(40, 40), GY - V(160, 200)], to: [sx - V(60, 80), E.H * V(0.22, 0.24)], str: 'БІЛЯСТІ ПЛЯМИ', color: FROST, start: tB, size: V(40, 46) });
  FX.snow(g, t, { count: 70, speed: 40 });
} });

// s07 — sunrise thaw; leaves recover; clock
registerShot('s07', { draw(g, t, info) {
  const u = ease.inOut(prog(t, 0.4, info.dur - 0.6)), cam = pushCam(t, info, 1.15, 1.2, { y: -lerp(0, 40, u) });
  const { GY, M } = coldField(g, t, cam, { thaw: u });
  const tV = wt('відновлюється', info, 2.63);
  layer(g, cam, 1, (g) => {
    drawFigure(g, { x: E.W / 2 - V(220, 260), y: GY + 30, s: SF(), facing: 1, outfit: FARMER, pose: breathe(posesAt(t, [[0, POSES.crossArms], [tV - 0.2, POSES.relaxed]]), t), expr: t > tV ? 'smile' : 'neutral', blink: (t % 2.9) > 2.8, rim: { color: M.rim, dir: [-0.5, -1] } });
    for (let i = 0; i < 3; i++) youngCorn(g, E.W / 2 + V(10, 0) + i * V(160, 150), GY + 50 + (i % 2) * 40, V(1.4, 1.5), { leaves: 4, frost: 0.6 * (1 - u), bend: 0.5 * (1 - u), color: mix(GREEN, '#7fd06a', u * 0.4), rim: M.rim, sway: Math.sin(t + i) * 5, t: t + i });
  });
  FX.clock(g, E.W - V(140, 150), E.H * V(0.15, 0.12), V(60, 70), t * 3);
  if (t > tV) FX.sparkle(g, E.W / 2 + V(170, 150), GY - 180, 30, S().ui.gold, 0.6 + 0.4 * Math.sin(t * 6));
  FX.dust(g, t, { count: 30, color: '#ffe2bd', a: 0.3 * u });
} });

// s08 — night storm: thermometer plunges to −3
registerShot('s08', { draw(g, t, info) {
  const cam = pushCam(t, info, 1.2, 1.28, { r: -0.01 });
  const { GY, M } = coldField(g, t, cam, { mood: 'night' });
  const t3 = wt('23', info, 1.55), val = lerp(0, -3.2, ease.inOut(prog(t, 0.2, t3 + 0.6)));
  layer(g, cam, 1, (g) => {
    coldThermo(g, E.W / 2 - V(170, 190), GY - V(40, 80), V(560, 600), val);
    youngCorn(g, E.W / 2 + V(200, 210), GY + 60, V(1.5, 1.7), { leaves: 4, frost: 1, shiver: 1, rim: M.rim, t });
  });
  UI.readout(g, { value: '−2 … −3 °C', x: E.W / 2, y: E.H * V(0.16, 0.13), align: 'center', size: V(90, 100), color: S().ui.accent, a: ease.out(prog(t, t3 - 0.1, t3 + 0.3)) });
  const tN = wt('нижче', info, 3.19); if (t > tN) text(g, 'І НИЖЧЕ', E.W / 2, E.H * V(0.16, 0.13) + V(100, 110), { size: V(50, 56), color: alpha(S().ui.accent, 0.9), font: FONTS.ui, weight: 900, spacing: 4, alpha: ease.out(prog(t, tN, tN + 0.3)) });
  FX.snow(g, t, { count: 220, speed: 120 }); FX.fog(g, GY - 120, 300, '#8aa4e0', 0.3);
} });

// s09 — sprouts ice over and collapse
registerShot('s09', { draw(g, t, info) {
  const tK = wt('знищити', info, 1.39), d = ease.inOut(prog(t, tK - 0.3, tK + 1.0));
  const sh = t > tK - 0.1 && t < tK + 0.6 ? Math.sin(t * 80) * 12 * (1 - (t - tK + 0.1) / 0.7) : 0;
  const cam = pushCam(t, info, 1.25, 1.32, { x: sh, y: sh * 0.5 });
  const { GY, M } = coldField(g, t, cam, { mood: 'night' });
  layer(g, cam, 1, (g) => { for (let i = 0; i < 4; i++) youngCorn(g, E.W * (0.12 + i * 0.26), GY + 50 + (i % 2) * 50, V(1.4, 1.6), { leaves: 4, frost: 1, dead: d, rim: M.rim, t: t + i }); });
  for (let i = 0; i < 8; i++) crystal(g, E.W * (0.08 + i * 0.12), GY - 220 - (i % 3) * 90, 14 + (i % 2) * 8, t + i, 0.7 * (1 - d * 0.5));
  if (t > tK - 0.1 && t < tK + 0.25) { g.fillStyle = alpha(FROST, 0.35 * (1 - (t - tK + 0.1) / 0.35)); g.fillRect(0, 0, E.W, E.H); }
  FX.snow(g, t, { count: 180, speed: 100 });
} });

// s13 — golden morning: dead stubs, new green shoots; 7 ДНІВ
registerShot('s13', { draw(g, t, info) {
  const cam = pushCam(t, info, 1.18, 1.24, { y: -30 }), u = ease.inOut(prog(t, 0.2, info.dur - 0.2));
  const { GY, M } = field(g, t, cam, { mood: 'golden', grow: 0 });
  layer(g, cam, 1, (g) => { for (let i = 0; i < 4; i++) youngCorn(g, E.W * (0.12 + i * 0.26), GY + 50 + (i % 2) * 50, V(1.4, 1.6), { leaves: 4, dead: 1, regrow: clamp(u * 1.2 - i * 0.08), rim: M.rim, t: t + i }); });
  const tT = wt('тижня', info, 1.0);
  UI.badge(g, { str: '7 ДНІВ', x: E.W / 2 + V(160, 140), y: E.H * V(0.16, 0.14), size: V(70, 80), a: ease.out(prog(t, tT - 0.1, tT + 0.3)) });
  FX.clock(g, E.W / 2 - V(160, 200), E.H * V(0.16, 0.135), V(50, 56), t * 6);
  FX.dust(g, t, { count: 40, color: '#ffe2bd', a: 0.35 });
} });

// s16 — sprouts die completely; FARMER sad
registerShot('s16', { draw(g, t, info) {
  const cam = pushCam(t, info, 1.25, 1.3), d = ease.inOut(prog(t, 0.2, 1.6));
  const { GY, M } = coldField(g, t, cam);
  layer(g, cam, 1, (g) => {
    drawFigure(g, { x: E.W / 2 - V(230, 270), y: GY + 30, s: SF(), facing: 1, outfit: FARMER, pose: breathe(posesAt(t, [[0, POSES.stand], [0.9, POSES.sad]]), t), expr: t > 0.9 ? 'sad' : 'worried', look: [0.6, 0.6], rim: { color: M.rim, dir: [0.5, -1] } });
    for (let i = 0; i < 3; i++) youngCorn(g, E.W / 2 + i * V(160, 150), GY + 50 + (i % 2) * 40, V(1.4, 1.5), { leaves: 4, frost: 0.5, dead: d, color: mix(GREEN, '#5a5040', d * 0.6), rim: alpha(M.rim, 1 - d * 0.6), t: t + i });
  });
  const x = ease.outBack(prog(t, 1.0, 1.35)); if (x > 0) { g.save(); g.translate(E.W / 2 + V(160, 150), E.H * V(0.2, 0.19)); g.scale(x, x); seg(g, [[-60, -60], [60, 60]], 18, S().ui.accent); seg(g, [[60, -60], [-60, 60]], 18, S().ui.accent); glow(g, 0, 0, 140, S().ui.accent, 0.3); g.restore(); }
  FX.snow(g, t, { count: 90, speed: 40 });
} });

// s17 — two plants side by side: normal vs frost-damaged growth
registerShot('s17', { draw(g, t, info) {
  const cam = pushCam(t, info, 1.05, 1.1, { y: V(-60, -120) }), u = ease.inOut(prog(t, 0.3, info.dur - 0.3));
  let GY, M, plant; blurLayer(g, 10, (g) => ({ GY, M, plant } = field(g, t, cam, { mood: 'golden', grow: 0.25 }))); veil(g, '#06100a', 0.35);
  plant = shade(plant, -0.45);
  layer(g, cam, 1, (g) => {
    g.fillStyle = alpha('#000000', 0.2); g.fillRect(E.W / 2 - 3, GY - V(900, 1000), 6, V(1000, 1100));
    cornPlant(g, E.W * 0.27, GY + 80, V(180, 200) + u * V(560, 640), { sway: Math.sin(t) * 6, seed: 4, color: plant, rim: M.rim, leaves: 8, tassel: u > 0.8, ear: false, w: 14 });
    cornPlant(g, E.W * 0.73, GY + 80, V(160, 180) + u * V(240, 280), { sway: Math.sin(t + 1) * 6, seed: 7, color: mix(plant, '#6a5a3a', 0.3), rim: M.rim, leaves: 6, tassel: false, ear: false, w: 12 });
  });
  const a = ease.out(prog(t, 0.4, 0.8));
  text(g, 'НОРМА', E.W * 0.27, E.H * V(0.14, 0.12), { size: V(46, 52), color: S().ui.cream, font: FONTS.ui, weight: 900, spacing: 3, alpha: a });
  text(g, 'ПІСЛЯ', E.W * 0.73, E.H * V(0.14, 0.12) - V(0, 30), { size: V(40, 44), color: '#9fd0ff', font: FONTS.ui, weight: 900, spacing: 3, alpha: a });
  text(g, 'ЗАМОРОЗКУ', E.W * 0.73, E.H * V(0.14, 0.12) + V(40, 26), { size: V(40, 44), color: '#9fd0ff', font: FONTS.ui, weight: 900, spacing: 3, alpha: a });
  FX.dust(g, t, { count: 40, color: '#ffe2bd', a: 0.35 });
} });
