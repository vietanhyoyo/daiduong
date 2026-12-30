// Đời sống dưới biển: cá bơi, tự kiếm ăn, săn, trốn; khách ghé; trứng. Không đụng tới trang web nên chạy mô phỏng riêng được (web/sim.mjs).
import { EDGE, School, ground } from './world.js';
import { RULES, SPECIES, addFish, advance, canHunt, crowded, devour, hatch, isFull, mood, nibble, own, visitor } from './rules.js';
import { clamp, curve, ease, rnd } from './util.js';

export const RIGHT = 0.62, LEFT = Math.PI - 0.62; // cá luôn nghiêng mặt về phía người xem
/** Trộn animation: mỗi khung là ma trận của các xương + 5 thanh trượt (phồng, gầy, há miệng, mếu, nhợt). */
export class Mixer {
  constructor(model) { this.m = model; this.n = model.meta.stride; this.nb = this.n - 5; this.out = new Float32Array(this.n); this.cur = { name: 'Swim', t: Math.random() }; this.old = null; this.rate = 1; }
  play(name, fade = 0.22, restart = false) { if (this.cur.name === name && !restart) return; this.old = { ...this.cur }; this.cur = { name, t: 0 }; this.fade = this.fadeLen = fade; }
  get done() { const c = this.m.meta.clips[this.cur.name]; return !c.loop && this.cur.t * 24 >= c.frames; }
  sample(p, w, add) {
    const c = this.m.meta.clips[p.name], A = this.m.anim; let f = p.t * 24; f = c.loop ? ((f % c.frames) + c.frames) % c.frames : Math.min(f, c.frames - 0.001); const i = Math.floor(f), k = f - i, a = (c.at + i) * this.n, b = a + this.n, o = this.out;
    for (let j = 0; j < this.n; j++) { const v = (A[a + j] * (1 - k) + A[b + j] * k) * w; o[j] = add ? o[j] + v : v; }
  }
  /** pose = false: chỉ tính giờ (cá ngoài khung nhìn), không trộn xương. */
  update(dt, pose) {
    this.cur.t += dt * (this.m.meta.clips[this.cur.name].loop ? this.rate : 1); this.fade = Math.max(0, (this.fade || 0) - dt); const w = this.old && this.fade > 0 ? this.fade / this.fadeLen : 0, s = w * w * (3 - 2 * w); if (s > 0) this.old.t += dt;
    if (!pose) return; this.sample(this.cur, 1 - s, false); if (s > 0) this.sample(this.old, s, true); this.bones = this.out.subarray(0, this.nb); this.morph = this.out.subarray(this.nb, this.nb + 4); this.pale = this.out[this.nb + 4];
  }
}

