// Giao diện 3D: con trai, bong bóng chọn cá, xô, lọ, biển gỗ, la bàn, chữ nổi. Nút HTML trong suốt chỉ giữ chỗ, nhận chạm và cho trình đọc màn hình.
// 1 đơn vị = 100 điểm ảnh CSS, gốc ở giữa màn hình.
import { Mixer } from './life.js';
import { SPECIES } from './rules.js';
import { DECOR, lid, lookOf } from './decor.js';
import { clamp, curve, ease, mat, mats, mul, rnd } from './util.js';
const U = 0.01, CREAM = [1, 0.95, 0.80, 1], TAN = [1, 0.84, 0.58, 1], CORAL = [1, 0.50, 0.36, 1], LEAF = [0.62, 0.95, 0.46, 1], SUN = [1, 0.80, 0.30, 1], WOOD = [0.80, 0.71, 0.65, 1], MOSS = [0.55, 0.80, 0.42, 1];
/** Cỡ và độ lệch (theo đơn vị mô hình) khi đặt trong bong bóng, cho những con có đuôi dài hay tua dài. */
const FIT = { jelly: [1.30, 0, 0.42], ray: [1.32, 0.36, 0], octopus: [1.12, 0.05, -0.05], seahorse: [1.08, 0.04, 0], turtle: [1.12, 0, 0], lantern: [1.02, -0.10, -0.08], squid: [1.10, -0.10, 0], prawn: [1.12, 0.10, 0.02], crab: [1.10, 0, 0.05], seastar: [1.0, 0, 0], hammer: [1.10, 0, 0] };
/** Loài dẹt hoặc đi ngang thì nghiêng, xoay sao cho thấy rõ nhất trong bong bóng: [thêm góc xoay, độ nghiêng, độ chúc mũi]. */
const POSE = { ray: [0, 0.75, 0], turtle: [0, 0.35, 0], crab: [1.05, 0, -0.38], seastar: [-0.52, 1.05, 0] };
const spring = (o, k, to, dt, S = 190, C = 17) => { const v = 'v_' + k; o[v] = (o[v] || 0) + ((to - (o[k] ||= 0)) * S - (o[v] || 0) * C) * dt; o[k] += o[v] * dt; };

/** Chữ nổi: dựng khối từ nét chữ, mỗi chuỗi một lưới, giữ lại dùng tiếp. */
export class Letters {
  constructor(R, meta, bin) { this.R = R; this.G = meta.glyphs; this.S = meta.scale / 32767; const last = (i) => Math.max(...Object.values(this.G).map((g) => g[i] + g[i + 1])); this.xy = new Int16Array(bin, meta.xy, 2 * last(0)); this.dir = new Int8Array(bin, meta.dir, 2 * last(0)); this.tri = new Uint16Array(bin, meta.tri, 3 * last(2)); this.edge = new Uint16Array(bin, meta.edge, 2 * last(4)); this.made = new Map(); }
  width(s) { let w = 0; for (const c of s) w += (this.G[c] || this.G['·'])[6]; return w; }
  get(s) {
    const key = '@' + s; if (this.made.has(s)) { this.made.delete(s); this.made.set(s, 1); return key; } const { G, S, xy, dir, tri, edge } = this, l = [...s].map((c) => G[c] || G['·']); let n = 0, k = 0, x0 = 0; for (const g of l) { n += g[1] * 4; k += g[3] * 3 + g[5] * 12; }
    const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), col = new Uint8Array(n * 4), idx = new Uint16Array(k); let v = 0, i = 0;
    for (const g of l) {
      const m = g[1]; for (let j = 0; j < m; j++) { const a = 2 * (g[0] + j), x = xy[a] * S + x0, y = xy[a + 1] * S - 0.36, dx = dir[a] / 127, dy = dir[a + 1] / 127; for (const [r, b, z, nz, nd, c] of [[0, 0, 0, 1, 0, 255], [1, 0, 0, 0.75, 0.66, 255], [2, 0.026, -0.026, 0.40, 0.92, 205], [3, 0.030, -0.17, 0, 1, 105]]) { const o = v + r * m + j; pos.set([x + dx * b, y + dy * b, z], 3 * o); nor.set([dx * nd, dy * nd, nz], 3 * o); col.set([c, c * 0.98, c * 0.96, 90], 4 * o); } }
      for (let j = 3 * g[2]; j < 3 * (g[2] + g[3]); j++) idx[i++] = v + tri[j]; for (let j = g[4]; j < g[4] + g[5]; j++) { const a = v + edge[2 * j], b = v + edge[2 * j + 1]; for (const r of [1, 2]) { const p = r * m, q = p + m; idx[i++] = a + p; idx[i++] = a + q; idx[i++] = b + p; idx[i++] = b + p; idx[i++] = a + q; idx[i++] = b + q; } }
      v += 4 * m; x0 += g[6];
    }
    this.R.mesh(key, pos, nor, idx, col); this.made.set(s, 1); if (this.made.size > 110) { const old = this.made.keys().next().value; this.made.delete(old); this.R.drop('@' + old); } return key;
  }
}

