// Thế giới: nền biển dốc dần từ rạn nông (trái) xuống vực sâu (phải), cây cỏ, đàn cá cơm.
import { clamp, curve, ease, rnd, seeded } from './util.js';
import { GLOW, drawLid, lookOf } from './decor.js';
export const EDGE = 55;
export const ZONES = [[-EDGE, 'Rạn san hô nắng'], [-25, 'Rừng rong bẹ'], [0, 'Vùng tàu đắm'], [28, 'Vực sâu']];
const FLOOR = [[-55, -6.2], [-40, -6.5], [-25, -7.4], [-12, -9.6], [0, -12], [14, -14], [27, -17], [38, -22.5], [47, -26], [55, -26.4]];
const base = (x) => { let i = 1; while (i < FLOOR.length - 1 && x > FLOOR[i][0]) i++; const [a, u] = FLOOR[i - 1], [b, v] = FLOOR[i], t = clamp((x - a) / (b - a), 0, 1); return u + (v - u) * t * t * (3 - 2 * t); };
/** Độ cao mặt cát. Phía trước (z > 0) thoải xuống, phía sau (z < -5) nổi đồi làm hậu cảnh. */
export function ground(x, z = 0) {
  let h = base(x) + 0.20 * Math.sin(x * 0.55 + z * 0.3) + 0.11 * Math.sin(x * 1.3 - z * 0.7 + 1) + 0.03 * Math.sin(x * 3.1 + z * 2.3);
  if (z > 0) h -= 0.10 * z * z; const b = clamp((-z - 4.5) / 10, 0, 1); if (b > 0) h += b * b * (2.3 + 1.5 * Math.sin(x * 0.21 + 1) + 0.9 * Math.sin(x * 0.47)); return h;
}
const CHUNK = 5, ZS = [9.5, 7.4, 5.6]; for (let z = 4.2; z > -16.5; z -= z > -3 ? 0.24 : z > -8 ? 0.45 : 0.85) ZS.push(z);
const FINE = ZS.flatMap((z, i) => (i ? [0.5, 1].map((k) => ZS[i - 1] + (z - ZS[i - 1]) * k) : [z])); // lưới mịn hơn để bóng tiếp xúc không vỡ ô
/** spots: chỗ đá và cây chạm cát [x, z, bán kính, độ tối], tô sẵn vào màu đỉnh thành bóng tiếp xúc. */
export function buildGround(R, spots = []) {
  const ZS = FINE, nx = 36, nz = ZS.length, e = 0.05, idx = []; for (let j = 0; j < nz - 1; j++) for (let i = 0; i < nx; i++) { const a = j * (nx + 1) + i, b = a + nx + 1; idx.push(a, a + 1, b + 1, a, b + 1, b); }
  const chunks = []; for (let x0 = -EDGE - 15; x0 < EDGE + 15; x0 += CHUNK) {
    const pos = [], nor = [], col = [], near = spots.filter((s) => s[0] + 2 * s[2] > x0 && s[0] - 2 * s[2] < x0 + CHUNK); for (const z of ZS) for (let i = 0; i <= nx; i++) { const x = x0 + CHUNK * i / nx, h = ground(x, z), a = ground(x + e, z) - ground(x - e, z), b = ground(x, z + e) - ground(x, z - e), l = Math.hypot(a, 2 * e, b); pos.push(x, h, z); nor.push(-a / l, 2 * e / l, -b / l); let k = 1; for (const [sx, sz, sr, sk] of near) { const q = ((x - sx) ** 2 + ((z - sz) * 1.25) ** 2) / (sr * sr); if (q < 5) k *= 1 - sk * Math.exp(-q * 1.1); } k = Math.round(255 * Math.max(0.25, k)); col.push(k, k, k, 255); }
    const name = `sand${chunks.length}`; R.mesh(name, new Float32Array(pos), new Float32Array(nor), new Uint16Array(idx), new Uint8Array(col)); chunks.push([name, x0]);
  }
  return (draw) => { const v = R.view, w = v.w / 2 * (R.D + 16.5) / R.D; for (const [n, x0] of chunks) if (x0 + CHUNK > v.cx - w && x0 < v.cx + w) draw(n); };
}

