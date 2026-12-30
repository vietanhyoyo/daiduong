// Đồ trang trí: loại nào vẽ ra sao, và những món người chơi tự đặt xuống đáy biển.
import { EDGE, ground, jarAt } from './world.js';
import { clamp, mat } from './util.js';
const coral = { kind: 6, tile: 'polyp', speed: 0.9 }, wood = { kind: 7, tile: 'wood' }, stone = { kind: 4, tile: 'rock' }, light = { kind: 8, speed: 0.8 };
/** Cách vẽ từng nhóm lưới của reef và flora. */
export const LOOK = [[/^(stone|crag|arch|column|vent|bones|amphora|anchor)/, stone], [/^(wreck|chest)/, wood], [/^(lamp|worms)/, light], [/^(stag|brain|star|table|fan|sponge|leather|reef|urchin)/, coral], [/^(kelp|far)/, { kind: 2, speed: 0.72, tex: 'flora' }], [/^anemone/, { kind: 2, speed: 1.05, tex: 'flora' }], [/./, { kind: 2, speed: 1.15, tex: 'flora' }]];
export const lookOf = (name) => LOOK.find(([q]) => q.test(name))[1];
/** Màu ánh sáng của từng loại san hô phát sáng. */
export const GLOW = { lamp0: [0.20, 0.95, 1.0], lamp1: [0.62, 0.30, 1.0], lamp2: [0.35, 1.0, 0.55] };
/** Món đặt được: name lưới, s cỡ khi đặt, icon [cỡ, độ hạ] trong bong bóng, home: cá hề ở được, hide: cá nhỏ nấp được. */
export const DECOR = {
  stag: { label: 'San hô sừng hươu', short: 'Sừng hươu', mesh: 'stag0', s: 1.1, hide: 0.5 }, violet: { label: 'San hô tím', short: 'San hô tím', mesh: 'stag1', s: 1.1, hide: 0.5 }, brain: { label: 'San hô não', short: 'San hô não', mesh: 'brain0', s: 1.2, icon: [1.05, -0.38] }, table: { label: 'San hô bàn', short: 'San hô bàn', mesh: 'table0', s: 1.3, icon: [1.15, -0.48], hide: 0.2 },
  fan: { label: 'San hô quạt', short: 'Quạt biển', mesh: 'fan0', s: 1.25, hide: 0.6 }, sponge: { label: 'Hải miên ống', short: 'Hải miên', mesh: 'sponge0', s: 1.1 }, leather: { label: 'San hô mềm', short: 'San hô mềm', mesh: 'leather0', s: 1.2, hide: 0.4 }, anemone: { label: 'Hải quỳ', short: 'Hải quỳ', mesh: 'anemone', s: 1, icon: [1.2, -0.5], home: 0.75 },
  starfish: { label: 'Sao biển trang trí', short: 'Sao cát', mesh: 'starfish0', s: 0.9, icon: [1.15, -0.55] }, urchin: { label: 'Nhím biển', short: 'Nhím biển', mesh: 'urchin', s: 0.9, icon: [1.15, -0.42] }, weed: { label: 'Rong lá', short: 'Rong lá', mesh: 'leaf1', s: 1.1, icon: [1.7, -0.75], hide: 0.5 }, lamp: { label: 'San hô phát sáng', short: 'Phát sáng', mesh: 'lamp0', s: 1, icon: [1.25, -0.55] },
  chest: { label: 'Rương báu', short: 'Rương báu', mesh: 'chestB', s: 1.1, icon: [0.88, -0.42] }, amphora: { label: 'Bình cổ', short: 'Bình cổ', mesh: 'amphora', s: 1.05, icon: [1.5, -0.6] }, anchor: { label: 'Mỏ neo', short: 'Mỏ neo', mesh: 'anchor', s: 1.1, icon: [1.4, -0.72] }, column: { label: 'Cột đền cổ', short: 'Cột cổ', mesh: 'column0', s: 1.15, icon: [1.75, -0.85] },
};
const maxDecor = 60;
/** Nắp rương mở hé rồi khép lại, thỉnh thoảng nhả bong bóng. */
export const lid = (t, ph = 0) => { const a = (t * 0.11 + ph) % 1; return a < 0.55 ? 0.10 : 0.10 + 0.75 * Math.sin(Math.PI * (a - 0.55) / 0.45) ** 0.7; };
/** Vẽ nắp cho thân rương ở (x, y, z), cỡ s, hướng a. Bản lề ở mép sau. */
export const drawLid = (R, x, y, z, s, a, t, o) => R.draw('chestL', mat(x + 0.25 * s * Math.sin(a), y + 0.30 * s, z - 0.25 * s * Math.cos(a), s, a, 0, -lid(t, x * 0.37)), { ...lookOf('chestL'), ...o });

