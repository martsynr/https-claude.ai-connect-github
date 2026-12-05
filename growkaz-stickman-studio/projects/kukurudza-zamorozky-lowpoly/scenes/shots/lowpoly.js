// Low-poly 3D storyboard frames: faceted diorama of a young corn field, frost, soil cutaways.
import { E, V, registerShot, text, rr, alpha, FONTS } from '/engine/core.js';

const BLUE = '#2f8fd8', TEAL = '#25b5a8', YEL = '#ffc93a', SOIL = '#7a5236', SOIL_D = '#5a3a26', GRASS = '#5cc26a', LEAF = '#46b04f', FROST = '#eef8ff', DEAD = '#6e5038';
const flat = (T, c, o = {}) => T.mat(c, { flat: true, ...o });

function leaf(T, len, color, frost) {
  const { THREE } = T, g = new THREE.Group();
  const m = new THREE.Mesh(new THREE.ConeGeometry(len * 0.13, len, 3), flat(T, color)); m.position.y = len / 2; m.scale.z = 0.35; m.castShadow = true; g.add(m);
  if (frost > 0) { const f = new THREE.Mesh(new THREE.ConeGeometry(len * 0.07, len * 0.4 * frost, 3), flat(T, FROST, { emissive: '#8fb8ff', emissiveIntensity: 0.25 })); f.position.y = len - len * 0.2 * frost; f.scale.z = 0.5; g.add(f); }
  return g;
}
function sprout(T, x, z, s = 1, o = {}) {
  const { THREE } = T, { frost = 0, dead = 0, leaves = 4, regrow = 0 } = o, g = new THREE.Group();
  const col = new THREE.Color(LEAF).lerp(new THREE.Color(DEAD), dead).getStyle();
  const h = (0.25 + 0.09 * leaves) * (1 - 0.5 * dead);
  const stem = T.cyl(0.025, 0.04, h, flat(T, col), 0, h / 2, 0, 5); stem.rotation.z = dead * 0.5; g.add(stem);
  for (let i = 0; i < leaves; i++) {
    const L = leaf(T, 0.42 - i * 0.05, col, frost); L.position.set(Math.sin(dead * 0.5) * -h * (0.25 + 0.18 * i), h * (0.25 + 0.18 * i) * (1 - dead * 0.3), 0);
    L.rotation.y = i * 2.4; L.rotation.z = (i % 2 ? 1 : -1) * (0.9 + dead * 1.3); g.add(L);
  }
  if (regrow > 0) { const r = leaf(T, 0.35 * regrow, '#8ce06a', 0); g.add(r); const r2 = leaf(T, 0.28 * regrow, '#8ce06a', 0); r2.rotation.z = 0.5; r2.rotation.y = 1.3; g.add(r2); }
  g.position.set(x, 0, z); g.scale.setScalar(s); return g;
}
function farmer(T, mood = 'smile') {
  const { THREE } = T, g = new THREE.Group();
  for (const sx of [-0.09, 0.09]) g.add(T.box(0.12, 0.5, 0.14, flat(T, '#3d5fa8'), sx, 0.25, 0));
  g.add(T.box(0.38, 0.45, 0.24, flat(T, '#e8603a'), 0, 0.72, 0));
  for (const sx of [-0.25, 0.25]) { const a = T.box(0.1, 0.42, 0.12, flat(T, '#e8603a'), sx, 0.7, 0); a.rotation.z = sx * (mood === 'cheer' ? -6 : 0.4); if (mood === 'cheer') a.position.y = 1.0; g.add(a); }
  const head = new THREE.Mesh(new THREE.IcosahedronGeometry(0.2, 1), flat(T, '#f0c09a')); head.position.y = 1.15; head.castShadow = true; g.add(head);
  g.add(T.cyl(0.21, 0.21, 0.1, flat(T, '#d8402e'), 0, 1.3, 0, 7)); g.add(T.box(0.2, 0.03, 0.2, flat(T, '#d8402e'), 0, 1.27, 0.15));
  for (const sx of [-0.07, 0.07]) g.add(T.box(0.04, 0.05, 0.02, T.basic('#1a1a22'), sx, 1.17, 0.19));
  const mouth = new THREE.Mesh(new THREE.TorusGeometry(0.05, 0.012, 3, 8, Math.PI), T.basic('#5a1f1f')); mouth.position.set(0, mood === 'sad' ? 1.05 : 1.09, 0.19); mouth.rotation.z = mood === 'sad' ? 0 : Math.PI; g.add(mouth);
  return g;
}
// floating diorama tile: soil block with grass top
function tile(T, st, o = {}) {
  const { w = 6, d = 4, grass = GRASS, frost = 0 } = o;
  st.add(T.box(w, 1.2, d, flat(T, SOIL), 0, -0.6, 0)); st.add(T.box(w, 0.08, d, flat(T, frost ? '#b8d4e8' : grass), 0, 0.0, 0));
  for (let i = -2; i <= 2; i++) st.add(T.box(w * 0.95, 0.05, 0.18, flat(T, frost ? '#d8ecff' : '#4aa058'), 0, 0.05, i * 0.75));
}
function cam(T, st, t, pos, look, fov = 40) { st.camera.fov = fov; st.camera.updateProjectionMatrix(); st.camera.position.set(pos[0] + t * 0.2, pos[1], pos[2]); st.camera.lookAt(...look); }
function pill(g, str, x, y, size = 54, bg = '#ffffff', fg = '#16324a') {
  g.font = `900 ${size}px ${FONTS.ui}`; const w = g.measureText(str).width + size * 1.1, h = size * 1.7;
  g.fillStyle = 'rgba(0,0,0,.25)'; rr(g, x - w / 2 + 6, y - h / 2 + 8, w, h, h / 2); g.fill(); g.fillStyle = bg; rr(g, x - w / 2, y - h / 2, w, h, h / 2); g.fill();
  text(g, str, x, y + 2, { size, color: fg, font: FONTS.ui, weight: 900 });
}
const big = (g, str, y, color = '#ffffff', size = 120) => text(g, str, E.W / 2, y, { size, color, font: FONTS.ui, weight: 900, glow: 24, glowColor: alpha('#000000', 0.5) });
const night = { mood: 'night', sky: ['#0d2a52', '#1d5a8f', '#3a8fc0'], fog: [18, 60], keyPos: [-4, 8, 5], keyIntensity: 2.0, ambient: 1.4, bloom: 0.3 };
const day = { mood: 'day', sky: ['#3aa0e8', '#8fd6f0', '#e8f8ff'], fog: [18, 60], keyPos: [-5, 9, 6], keyIntensity: 3.0, ambient: 1.6, bloom: 0.25 };

