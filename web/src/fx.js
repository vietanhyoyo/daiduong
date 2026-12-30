// Hạt trong nước: bọt khí, vụn thức ăn, lấp lánh, phù du.
import { EDGE, ground } from './world.js';
import { clamp, ease, rnd } from './util.js';
export class Fx {
  constructor() {
    this.parts = []; this.clock = 0; this.vents = Array.from({ length: 28 }, (_, i) => ({ x: -EDGE + 3 + i * 3.9 + rnd(-1, 1), z: rnd(-2.6, -0.5), next: rnd(0, 2) }));
    this.motes = Array.from({ length: 150 }, () => [Math.random(), Math.random(), rnd(-5, 1.6), rnd(0.006, 0.014), rnd(0, 6.28)]);
  }
  bubble(x, y, z, r) { if (this.parts.length < 380) this.parts.push({ k: 0, x, y, z, r, vy: 0.45 + r * 9, w: rnd(0, 6), a: 1, age: 0 }); }
  /** Một chùm bong bóng tung ra (ợ, vỡ bong bóng, trứng nở). */
  burst(q, n, d = 0.15) { for (let i = 0; i < n; i++) this.bubble(q[0] + rnd(-d, d), q[1] + rnd(-d, d), q[2] + rnd(-d, d) * 0.5, rnd(0.014, 0.05)); }
  /** Miệng phun dưới vực: khói đen cuộn lên và bọt khí nhỏ. */
  smoke(v, dt) { if (this.parts.length < 380 && Math.random() < dt * 9) this.parts.push({ k: 6, x: v.x + rnd(-0.05, 0.05), y: v.y, z: v.z + rnd(-0.05, 0.05), r: rnd(0.09, 0.14) * v.s, vy: rnd(0.75, 1.0), vx: rnd(-0.06, 0.1), a: 0, age: 0, g: rnd(0.05, 0.13), life: rnd(3.4, 5.2) }); if (Math.random() < dt * 1.6) this.bubble(v.x, v.y, v.z + 0.1, rnd(0.01, 0.03)); }
  /** Cát bụi tung lên khi đồ vật chạm đáy. */
  dust(x, y, z, w) { for (let i = 0; i < 9; i++) { const a = rnd(0, 6.28); this.parts.push({ k: 6, x: x + Math.cos(a) * w * 0.4, y: y + 0.03, z: z + 0.15 + Math.sin(a) * w * 0.3, r: rnd(0.07, 0.12), vy: rnd(0.10, 0.28), vx: Math.cos(a) * 0.35, a: 0, age: 0, g: rnd(0.55, 0.72), life: rnd(0.9, 1.6) }); } }
  /** Bạch tuộc phun mực: một đám mây đen loang ra rồi tan. */
  ink(x, y, z, s) { for (let i = 0; i < 22; i++) { const a = rnd(0, 6.28), d = rnd(0, 0.62) * s; this.parts.push({ k: 6, x: x + Math.cos(a) * d, y: y + Math.sin(a) * d, z: z + 0.2 + rnd(-0.1, 0.25), r: rnd(0.07, 0.24) * (0.5 + s), vy: rnd(-0.10, 0.20), vx: Math.cos(a) * rnd(0.05, 0.6), a: 0, age: 0, g: rnd(0.03, 0.09), o: rnd(0.12, 0.36), life: rnd(2.2, 5) }); } }
  crumbs(q, n) { for (let i = 0; i < n; i++) this.parts.push({ k: 1, x: q[0], y: q[1], z: q[2] + 0.05, r: rnd(0.004, 0.012), vx: rnd(-0.35, 0.35), vy: rnd(-0.1, 0.35), w: 0, a: 1, age: 0 }); if (Math.random() < 0.7) this.bubble(q[0], q[1], q[2], rnd(0.012, 0.022)); }
  sparkle(f, n = 12) { for (let i = 0; i < n; i++) { const a = rnd(0, 6.28), d = rnd(0.8, 1.5) * f.size; this.parts.push({ k: 2, x: f.x + Math.cos(a) * d, y: f.y + Math.sin(a) * d, z: f.z + 0.7, r: rnd(0.05, 0.10), vx: Math.cos(a) * 0.12, vy: 0.1 + Math.sin(a) * 0.1, a: 0, age: -rnd(0.4, 1.1), life: 1.1 }); } }
  update(dt, R) {
    const P = this.parts; this.clock += dt; for (const v of this.vents) { v.next -= dt; if (v.next < 0) { v.next = Math.random() < 0.55 ? rnd(0.12, 0.3) : rnd(0.8, 2.4); const y = ground(v.x, v.z); if (R.sees(v.x, y, v.z, 4)) this.bubble(v.x + rnd(-0.03, 0.03), y + 0.02, v.z, rnd(0.018, 0.062)); } }
    for (let i = P.length - 1; i >= 0; i--) {
      const p = P[i]; p.age += dt; let dead = false;
      if (p.k === 0) { p.y += p.vy * dt; p.x += Math.sin(p.age * 4 + p.w) * 0.09 * dt; p.a = clamp((-0.05 - p.y) * 5, 0, 1); p.s = p.r * Math.min(1, p.age * 5) * (1 + 0.04 * p.age); dead = p.a <= 0 || p.age > 30 || (p.age > 3 && !R.sees(p.x, p.y, p.z, 3)); }
      else if (p.k === 1) { p.vx *= 1 - 2.5 * dt; p.vy += (-0.28 - p.vy) * ease(dt, 2.5); p.x += p.vx * dt; p.y += p.vy * dt; p.a = 1 - p.age / 1.6; p.s = p.r; dead = p.a <= 0; }
      else if (p.k === 6) { const k = p.age / p.life; p.vy *= 1 - 0.28 * dt; p.y += p.vy * dt; p.x += (p.vx + 0.10 * Math.sin(p.age * 1.7 + p.g * 90)) * dt; p.s = p.r * (1 + 4.2 * k); p.a = (p.o || (p.g < 0.3 ? 0.34 : 0.5)) * Math.min(1, p.age * 4) * (1 - k) ** 1.3; dead = k >= 1; }
      else if (p.age >= 0) { p.x += p.vx * dt; p.y += p.vy * dt; p.a = Math.sin(Math.PI * Math.min(1, p.age / p.life)); p.s = p.r; dead = p.age > p.life; } else p.a = 0;
      if (dead) P.splice(i, 1);
    }
  }
  /** Ghi các hạt vào mảng điểm cho bộ vẽ: x, y, z, cỡ, độ rõ, 0, 0, loại. */
  draw(out, v) {
    const t = this.clock, bw = v.w * 1.8, bh = v.h * 1.8, wrap = (a, b) => ((a % b) + b) % b;
    for (const m of this.motes) { const x = v.cx - bw / 2 + wrap(m[0] * bw + t * 0.06 + 0.2 * Math.sin(t * 0.3 + m[4]) - v.cx, bw), y = v.cy - bh / 2 + wrap(m[1] * bh - t * 0.035 - v.cy, bh); if (y < -0.1) out.push(x, y, m[2], m[3] * v.h / 4.4, 0.16 + 0.34 * clamp(-y / 24, 0, 1) + 0.06 * Math.sin(t + m[4]), 0, 0, 3); }
    for (const p of this.parts) if (p.a > 0) out.push(p.x, p.y, p.z, p.s || p.r, p.a, p.g || 0, 0, p.k);
  }
}