const CLIPS = { eat: 'Eat', happy: 'Happy', refuse: 'Refuse' };
export class Life {
  /** h: { state(), now(), models, plants, sound, fx, sees(x, y, z, r), acted(event), say(text), changed(), warn(kẻ săn, con mồi), view() khung đang xem nếu có, part: phần cá trong đàn được vẽ } */
  constructor(h) { this.h = h; this.fishes = []; this.schools = []; this.next = rnd(18, 34); this.nests = new Map(); this.clock = 0; this.grumbled = 0; this.log = { rush: 0, eaten: 0, lost: 0, hidden: 0, spat: 0, hatched: 0, nibbles: 0, visits: 0 }; }
  rec(id) { return this.h.state().fish.find((f) => f.id === id); }
  shown(r) { return Math.max(Math.min(5, r.n), Math.round(r.n * this.h.part)); } // điện thoại vẽ đàn thưa hơn
  heard(f) { return this.h.sees(f.x, f.y, f.z, 0.5); }
  /** Dựng cá theo bản lưu. Con nào đang bơi thì giữ nguyên chỗ, không đặt lại. */
  populate() {
    const had = new Map([...this.fishes, ...this.schools].map((f) => [f.id, f])); this.fishes = []; this.schools = [];
    for (const r of this.h.state().fish) { const o = had.get(r.id); if (SPECIES[r.sp].school) { const s = o || new School(r); if (!o) s.resize(this.shown(r)); this.schools.push(s); } else this.fishes.push(o || this.spawn(r)); }
  }
  /** Mỗi con quanh quẩn vùng nước nơi nó được thả. Cá hề ở gần hải quỳ thì nhận hải quỳ làm nhà. */
  spawn(r) {
    const sp = SPECIES[r.sp], near = r.sp === 'clown' ? this.h.plants.homes.map((h) => [Math.abs(h.x - r.x), h]).sort((a, b) => a[0] - b[0])[0] : null, home = near && near[0] < 6 ? near[1] : null, hx = sp.way === 'deep' && r.x < 33 ? 34 + rnd(0, 15) : r.x, x = home ? home.x + rnd(-0.8, 0.8) : hx, lane = home ? home.z + 0.5 + rnd(0, 0.75) : r.id === 'mit' ? 0 : rnd(-0.9, 0.2), side = Math.random() < 0.5 ? -1 : 1;
    const f = { id: r.id, sp, kind: r.sp, home, hx, x, y: 0, z: lane, lane, vx: 0.3 * side, vy: 0, vz: 0, side, ang: side > 0 ? RIGHT : LEFT, w: 0, pitch: 0, roll: 0, size: sp.size(r.grow), act: 'swim', tx: x + side, ty: 0, food: null, bitten: false, grumble: rnd(2, 12), clock: rnd(0, 60), mix: new Mixer(this.h.models[r.sp]), lod: 1, hunt: null, rest: rnd(3, 8), danger: null, hidden: 0, bubble: 0, belly: 0, gulp: 0, wind: 1, look: rnd(0, 0.5), wary: 0, hab: null, idle: rnd(5, 16), air: rnd(30, 90), cover: 0, tuck: 0, sink: 0, keen: 0, face: rnd(-0.35, 0.35), inked: 0, glide: rnd(2, 6), meal: null, fast: rnd(2, 9), greed: rnd(...RULES.greed) };
    if (sp.side) f.ang = Math.PI / 2; f.y = home ? home.y + 0.4 : sp.way === 'floor' ? ground(x, lane) + sp.tall * f.size : ground(x) + Math.max(1.7, sp.tall ? (sp.tall + 0.5) * f.size : 0); this.roam(f); return f;
  }
  /** Hải quỳ được đặt thêm, dời đi hoặc cất: cá hề đổi nhà theo. */
  rehome() { const H = this.h.plants.homes; for (const f of this.fishes) if (f.kind === 'clown' && !H.includes(f.home)) { const same = f.home?.id && H.find((h) => h.id === f.home.id), near = same || H.map((h) => [Math.hypot(h.x - f.x, h.y - f.y), h]).sort((a, b) => a[0] - b[0]).filter((a) => a[0] < 6)[0]?.[1]; f.home = near || null; f.hidden = 0; if (near) { f.lane = near.z + 0.5 + rnd(0, 0.75); f.hx = near.x; } else f.hx = f.x; this.roam(f); } }
  /** Thả cá: rơi từ trên mặt nước (hoặc từ mép trên khung nhìn nếu đang ở sâu), chìm một đoạn rồi tự bơi đi. Trả về bản ghi, hoặc null nếu biển đã đông. */
  release(sp, x, top) {
    const { h } = this; advance(h.state(), h.now()); const id = sp + h.now().toString(36) + Math.floor(Math.random() * 1e6).toString(36), S = SPECIES[sp], room = () => addFish(h.state(), sp, x, id); let r = room(); while (!r && !S.school && own(h.state()) < RULES.maxFish && this.depart()) r = room(); if (!r) return null; const wet = top < 0;
    if (S.school) { let s = this.schools.find((o) => o.id === r.id); if (!s) { s = new School(r, true); this.schools.push(s); } s.add(Math.max(4, Math.round(S.batch * h.part)), x, top); h.say(r.id === id ? 'Một đàn cá cơm mới' : `Đàn cá cơm giờ có ${r.n} con`); }
    else { const f = this.spawn(r); Object.assign(f, { x, y: top, z: f.lane, act: 'fall', wet, vx: rnd(-0.35, 0.35), vy: wet ? -3.2 : -2, pitch: -0.5 }); this.fishes.push(f); h.say(S.way === 'deep' && x < 26 ? `${r.name} vừa xuống biển, sẽ bơi về vực sâu` : `${r.name} vừa xuống biển`); }
    if (!wet || S.school) this.splash(x, Math.min(top, -0.05), S.school ? 0.5 : 0.7 + S.size(0)); h.acted(['add', id, sp, x]); h.changed(); return r;
  }
  /** Khách tự ghé: bơi vào từ ngoài mép khung đang xem, hoặc từ một chỗ bất kỳ. Bị ăn thì mất hẳn, đánh dấu cá cưng thì ở lại. */
  visit(sp) {
    if (crowded(this.h.state())) this.depart(); sp ||= visitor(this.h.state());
    if (!sp) return null; const { h } = this, S = SPECIES[sp], v = h.view?.(), deep = S.way === 'deep', id = sp + h.now().toString(36) + Math.floor(Math.random() * 1e6).toString(36), size = S.size(30); let to = rnd(-48, 48), x = to, y = null;
    if (deep) to = x = rnd(34, 50); if (v && (!deep || v.cx > 32)) { to = clamp(v.cx + rnd(-0.28, 0.28) * v.w, deep ? 34 : -50, 50); const far = v.w / 2 + 1 + 1.4 * size; let a = Math.random() < 0.5 ? -1 : 1; if (Math.abs(v.cx + a * far) > EDGE - 1.5 * size) a = -a; x = clamp(v.cx + a * far, -EDGE + 1.5 * size, EDGE - 1.5 * size); y = v.cy + rnd(-0.25, 0.25) * v.h; }
    advance(h.state(), h.now()); const grow = S.school ? 0 : Math.round(rnd(0, 1) ** 1.3 * 75), r = addFish(h.state(), sp, to, id, Math.random, true); if (!r) return null; this.log.visits++; const side = to > x ? 1 : -1;
    if (S.school) { let s = this.schools.find((o) => o.id === r.id); if (!s) { s = new School(r, true); this.schools.push(s); } s.add(Math.max(4, Math.round(S.batch * h.part)), x, clamp(y ?? -3, ground(x) + 1, -0.8)); }
    else { r.wild = true; r.grow = grow; const f = this.spawn(r), g = ground(x) + (S.tall || 0.95) * f.size; Object.assign(f, { x, y: clamp(y ?? g + rnd(0, S.rise ?? 3), g, Math.max(g, Math.min(-0.5 - 1.1 * f.size, g + (S.rise ?? 4.5)))), side, ang: S.side ? Math.PI / 2 : side > 0 ? RIGHT : LEFT, vx: 0.6 * side, tx: f.home ? f.home.x : to, rest: rnd(3, 7) }); if (S.way === 'floor') f.y = g; if (S.pace < 0.2) { f.x = f.tx = to; f.vx = 0; f.sink = 6; for (let i = 0; i < 3; i++) h.fx.dust(to, ground(to, f.z), f.z, f.size); } f.ty = f.y; this.fishes.push(f); } // sao biển không bơi vào được: trồi lên từ cát
    h.sound.arrive({ x, y: y ?? ground(x) + 1, kind: sp, size }); h.say(S.school ? 'Một đàn cá cơm vừa ghé biển' : `${S.label} ${r.name} vừa ghé biển`); h.acted(['add', id, sp, to, grow]); h.changed(); return r;
  }
  /** Khách cũ nhất đang ở khuất tầm mắt thì bơi về khơi. Cá của bạn không bao giờ bỏ đi. */
  depart() { const s = this.h.state(), f = this.fishes.find((q) => !q.seen && q.act === 'swim' && !q.hunt && !(q.bubble > 0) && this.rec(q.id)?.wild && !this.hunters(q).length); if (!f) return false; s.fish.splice(s.fish.indexOf(this.rec(f.id)), 1); this.fishes.splice(this.fishes.indexOf(f), 1); this.log.left = (this.log.left || 0) + 1; this.h.acted(['left', f.id]); this.h.changed(); return true; }
  splash(x, y, k) { this.h.sound.splash({ x, y, size: k }); for (let i = 0; i < 26 * k; i++) this.h.fx.bubble(x + rnd(-0.45, 0.45), y - rnd(0, 0.7), rnd(-0.4, 0.4), rnd(0.014, 0.06)); }
  /** Sứa và đèn của cá lồng đèn tự phát sáng: [chỗ, cỡ, màu, độ mạnh]. */
  glows() { const out = []; for (const f of this.fishes) if (f.seen && f.act !== 'caught') { if (f.kind === 'jelly') out.push({ x: f.x, y: f.y, z: f.z, s: 0.55 + 0.9 * f.size, c: [0.72, 0.36, 1.0], k: 0.9 }); else if (f.kind === 'lantern') { const q = this.point(f, this.h.models.lantern.meta.lure, 'dorsal_02'); out.push({ x: q[0], y: q[1], z: q[2], s: 0.55 + 0.7 * f.size, c: [0.30, 1.0, 0.86], lure: true, k: f.hunt ? 1.35 + 0.25 * Math.sin(f.clock * 5) : 1 }); } } return out; }
  range(f) { const s = f.size; return { lo: ground(f.x, f.z) + (f.sp.tall || 0.95) * s, hi: -0.25 - 1.1 * s, x: EDGE - 1.2 * s }; }
  roam(f) {
    const r = this.rec(f.id), m = r ? mood(r) : 'ok', b = this.range(f), S = f.sp.small; if (f.home) { f.tx = f.home.x + rnd(-1.5, 1.5); if (Math.abs(f.tx - f.x) < 0.6) f.tx = f.x + (f.x > f.home.x ? -1 : 1) * rnd(0.7, 1.4); f.ty = f.home.y + (m === 'hungry' ? rnd(-0.1, 0.5) : rnd(0.05, 1.25)); return; }
    if (f.sp.hunts && r.food < f.sp.hungry + 25) { const q = this.nearestPrey(f, r, 200); f.scout = q ? clamp(q.x - f.hx, -30, 30) : 0; } else f.scout = 0; // kẻ săn đói mà quanh nhà hết mồi thì đi xa hơn
    const at = f.hx + f.scout, go = (S ? rnd(1.2, 3) : rnd(2.4, 6) * (f.sp.reach || 1)) * (Math.random() < 0.72 ? f.side : -f.side), w = f.sp.wander || (S ? 5 : 9), lo = Math.max(at - w, -52), hi = Math.min(at + w, 52); f.tx = f.x + go; if (f.tx < lo || f.tx > hi) f.tx = f.x - go; f.tx = clamp(f.tx, lo, hi); const g = ground(f.tx, 0) + (f.sp.tall || 0.95) * f.size, top = Math.max(g, Math.min(b.hi, g + (f.sp.rise ?? 3.6)));
    if (f.sp.pace < 0.2) f.tx = clamp(f.x + rnd(0.3, 1) * f.side * (Math.random() < 0.8 ? 1 : -1), -52, 52); f.ty = m === 'weak' || (f.sp.way === 'floor' && Math.random() < 0.8) ? g + 0.02 : m === 'hungry' && !f.sp.hunts ? rnd(g, g + (top - g) * 0.4) : rnd(g, top);
  }
  /** Một điểm gắn trên thân (miệng, chóp đèn) đang ở đâu trong biển. bone: đi theo xương nào thì tính cả dáng đang uốn của xương đó. */
  point(f, m, bone) {
    let [X0, Y0, Z0] = m; const M = f.mix.bones, i = bone && M ? this.h.models[f.kind].meta.bones.indexOf(bone) * 12 : -1; if (i >= 0) [X0, Y0, Z0] = [0, 4, 8].map((r) => M[i + r] * m[0] + M[i + r + 1] * m[1] + M[i + r + 2] * m[2] + M[i + r + 3]);
    const s = f.size, c = Math.cos(f.ang), n = Math.sin(f.ang), p = f.pitch, X = X0 * Math.cos(p) - Y0 * Math.sin(p); return [f.x + (X * c - Z0 * n) * s, f.y + (X0 * Math.sin(p) + Y0 * Math.cos(p)) * s, f.z + (X * n + Z0 * c) * s];
  }
  mouth(f) { const s = f.size, c = Math.cos(f.ang), p = f.pitch, m = this.h.models[f.kind].meta.mouth, X = m[0] * Math.cos(p) - m[1] * Math.sin(p); return [f.x + X * c * s, f.y + (m[0] * Math.sin(p) + m[1] * Math.cos(p)) * s, f.z + X * Math.sin(f.ang) * s]; }
  // ------------------------------------------------------------ tự kiếm ăn
  /** Chỗ kiếm ăn gần đây: đá và san hô để rỉa, rong để gặm, cát để bới, hoặc một hạt phù du trôi trước mặt. */
  table(f, on) {
    const P = this.h.plants, b = this.range(f), near = (l, r) => { const q = l.filter((s) => Math.abs(s.x - f.x) < r && s.z > -3.2); return q[Math.floor(Math.random() * q.length)]; };
    if (on === 'sand') { const s = f.sp.pace < 0.2 ? { x: clamp(f.x + rnd(0.04, 0.2) * f.side, -b.x, b.x), z: f.z } : this.bare(f); return s && { x: s.x, y: ground(s.x, s.z) + 0.04, z: s.z, on }; }
    if (on === 'water') { const c = f.home || f, x = clamp((f.home ? c.x : f.x) + rnd(-1, 1) * (f.home ? 1.4 : 1.2) + (f.home ? 0 : 0.8 * f.side), -b.x + 0.6, b.x - 0.6); return { x, y: clamp((f.home ? c.y + rnd(0.1, 1.1) : f.y + rnd(-0.4, 0.5)), b.lo + 0.1, Math.max(b.lo + 0.1, b.hi)), z: f.lane + 0.4 * f.size, on }; }
    const s = near(on === 'leaf' ? P.perches : P.hides, f.sp.small ? 7 : 11); return s ? { x: s.x + rnd(-0.3, 0.3), y: s.y + rnd(-0.05, 0.3), z: Math.max(s.z, -1.3) + 0.35, on } : null;
  }
  /** Sắp đói thì tự tìm chỗ ăn, tới nơi thì gặm từng miếng cho tới khi no. Trả về chỗ cần đưa miệng tới, hoặc null. */
  forage(f, r, dt) {
    const { h } = this, F = f.sp.feed; if (!F) return null; let m = f.meal; f.fast -= dt;
    if (F.on === 'drift') { if (f.sip) { r.food = Math.min(100, r.food + F.gain * dt); f.sip = r.food < f.sp.hungry + 34; } else f.sip = r.food < f.sp.hungry + f.greed; return null; }
    if (!m) { if (f.fast > 0 || f.hab || r.food >= f.sp.hungry + f.greed) return null; f.fast = 3; const s = this.table(f, F.on); if (!s) return null; m = f.meal = { ...s, x0: s.x, t: 40, wait: 0.2, n: 0 }; }
    m.t -= dt; m.wait -= dt; if (m.t < 0 || isFull(r) || m.n >= 12) { this.sated(f, r); return null; }
    const q = this.mouth(f); if (m.wait <= 0 && Math.hypot(q[0] - m.x, q[1] - m.y) < 0.13 + (f.sp.upright ? 0.5 : 0.14) * f.size) {
      m.n++; m.wait = rnd(0.8, 1.4); this.log.nibbles++; f.mix.play('Eat', 0.12, true); if (m.on === 'sand') { if (m.n % 2) h.fx.dust(m.x, m.y, m.z, 0.5 * f.size); } else if (m.on === 'water') h.fx.crumbs(q, 1); else h.fx.crumbs(q, 3); if (this.heard(f) && Math.random() < 0.5) h.sound.nip(f);
      if (nibble(r)) h.grown(f, r); const s = m.on === 'water' ? this.table(f, 'water') : { x: m.x0 + rnd(-0.28, 0.28), y: m.on === 'sand' ? m.y : m.y + rnd(-0.10, 0.10) }; m.x = s.x; m.y = s.y; if (m.on === 'sand') m.y = ground(m.x, m.z) + 0.04;
    }
    return { ...m, x: m.x + 0.07 * Math.sin(f.clock * 1.9), y: m.y + (m.on === 'sand' ? 0 : 0.05 * Math.sin(f.clock * 2.6)) }; // vừa gặm vừa nhích qua nhích lại, không đứng sững
  }
  /** Ăn xong: vui một chút rồi bơi tiếp. greed: lần sau đói tới đâu mới đi ăn, mỗi lần một khác. */
  sated(f, r) { const ate = f.meal.n > 3; f.meal = null; f.fast = rnd(6, 14); f.greed = rnd(...RULES.greed); if (ate && f.act === 'swim' && r.food > f.sp.hungry + 25) this.act(f, 'happy'); else this.roam(f); }