/** Cây cỏ và đá, rải cố định theo từng vùng. Trả về hàm vẽ những gì trong khung nhìn và chỗ ở của cá hề. */
const ROCK = /^(stone|crag)/, SOLID = /^(stone|crag|reef|arch|wreck|vent|bones|column|chest|amphora|anchor)/, FIXED = /^(stag|brain|star|table|fan|sponge|leather|urchin|worms|lamp|anemone)/;
/** Cảnh xếp tay của từng vùng: [lưới, x, z, cỡ, hướng]. */
const SCENE = [
  // rạn san hô nắng
  ['reef2', -43.4, -2.9, 1.25, 0.3], ['reef0', -36.0, -2.9, 1.2, 1.9], ['reef1', -46.2, -3.6, 1.3, 4.0], ['reef2', -51.2, -3.0, 1.2, 2.2], ['reef0', -33.0, -4.0, 1.5, 5.1], ['reef1', -28.8, -2.6, 1.3, 0.6], ['reef0', -39.6, -5.0, 1.7, 3.3],
  ['stag0', -41.6, -1.7, 1.15, 0.4], ['stag1', -36.9, -1.35, 1.0, 2.0], ['table0', -44.9, -1.5, 1.2, 1.0], ['table1', -34.6, -2.0, 1.4, 0.2], ['brain0', -42.4, -0.95, 0.85, 1.4], ['star0', -35.5, -1.0, 0.95, 0.5], ['fan0', -44.4, -2.0, 1.35, 0.25], ['fan1', -34.0, -1.7, 1.3, -0.3], ['leather0', -40.6, -2.2, 1.35, 0.8], ['leather1', -46.3, -1.25, 1.2, 0.8], ['sponge0', -37.6, -2.5, 1.25, 0.0], ['sponge1', -48.8, -1.9, 1.2, 1.1],
  ['stag0', -49.8, -1.2, 1.2, 3.0], ['stag1', -52.6, -1.6, 1.3, 1.2], ['fan1', -50.6, -2.0, 1.4, 0.2], ['table0', -30.2, -1.9, 1.4, 2.4], ['brain0', -32.8, -1.15, 1.0, 0.2], ['stag1', -29.6, -1.0, 0.95, 4.0], ['fan0', -27.4, -2.0, 1.4, -0.2], ['leather0', -26.6, -1.3, 1.1, 2.0], ['starfish0', -40.7, -0.55, 0.85, 0.2], ['starfish1', -45.6, -0.75, 0.8, -0.3], ['starfish2', -37.9, -0.35, 0.62, 0.5], ['starfish0', -30.9, -0.7, 0.85, -0.4], ['starfish2', -48.0, -0.5, 0.6, 0.1], ['urchin', -43.7, -0.75, 0.75, 0], ['urchin', -34.9, -0.55, 0.65, 1], ['urchin', -28.0, -0.8, 0.8, 2],
  // rừng rong bẹ
  ['arch', -23.6, -3.4, 1.75, 0.25], ['sponge1', -20.2, -1.5, 1.2, 0], ['leather1', -16.4, -1.2, 1.2, 1], ['starfish1', -18.3, -0.6, 0.85, 0.3], ['urchin', -14.2, -0.7, 0.85, 0], ['urchin', -13.7, -1.0, 0.7, 2], ['star0', -10.8, -1.1, 1.1, 0], ['sponge0', -7.4, -1.7, 1.3, 2], ['starfish0', -5.2, -0.7, 0.9, 0], ['reef1', -4.0, -3.6, 1.2, 1.2],
  // vùng tàu đắm
  ['wreck', 13.6, -5.0, 1.0, -0.16], ['anchor', 8.0, -1.0, 1.15, 0.2], ['chestB', 11.7, -0.85, 1.15, 0.35], ['amphora', 16.6, -0.9, 1.0, 0.3], ['amphora', 18.1, -1.6, 1.15, 0.9], ['amphora', 10.2, -1.7, 0.95, 1.2], ['column0', 22.4, -2.4, 1.35, 0.4], ['column1', 24.3, -1.7, 1.25, 0.2], ['column0', 26.4, -3.2, 1.6, 2.0], ['column1', 3.4, -2.2, 1.2, 0.5], ['fan0', 6.2, -2.0, 1.5, 0.2], ['fan1', 19.4, -2.0, 1.5, -0.2], ['sponge0', 9.2, -2.2, 1.3, 1], ['leather0', 20.6, -1.3, 1.2, 0], ['starfish2', 14.4, -0.5, 0.7, 0.2], ['starfish0', 4.9, -0.8, 0.95, 0.1], ['urchin', 18.8, -0.8, 0.9, 0], ['stag0', 21.6, -1.2, 1.15, 1],
  // vực sâu
  ['bones', 48.6, -2.3, 1.05, 0.22], ['vent0', 35.0, -2.5, 1.35, 0], ['vent1', 36.7, -1.9, 1.25, 1], ['vent0', 53.0, -3.2, 1.55, 2], ['vent1', 44.0, -2.9, 1.5, 0], ['vent1', 39.6, -3.6, 1.6, 2], ['worms', 34.0, -1.5, 1.05, 0], ['worms', 35.9, -1.2, 0.85, 2], ['worms', 37.7, -1.5, 1.0, 1], ['worms', 44.9, -1.7, 1.05, 3], ['worms', 51.6, -1.6, 0.9, 1],
  ['lamp0', 30.6, -1.2, 1.1, 0], ['lamp1', 32.4, -1.7, 1.3, 1], ['lamp2', 38.7, -1.0, 1.05, 2], ['lamp1', 40.6, -1.8, 1.4, 0], ['lamp0', 42.2, -0.9, 1.15, 1], ['lamp2', 47.6, -1.3, 1.2, 0], ['lamp0', 46.2, -3.6, 1.6, 0], ['lamp1', 50.6, -1.0, 1.15, 3], ['lamp0', 52.9, -1.2, 1.2, 1], ['lamp2', 28.4, -2.0, 1.1, 1], ['lamp1', 43.4, -3.9, 1.5, 2], ['lamp2', 33.6, -3.4, 1.5, 0],
];
export function buildPlants(R) {
  const g = seeded(7), r = (a, b) => a + g() * (b - a), kinds = new Map(), homes = [], hides = [], spots = [], pick = (k, n) => k + Math.floor(g() * n);
  const put = (name, x, z, s, amp = 1, sink = 0.02) => {
    const q = ROCK.test(name) ? 0.42 * R.meshes[name].scale * s : 0; if (!kinds.has(name)) kinds.set(name, []);
    const y = q ? Math.min(ground(x - q, z), ground(x + q, z), ground(x, z)) - (name[0] === 'c' ? 0.55 : 0.12) * q : ground(x, z) - sink * s; kinds.get(name).push([x, y, z, s, r(0, 6.28), 0, r(0, 6.28), amp]); spots.push(q ? [x, z, q * 1.6, 0.72] : name === 'anemone' ? [x, z, 0.62 * s, 0.6] : [x, z, name[0] === 'k' || name[0] === 'f' ? 0.30 : 0.36 * s, name[0] === 'k' || name[0] === 'f' ? 0.35 : 0.42]); // đá nằm sâu theo mép dốc để khỏi hở chân
  };
  const back = (d = 6.5) => -0.7 - d * g() ** 1.5, hide = (x, z) => { if (z > -3.2) hides.push({ x, y: ground(x, z) + 0.42, z: z - 0.12 }); };
  const bed = (x, z, n, s0, s1, w) => { hide(x, z); for (let i = 0; i < n; i++) put(pick('grass', 4), x + r(-w, w), z + r(-0.5, 0.5) * w, r(s0, s1)); };
  const rocks = (x, z, n, s0, s1) => { for (let i = 0; i < n; i++) { const s = r(s0, s1) * (i ? 0.45 : 1); put(pick('stone', 8), x + (i ? r(-0.16, 0.16) * s0 : 0), z + (i ? r(0.02, 0.12) * s0 : 0), s, 0); } };
  const bush = (x, z, kind, n, s0, s1, w) => { if (n > 1) hide(x, z); for (let i = 0; i < n; i++) put(pick(kind, kind === 'ulva' ? 2 : 3), x + r(-w, w), z + r(-0.4, 0.4) * w, r(s0, s1)); };
  for (let x = -EDGE - 6; x < EDGE + 6; x += r(4, 9)) { const z = r(-7, -12.5); put(pick('crag', 4), x, z, r(14, 27), 0); if (g() < 0.6) put(pick('crag', 4), x + r(-2.6, 2.6), z + r(0.6, 1.8), r(7, 13), 0); } // vách đá xa
  for (let x = -EDGE; x < -24; x += r(1.3, 2.3)) { const z = back(), q = g(); if (q < 0.34) bed(x, z, 5, 0.8, 1.35, 0.55); else if (q < 0.60) bush(x, z, 'red', 2, 0.9, 1.5, 0.35); else if (q < 0.80) bush(x, z, 'ulva', 3, 0.7, 1.2, 0.35); else bush(x, z, 'leaf', 2, 0.6, 1.0, 0.4); if (g() < 0.8) rocks(x + r(-1, 1), z - r(0.1, 0.6), 1 + Math.floor(g() * 3), 2.6, 6.5); }
  for (let x = -25; x < 1; x += r(0.5, 0.95)) { const z = g() < 0.35 ? r(-0.9, -2.2) : -1.6 - 8.5 * g(), k = pick('kelp', 4); hide(x, z); put(z < -3.6 ? k.replace('kelp', 'far') : k, x, z, Math.min(r(0.72, 1.12), (-0.55 - ground(x, z)) / R.meshes[k].scale)); const q = g(); if (q < 0.30) bush(x + 0.4, back(), 'leaf', 2, 0.7, 1.25, 0.4); else if (q < 0.42) bush(x, back(), 'red', 2, 0.9, 1.4, 0.4); if (g() < 0.4) rocks(x, back(), 2, 3, 8); }
  for (let x = 1; x < 29; x += r(1.5, 2.8)) { const z = back(), q = g(); if (q < 0.4) bush(x, z, 'leaf', 2, 0.8, 1.4, 0.5); else if (q < 0.7) bed(x, z, 4, 0.8, 1.3, 0.6); else bush(x, z, 'red', 2, 0.9, 1.5, 0.4); if (g() < 0.85) rocks(x + r(-1, 1), z - 0.4, 2, 4, 12); }
  for (let x = 29; x < EDGE; x += r(1.8, 3.6)) { const z = back(); rocks(x, z, 3, 5, 15); if (g() < 0.4) bush(x, z + 0.8, 'red', 2, 0.8, 1.3, 0.4); }
  const vents = [], lamps = [], chests = []; for (const [name, x, z, s, a] of SCENE) {
    const w = R.meshes[name].scale * s * (name === 'wreck' ? 0.35 : name === 'arch' ? 0.8 : 0.5), wide = SOLID.test(name) || /^(brain|star\d|table)/.test(name), y = name === 'wreck' ? ground(x, z) - 0.15 : Math.min(ground(x - w * 0.5, z), ground(x + w * 0.5, z), ground(x, z)) - 0.03 * s; if (!kinds.has(name)) kinds.set(name, []); kinds.get(name).push([x, y, z, s, a, 0, r(0, 6.28), 1]);
    if (name === 'wreck') for (let i = -4; i <= 4; i++) spots.push([x + i * 1.05, z + 0.5 + i * 0.17, 1.5, 0.62]); else if (name === 'arch') for (const e of [-1, 1]) spots.push([x + e * 1.25 * s, z, 0.75 * s, 0.7]); else spots.push([x, z, Math.max(0.3, w * (wide ? 1.25 : 0.9)), wide ? 0.68 : 0.5]);
    if (/^(reef|fan|stag|leather|table|amphora|arch|chest|column1)/.test(name) && z > -3.7) hides.push({ x, y: y + Math.min(0.9, 0.55 * s), z: Math.max(z, -3) - 0.1 }); if (name === 'wreck') for (const e of [-1.5, 1.6]) hides.push({ x: x + e, y: y + 1.3, z: z + 1.5 });
    if (name[0] === 'v') vents.push({ x, y: y + R.meshes[name].scale * s * 0.97, z, s }); if (GLOW[name]) lamps.push({ x, y: y + 0.42 * s, z: z + 0.1, s, c: GLOW[name] }); if (name === 'chestB') chests.push([x, y, z, s, a]);
  }
  for (const [x, z, s] of [[-39.2, -1.15, 1.25], [-38.2, -1.7, 0.95], [-47.5, -1.6, 1.1], [-31.5, -1.4, 1.15]]) { put('anemone', x, z, s, 1, 0.02); homes.push({ x, y: ground(x, z) + 0.75 * s, z }); }
  // cây không mọc xuyên qua đá, đá và cây rải ngẫu nhiên không chen vào cảnh xếp tay
  const made = new Set(SCENE.map((e) => e[0])), area = (n, p) => n === 'wreck' ? [-3.6, -1.8, 0, 1.8, 3.6].map((d) => [p[0] + d, p[2] + 0.17 * d, 1.7]) : n === 'arch' ? [[p[0], p[2], 2.2 * 1.0]] : [[p[0], p[2], (n === 'bones' ? 0.55 : 0.42) * R.meshes[n].scale * p[3]]], placed = [...kinds].filter(([n]) => made.has(n) || n === 'anemone').flatMap(([n, l]) => l.flatMap((p) => area(n, p)));
  for (const [n, l] of kinds) if (ROCK.test(n) && n[0] === 's') kinds.set(n, l.filter((p) => !placed.some(([x, z, q]) => Math.hypot(p[0] - x, p[2] - z) < q + 0.30 * R.meshes[n].scale * p[3])));
  const solid = [...kinds].filter(([n]) => ROCK.test(n)).flatMap(([n, l]) => l.map((p) => [p[0], p[2], 0.40 * R.meshes[n].scale * p[3]])).concat(placed);
  for (const [n, l] of kinds) if (!SOLID.test(n) && !FIXED.test(n)) kinds.set(n, l.filter((p) => !solid.some(([x, z, q]) => Math.hypot(p[0] - x, p[2] - z) < q)));
  // chỗ cho cá ngựa quấn đuôi, bình cổ cho bạch tuộc chui vào
  const perches = [], jars = []; for (const [n, l] of kinds) { if (/^(kelp|leaf|red|fan|stag|ulva)/.test(n)) for (const p of l) if (p[2] > -2.6 && p[2] < 0.6) perches.push({ x: p[0], y: p[1] + clamp(0.40 * R.meshes[n].scale * p[3], 0.22, 0.9), z: p[2] + 0.10, red: /^(red|stag1|fan)/.test(n) }); if (n === 'amphora') for (const p of l) jars.push(jarAt(p[0], p[1], p[2], p[3], p[4])); }
  /** back: lượt vẽ hậu cảnh (vách đá, rong xa), vẽ sau cùng để phần bị che khỏi tốn công. */
  const buf = new Float32Array(8 * 400), sets = [...kinds].map(([name, list]) => [name, list, R.meshes[name].scale, lookOf(name)]), draw = (t = 0, back = false) => {
    for (const [name, list, top, how] of sets) { if (/^(crag|far)/.test(name) !== back) continue; let n = 0; for (const p of list) if (n < 400 && R.sees(p[0], p[1] + top * p[3] * 0.5, p[2], top * p[3] * 0.75)) { buf.set(p, 8 * n++); if (name === 'starfish2') { buf[8 * n - 8] += 0.35 * Math.sin(t * 0.021 + p[6]); buf[8 * n - 4] += 0.5 * Math.sin(t * 0.017 + p[6]); } } R.many(name, buf, n, how); } // sao biển bò rất chậm trên cát
  }, lids = (t) => { for (const [x, y, z, s, a] of chests) if (R.sees(x, y, z, 1)) drawLid(R, x, y, z, s, a, t); };
  return { draw, lids, perches, jars, perches0: perches, jars0: jars, homes, hides, homes0: homes, hides0: hides, vents, lamps, spots, count: [...kinds.values()].reduce((a, l) => a + l.length, 0) };
}