export class UI {
  /** h: { models, camX(), info(), sound(), zone() } */
  constructor(R, font, h) {
    this.R = R; this.F = font; this.h = h; this.t = 0; this.items = new Map(); this.par = [0, 0]; this.eye = [0, 0]; this.dots = []; this.bits = []; this.open = false; this.zones = false; this.card = { k: 0, a: 0 }; this.msg = { k: 0, text: '', lines: [], left: 0 }; this.jaw = 0; this.trunk = 0; this.M = null; this.mix = {};
    for (const k of Object.keys(h.models)) this.mix[k] = new Mixer(h.models[k]); addEventListener('pointermove', (e) => { if (e.pointerType === 'mouse') this.par = [e.clientX / innerWidth - 0.5, 0.5 - e.clientY / innerHeight]; });
  }
  add(el, id) {
    const o = { id, el, hover: 0, press: 0, show: 0, kick: 0, x: 0, y: 0, w: 0, h: 0 }; this.items.set(id, o); el.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') o.over = true; }); el.addEventListener('pointerleave', () => { o.over = o.down = false; }); el.addEventListener('pointerdown', () => { o.down = true; }); for (const n of ['pointerup', 'pointercancel']) el.addEventListener(n, () => { o.down = false; });
    el.addEventListener('focus', () => { o.focus = el.matches(':focus-visible'); }); el.addEventListener('blur', () => { o.focus = false; }); return o;
  }
  /** Đọc lại chỗ của các nút. Gọi khi đổi cỡ cửa sổ hoặc khi bố cục đổi. */
  layout() { this.W = innerWidth; this.H = innerHeight; for (const o of this.items.values()) { const r = o.el.getBoundingClientRect(); if (r.width) { o.x = r.left + r.width / 2; o.y = r.top + r.height / 2; o.w = r.width; o.h = r.height; } o.on = r.width > 0; } const s = document.querySelector('claude-share')?.getBoundingClientRect(); this.share = s && s.width > 20 ? { x: s.left + s.width / 2, y: s.top + s.height / 2, w: s.width, h: s.height } : null; }
  say(text) { const max = Math.min(this.W * 0.86, 620) - 56, size = this.W < 700 ? 15 : 17, lines = ['']; for (const w of text.split(' ')) { const l = lines[lines.length - 1], n = l ? `${l} ${w}` : w; if (l && this.F.width(n) * size > max) lines.push(w); else lines[lines.length - 1] = n; } Object.assign(this.msg, { text, lines, size, w: Math.max(...lines.map((l) => this.F.width(l))) * size + 56, left: 1.6 + text.length * 0.045 }); this.msg.v_k = Math.max(this.msg.v_k || 0, 3); }
  burst(px, py, n, r) { for (let i = 0; i < n; i++) { const a = rnd(0, 6.28), s = rnd(0.4, 1); this.bits.push({ x: px + Math.cos(a) * r * s, y: py + Math.sin(a) * r * s, u: Math.cos(a) * 60 * s, v: -40 - 60 * s, r: rnd(2, 6), age: 0, life: rnd(0.5, 1) }); } }
  step(dt) {
    this.t += dt; const e = ease(dt, 5); for (const i of [0, 1]) this.eye[i] += (this.par[i] * 2.4 - this.eye[i]) * e; let i = 0;
    for (const o of this.items.values()) { spring(o, 'hover', o.over || o.focus ? 1 : 0, dt); spring(o, 'press', o.down ? 1 : 0, dt, 400, 26); spring(o, 'kick', 0, dt, 120, 7); if (o.group) { o.wait = Math.max(0, (o.wait || 0) - dt); spring(o, 'show', this[o.group] && !o.wait ? 1 : 0, dt, 150, 16); } i++; }
    spring(this, 'jaw', this.open ? 1 : 0, dt, 90, 11); spring(this, 'trunk', this.deco ? 1 : 0, dt, 90, 11); const c = this.card, on = !!this.h.info(); spring(c, 'k', on ? 1 : 0, dt, 85, 13); spring(c, 'a', 0, dt, 26, 1.7); const m = this.msg; m.left -= dt; spring(m, 'k', m.left > 0 ? 1 : 0, dt, 150, 15);
    for (const k in this.mix) this.mix[k].update(dt, this.jaw > 0.02 || !!this.held || this.wished?.has(k)); for (let j = this.bits.length - 1; j >= 0; j--) { const b = this.bits[j]; b.age += dt; b.x += b.u * dt; b.y += b.v * dt; b.u *= 1 - 2 * dt; if (b.age > b.life) this.bits.splice(j, 1); }
  }
  toggle(k, v = !this[k]) { this[k] = v; let i = 0; for (const o of this.items.values()) if (o.group === k) { o.wait = v ? 0.05 + 0.028 * i : 0; i++; o.el.disabled = !v; } }