  // ------------------------------------------------------------ săn và trốn
  /** Con mồi đang bơi ngoài trống, bắt được. */
  open(q) { return q.kind === 'anchovy' ? !(q.shield > 0) && q.n > 0 : q.hidden <= 0 && q.bubble <= 0 && !(q.cover > 0.5) && (q.act === 'swim' || q.act === 'happy' || q.act === 'refuse' || q.act === 'eat'); }
  nearestPrey(f, r, reach) {
    let best = null, bd = 1e9; for (const q of [...this.fishes, ...this.schools]) { if (q === f || !this.open(q)) continue; const o = this.rec(q.id); if (!o || !canHunt(r, o) || (f.sp.hunts[q.kind] === 0 && f.wary > 0)) continue; const d = Math.hypot(q.x - f.x, q.y - f.y), c = d - (f.sp.hunts[q.kind] || 20) / 12; if (d < reach && c < bd) { bd = c; best = q; } }
    return best;
  }
  hunters(q) { return this.fishes.filter((f) => f.hunt && f.hunt.q === q); }
  lose(f, rest) { f.hunt = null; f.rest = rest; this.log.lost++; this.roam(f); }
  /** Mồi lọt vào tầm săn thì bám theo, đủ gần thì lao ra rượt. Hụt thì nghỉ một lúc mới săn tiếp. No rồi thì thôi. Càng đói thì (keen) nghỉ càng ngắn, nhìn càng xa, đuổi càng dai. Trả về điểm nhắm, hoặc null nếu không săn. */
  chase(f, r, dt) {
    const T = f.sp.dash; f.keen = T ? clamp((f.sp.hungry + 22 - r.food) / 42, 0, 1) : 0; f.rest -= dt * (1 + f.keen + (f.seen ? 0.7 : 0)); f.wary -= dt; if (!T || isFull(r) || f.rest > 0) { f.hunt = null; return null; } let h = f.hunt;
    if (h) { const o = this.rec(h.q.id); if (!o || !canHunt(r, o) || !this.open(h.q)) { this.lose(f, rnd(2, 5)); return null; } }
    else { f.look -= dt; if (f.look > 0) return null; f.look = 0.6; const q = this.nearestPrey(f, r, f.sp.sight * (1 + 0.5 * f.keen)); if (!q) return null; h = f.hunt = { q, i: 0, mode: 'stalk', t: 0, pick: 0 }; if (f.sp.way === 'deep' && q.kind !== 'anchovy') q.charm = { by: f, t: 14 }; if (this.heard(f) || this.heard(q)) this.h.warn(f, q); }
    h.t += dt; const { q } = h, p = this.mouth(f); let at = q;
    if (q.kind === 'anchovy') { h.pick -= dt; if (h.pick < 0 || h.i >= q.n) { h.pick = 0.3; h.i = q.nearest(p[0], p[1]); } at = { x: q.X[h.i], y: q.Y[h.i], z: q.Z[h.i] }; }
    const d = Math.hypot(at.x - p[0], at.y - p[1]);
    if (h.mode === 'stalk') { if (h.t > 26) { this.lose(f, rnd(3, 6)); return null; } if (h.t > (f.sp.calm ? 1.4 : 0.5) && d < T.from && (f.sp.way === 'drift' || Math.sign(at.x - f.x) === f.side)) { h.mode = 'rush'; h.t = 0; this.log.rush++; if (q.danger !== undefined) q.danger = { by: f, t: 0, wait: rnd(0.05, 0.35), need: rnd(1.8, 3.8) }; if (this.heard(f)) this.h.sound.dash(f); } }
    else { if (h.t > T.time * (1 + 0.3 * f.keen)) { this.lose(f, rnd(...T.rest)); return null; } if (d < 0.10 + T.jaw * f.size && (f.sp.way === 'drift' || f.side === (Math.sign(at.x - f.x) || f.side))) { this.grab(f, h); return null; } }
    return { x: at.x, y: at.y, z: at.z, rush: h.mode === 'rush', d };
  }
  grab(f, h) {
    let { q } = h; f.hunt = null; if (q.kind === 'anchovy') { q = q.take(h.i); } else { q.act = 'caught'; q.danger = null; q.hunt = null; q.gulp = 0; q.food = q.meal = null; }
    q.prey = h.q.id; q.held = true; f.food = q; f.bitten = false; f.chewed = 0; this.act(f, 'eat');
  }
  swallow(f, q) {
    const { h } = this, i = this.fishes.indexOf(q); f.food = null;
    if (f.sp.hunts[q.kind] === 0) { this.log.spat++; Object.assign(q, { act: 'swim', gulp: 0, prey: null, held: false, vx: f.side * 2.4, vy: 0.5, rest: 10 }); this.act(q, 'happy'); f.wary = 400; f.rest = rnd(20, 40); this.act(f, 'refuse'); if (this.heard(f)) { h.sound.spit(f); h.say(`${this.rec(q.id).name} phồng gai, ${f.sp.label.toLowerCase()} phải nhả ra`); } h.fx.burst(this.mouth(f), 16); return; }
    const name = this.rec(q.prey)?.name, egg = devour(h.state(), f.id, q.prey, q.x, h.now()); if (i >= 0) this.fishes.splice(i, 1); if (!egg) return; this.log.eaten++; if (q.kind !== 'anchovy') this.log.big = (this.log.big || 0) + 1; f.belly = Math.min(1, f.belly + (q.kind === 'anchovy' ? 0.3 : 1)); f.burp = q.kind !== 'anchovy';
    if (egg.id && !this.nests.has(egg.id)) this.nests.set(egg.id, { x: egg.x, y: q.y, z: 0.1, vy: 0, spin: rnd(0, 6) }); if (this.heard(f)) { h.sound.gulp(f); if (q.kind !== 'anchovy') h.say(egg.id ? `${f.sp.label} nuốt mất ${name}, để lại một quả trứng` : `${f.sp.label} nuốt mất ${SPECIES[egg.sp].label.toLowerCase()} ${name}`); } h.acted(['gone', q.prey, f.id, egg.x]); h.changed();
  }
  /** Con mồi: bị lao vào thì phóng đi trốn; thấy kẻ săn đói lảng vảng thì lánh trước. Vào chỗ nấp là an toàn. Bơi hết sức thì mệt dần. */
  flee(f, dt) {
    f.wind = Math.min(1, f.wind + dt * 0.10); f.inked -= dt; if (f.bubble > 0 || f.cover > 0.5) return null; const t = f.clock;
    if (f.hidden > 0) { f.hidden -= dt; const s = f.hide; f.danger = null; f.look = rnd(5, 12); if (f.sp.crawl) return { x: s.x, y: s.y, z: s.z, v: 0.2, k: 4 }; return { x: s.x + 0.30 * Math.sin(t * 1.5), y: s.y + 0.13 * Math.sin(t * 2.1), z: s.z, v: 0.42, k: 3 }; }
    if (!f.danger) { f.look -= dt; if (f.look > 0) return null; f.look = 0.45; const r = this.rec(f.id); for (const p of this.fishes) if (p.sp.hunts && p.rest <= 0 && Math.hypot(p.x - f.x, p.y - f.y) < 1.7 + 1.4 * Math.min(p.size, 1.1) && f.sp.shy !== 0 && f.charm?.by !== p && canHunt(this.rec(p.id), r) && Math.random() < 0.05) { f.danger = { by: p, t: 0, wait: 0, calm: true }; break; } if (!f.danger) return null; }
    const d = f.danger, p = d.by; d.t += dt; if (d.t < d.wait) return null; const gap = Math.hypot(p.x - f.x, p.y - f.y); if (!this.fishes.includes(p) || d.t > 10 || (p.hunt?.q !== f && gap > 4 + p.size)) { f.danger = null; return null; }
    if (f.sp.ink && f.inked <= 0 && !d.calm && gap < 1.3 + 1.2 * p.size) { f.inked = 45; this.log.inked = (this.log.inked || 0) + 1; this.h.fx.ink(f.x, f.y, f.z, f.size); this.lose(p, rnd(7, 12)); if (this.heard(f)) { this.h.sound.ink(f); this.h.say(`${this.rec(f.id).name} phun mực rồi chuồn mất`); } }
    const late = !(d.t < d.need), near = d.spot && Math.hypot(d.spot.x - f.x, d.spot.y - f.y) < 0.34; if (!d.spot || (d.again -= dt) < 0 || (near && !late)) { d.again = late ? 0.8 : 1.4; d.spot = this.refuge(f, p, !late); } const s = d.spot;
    if (s.safe && late && near) { f.hidden = rnd(3.5, 6.5); f.hide = s; f.danger = null; this.log.hidden++; if (f.sp.crawl) this.h.fx.dust(f.x, ground(f.x, f.z), f.z, f.size * 1.4); if (this.heard(f)) this.h.sound.rustle(f); return null; }
    f.wind = Math.max(0, f.wind - dt * (d.calm ? 0.12 : 0.20)); return { x: s.x, y: s.y, z: s.z, v: (d.calm ? 1.3 : 2.5) * (0.5 + 0.5 * f.wind) * (f.sp.fleet || 1), k: 6, run: true };
  }
  /** Chỗ nấp hợp nhất: gần mình, không phải chạy ngang mặt kẻ săn. Không có thì chạy thẳng ra xa. run: vừa bị rượt, phải chạy một đoạn đã, chưa chui ngay vào chỗ sát bên. */
  refuge(f, p, run) {
    if (f.sp.crawl) { const a = Math.sign(f.x - p.x) || 1; let x = f.x + a * rnd(0.9, 2.4); if (Math.abs(x) > 53) x = f.x - a * 2; return { x, y: f.y, z: f.lane, safe: true }; } // cua: chạy ngang một đoạn rồi vùi xuống cát
    let best = null, bd = 1e9; const list = f.home && !run ? [{ ...f.home, y: f.home.y + 0.02, z: f.home.z + 0.12 }] : f.kind === 'octopus' && this.h.plants.jars.some((j) => Math.abs(j.x - f.x) < 6.5) ? this.h.plants.jars : this.h.plants.hides; for (const s of list) { const d = Math.hypot(s.x - f.x, s.y - f.y); if (d > (f.home ? 9 : 6.5) || (run && d < 2.2)) continue; const e = Math.hypot(s.x - p.x, s.y - p.y), c = d + (e < d ? 3 : 0); if (c < bd) { bd = c; best = s; } }
    if (best) return { x: best.x, y: best.y, z: best.z, safe: true }; const b = this.range(f), a = Math.sign(f.x - p.x) || 1; let x = f.x + 4 * a; if (Math.abs(x) > 53) x = f.x - 4 * a; return { x, y: clamp(f.y + (f.y > p.y ? 1.4 : -1.4), b.lo, b.hi), z: f.lane, safe: false };
  }
  /** Người chơi cứu: bọc bong bóng. Kẻ săn chịu thua. */
  protect(q) { if (q.kind === 'anchovy') q.shield = 9; else { q.bubble = 9; q.danger = null; q.hidden = 0; } for (const f of this.hunters(q)) this.lose(f, rnd(14, 24)); this.h.sound.wrap(q); this.h.fx.sparkle(q.kind === 'anchovy' ? { x: q.x, y: q.y, z: q.z, size: 0.6 } : q, 14); }