/** Miệng bình cổ nằm nghiêng: bình ở (x, y, z), cỡ s, hướng a. */
export const jarAt = (x, y, z, s, a, id) => { const c = Math.cos(a), n = Math.sin(a); return { x: x + (0.46 * c - 0.24 * n) * s, y: y + 0.68 * s, z: z + (0.46 * n + 0.24 * c) * s, jar: true, id }; };
/** Đàn cá cơm: mỗi con tránh nhau, bơi cùng hướng, giữ đàn; dạt ra khi cá lớn hoặc con trỏ tới gần; đói thì cả đàn kéo tới rỉa viên thức ăn. */
export class School {
  constructor(rec, start) {
    let h = 7; for (const c of rec.id) h = (h * 31 + c.charCodeAt(0)) % 997; this.id = rec.id; this.kind = 'anchovy'; this.n = 0; this.cap = 130; const F = () => new Float32Array(this.cap); for (const k of ['X', 'Y', 'Z', 'U', 'V', 'W', 'fx', 'fy', 'fz', 'ph', 'sz', 'fear', 'NX', 'NY', 'NZ']) this[k] = F(); this.data = new Float32Array(this.cap * 8);
    this.x0 = Math.max(rec.x - 9, -EDGE + 4); this.x1 = Math.min(rec.x + 9, EDGE - 4); this.depth = 2.5 + (h % 10) * 0.1; this.seed = h; this.t = start ? 0 : h * 0.4; this.clock = h; this.size = 0.9; [this.x, this.y, this.z] = this.goal = this.path();
  }
  /** Thêm con. Có y thì chúng rơi từ trên xuống ở (x, y), không thì xuất hiện giữa đàn. */
  add(count, x, y, vy = -2.6) {
    for (let c = 0; c < count && this.n < this.cap; c++) { const i = this.n++, d = y !== undefined; this.X[i] = (d ? x : this.x) + rnd(-0.6, 0.6); this.Y[i] = d ? y + rnd(0, 1.1) : this.y + rnd(-0.4, 0.4); this.Z[i] = (d ? -0.8 : this.z) + rnd(-0.4, 0.4); this.U[i] = d ? rnd(-0.3, 0.3) : 0.6; this.V[i] = d ? vy : 0; this.W[i] = 0; this.fx[i] = d ? 0.35 : 1; this.fy[i] = d ? Math.sign(vy) * 0.9 : 0; this.fz[i] = 0.2; this.ph[i] = rnd(0, 6.28); this.sz[i] = rnd(0.20, 0.27); this.fear[i] = d ? 1 : 0; }
  }
  /** Con gần điểm (x, y) nhất. */
  nearest(x, y) { let b = 0, d = 1e9; for (let i = 0; i < this.n; i++) { const e = (this.X[i] - x) ** 2 + (this.Y[i] - y) ** 2; if (e < d) { d = e; b = i; } } return b; }
  /** Bắt con thứ i ra khỏi đàn, trả về vị trí và dáng để vẽ tiếp lúc bị nuốt. */
  take(i) { const o = { kind: 'anchovy', x: this.X[i], y: this.Y[i], z: this.Z[i], s: this.sz[i], yaw: Math.atan2(this.fz[i], this.fx[i]), ph: this.ph[i], gulp: 0 }, l = --this.n; for (const k of ['X', 'Y', 'Z', 'U', 'V', 'W', 'fx', 'fy', 'fz', 'ph', 'sz', 'fear', 'NX', 'NY', 'NZ']) this[k][i] = this[k][l]; return o; }
  resize(n) { if (n > this.n) this.add(n - this.n); this.n = n; }
  path() { const m = (this.x0 + this.x1) / 2, a = (this.x1 - this.x0) / 2, t = this.t, x = m + a * Math.sin(t * 0.055), g = ground(x, -1.4); return [x, clamp(g + this.depth + 0.9 * Math.sin(t * 0.17 + this.seed), g + 1, -0.9), -1.35 + 0.45 * Math.sin(t * 0.11)]; }
  step(dt, scares) {
    this.t += dt; this.clock += dt; this.tick = (this.tick || 0) + 1; const { n, X: x, Y: y, Z: z, U: u, V: v, W: w, fx, fy, fz, clock: T } = this, to = this.path(), eg = ease(dt, 0.9); for (const k of [0, 1, 2]) this.goal[k] += (to[k] - this.goal[k]) * eg;
    const [cx, cy, cz] = this.goal, R = 0.36 + 0.10 * Math.sqrt(n), floor = 0.35; let mx = 0, my = 0, mz = 0;
    for (let i = 0; i < n; i++) {
      let ax = 0, ay = 0, az = 0;  const X = x[i], Y = y[i], Z = z[i];
      if ((i + this.tick) % 3 === 0) { // hàng xóm: mỗi bước tính một phần ba đàn, nhẹ máy mà mắt không thấy khác
      let m = 0, mu = 0, mv = 0, mw = 0, px = 0, py = 0, pz = 0;
      for (let j = 0; j < n; j++) { if (j === i) continue; const dx = X - x[j], dy = Y - y[j], dz = Z - z[j], d = dx * dx + dy * dy + dz * dz; if (d > 0.42) continue; m++; mu += u[j]; mv += v[j]; mw += w[j]; px += x[j]; py += y[j]; pz += z[j]; if (d < 0.06) { const k = 0.042 / (d + 0.004); ax += dx * k; ay += dy * k; az += dz * k; } }
      if (m) { ax += (mu / m - u[i]) * 1.7 + (px / m - X) * 1.1; ay += (mv / m - v[i]) * 1.7 + (py / m - Y) * 1.1; az += (mw / m - w[i]) * 1.7 + (pz / m - Z) * 1.1; }
      this.NX[i] = ax; this.NY[i] = ay; this.NZ[i] = az; } else { ax = this.NX[i]; ay = this.NY[i]; az = this.NZ[i]; }
      const dx = cx - X, dy = cy - Y, dz = cz - Z, d = Math.hypot(dx * 0.66, dy * 1.55, dz) || 1, q = i * 2.39996, pull = d > R ? 1.5 * (d - R) / d + 0.35 : 0.35; ax += dx * pull - dy * 0.55; ay += dy * pull * 1.5 + dx * 0.32; az += dz * pull; // hơi xoáy quanh tâm đàn
      ax += 0.5 * Math.sin(T * 0.9 + q); ay += 0.65 * Math.sin(T * 1.25 + q * 1.7) + 0.35 * Math.sin(T * 0.8 - X * 1.6); az += 0.4 * Math.cos(T * 0.7 + q); // mỗi con một nhịp riêng
      let fear = this.fear[i] * (1 - 1.4 * dt);
      for (const s of scares) { const sx = X - s.x, sy = Y - s.y, sz = (Z - s.z) * 0.6, q = Math.hypot(sx, sy, sz); if (q < s.r) { const k = 1 - q / s.r; fear = Math.max(fear, k); ax += sx / q * 11 * k; ay += sy / q * 9 * k; az += sz / q * 5 * k; } }
      this.fear[i] = fear; const g = ground(X, Z) + floor; if (Y < g) ay += (g - Y) * 14; if (Y > -0.45) ay -= Math.min(Y + 0.45, 0.6) * 14; if (Z > 0.15) az -= (Z - 0.15) * 8; if (Z < -3) az += (-3 - Z) * 8;
      u[i] += ax * dt; v[i] += (ay - v[i] * 1.1) * dt; w[i] += (az - w[i] * 0.7) * dt; const sp = Math.hypot(u[i], v[i], w[i]) || 1, lim = clamp(sp, 0.45, 0.95 + 1.7 * fear), k = 1 + (lim / sp - 1) * ease(dt, 6); u[i] *= k; v[i] *= k; w[i] *= k;
      x[i] = clamp(X + u[i] * dt, -EDGE, EDGE); y[i] = Y + v[i] * dt; z[i] = Z + w[i] * dt; mx += x[i]; my += y[i]; mz += z[i]; const s2 = sp * k, e = ease(dt, 5 + 5 * fear); fx[i] += (u[i] / s2 - fx[i]) * e; fy[i] += (v[i] / s2 - fy[i]) * e; fz[i] += ((w[i] / s2) * 0.7 + (Math.abs(fx[i]) < 0.35 ? 0.5 : 0.12) - fz[i]) * e; this.ph[i] += dt * (6 + 11 * s2);
    }
    if (n) { this.x = mx / n; this.y = my / n; this.z = mz / n; }
  }
  draw(R) {
    const { data: d, n } = this; let c = 0; for (let i = 0; i < n; i++) if (this.Y[i] < 0.12 && R.sees(this.X[i], this.Y[i], this.Z[i], 0.2)) { const l = Math.hypot(this.fx[i], this.fz[i]) || 1, o = 8 * c++; d[o] = this.X[i]; d[o + 1] = this.Y[i]; d[o + 2] = this.Z[i]; d[o + 3] = this.sz[i]; d[o + 4] = Math.atan2(this.fz[i], this.fx[i]); d[o + 5] = Math.atan2(this.fy[i], l) * 0.85; d[o + 6] = this.ph[i]; d[o + 7] = 1; }
    this.seen = c > 0; R.many(R.pixels(0.2, this.z) > 80 ? 'anchovy' : 'anchovy1', d, c, { kind: 3, tex: 'anchovy' }); return c;
  }
}