  // ------------------------------------------------------------ dụng cụ vẽ
  X(px) { return (px - this.W / 2) * U; } Y(py) { return (this.H / 2 - py) * U; }
  D(name, m, o) { this.R.draw(name, this.M ? mul(this.M, m) : m, o); }
  /** Chữ nổi tại (x, y, z) đơn vị giao diện. ax: 0 canh trái, 0.5 giữa, 1 phải. max: bề ngang tối đa, dài quá thì thu nhỏ. */
  text(s, x, y, z, px, tint = CREAM, ax = 0.5, max = 0, glow = 0.18) { if (!s) return 0; let k = px * U, w = this.F.width(s) * k; if (max && w > max) { k *= max / w; w = max; } this.D(this.F.get(s), mat(x - w * ax, y, z, k), { tint, glow }); return w; }
  /** Tấm ván cỡ w x h điểm ảnh, tâm (x, y), kèm chữ. */
  plank(x, y, z, w, h, s, px, o = {}) { const d = o.d || 0.5; this.D(o.mesh || 'plank', mats(x, y, z, w * U / (o.mesh ? 3 : 4), h * U / 0.8, d, 0, o.pitch || 0), { glow: o.glow || 0, tint: o.wood || WOOD }); if (s) this.text(s, x + (o.tx || 0), y, z + 0.115 * d + 0.0014 * px, px, o.color, 0.5, (w - 18) * U); }
  bubble(x, y, z, r, a = 1) { this.dots.push(x, y, z, r, a, 0, 0, 0); }
  /** Đặt một loài cá vào bong bóng tâm (x, y), bán kính r. */
  fish(k, x, y, z, r, i = 0) {
    const R = this.R, y0 = y + 0.03 * r * Math.sin(this.t * 1.7 + i), yaw = 0.52 + 0.22 * Math.sin(this.t * 0.6 + i * 1.7);
    if (k === 'anchovy') { for (const [dx, dy, dz] of [[-0.22, 0.30, 0], [0.18, 0.02, 0.2], [-0.12, -0.30, 0.1]]) R.draw('anchovy', mat(x + dx * r, y0 + dy * r, z + dz * r, r * 1.35, yaw * 0.6, 0.06 * Math.sin(this.t * 2 + dx * 9)), { kind: 3, tex: 'anchovy', tint: [0.74, 0.80, 0.85, 1], morph: [Math.cos(this.t * 9 + dx * 9), Math.sin(this.t * 9 + dx * 9), 0, 0] }); return; }
    const m = this.mix[k], name = R.meshes[k + '2'] ? k + '2' : k, [fit, ox, oy] = FIT[k] || [1, 0, 0], [turn, lean, nod] = POSE[k] || [0, 0, 0], s = 1.12 * fit * r / R.meshes[name].scale; R.draw(name, mat(x + ox * s * Math.cos(yaw), y0 + oy * s, z, s, yaw + turn, nod + 0.05 * Math.sin(this.t * 1.3 + i), lean), { kind: 3, bones: m.bones, morph: m.morph, tex: R.tex[k] ? k : null, glow: k === 'jelly' ? 0.25 : 0 });
  }
  /** Một món trang trí trong bong bóng, xoay chậm. */
  thing(k, x, y, z, r, i = 0) { const D = DECOR[k], R = this.R, [q, dy] = D.icon || [1.5, -0.62], s = q * r / R.meshes[D.mesh].scale, t = this.t, a = t * 1.1 + i, o = { ...lookOf(D.mesh), grit: 1 / s, morph: [0.6 * Math.cos(a), 0.6 * Math.sin(a), 0, 0] }, yaw = (D.turn || 0) + 0.35 * Math.sin(t * 0.6 + i); y += dy * r + 0.02 * r * Math.sin(t * 1.5 + i); R.draw(D.mesh, mat(x, y, z, s, yaw, 0, 0.22), o); if (k === 'chest') R.draw('chestL', mul(mat(x, y, z, s, yaw, 0, 0.22), mat(0, 0.30, -0.25, 1, 0, 0, -0.5)), { ...lookOf('chestL'), grit: 1 / s }); }