  // ------------------------------------------------------------ nét riêng từng loài lúc rảnh
  /** Chỗ cát trống gần đó, không vướng đá và cây. */
  bare(f) { for (let i = 0; i < 12; i++) { const x = clamp(f.x + f.side * rnd(0.4, 2.6) * (i < 8 ? 1 : -1), -EDGE + 2, EDGE - 2), z = rnd(-0.9, 0.35); if (!this.h.plants.spots.some((s) => Math.hypot(s[0] - x, s[1] - z) < s[2] * 0.7 + 0.8 * f.size) && !this.fishes.some((q) => q !== f && q.hab?.x !== undefined && Math.hypot(q.hab.x - x, q.hab.z - z) < f.size + q.size)) return { x, z }; } return null; }
  /** Trả về { x, y, z, v, k, clip, rate } là điểm muốn tới, hoặc null nếu cứ bơi như thường. on: đã tới nơi. */
  habit(f, r, dt) {
    const { h } = this, way = f.sp.way, H = f.hab, t = f.clock; f.idle -= dt; if (way === 'air') { f.air -= dt; f.glide -= dt; if (f.glide < -3) f.glide = rnd(5, 10); }
    if (H) { H.t -= dt; if (H.t <= 0) { this.leave(f); return null; } }
    if (way === 'perch') { // cá ngựa: quấn đuôi vào rong, đung đưa theo nước, đổi màu theo cây
      if (!H) { if (f.idle > 0) return null; f.idle = 3; const taken = this.fishes.filter((q) => q.hab).map((q) => q.hab.s), l = h.plants.perches.filter((s) => Math.abs(s.x - f.x) < 7 && !taken.includes(s)).map((s) => [Math.hypot(s.x - f.x, s.y - f.y) + rnd(0, 3), s]).sort((a, b) => a[0] - b[0]); if (l.length) f.hab = { s: l[0][1], t: 32, on: false }; return null; }
      const { s } = H, y = s.y + 0.66 * f.size; if (!H.on && Math.hypot(s.x - f.x, y - f.y) < 0.14) { H.on = true; H.t = rnd(14, 26); if (this.heard(f)) h.sound.rustle(f); }
      return H.on ? { x: s.x + 0.05 * Math.sin(t * 0.9), y: y + 0.03 * Math.sin(t * 1.3), z: s.z, v: 0.4, k: 3, clip: 'Hold' } : { x: s.x, y, z: s.z, v: 0.5, k: 2 };
    }
    if (f.kind === 'ray') { // cá đuối: hất cát phủ lên mình, chỉ chừa hai mắt
      if (!H) { if (f.idle > 0) return null; f.idle = 4; const s = this.bare(f); if (s) f.hab = { ...s, t: 16, on: false }; return null; }
      const y = ground(H.x, H.z), near = Math.hypot(H.x - f.x, y + 0.2 - f.y); if (!H.on && near < 0.24 + 0.2 * f.size) { H.on = true; H.t = rnd(9, 15); for (let i = 0; i < 3; i++) h.fx.dust(f.x, y, f.z, f.size * 1.5); if (this.heard(f)) h.sound.rustle(f); }
      return H.on ? { x: H.x + 0.02 * Math.sin(t), y: y + (0.045 + 0.02 * Math.sin(t * 1.6)) * f.size, z: H.z, v: 0.45, k: 3, clip: 'Rest', on: true } : { x: H.x, y: y + 0.1, z: H.z, v: 0.6, k: 2 };
    }
    if (f.kind === 'octopus') { // bạch tuộc: chui vào bình cổ, hoặc bò chậm trên cát, da đổi màu cho lẫn vào nền
      if (!H) { if (f.idle > 0) return null; f.idle = 4; const j = h.plants.jars.filter((q) => Math.abs(q.x - f.x) < 9 && !this.fishes.some((o) => o !== f && o.hab?.jar === q))[0]; if (j && Math.random() < 0.65) f.hab = { jar: j, t: 26, on: false }; else { const s = this.bare(f); if (s) f.hab = { ...s, t: 16, on: false, dir: f.side }; } return null; }
      if (H.jar) { const j = H.jar; if (!H.on && Math.hypot(j.x - f.x, j.y - f.y) < 0.22) { H.on = true; H.t = rnd(10, 18); if (this.heard(f)) h.sound.rustle(f); } return { x: j.x + (H.on ? 0.03 * Math.sin(t * 0.8) : 0), y: j.y + (H.on ? 0.05 * Math.sin(t * 0.6) - 0.20 * f.size : 0), z: j.z, v: H.on ? 0.4 : 0.6, k: 2.4, clip: H.on ? 'Rest' : null, on: H.on }; }
      const gy = ground(f.x, f.z) + 0.52 * f.size; if (!H.on && Math.hypot(H.x - f.x, gy - f.y) < 0.3) { H.on = true; H.t = rnd(8, 14); } return H.on ? { x: f.x + H.dir, y: gy, z: H.z, v: 0.13, k: 2, clip: 'Rest', on: true } : { x: H.x, y: ground(H.x, H.z) + 0.52 * f.size, z: H.z, v: 0.5, k: 2 };
    }
    if (way === 'air') { // rùa: hết hơi thì ngoi lên mặt nước thở, xong lại lặn; bơi vài nhịp rồi lướt
      if (!H) { if (f.air > 0) return f.glide < 0 ? { clip: 'Glide' } : null; f.hab = { x: clamp(f.x + f.side * rnd(3, 6), -EDGE + 3, EDGE - 3), t: 70, on: false }; return null; }
      const y = -0.03 - 0.10 * f.size; if (!H.on && f.y > y - 0.10) { H.on = true; H.t = rnd(3.5, 5); f.air = rnd(80, 130); const q = this.mouth(f); h.fx.burst(q, 14, 0.12); if (this.heard(f)) h.sound.breath(f); }
      return H.on ? { x: f.x + 2 * f.side, y, z: f.lane, v: 0.42, k: 1.6, clip: 'Glide', on: true } : { x: Math.abs(H.x - f.x) < 0.6 ? f.x + 0.8 * f.side : H.x, y: 0.4, z: f.lane, v: 1.0, k: 1.6 };
    }
    if (way === 'floor') { // cua, tôm, sao biển: đi một quãng lại nghỉ. Cua có lúc vùi mình xuống cát, chỉ chừa hai mắt
      if (!H) { if (f.idle > 0 || f.y - ground(f.x, f.z) > f.sp.tall * f.size + 0.15) return null; const dig = f.kind === 'crab' && Math.random() < 0.35; f.hab = { x: f.x, z: f.z, y: f.y, t: dig ? rnd(8, 14) : rnd(2.5, 7), dig, on: true }; if (dig) { for (let i = 0; i < 2; i++) h.fx.dust(f.x, ground(f.x, f.z), f.z, f.size * 1.4); if (this.heard(f)) h.sound.rustle(f); } return null; }
      return { x: H.x, y: H.y, z: H.z, v: 0, k: 5, clip: H.dig || f.kind !== 'crab' ? 'Rest' : 'Swim', on: true, plain: !H.dig };
    }
    if (way === 'groom') { // cá đuôi gai: bơi theo rùa, rỉa rêu trên mai. Rùa thích, cá cũng no thêm chút
      if (!H) { if (f.idle > 0) return null; f.idle = rnd(5, 9); const q = this.fishes.filter((o) => o.kind === 'turtle' && o.act === 'swim' && Math.hypot(o.x - f.x, o.y - f.y) < 10 && this.fishes.filter((e) => e.hab?.q === o).length < 4)[0]; if (q) f.hab = { q, t: rnd(12, 20), a: rnd(-0.35, 0.30), b: rnd(-0.22, 0.26), n: 0, on: false }; return null; }
      const { q } = H; if (!this.fishes.includes(q) || q.act === 'caught') { this.leave(f); return null; } const c = Math.cos(q.ang), n = Math.sin(q.ang), a = H.a + 0.10 * Math.sin(t * 0.7), x = q.x + (a * c - H.b * n) * q.size, z = q.z + (a * n + H.b * c) * q.size, y = q.y + 0.20 * q.size + 0.52 * f.size + 0.03 * Math.sin(t * 5), d = Math.hypot(x - f.x, y - f.y);
      if (d < 0.35) { H.on = true; H.n -= dt; if (H.n < 0) { H.n = rnd(0.7, 1.4); const m = this.mouth(f); h.fx.crumbs([m[0], m[1] - 0.05, m[2]], 2); const o = this.rec(f.id); o.food = Math.min(100, o.food + 1); this.log.groom = (this.log.groom || 0) + 1; } } return { x, y, z, v: Math.min(2.2, 0.25 + d * 2.4 + Math.hypot(q.vx, q.vy)), k: 4.5, nose: H.on ? -0.45 : 0 };
    }
    return null;
  }
  /** Thôi việc đang làm, một lúc sau mới làm lại. */
  leave(f) { const H = f.hab; if (!H) return; if ((f.kind === 'ray' && H.on) || H.dig) { for (let i = 0; i < 2; i++) this.h.fx.dust(f.x, ground(f.x, f.z), f.z, f.size * 1.5); f.vy = 0.5; } f.hab = null; f.idle = { perch: rnd(6, 13), groom: rnd(14, 34), low: rnd(15, 32), floor: rnd(7, 17) }[f.sp.way] || 5; this.roam(f); }