registerShot('L1', { kind: '3d',
  init(T) { const st = T.stage({ ...night, fov: 40 }); tile(T, st, { frost: 1 }); for (let r = -1; r <= 1; r++) for (let c = -3; c <= 3; c++) st.add(sprout(T, c * 0.8, r * 1.2, 1, { frost: 1 }));
    st.add(T.box(1.2, 1, 1, flat(T, '#e8d8b8'), 2.2, 0.5, -1.6)); const roof = T.cone(0.95, 0.7, flat(T, '#c8402e'), 2.2, 1.35, -1.6, 4); roof.rotation.y = Math.PI / 4; st.add(roof); return { stage: st }; },
  draw(s, t, info, T) { cam(T, s.stage, t, [0, 6.5, 13], [0, 0.2, 0], 40); },
  overlay(g) { big(g, 'ЗАМОРОЗКИ?', E.H * 0.15, '#dff3ff'); } });
registerShot('L2', { kind: '3d',
  init(T) { const st = T.stage({ ...night }); tile(T, st, { frost: 1 }); for (let c = -2; c <= 2; c++) st.add(sprout(T, c * 0.8 + 0.6, 0.6, 1.2, { frost: 0.6 }));
    st.add(T.box(0.18, 2.6, 0.18, flat(T, '#8a5e3a'), -1.6, 1.3, -0.4)); st.add(T.box(0.22, 1.8, 0.06, flat(T, '#f2f6fa'), -1.6, 1.5, -0.28));
    st.add(T.box(0.08, 0.7, 0.07, flat(T, BLUE, { emissive: BLUE, emissiveIntensity: 0.6 }), -1.6, 0.95, -0.24)); const b = new T.THREE.Mesh(new T.THREE.IcosahedronGeometry(0.12, 1), flat(T, BLUE, { emissive: BLUE, emissiveIntensity: 0.8 })); b.position.set(-1.6, 0.55, -0.24); st.add(b); return { stage: st }; },
  draw(s, t, info, T) { cam(T, s.stage, t, [-0.5, 2.8, 8], [-0.5, 0.9, 0], 40); },
  overlay(g) { pill(g, '0 … −1 °C', E.W / 2, E.H * 0.14, 70); } });