  // ------------------------------------------------------------ vẽ
  /** marks: { wishes: [{x, y, food}], tag: {x, y, name} } theo điểm ảnh CSS. */
  draw(marks) {
    const { R, t } = this, at = (id) => this.items.get(id); this.dots.length = 0; this.M = null; R.ui(this.eye[0], this.eye[1]);
    this.wished = new Set(marks.wishes.map((w) => w.food)); for (const w of marks.wishes) { if (w.food !== 'anchovy' && !this.mix[w.food].bones) continue; const x = this.X(w.x), y = this.Y(w.y) + 0.03 * Math.sin(t * 2 + w.x), k = w.k; this.fish(w.food, x + 0.12, y + 0.44, -0.8, 0.27 * k); this.bubble(x + 0.12, y + 0.44, -0.6, 0.345 * k); this.bubble(x - 0.06, y + 0.10, -0.8, 0.060 * k); this.bubble(x - 0.13, y, -0.8, 0.032 * k); }
    if (marks.tag) { const w = this.F.width(marks.tag.name) * 15 + 26; this.plank(this.X(marks.tag.x), this.Y(marks.tag.y), -0.8, w, 25, marks.tag.name, 15, { d: 0.3, pitch: 0.02 * Math.sin(t * 1.6) }); }
    // con trai và bong bóng chọn cá
    const c = at('clam'), s = c.w / 230 * (1 + 0.07 * c.hover - 0.08 * c.press), cx = this.X(c.x), cy = this.Y(c.y + 8), gape = 0.10 + 0.05 * Math.sin(t * 1.1) + 0.72 * this.jaw + 0.14 * c.hover, base = mat(cx, cy, 0, s, -0.12 + 0.05 * Math.sin(t * 0.7), 0, 0.42);
    R.draw('clamL', base, { glow: 0.12 * c.hover }); R.draw('pearl', mul(base, mat(0, -0.16 + 0.10 * this.jaw, 0.25, 0.25)), { glow: 0.1 }); R.draw('clamU', mul(mul(base, mat(0, 0, -0.72, 1, 0, 0, -gape)), mat(0, 0, 0.72, 1)), { glow: 0.12 * c.hover }); let i = 0;
    // rương đồ trang trí
    const d = at('deco'), ds = d.w / 112 * (1 + 0.07 * d.hover - 0.08 * d.press), dx0 = this.X(d.x), dy0 = this.Y(d.y + d.h * 0.30), dm = mat(dx0, dy0, 0, ds, 0.32 + 0.05 * Math.sin(t * 0.8), 0, 0.30), lt = { kind: 7, tile: 'wood', grit: 1 / ds, glow: 0.10 + 0.12 * d.hover }; R.draw('chestB', dm, lt); R.draw('chestL', mul(dm, mat(0, 0.30, -0.25, 1, 0, 0, -(0.10 + 0.04 * Math.sin(t * 1.3) + 1.25 * this.trunk + 0.2 * d.hover))), lt);
    for (const o of this.items.values()) if (o.group === 'open' || o.group === 'deco') { i++; const k = o.show; if (k < 0.02) continue; const r = 0.335 * Math.min(1, o.w / 78) * k * (1 + 0.10 * o.hover - 0.08 * o.press), deco = o.group === 'deco', X0 = deco ? dx0 : cx, Y0 = deco ? dy0 : cy, x = X0 + (this.X(o.x) - X0) * k, y = Y0 + (this.Y(o.y - 9) - Y0) * k + 0.02 * Math.sin(t * 1.4 + i); if (deco) this.thing(o.kind, x, y, 0, r, i); else this.fish(o.id, x, y, 0, r, i); this.bubble(x, y, r * 0.9, r * 1.08); if (k > 0.5) this.plank(x, y - r - 0.115, 0.05, (o.w - 4) * k, 23 * o.w / 84, (deco ? DECOR[o.kind] : SPECIES[o.id]).short, 14.5 * o.w / 84, { d: 0.3, glow: 0.2 * o.hover }); }
    // ốc: nằm ngửa là có tiếng, úp xuống là tắt
    const h = at('sound'), on = this.h.sound(); h.flip = (h.flip ?? 0) + ((on ? 0 : 1) - (h.flip ?? 0)) * 0.12; R.draw('conch', mat(this.X(h.x), this.Y(h.y), 0, h.w / 210 * (1 + 0.10 * h.hover - 0.08 * h.press), 0.25 + 0.08 * Math.sin(t * 0.9), 0.15 + 0.05 * Math.sin(t * 1.3), 0.25 + Math.PI * h.flip), { glow: 0.12 * h.hover, tint: h.flip > 0.5 ? [0.62, 0.68, 0.76, 1] : null }); if (on && Math.random() < 0.012) this.bits.push({ x: h.x + h.w * 0.22, y: h.y, u: rnd(-8, 14), v: rnd(-34, -20), r: rnd(2, 4.5), age: 0, life: 1.4 });
    // la bàn: kim chỉ vùng đang xem
    const q = at('compass'), qs = q.w / 236 * (1 + 0.08 * q.hover - 0.08 * q.press), qm = mat(this.X(q.x), this.Y(q.y + 3), 0, qs, 0.16 * Math.sin(t * 0.8), 0.04 * Math.sin(t * 1.1), 0.10), dir = curve(this.h.camX(), [[-52, 1.95], [-40, 1.833], [-12.5, 0.611], [14, -0.611], [41, -1.833], [52, -1.95]]); this.needle = (this.needle ?? dir) + (dir - (this.needle ?? dir)) * 0.08; R.draw('compass', qm, { glow: 0.12 * q.hover }); R.draw('needle', mul(qm, mat(0, 0, 0.10, 0.92, 0, this.needle + 0.03 * Math.sin(t * 3))), {}); this.bubble(this.X(q.x), this.Y(q.y + 3), 0.16, 0.80 * qs, 0.55);
    for (const o of this.items.values()) if (o.group === 'zones' && o.show > 0.02) { const k = o.show, here = this.h.zone() === o.zone; this.plank(this.X(q.x) + (this.X(o.x) - this.X(q.x)) * k, this.Y(q.y) + (this.Y(o.y) - this.Y(q.y)) * k, 0.1, o.w * k * (1 + 0.04 * o.hover), 38 * k, o.label, 16.5 * k, { mesh: 'arrow', d: 0.5, tx: -0.03, glow: 0.22 * o.hover, wood: here ? MOSS : null, pitch: 0.012 * Math.sin(t * 1.3 + o.zone * 2) }); }
    const sh = this.share; if (sh) this.plank(this.X(sh.x), this.Y(sh.y), 0, sh.w + 26, sh.h + 12, '', 0, { d: 0.35 });
    const g = this.held; if (g) { g.k += (1 - g.k) * 0.18; const x = this.X(g.x), y = this.Y(g.y) + 0.22; this.fish(g.kind, x, y, 1.1, 0.46 * g.k); this.bubble(x, y, 1.6, 0.52 * g.k); }
    this.sign(at); this.toast();
    for (const o of this.bits) this.bubble(this.X(o.x), this.Y(o.y), 0.5, o.r * U, 1 - o.age / o.life);
    R.uiEnd(this.dots, () => { if (this.vial) R.draw('vial', this.vial, { glass: true }); });
  }
  /** Biển gỗ của con cá đang chọn, treo bằng hai sợi dây từ mép trên. */
  sign(at) {
    const c = this.card, o = at('card'), f = this.h.info() || c.last; this.vial = null; if (c.k < 0.01 || !f) return; if (f !== c.last) { if (c.last && c.last.id !== f.id) c.v_a = 0.55; c.last = f; }
    const { R, t } = this, w = 258, q = o.w / w, h = o.h / q, L = -w / 2, T = (o.y - o.h / 2) / q, x = (px) => (L + px) * U, y = (py) => -(T + py) * U, z = 0.075, Yn = f.school ? [27, 50, 84, 106, 0, 151] : [33, 59, 106, 127, 151, 195]; this.M = mat(this.X(o.x), this.H / 2 * U + (1 - c.k) * (T + h + 30) * q * U, 0, q, 0.035 * Math.sin(t * 0.6), c.a * 0.10 + 0.007 * Math.sin(t * 1.1), 0.03 * Math.sin(t * 0.8));
    for (const s of [-1, 1]) this.D('rope', mats(s * w * 0.36 * U, 0.4, -0.02, 0.85, (T + 10) * U + 0.4, 0.85)); this.D('board', mats(0, -(T + h / 2) * U, 0, w * U / 3.04, h * U / 2.08, 0.55), { tint: WOOD }); const g = (id, k = 0.16) => k * at(id).hover, B = (id) => { const e = at(id); return [(e.x - o.x) / q * U, -e.y / q * U, 1 + 0.10 * e.hover - 0.10 * e.press]; };
    this.text(f.name, x(20), y(Yn[0]), z, 26, CREAM, 0, (w - 74) * U); this.text(f.sub, x(20), y(Yn[1]), z, 14.5, TAN, 0, (w - 40) * U); const [ax, ay, ak] = B('close'); this.D('cross', mat(ax, ay, z, 0.115 * ak, 0, 0.05 * Math.sin(t)), { glow: g('close', 0.3) });
    const col = { happy: LEAF, ok: SUN, hungry: CORAL, weak: CORAL }[f.mood]; this.text('Độ no', x(20), y(Yn[2]), z, 15, TAN, 0); this.text(f.moodText, x(w - 20), y(Yn[2]), z, 15.5, col, 1); const vw = (w - 48) * U, r = 0.085 / 0.11, vy = y(Yn[3]); c.food = (c.food ?? f.food) + (f.food - (c.food ?? f.food)) * 0.08; this.D('fluid', mats(x(24), vy, z + 0.02, Math.max(0.01, vw * c.food / 100), r, r), { tint: col, glow: 0.35 }); for (const s of [0, 1]) this.D('cap', mats(x(24) + vw * s, vy, z + 0.02, 0.8, 0.8, 0.8, s * Math.PI)); this.D('ring', mats(x(24) + vw * f.hungryAt / 100, vy, z + 0.02, 0.9, 0.76, 0.76)); this.vial = mul(this.M, mats(x(24), vy, z + 0.02, vw, r, r));
    if (f.growText) { this.text(f.growText, x(20), y(Yn[4]), z, 14.5, TAN, 0, (w - 40) * U); const N = 12; for (let i = 0; i < N; i++) { const on = f.grow * N > i + 0.001, k = 0.062 * (on ? 1 : 0.62); this.D('pearl', mat(x(28 + (w - 56) * i / (N - 1)), y(167 + 2.5 * Math.sin(Math.PI * i / (N - 1))), z + 0.02, k), { tint: on ? null : [0.42, 0.30, 0.20, 1], glow: on ? 0.12 : 0 }); } }
    this.text(f.note, x(20), y(Yn[5]), z, 14.5, TAN, 0, (w - 40) * U); if (!f.school) { const [hx, hy, hk] = B('pet'), beat = f.pet ? 1 + 0.06 * Math.max(0, Math.sin(t * 5)) ** 6 : 0.9; this.D('heart', mat(hx, hy, z + 0.06, 0.155 * hk * beat, 0.25 * Math.sin(t * 0.9)), { tint: f.pet ? null : [0.50, 0.36, 0.28, 1], glow: (f.pet ? 0.1 : 0) + g('pet') }); }
    const [fx, fy, fk] = B('follow'), fo = at('follow'); this.plank(fx, fy, z + 0.05, fo.w / q * fk, 33 * fk, f.follow ? 'Đang theo' : 'Bơi theo', 16 * fk, { d: 0.45, wood: f.follow ? MOSS : [1, 0.92, 0.84, 1], glow: 0.12 + g('follow') }); this.M = null;
  }
  toast() { const m = this.msg; if (m.k < 0.02 || !m.text) return; const h = 22 + m.lines.length * (m.size + 6), y = this.Y(this.H - this.foot - h / 2 - 12), k = m.k, z = 0.6; this.M = mat(0, y - (1 - k) * 0.5, z, k, 0.05 * Math.sin(this.t * 0.9), 0.012 * Math.sin(this.t * 1.7)); this.plank(0, 0, 0, m.w, h, '', 0, { d: 0.5 }); m.lines.forEach((l, i) => this.text(l, 0, ((m.lines.length - 1) / 2 - i) * (m.size + 6) * U, 0.075, m.size)); this.M = null; }
}