  // ------------------------------------------------------------ một con cá, một bước
  fish(f, dt) {
    const { h } = this, r = this.rec(f.id); if (!r) return; const sp = f.sp, t = f.clock += dt, m = mood(r), b = this.range(f), tiny = sp.small, H = sp.hungry; f.size += (sp.size(r.grow) - f.size) * ease(dt, 1.5); f.belly = Math.max(0, f.belly - dt / 50);
    const see = () => { f.seen = h.sees(f.x, f.y, f.z, (sp.wide || 1.3) * f.size + 0.3); f.mix.update(dt, f.seen); };
    if (f.act === 'caught') { f.mix.play('Chase', 0.2); see(); return; }
    if (f.act === 'fall') { // rơi xuống nước, chậm dần, rồi lắc mình bơi đi
      if (f.y > 0) f.vy -= 9 * dt; else { if (!f.wet) { f.wet = true; this.splash(f.x, -0.05, 0.6 + f.size); } f.vy += (-0.15 - f.vy) * ease(dt, 1.25); if (Math.random() < 14 * dt) h.fx.bubble(f.x + rnd(-0.2, 0.2), f.y + 0.6 * f.size, f.z, rnd(0.012, 0.035)); }
      f.vy = Math.max(f.vy, -Math.max(0.05, (f.y - b.lo) * 2.6)); f.x += f.vx * dt; f.y += f.vy * dt; f.pitch += (clamp(f.vy * 0.4, -0.95, 0) * (sp.upright || 1) - f.pitch) * ease(dt, 4); f.mix.play('Chase', 0.3); see(); if (f.vy > -0.5) this.act(f, 'happy'); return;
    }
    if (f.act !== 'swim') {
      const c = f.mix.cur.t * 24;
      if (f.act === 'eat') {
        const q = this.mouth(f), x = f.food; if (x && c < 9) { x.x += (q[0] + 0.1 * f.side * f.size - x.x) * ease(dt, 12); x.y += (q[1] - x.y) * ease(dt, 12); x.z += (q[2] - x.z) * ease(dt, 10); x.gulp = clamp((c - 2) / 7, 0, 1); }
        if (c >= 9 && !f.bitten) { f.bitten = true; if (x) this.swallow(f, x); if (f.act !== 'eat') { see(); return; } }
        for (const k of [12, 18, 24]) if (c >= k && f.chewed < k) { f.chewed = k; if (this.heard(f)) h.sound.chew(f); h.fx.crumbs(q, 3); }
      }
      if (f.mix.done) { const was = f.act; f.act = 'swim'; f.food = null; if (was === 'eat') f.rest = rnd(4, 8); if (f.burp) { f.burp = false; h.fx.burst(this.mouth(f), 9); if (this.heard(f)) h.sound.burp(f); } if (was === 'eat') this.act(f, 'happy'); else this.roam(f); }
    }
    if (f.bubble > 0) { f.bubble -= dt; if (f.bubble <= 0) { h.fx.burst([f.x, f.y, f.z], 14, f.size); if (this.heard(f)) h.sound.pop(f); this.roam(f); } }
    const lazy = sp.pace || 1; let v = (m === 'weak' ? 0.12 : curve(r.food, sp.hunts && !sp.calm ? [[0, 0.40], [H, 0.62], [H + 30, 0.58], [100, 0.52]] : [[0, 0.22], [H, 0.32], [H + 30, 0.55], [100, 0.64]]) * (tiny ? 0.72 + 0.18 * Math.sin(t * 0.7) : 1)) * lazy, clip = { happy: 'Swim', ok: 'Swim', hungry: sp.hunts ? 'Swim' : 'Hungry', weak: 'Weak' }[m], k = 1.6, nose = 0, rate = 0, lane = null; if (Math.abs(f.scout || 0) > 4) v *= 1.5; // kẻ săn đi tìm mồi thì bơi nhanh hơn
    const swim = f.act === 'swim' && f.bubble <= 0, run = swim ? this.flee(f, dt) : null; if (f.act !== 'swim') f.danger = f.danger?.by ? f.danger : null;
    const hunt = swim && !run ? this.chase(f, r, dt) : (f.hunt = null), meal = swim && !run && !hunt && !f.charm ? this.forage(f, r, dt) : null; if (!meal && f.meal && (run || hunt || f.act !== 'swim')) { f.meal = null; f.fast = rnd(4, 9); }
    const aim = meal || (hunt?.rush ? hunt : null), free = f.act === 'swim' && swim && !run && !meal && !hunt; if (!free && f.hab) this.leave(f); const own = free && sp.way ? this.habit(f, r, dt) : null, lure = free && f.charm ? this.charmed(f, dt) : null;
    if (run) { f.want = 0; f.tx = run.x; f.ty = run.y; v = run.v; k = run.k; lane = run.z; rate = run.run ? 2.1 : 1.2; clip = 'Swim'; }
    else if (aim) {
      const [bx, by] = sp.bite || [0.80, -0.12], L = bx * f.size, dx = aim.x - f.x; if (Math.abs(dx) > Math.max(0.05, L * 0.55)) f.want = Math.sign(dx); f.want ||= f.side; if (Math.abs(aim.x - f.want * L * 0.8) > b.x) f.want = Math.sign(aim.x); // sát mép biển: chỉ còn một phía đủ chỗ
      f.tx = aim.x - f.want * L; f.ty = aim.y - by * f.size; v = hunt ? sp.dash.v * (1 + 0.12 * f.keen) : (tiny ? 0.75 : 0.95) * lazy; k = hunt ? 5 : 3; clip = hunt ? 'Chase' : f.mix.cur.name === 'Eat' && !f.mix.done ? 'Eat' : 'Swim'; lane = aim.z - 0.5 * f.size; if (hunt) rate = 1.5;
      const floor = ground(aim.x, aim.z) + (sp.tall ? 0.8 * sp.tall : 0.72) * f.size; if (f.ty < floor && (sp.upright || sp.way === 'floor')) f.ty = floor; else if (f.ty < floor) { nose = -Math.asin(Math.min(0.85, (floor - f.ty) / (0.96 * f.size))); f.ty = floor; f.tx = aim.x - f.want * L * Math.cos(nose); } // mồi trên cát: chúi đầu nhặt
    } else if (hunt) { f.want = 0; f.tx = hunt.x; f.ty = hunt.y - 0.2; v = sp.dash.creep; k = 1.8; rate = 0.75; lane = hunt.z - 0.3; } // rình: chậm rãi, hơi thấp hơn con mồi
    else if (lure || own?.x !== undefined) { const o = lure || own; f.want = 0; f.tx = o.x; f.ty = o.y; v = o.v; k = o.k; lane = o.z; nose = o.nose || 0; if (o.clip) clip = o.clip; }
    else { f.want = 0; if (own?.clip) { clip = own.clip; v *= 0.8; } if (sp.way === 'deep' && f.hx - f.x > 14) v = 1.1; if (f.act === 'swim' && (Math.abs(f.tx - f.x) < 0.07 || Math.hypot(f.tx - f.x, (f.ty - f.y) * 1.5) < (tiny ? 0.16 : 0.25 * Math.max(1, f.size * 1.6)))) this.roam(f); } // tới nơi theo chiều ngang là đi tiếp, không đứng chờ
    f.tx = clamp(f.tx, -b.x, b.x); if (own?.on) ; else if (own?.x !== undefined) f.ty = Math.max(f.ty, sp.way === 'air' ? f.ty : b.lo); else if (!aim) f.ty = run ? Math.min(f.ty, b.hi) : clamp(f.ty, b.lo, Math.max(b.lo, b.hi)); else f.ty = Math.min(f.ty, b.hi + 0.3);
    if (f.act !== 'swim') { v = 0.10; f.tx = f.x + f.side; f.ty = f.y; k = 3; } else if (f.bubble > 0 && !own) { v = 0.22; f.tx = f.x + f.side; f.ty = Math.min(f.y + 0.4, b.hi); k = 2; }
    const dx = f.tx - f.x, dy = f.ty - f.y, d = Math.hypot(dx, dy) || 1, slow = aim ? Math.min(1, d / (meal ? 0.35 : 0.12)) : 1, turn = f.act === 'swim' ? (f.want || (Math.abs(dx) > (own ? 0.16 : 0.08) ? Math.sign(dx) * (run && sp.back && !f.hidden ? -1 : 1) : f.side)) : f.side; if (turn !== f.side) { f.side = turn; f.turning = 0.75; }
    if (sp.way === 'drift') { const c = this.h.models[f.kind].meta.clips[f.mix.cur.name], a = (f.mix.cur.t * 24 / c.frames) % 1; v *= 0.35 + 1.5 * Math.max(0, Math.sin(6.283 * (a - 0.06))) ** 1.5; if (!c.loop) v = 0.05; } // sứa: mỗi nhịp bóp chuông đẩy đi một đoạn
    if (run && sp.back && !f.hidden) clip = 'Jet'; const slip = run && sp.back ? 1 : 0;
    f.turning = Math.max(0, (f.turning || 0) - dt); const facing = sp.crawl ? 1 : clamp(Math.cos(f.ang) * f.side / Math.cos(RIGHT), -0.3, 1), y0 = f.y, wob = f.act === 'swim' && !aim ? Math.sin(t * 0.9) * 0.10 * Math.min(v, 1) : 0;
    f.vx += (dx / d * v * slow * Math.max(sp.way === 'drift' || own?.on || slip ? 0.8 : 0.12, facing) - f.vx) * ease(dt, k); f.vy += (dy / d * v * slow + wob - f.vy) * ease(dt, k); f.vx = clamp(f.vx, -Math.max(0, f.x + b.x) * 4, Math.max(0, b.x - f.x) * 4); f.x = clamp(f.x + f.vx * dt, -b.x, b.x); f.y += f.vy * dt; const gap = nose || run || own?.on ? 0 : clamp((b.lo - 0.12 * f.size - f.y) * 4, 0, 0.5); f.lift = (f.lift || 0) + (gap - (f.lift || 0)) * ease(dt, 5); f.y += f.lift * dt; if (sp.way === 'air') { const top = -0.03 - 0.10 * f.size, up = top + 0.25 - f.y; if (up < 0.35 && f.vy > 0) f.vy = Math.min(f.vy, Math.max(0, up - 0.10) * 2.4); } // rùa chạm mặt nước thì dừng êm, không nhô hẳn lên trời
    // Cua và sao biển bám nền cát, không bơi. slope: độ dốc nền dưới chân, để thân nghiêng theo
    const floor = sp.way === 'floor', near = floor && f.y - b.lo < 0.10, slope = near || sp.crawl ? Math.atan((ground(f.x + 0.15, f.z) - ground(f.x - 0.15, f.z)) / 0.3) : 0; if (sp.crawl) { f.sink += ((f.hidden > 0 || (own?.on && !own.plain) ? 1 : 0) - f.sink) * ease(dt, 1.6); f.vy = 0; f.y = y0 + clamp((b.lo - Math.min(f.sink, 1.5) * sp.bury * f.size - y0) * ease(dt, 9), -0.9 * dt, 2.4 * dt); }
    const gz = (lane ?? f.lane + 0.1 * Math.sin(t * 0.31)) - f.z; f.vz = (f.vz || 0) + (clamp(gz * (lane !== null ? 3.2 : 1), -1.1, 1.1) - (f.vz || 0)) * ease(dt, 6); f.z += f.vz * dt;
    // Quay đầu qua phía người xem, tăng rồi giảm tốc mượt. Cá nhỏ quay nhanh hơn, cá lớn chậm rãi
    const q = tiny ? 1.35 : sp.heavy || 1, goal = sp.side ? Math.PI / 2 - 0.24 * f.side : sp.crawl ? f.face : f.side > 0 ? RIGHT : LEFT; f.w += ((goal - f.ang) * 46 * q * q - f.w * 12.5 * q) * dt; f.ang += f.w * dt; f.roll += ((sp.side ? slope : sp.crawl ? 0.34 : clamp(-f.w * 0.07, -0.25, 0.25)) - f.roll) * ease(dt, 6); f.pitch += (clamp(f.vy / (Math.abs(f.vx) + 0.45), -0.7, 0.7) * 0.75 * (nose ? 0.3 : 1) * (own?.on ? 0.1 : sp.upright || 1) + nose + (sp.side ? 0 : slope * (sp.crawl ? 1 : f.side)) - f.pitch) * ease(dt, 4);
    const pace = Math.abs(f.vx); let feet = 0; if (floor && sp.stride && f.act === 'swim' && (near || sp.crawl) && clip !== 'Weak' && clip !== 'Jet') { if (pace > 0.035) { if (clip !== 'Chase') clip = 'Walk'; feet = clamp(pace / (sp.stride * (clip === 'Chase' ? 1.33 : 1) * f.size), 0.45, 3.4) * (sp.side ? Math.sign(f.vx) : 1); } else if (clip === 'Walk' || !own?.clip) clip = sp.side ? 'Swim' : 'Rest'; } // chân bước khớp quãng đường, không trượt trên cát
    if (f.act === 'swim') { if (f.turning > 0 && !sp.crawl && !feet && sp.way !== 'drift' && !own?.clip && m !== 'hungry' && m !== 'weak' && !aim && !run) f.mix.play('Turn', 0.15); else f.mix.play(clip, aim && !meal ? 0.35 : meal ? 0.3 : 0.9); }
    f.mix.rate = feet || rate || (aim && !meal ? 1.05 : m === 'hungry' || m === 'weak' ? 1 : curve(r.food, [[H, 0.8], [H + 30, 1], [100, 1.12]])) * (sp.way === 'perch' ? 1 : tiny ? 1.3 : sp.heavy || 1); const hid = (own?.on && !own.plain) || (own?.clip === 'Hold') ? 1 : 0; f.cover += (hid * (sp.way === 'air' || sp.way === 'groom' ? 0 : 1) - f.cover) * ease(dt, 0.9); f.tuck += ((f.hab?.jar && f.hab.on) || (f.hidden > 0 && f.hide?.jar) ? 1 - f.tuck : -f.tuck) * ease(dt, 2.2); see();
    // Đói từ từ: 30 điểm cuối trước khi đói thì bụng hóp dần, mặt buồn dần, nhạt màu dần, tới ngưỡng thì khớp với dáng đói. Vừa nuốt mồi thì bụng căng tròn
    if (f.seen) { const hunger = clamp((H + 30 - r.food) / 30, 0, 1) * (sp.hunts ? 0.55 : 1), M = f.mix.morph, calm = f.act === 'swim' && !aim; f.hollow = (f.hollow ?? hunger) + (hunger - (f.hollow ?? hunger)) * ease(dt, 0.9); f.sad = (f.sad ?? 0) + ((calm ? hunger : 0) - (f.sad ?? 0)) * ease(dt, 2.5); f.full = (f.full ?? 0) + (f.belly - (f.full ?? 0)) * ease(dt, 3); M[0] = Math.max(M[0], 1.15 * f.full); M[1] = Math.max(M[1] * (1 - f.full), 0.8 * f.hollow * (1 - f.full)); M[3] = Math.max(M[3], 0.5 * f.sad); f.mix.pale = Math.max(f.mix.pale, 0.22 * f.hollow); }
    if (m === 'hungry' || m === 'weak') { f.grumble -= dt; if (f.grumble < 0) { f.grumble = rnd(14, 26); if (this.heard(f) && this.clock - this.grumbled > 5) { this.grumbled = this.clock; h.sound.hungry(f); } } }
  }
  /** Con mồi nhỏ mê ánh đèn của cá lồng đèn: lững lờ bơi tới sát chóp đèn. */
  charmed(f, dt) { const C = f.charm, p = C.by; C.t -= dt; if (C.t < 0 || !this.fishes.includes(p) || p.hunt?.q !== f || p.hunt.mode === 'rush') { f.charm = null; return null; } const q = this.point(p, this.h.models.lantern.meta.lure, 'dorsal_02'); return { x: q[0] + 0.12 * p.side, y: q[1] - 0.05 + 0.05 * Math.sin(f.clock * 2), z: q[2], v: 0.42, k: 1.6 }; }
  /** Cá quá sát nhau thì khẽ dạt ra, trước hết là lệch lớp nước gần xa. */
  spread(dt) {
    const F = this.fishes; for (let i = 0; i < F.length; i++) for (let j = 0; j < i; j++) { const a = F[i], b = F[j], dx = a.x - b.x, dy = a.y - b.y, r = (a.size + b.size) * 0.95; if (Math.abs(dx) > r || Math.abs(dy) > r || a.hunt?.q === b || b.hunt?.q === a || a.hab?.q === b || b.hab?.q === a || a.hab?.on || b.hab?.on) continue; const dz = (a.z - b.z) || 0.01, d = Math.hypot(dx, dy, dz) || 0.01; if (d > r) continue; const k = (1 - d / r) * 2.4 * dt; for (const [f, s] of [[a, 1], [b, -1]]) if (f.act === 'swim') { f.vy += s * dy / d * k * 0.8; f.vz += s * dz / d * k * 1.6; } }
  }
  act(f, name) { f.act = name; f.meal = null; f.mix.play(CLIPS[name], name === 'eat' ? 0.10 : 0.2, true); if (!this.heard(f)) return; if (name === 'happy') { this.h.sound.happy(f); this.h.fx.sparkle(f); } if (name === 'refuse') this.h.sound.refuse(f); }
  /** Chạm vào chỗ nước trống: bọt nổi lên, cá rảnh ở gần tò mò bơi lại xem. */
  poke(x, y) { const { h } = this; h.fx.burst([x, y, 0.3], 10, 0.1); h.sound.plop({ x, y }); for (const f of this.fishes) if (f.act === 'swim' && !f.hunt && !f.danger && !f.hab && !f.meal && !(f.hidden > 0) && Math.hypot(f.x - x, f.y - y) < 3 + 2 * f.size) { f.tx = x + rnd(-0.5, 0.5); f.ty = y + rnd(-0.3, 0.3); } }
  /** Đàn cá cơm: sắp đói thì cả đàn lọc phù du tới khi no. */
  school(s, dt, scares) {
    const { h } = this, r = this.rec(s.id); if (!r) return; const S = SPECIES.anchovy; if (s.meal) { r.food = Math.min(100, r.food + S.feed.gain * dt); if (isFull(r)) s.meal = false; else if (s.seen && Math.random() < 2.5 * dt) h.fx.crumbs([s.x + rnd(-0.6, 0.6), s.y + rnd(-0.3, 0.3), s.z], 1); } else if (r.food < S.hungry - 2) s.meal = true;
    if (s.shield > 0) { s.shield -= dt; if (s.shield <= 0 && s.seen) { h.sound.pop(s); h.fx.burst([s.x, s.y, s.z], 24, 0.9); } } if (!s.seen) s.resize(this.shown(r)); s.step(dt, scares);
  }