registerShot('L3', { kind: '3d',
  init(T) { const st = T.stage({ ...night, fog: [6, 30] }); tile(T, st, { frost: 1, w: 4, d: 3 }); st.add(sprout(T, 0, 0, 2.6, { frost: 0.9 })); return { stage: st }; },
  draw(s, t, info, T) { cam(T, s.stage, t, [0.4, 1.6, 2.6], [0, 0.9, 0], 45); },
  overlay(g) { pill(g, 'БІЛІ КІНЧИКИ', E.W * 0.5, E.H * 0.12, 54); pill(g, 'ПЛЯМИ НА ЗГИНІ', E.W * 0.5, E.H * 0.6, 48, '#eef8ff'); } });
registerShot('L4', { kind: '3d',
  init(T) { const st = T.stage({ ...day }); tile(T, st); for (let c = 0; c <= 3; c++) st.add(sprout(T, 0.1 + c * 0.6, 0.1 - c * 0.3, 1.2, { frost: 0.1 }));
    const f = farmer(T, 'cheer'); f.position.set(-0.7, 0, 0.9); f.rotation.y = 0.25; st.add(f); const sun = T.sphere(0.7, T.basic(YEL), 1.4, 5.2, -9); st.add(sun); return { stage: st }; },
  draw(s, t, info, T) { cam(T, s.stage, t, [0.2, 2.4, 7.5], [0.2, 0.8, 0], 40); },
  overlay(g) { pill(g, 'ЛИСТЯ ВІДНОВЛЮЄТЬСЯ ✓', E.W / 2, E.H * 0.12, 48, '#ffffff', '#1d7a3a'); } });
registerShot('L5', { kind: '3d',
  init(T) { const st = T.stage({ ...night, sky: ['#061428', '#0d2a52', '#1d4a7a'] }); tile(T, st, { frost: 1 }); for (let c = -2; c <= 2; c++) st.add(sprout(T, c * 0.9, 0.3, 1.3, { frost: 0.5, dead: 1 }));
    for (let i = 0; i < 9; i++) { const o = new T.THREE.Mesh(new T.THREE.OctahedronGeometry(0.12, 0), flat(T, FROST, { emissive: '#9fd0ff', emissiveIntensity: 0.6 })); o.position.set(-2 + i * 0.5, 1.4 + (i % 3) * 0.35, -0.5 + (i % 2)); o.rotation.set(i, i * 2, 0); st.add(o); }
    return { stage: st }; },
  draw(s, t, info, T) { cam(T, s.stage, t, [0, 3.0, 7.5], [0, 0.6, 0], 40); },
  overlay(g) { big(g, '−2…−3 °C', E.H * 0.14, '#ff7a6a', 130); pill(g, 'НАДЗЕМНА ЧАСТИНА ГИНЕ', E.W / 2, E.H * 0.24, 40, '#ffe0dc', '#8a1f1f'); } });