/** Những món người chơi đặt. Bản ghi: { id, k, x, z, a: hướng xoay }. */
export class Decor {
  /** h: { R, list() mảng bản ghi trong bản lưu, plants, changed() } */
  constructor(h) { this.h = h; this.buf = new Float32Array(8 * maxDecor); this.held = null; this.fall = new Map(); }
  /** Món vừa thả thì chìm xuống cát, chạm đáy gọi land(món). */
  sink(id, h) { this.fall.set(id, { h, v: 0 }); }
  step(dt, land) { for (const [id, f] of this.fall) { f.v += (-2.6 - f.v) * Math.min(1, dt * 2.4); f.h += f.v * dt; if (f.h <= 0) { this.fall.delete(id); const o = this.h.list().find((q) => q.id === id); if (o) land(o); } } }
  all() { return this.held ? [...this.h.list().filter((o) => o.id !== this.held.id), this.held] : this.h.list(); }
  y(o) { return ground(o.x, o.z) - 0.02 + (o.lift || 0) + (this.fall.get(o.id)?.h || 0); }
  /** Điểm trên cát nằm dưới con trỏ: dò dọc tia nhìn từ gần ra xa. */
  spot(px, py) {
    const { R } = this.h; let z = 0.7, p = R.toWorld(px, py, z); if (p[1] > ground(p[0], z)) for (z = 0.6; z > -4.6; z -= 0.1) { p = R.toWorld(px, py, z); if (p[1] <= ground(p[0], z)) break; } return { x: clamp(p[0], -EDGE + 2, EDGE - 2), z: clamp(z, -4.5, 0.7) };
  }
  top(o) { const D = DECOR[o.k]; return this.h.R.meshes[D.mesh].scale * D.s; }
  /** Món nằm dưới con trỏ, ưu tiên món gần người xem. */
  at(px, py) { const { R } = this.h; let best = null; for (const o of this.h.list()) { const t = this.top(o), [x, y] = R.toWorld(px, py, o.z), g = ground(o.x, o.z); if (Math.abs(x - o.x) < Math.max(0.26, t * 0.62) && y > g - 0.12 && y < g + Math.max(0.36, t * 1.05) && (!best || o.z > best.z)) best = o; } return best; }
  /** Chỗ ở của cá hề và chỗ nấp do đồ trang trí tạo ra. Món được dời thì chỗ cũ mất hiệu lực. */
  refresh() {
    const { plants } = this.h; plants.homes = [...plants.homes0]; plants.hides = [...plants.hides0]; plants.perches = [...plants.perches0]; plants.jars = [...plants.jars0];
    for (const o of this.h.list()) { const D = DECOR[o.k], y = ground(o.x, o.z); if (D.home) plants.homes.push({ x: o.x, y: y + D.home * D.s, z: o.z, id: o.id }); if (/^(weed|fan|stag|violet)$/.test(o.k)) plants.perches.push({ x: o.x, y: y + clamp(0.40 * this.top(o), 0.22, 0.9), z: o.z + 0.10, red: o.k === 'fan' || o.k === 'violet' }); if (o.k === 'amphora') plants.jars.push(jarAt(o.x, y, o.z, D.s, o.a, o.id)); if (D.hide && o.z > -3.2) plants.hides.push({ x: o.x, y: y + D.hide * D.s, z: o.z - 0.12 }); }
  }
  /** Vẽ hàng loạt theo từng loại. Gọi trong lượt batch. */
  draw(t) {
    const { R } = this.h, all = this.all(); if (!all.length) return; const kinds = new Map(); for (const o of all) (kinds.get(o.k) || kinds.set(o.k, []).get(o.k)).push(o);
    for (const [k, l] of kinds) {
      const D = DECOR[k], top = R.meshes[D.mesh].scale * D.s; let n = 0; for (const o of l) { const y = this.y(o); if (n < maxDecor && R.sees(o.x, y + top * 0.5, o.z, top)) this.buf.set([o.x + (k === 'starfish' ? 0.05 * Math.sin(t * 0.05 + o.x) : 0), y, o.z, D.s, o.a, 0, o.x * 2.7, 1], 8 * n++); } R.many(D.mesh, this.buf, n, lookOf(D.mesh));
    }
  }
  /** Nắp rương vẽ riêng vì phải xoay quanh bản lề. */
  lids(t) { const { R } = this.h, D = DECOR.chest; for (const o of this.all()) if (o.k === 'chest' && R.sees(o.x, this.y(o), o.z, 1)) drawLid(R, o.x, this.y(o), o.z, D.s, o.a, t); }
}