  // ------------------------------------------------------------ trứng
  eggs(dt) {
    const { h } = this, s = h.state(), now = h.now(); if (!s.eggs.length) { if (this.nests.size) this.nests.clear(); return; }
    for (const e of s.eggs) { let n = this.nests.get(e.id); if (!n) this.nests.set(e.id, n = { x: e.x, y: ground(e.x, 0.1) + 0.12, z: 0.1, vy: 0, spin: rnd(0, 6) }); const g = ground(n.x, n.z) + (e.n > 1 || SPECIES[e.sp].school ? 0.05 : 0.10); if (n.y > g) { n.vy += (-0.5 - n.vy) * ease(dt, 2); n.y = Math.max(g, n.y + n.vy * dt); n.spin += dt; } n.left = e.at - now; n.many = SPECIES[e.sp].school ? e.n : 0; }
    for (const [e, r] of hatch(s, now)) {
      const n = this.nests.get(e.id); this.nests.delete(e.id); this.log.hatched++; const S = SPECIES[r.sp]; h.fx.burst([n.x, n.y + 0.1, n.z], 10, 0.2);
      if (S.school) { let o = this.schools.find((q) => q.id === r.id); if (!o) { o = new School(r, true); this.schools.push(o); } o.add(Math.max(1, Math.round(e.n * h.part)), n.x, n.y + 0.15, 0.6); }
      else { const f = this.spawn(r); Object.assign(f, { x: n.x, y: n.y + 0.1, z: n.z, vy: 0.5 }); this.fishes.push(f); this.act(f, 'happy'); }
      if (h.sees(n.x, n.y, n.z, 0.5)) { h.sound.hatch(n); h.say(S.school ? `Ổ trứng nở, thêm ${e.n} cá cơm con` : `Trứng nở rồi: ${r.name} chào đời`); } h.acted(); h.changed();
    }
  }
  step(dt, pointer) {
    this.clock += dt; if ((this.next -= dt) < 0) { this.next = rnd(...RULES.visit); this.visit(); }
    this.spread(dt); for (const f of [...this.fishes]) this.fish(f, dt); this.eggs(dt); const scares = this.fishes.map((f) => ({ x: f.x, y: f.y, z: f.z, r: f.sp.calm ? 0.12 + 0.45 * f.size : f.hunt?.mode === 'rush' ? 0.9 + 1.5 * Math.min(f.size, 0.9) : 0.45 + 1.5 * Math.min(f.size, 0.7) })); if (pointer) scares.push(pointer); for (const s of this.schools) this.school(s, dt, scares);
  }
}