function cutaway(T, st, dry) {
  const lay = dry ? '#d98a3a' : '#3f7fd0';
  st.add(T.box(4, 0.08, 2, flat(T, GRASS), 0, 0, 0)); st.add(T.box(4, 1.0, 2, flat(T, lay, { emissive: lay, emissiveIntensity: 0.15 }), 0, -0.54, 0)); st.add(T.box(4, 1.0, 2, flat(T, SOIL_D), 0, -1.55, 0));
  if (dry) for (let i = 0; i < 6; i++) { const c = T.box(0.04, 0.7, 0.05, T.basic('#3a2414'), -1.6 + i * 0.6, -0.4, 1.0); c.rotation.z = (i % 2 ? 0.3 : -0.25); st.add(c); }
  else for (let i = 0; i < 12; i++) st.add(T.sphere(0.04, T.basic('#cfe8ff'), -1.8 + i * 0.32, -0.3 - (i % 3) * 0.25, 1.02));
  st.add(T.cyl(0.03, 0.03, 1.8, flat(T, LEAF), 0, -0.3, 1.0, 5));
  for (let a = -3; a <= 3; a++) { const r = T.cyl(0.012, 0.012, 0.6, T.basic('#e8d8c0'), a * 0.1, -1.35, 1.0, 4); r.rotation.z = a * 0.25; st.add(r); }
}
function gp(T, st, y, col) { const m = new T.THREE.Mesh(new T.THREE.IcosahedronGeometry(0.1, 0), flat(T, col, { emissive: col, emissiveIntensity: 1.2 })); m.position.set(0, y, 1.05); st.add(m); }
registerShot('L6', { kind: '3d',
  init(T) { const st = T.stage({ ...day, fog: false }); cutaway(T, st, false); const s = sprout(T, 0, 1.0, 1.3, { leaves: 4 }); st.add(s); gp(T, st, -0.3, YEL); return { stage: st }; },
  draw(s, t, info, T) { cam(T, s.stage, t, [0, 0.3, 4.6], [0, -0.2, 0], 50); },
  overlay(g) { pill(g, 'ДО 5 ЛИСТКІВ', E.W / 2, E.H * 0.1, 50); pill(g, 'ВОЛОГИЙ ШАР', E.W * 0.3, E.H * 0.6, 40, '#e0eeff'); pill(g, 'ТОЧКА РОСТУ ↓', E.W * 0.68, E.H * 0.5, 40, YEL); big(g, '7 ДНІВ ✓', E.H * 0.94, '#8ff0a0', 100); } });
registerShot('L7', { kind: '3d',
  init(T) { const st = T.stage({ ...day, sky: ['#e8a060', '#f8d8a0', '#fff4e0'], fog: false }); cutaway(T, st, true); const s = sprout(T, 0, 1.0, 1.3, { leaves: 4, dead: 0.6 }); st.add(s); gp(T, st, 0.25, '#ff4a3a'); return { stage: st }; },
  draw(s, t, info, T) { cam(T, s.stage, t, [0, 0.3, 4.6], [0, -0.2, 0], 50); },
  overlay(g) { pill(g, 'СУХИЙ ШАР', E.W * 0.3, E.H * 0.6, 40, '#ffe8d0', '#8a3a10'); pill(g, 'ВИЩЕ ҐРУНТУ', E.W * 0.68, E.H * 0.38, 40, '#ff6a5a', '#ffffff'); big(g, 'ГИНУТЬ', E.H * 0.94, '#ff6a5a', 110); } });
registerShot('L8', { kind: '3d',
  init(T) { const st = T.stage({ ...day }); tile(T, st, { w: 7 });
    st.add(sprout(T, -1.4, 0.2, 2.6, { leaves: 5 })); st.add(sprout(T, 0.0, 0.2, 1.4, { leaves: 4, dead: 0.15 }));
    for (let i = 0; i < 10; i++) { const miss = i >= 8; const b = T.box(0.36, 0.22, 0.36, flat(T, miss ? '#ffffff' : YEL, miss ? { transparent: true, opacity: 0.25 } : {}), 0.9 + (i % 5) * 0.4, 0.15 + Math.floor(i / 5) * 0.25, 0.9); st.add(b); }
    return { stage: st }; },
  draw(s, t, info, T) { cam(T, s.stage, t, [-0.1, 3.6, 13], [-0.1, 0.9, 0], 40); },
  overlay(g) { pill(g, '+2–3 ТИЖНІ', E.W / 2, E.H * 0.1, 60, '#ffffff', '#2f6fd0'); pill(g, '−10–20 % ВРОЖАЮ', E.W / 2, E.H * 0.2, 54, '#ff6a5a', '#ffffff'); } });
