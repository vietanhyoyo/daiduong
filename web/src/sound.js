import { clamp, rnd } from './util.js';

/* Toàn bộ âm thanh tự dựng, không cần file. Không có nốt nhạc nào: mỗi tiếng ghép từ những thứ có thật dưới nước.
   Bong bóng kêu ở tần số Minnaert (bong bóng càng to tiếng càng trầm, tắt càng chậm), dòng nước là tiếng ồn chạy qua bộ lọc trôi,
   cát và vỏ giòn là hàng chục hạt va nhau, vật nặng là vài kiểu rung tắt nhanh. Rạn san hô thật lách tách suốt ngày vì tôm gõ mõ: đó là nền của vùng rạn. */
const RATE = 32000, TURN = 2 * Math.PI, any = (l) => l[Math.floor(Math.random() * l.length)], logr = (a, b) => a * (b / a) ** Math.random();

/** Tờ nháp một tiếng: mỗi hàm cộng thêm một lớp vào mảng mẫu d. */
export class Take {
  constructor(sec) { this.d = new Float32Array(Math.ceil(sec * RATE)); }
  /** Một bong bóng: t giây, f héc, to nhỏ a. rise: cao độ nhích lên bao nhiêu khi nó trồi. */
  drop(t, f, a, rise = 0.08) {
    const d = this.d, damp = 0.0433 * f + 0.00139 * f ** 1.5, n0 = Math.floor(t * RATE), n = Math.min(d.length - n0, Math.ceil(7 / damp * RATE)); let p = 0;
    for (let i = 0; i < n; i++) { const s = i / RATE; p += f * (1 + rise * damp * s) / RATE; d[n0 + i] += a * Math.min(1, s * f * 0.8) * Math.exp(-damp * s) * Math.sin(TURN * p); } return this;
  }
  /** n bong bóng rải từ t0 tới t1, cao dần từ f0 tới f1 (mỗi con lệch ngẫu nhiên), thưa dần về cuối nếu fade. */
  stream(t0, t1, n, f0, f1, a, fade = 1) { for (let i = 0; i < n; i++) { const q = fade ? Math.random() ** 1.6 : (i + Math.random()) / n, f = f0 * (f1 / f0) ** q * rnd(0.72, 1.38); this.drop(t0 + (t1 - t0) * q, f, a * rnd(0.35, 1) * (1 - 0.55 * q * fade) * Math.min(1, (600 / f) ** 0.3)); } return this; }
  /** Dòng nước: ồn lọc dải trôi từ f0 tới f1. k: độ hẹp. up: phần thời gian dành cho lúc to dần. */
  flow(t, sec, f0, f1, k, a, up = 0.4) {
    const d = this.d, n0 = Math.floor(t * RATE), n = Math.min(d.length - n0, Math.floor(sec * RATE)); let u = 0, v = 0, g = 0, h = 0, w = 0, x = 0;
    for (let i = 0; i < n; i++) {
      const q = i / n; if (i % 24 === 0) { g = Math.tan(Math.PI * Math.min(0.45, f0 * (f1 / f0) ** q * (1 + 0.18 * Math.sin(q * 9 + f0)) / RATE)); h = 1 / (1 + g * (g + 1 / k)); x = rnd(0.75, 1.25); } w += (x - w) * 0.004;
      const s = Math.random() * 2 - 1, c = s - v, b = h * (u + g * c), l = v + g * b; u = 2 * b - u; v = 2 * l - v; d[n0 + i] += a * w * (b / k) * (q < up ? Math.sin(Math.PI / 2 * q / up) ** 2 : Math.cos(Math.PI / 2 * (q - up) / (1 - up)) ** 2) * 2.2;
    } return this;
  }
  /** n hạt nhỏ va nhau (cát, vỏ giòn, rêu): mỗi hạt vang vài phần nghìn giây. */
  grit(t, sec, n, f0, f1, a, fade = 1) { const d = this.d; for (let i = 0; i < n; i++) { const q = Math.random(), f = logr(f0, f1), s0 = Math.floor((t + sec * q) * RATE), k = f * rnd(0.10, 0.28), b = a * rnd(0.15, 1) ** 2 * (1 - 0.85 * q * fade), ph = rnd(0, TURN), m = Math.min(d.length - s0, Math.floor(6 / k * RATE)); for (let j = 0; j < m; j++) { const s = j / RATE; d[s0 + j] += b * Math.exp(-k * s) * Math.min(1, j / 5) * Math.sin(ph + TURN * f * s) * (0.55 + 0.9 * Math.random()); } } return this; }
  /** Vật rắn bị gõ: modes là các bộ [tần số, giây tắt, to nhỏ]. */
  knock(t, modes, a = 1) { const d = this.d, n0 = Math.floor(t * RATE); for (const [f, s, k] of modes) { const g = f * rnd(0.97, 1.03), n = Math.min(d.length - n0, Math.floor(6 * s * RATE)); for (let i = 0; i < n; i++) d[n0 + i] += a * k * Math.min(1, i / (0.0012 * RATE)) * Math.exp(-i / (s * RATE)) * Math.sin(TURN * g * i / RATE); } return this; }
  /** Tiếng gừ của cá: bong bóng hơi trong bụng co bóp nhanh. */
  grunt(t, sec, f, a) { for (let s = 0; s < sec; s += rnd(0.88, 1.12) / f) { const e = Math.sin(Math.PI * s / sec) * a; this.knock(t + s, [[f * 2.7, 0.010, 1], [f * 4.3, 0.006, 0.5]], e); } return this; }
  /** Cân cho đỉnh cao nhất bằng 0,9, bỏ phần lệch, vuốt đuôi cho khỏi lạch cạch. */
  done() { const d = this.d; let m = 1e-6, lp = 0; for (let i = 0; i < d.length; i++) { lp += (d[i] - lp) * 0.004; d[i] -= lp; m = Math.max(m, Math.abs(d[i])); } const e = Math.min(d.length, 0.02 * RATE); for (let i = 0; i < d.length; i++) d[i] *= 0.9 / m * Math.min(1, (d.length - i) / e); return d; }
}
const take = (sec) => new Take(sec);
/** Công thức từng tiếng: [to nhỏ, số bản khác nhau, cách nhau ít nhất mấy giây, độ vang, hàm dựng]. */
export const RECIPES = {
  plop: [0.30, 4, 0.05, 0.10, () => take(0.6).flow(0, 0.11, 700, 1700, 0.8, 0.25, 0.2).drop(0.015, rnd(330, 440), 0.9, 0.14).drop(rnd(0.09, 0.13), rnd(640, 860), 0.35).drop(rnd(0.17, 0.24), rnd(900, 1400), 0.2)],
  splash: [0.46, 3, 0.10, 0.22, () => take(1.7).flow(0, 0.60, 2300, 800, 0.5, 0.75, 0.04).flow(0.08, 1.2, 620, 330, 0.6, 0.35, 0.2).drop(0.05, rnd(115, 145), 0.9, 0.16).drop(0.12, rnd(190, 240), 0.6, 0.14).stream(0.06, 1.4, 42, 420, 1500, 0.30)],
  bite: [0.40, 5, 0.08, 0.10, () => take(0.42).grit(0, 0.055, 16, 800, 2900, 0.7, 0).grit(0.07, 0.05, 7, 700, 2200, 0.35).knock(0, [[138, 0.030, 0.9], [305, 0.018, 0.5]]).flow(0, 0.16, 1300, 480, 0.8, 0.45, 0.1).stream(0.10, 0.30, 4, 500, 1100, 0.22)],
  chew: [0.20, 6, 0.10, 0.06, () => take(0.34).grit(0, 0.06, 9, 600, 2000, 0.6, 0).knock(0, [[176, 0.020, 0.45]]).grit(0.13, 0.06, 7, 600, 1900, 0.45, 0).flow(0.02, 0.24, 700, 480, 0.8, 0.22, 0.4)],
  flick: [0.22, 4, 0.10, 0.10, () => take(0.40).flow(0, 0.20, 420, 1250, 0.9, 0.7, 0.3).flow(0.12, 0.20, 900, 380, 0.9, 0.35, 0.3).stream(0.08, 0.30, 4, 900, 1700, 0.16)],
  happy: [0.26, 4, 0.25, 0.14, () => { const w = take(1.1); [0, 0.17, 0.34].forEach((t, i) => w.flow(t, 0.17, 380 + 60 * i, 780 + 90 * i, 0.9, 0.5 - 0.1 * i, 0.4)); return w.stream(0.05, 0.95, 20, 480, 1750, 0.42, 0); }],
  refuse: [0.24, 3, 0.25, 0.10, () => take(0.62).grunt(0, 0.15, rnd(66, 76), 0.8).grunt(0.23, 0.20, rnd(56, 64), 0.7).flow(0.30, 0.26, 700, 300, 0.8, 0.35, 0.3)],
  hungry: [0.30, 4, 0.60, 0.05, () => { const w = take(1.25).flow(0, 1.1, 190, 300, 1.2, 0.45, 0.5); for (let t = 0; t < 1.0; t += rnd(0.045, 0.13)) w.drop(t, logr(135, 340), rnd(0.35, 0.8) * Math.sin(Math.PI * (0.12 + 0.8 * t)), rnd(-0.06, 0.16)); return w; }],
  grow: [0.34, 2, 0.50, 0.25, () => take(1.9).flow(0, 1.7, 260, 1100, 0.6, 0.45, 0.6).stream(0, 1.6, 46, 300, 2100, 0.42, 0)],
  gulp: [0.46, 5, 0.08, 0.12, () => take(0.95).flow(0, 0.19, 330, 1350, 1.0, 0.6, 0.75).drop(0.16, rnd(150, 185), 1, 0.26).drop(0.21, rnd(225, 270), 0.55, 0.2).stream(0.30, 0.80, 7, 480, 1150, 0.24)],
  burp: [0.26, 4, 0.40, 0.12, () => { const w = take(1.1); let t = 0; for (let i = 0; i < 12; i++) { w.drop(t, rnd(150, 260) * (1 + 0.05 * i), 0.8 * (1 - i / 16), 0.12); t += rnd(0.020, 0.038); } return w.stream(0.34, 0.95, 8, 480, 1000, 0.26); }],
  spit: [0.42, 3, 0.10, 0.14, () => take(0.95).flow(0, 0.30, 520, 1500, 0.7, 0.9, 0.2).flow(0.10, 0.5, 240, 150, 1.0, 0.5, 0.3).drop(0.03, 210, 0.7, 0.2).stream(0.08, 0.75, 16, 420, 1300, 0.28)],
  dash: [0.34, 5, 0.18, 0.14, () => take(1.0).flow(0, 0.42, 150, 560, 0.9, 0.9, 0.5).flow(0.26, 0.62, 520, 170, 0.8, 0.6, 0.2).flow(0, 0.6, 72, 120, 1.4, 0.8, 0.3).stream(0.15, 0.8, 7, 600, 1300, 0.12)],
  rustle: [0.17, 5, 0.18, 0.06, () => take(0.60).grit(0, 0.46, 80, 1300, 4600, 0.42).flow(0, 0.50, 2100, 1200, 0.6, 0.26, 0.2)],
  danger: [0.50, 2, 1.00, 0.16, () => { const w = take(1.7).flow(0, 1.5, 170, 300, 1.0, 0.34, 0.6); for (const [t, a] of [[0, 0.8], [0.86, 1]]) w.knock(t, [[98, 0.075, 1], [174, 0.050, 0.8], [292, 0.024, 0.4]], a).knock(t + 0.23, [[112, 0.055, 0.8], [204, 0.036, 0.6]], 0.75 * a); return w; }],
  wrap: [0.38, 3, 0.10, 0.18, () => take(1.1).flow(0, 0.55, 300, 820, 0.8, 0.35, 0.6).drop(0.02, rnd(140, 165), 1, 0.30).drop(0.09, rnd(230, 270), 0.6, 0.26).stream(0.10, 0.85, 14, 560, 1500, 0.24)],
  pop: [0.26, 5, 0.05, 0.10, () => take(0.42).grit(0, 0.008, 5, 1600, 3800, 0.8, 0).flow(0, 0.05, 2300, 1000, 0.8, 0.6, 0.1).stream(0.015, 0.30, 7, 650, 1700, 0.32)],
  hatch: [0.28, 3, 0.20, 0.16, () => { const w = take(1.1); for (let i = 0, t = 0; i < 5; i++, t += rnd(0.05, 0.12)) w.grit(t, 0.012, 4, 1000, 2400, 0.7, 0).drop(t + 0.01, rnd(420, 700), 0.3); return w.stream(0.30, 1.0, 16, 800, 2100, 0.34); }],
  thud: [0.50, 3, 0.08, 0.10, () => take(1.0).knock(0, [[67, 0.070, 1], [111, 0.050, 0.6], [188, 0.022, 0.3]]).flow(0, 0.55, 460, 230, 0.7, 0.5, 0.06).grit(0.02, 0.65, 100, 800, 2900, 0.26)],
  scrape: [0.12, 6, 0.10, 0.06, () => take(0.16).grit(0, 0.05, 9, 1500, 3700, 0.7, 0).flow(0, 0.08, 2500, 1600, 0.9, 0.35, 0.2)],
  sift: [0.11, 6, 0.10, 0.05, () => take(0.32).grit(0, 0.22, 34, 1300, 4200, 0.6).flow(0, 0.22, 1700, 1100, 0.6, 0.22, 0.3)],
  tear: [0.11, 5, 0.10, 0.05, () => take(0.26).flow(0, 0.12, 1100, 2300, 0.9, 0.5, 0.5).grit(0.03, 0.10, 14, 1100, 2900, 0.5)],
  sip: [0.11, 6, 0.10, 0.08, () => take(0.24).flow(0, 0.07, 520, 1200, 0.9, 0.4, 0.7).drop(0.045, rnd(560, 820), 0.7, 0.12)],
  arrive: [0.24, 4, 0.50, 0.24, () => take(1.9).flow(0, 0.85, 140, 380, 0.9, 0.8, 0.6).flow(0.70, 1.05, 360, 150, 0.8, 0.6, 0.3).stream(0.35, 1.6, 9, 520, 1250, 0.16)],
  ink: [0.42, 3, 0.10, 0.16, () => take(1.1).flow(0, 0.55, 820, 230, 0.6, 1, 0.07).flow(0, 0.7, 130, 78, 1.2, 0.7, 0.1).stream(0.05, 0.9, 18, 230, 720, 0.30)],
  breath: [0.30, 3, 0.40, 0.10, () => take(1.7).flow(0, 0.46, 1500, 820, 0.45, 0.9, 0.12).flow(0.60, 0.55, 780, 1500, 0.5, 0.42, 0.55).stream(0, 0.35, 9, 520, 1500, 0.30).stream(1.10, 1.6, 8, 420, 1000, 0.26)],
  tap: [0.20, 4, 0.03, 0.05, () => take(0.22).knock(0, [[415, 0.020, 1], [845, 0.012, 0.5], [1470, 0.006, 0.3], [2250, 0.003, 0.2]]).drop(0.02, rnd(520, 700), 0.16)],
  shell: [0.18, 3, 0.03, 0.08, () => take(0.26).knock(0, [[1180, 0.009, 1], [2050, 0.006, 0.6], [3150, 0.003, 0.4]]).knock(rnd(0.045, 0.06), [[980, 0.011, 0.6], [1760, 0.007, 0.4]]).knock(0, [[330, 0.014, 0.5]])],
  hull: [0.16, 3, 6.00, 0.60, () => take(2.2).knock(0, [[124, 0.28, 1], [229, 0.19, 0.6], [349, 0.12, 0.4], [545, 0.05, 0.2]]).knock(rnd(0.35, 0.6), [[117, 0.22, 0.5], [213, 0.15, 0.3]])],
  trail: [0.10, 6, 0.30, 0.20, () => take(1.6).stream(0, 1.4, 3 + Math.floor(rnd(0, 7)), 420, 1500, 0.5, 0)],
};
/** Ba lớp nền chạy vòng, mỗi lớp hai kênh. Đầu và cuối trộn chồng nên không nghe thấy chỗ nối. */
export const BEDS = {
  deep: (sec = 9) => bed(sec, () => { let a = 0, b = 0; return () => { a += (Math.random() * 2 - 1 - a) * 0.020; b += (a - b) * 0.045; return b * 9; }; }), // khối nước trầm đục
  wash: (sec = 12) => bed(sec, () => { let a = 0, b = 0, c = 0; const p = Math.random(); return (q) => { const w = Math.random() * 2 - 1; a += (w - a) * 0.22; b += (a - b) * 0.10; c += (b - c) * 0.030; const s = 0.5 - 0.5 * Math.cos(TURN * (2 * q + 0.12 * p)), z = 0.5 - 0.5 * Math.cos(TURN * (3 * q + p)); return (b - c) * 2.3 * (0.22 + 0.60 * s * s + 0.18 * z); }; }), // sóng xô trên mặt
  crackle: (sec = 11) => { const n = Math.floor(sec * RATE), L = new Float32Array(n), G = new Float32Array(n); for (let i = 0; i < sec * 40; i++) { const near = Math.random() ** 6, a = 0.05 + 0.85 * near, f = logr(1700, 6200) * (0.72 + 0.28 * near), k = f * rnd(0.22, 0.5), pan = rnd(0.1, 0.9), s0 = Math.floor(Math.random() * n), m = Math.floor(6 / k * RATE); for (let r = 0, t0 = s0, b = a; r < 3; r++, t0 += Math.floor(rnd(0.0015, 0.007) * RATE), b *= 0.38) for (let j = 0; j < m; j++) { const v = b * Math.exp(-k * j / RATE) * Math.min(1, j / 3) * Math.sin(TURN * f * j / RATE) * (0.5 + Math.random()); L[(t0 + j) % n] += v * (1 - pan); G[(t0 + j) % n] += v * pan; } } return [L, G]; }, // tôm gõ mõ lách tách khắp rạn
};
function bed(sec, voice) { const n = Math.floor(sec * RATE), x = Math.floor(0.8 * RATE); return [0, 1].map(() => { const f = voice(), d = new Float32Array(n), t = new Float32Array(x); for (let i = 0; i < RATE / 4; i++) f(0); for (let i = 0; i < n; i++) d[i] = f(i / n); for (let i = 0; i < x; i++) t[i] = f(i / n); for (let i = 0; i < x; i++) { const q = i / x; d[i] = d[i] * Math.sqrt(q) + t[i] * Math.sqrt(1 - q); } return d; }); }
/** Tiếng nền theo vùng (rạn, rừng rong, tàu đắm, vực sâu): [lách tách, sóng xô, khối nước trầm]. */
const MOODS = [[0.170, 1.00, 0.55], [0.070, 0.85, 0.75], [0.050, 0.70, 0.95], [0.008, 0.45, 1.25]];

export class Sound {
  constructor(on) { this.on = on; this.view = () => null; this.bank = {}; this.last = {}; this.beds = {}; }
  start() {
    if (this.ctx) { if (this.on && this.ctx.state !== 'running') this.ctx.resume(); return; }
    const A = window.AudioContext || window.webkitAudioContext; if (!A) return; const c = this.ctx = new A();
    this.out = c.createGain(); this.out.gain.value = this.on ? 0.9 : 0; const comp = c.createDynamicsCompressor(); comp.threshold.value = -16; comp.ratio.value = 5; comp.attack.value = 0.004; comp.release.value = 0.22; this.out.connect(comp).connect(c.destination);
    this.wet = c.createGain(); const v = c.createConvolver(), n = Math.floor(1.5 * c.sampleRate), ir = c.createBuffer(2, n, c.sampleRate); for (let k = 0; k < 2; k++) { const d = ir.getChannelData(k); let a = 0; for (let i = 0; i < n; i++) { const q = i / n; a += (Math.random() * 2 - 1 - a) * (0.45 - 0.36 * q); d[i] = a * (1 - q) ** 3.2 * Math.min(1, i / 300); } } v.buffer = ir; this.wet.connect(v).connect(this.out); // vọng của cả khối nước: tối và ngắn. Bộ vọng đòi đúng tần số mẫu của máy
    const jobs = [...Object.keys(BEDS).map((k) => () => this.lay(k)), ...Object.keys(RECIPES).map((k) => () => this.pick(k))], next = () => { const j = jobs.shift(); if (!j) return; j(); setTimeout(next, 30); }; setTimeout(next, 0); // dựng dần từng tiếng cho khỏi khựng hình
    this.nextBubble = c.currentTime + 2; this.nextHull = c.currentTime + 9; this.nextMood = 0;
  }
  set(on) { this.on = on; if (on) this.start(); if (this.ctx) this.out.gain.setTargetAtTime(on ? 0.9 : 0, this.ctx.currentTime, 0.05); }
  pause(p) { if (this.ctx) p ? this.ctx.suspend() : this.on && this.ctx.resume(); }
  buffer(ch) { const b = this.ctx.createBuffer(ch.length, ch[0].length, RATE); ch.forEach((d, i) => b.getChannelData(i).set(d)); return b; }
  lay(k) { const c = this.ctx, s = c.createBufferSource(), g = c.createGain(); s.buffer = this.buffer(BEDS[k]()); s.loop = true; g.gain.value = 0; s.connect(g).connect(this.out); s.start(); this.beds[k] = g; this.nextMood = 0; }
  /** Lấy một bản của tiếng k. Lần đầu thì dựng, sau đó dùng lại, thỉnh thoảng thêm bản mới cho khỏi lặp y hệt. */
  pick(k) { const l = this.bank[k] ||= []; if (l.length < RECIPES[k][1] && (!l.length || Math.random() < 0.6)) { l.push(this.buffer([RECIPES[k][4]().done()])); return l[l.length - 1]; } return any(l); }
  /** Con ở (x, y) nghe từ khung nhìn: lệch trái hay phải, ngoài khung thì nhỏ và đục dần, kéo ra xa cũng nhỏ bớt. */
  spot(o) { const v = this.view(); if (!v || !o || !isFinite(o.x)) return { pan: 0, gain: 1, cut: 9000 }; const w = v.w / 2, h = v.h / 2, dx = (o.x - v.cx) / w, dy = ((o.y ?? v.cy) - v.cy) / h, out = Math.hypot(Math.max(0, Math.abs(dx) - 1), Math.max(0, Math.abs(dy) - 1)); return { pan: clamp(dx * 0.65, -0.85, 0.85), gain: clamp(5.2 / v.h, 0.45, 1.25) ** 0.7 / (1 + 2.4 * out * out), cut: clamp(9000 * clamp(5.2 / v.h, 0.5, 1.2) / (1 + 2.5 * out), 700, 10000) }; }
  /** Phát tiếng k ở chỗ con o. Con to thì tiếng trầm và dài hơn. */
  play(k, o, vol = 1, at = 0) {
    if (!this.ctx || !this.on || this.ctx.state === 'closed') return; const c = this.ctx, [loud, , gap, wet] = RECIPES[k], t = c.currentTime + at; if (t - (this.last[k] ?? -9) < gap) return; const p = this.spot(o), g = loud * vol * p.gain; if (g < 0.004) return; this.last[k] = t;
    const s = c.createBufferSource(), f = c.createBiquadFilter(), a = c.createGain(), e = c.createGain(); s.buffer = this.pick(k); s.playbackRate.value = rnd(0.94, 1.06) * clamp((0.55 / (o?.size || 0.55)) ** 0.32, 0.66, 1.45); f.type = 'lowpass'; f.frequency.value = p.cut; f.Q.value = 0.4; a.gain.value = g; e.gain.value = wet; let last = a; s.connect(f).connect(a);
    if (c.createStereoPanner) { last = c.createStereoPanner(); last.pan.value = p.pan; a.connect(last); } last.connect(this.out); last.connect(e).connect(this.wet); s.onended = () => { last.disconnect(); e.disconnect(); }; s.start(t);
  }
  /** Gọi mỗi bước: đổi tiếng nền theo vùng và độ sâu, lâu lâu có chuỗi bong bóng trồi lên, xác tàu gõ khẽ. */
  ambient() {
    const c = this.ctx, v = this.view(); if (!c || !this.on || !v) return; const t = c.currentTime; if (t >= this.nextMood) {
      this.nextMood = t + 0.25; const q = [-25, 0, 28].map((x) => clamp((v.cx - x) / 6 + 0.5, 0, 1)), m = [0, 1, 2].map((i) => { let r = MOODS[0][i]; q.forEach((k, j) => { r += (MOODS[j + 1][i] - r) * k; }); return r; }), top = clamp(1 + (v.cy + v.h * 0.2) / 7, 0.10, 1), near = clamp(5.2 / v.h, 0.5, 1.2);
      for (const [k, g] of [['crackle', m[0] * (0.6 + 0.4 * near)], ['wash', 0.095 * m[1] * top], ['deep', 0.034 * m[2] * (1.12 - 0.3 * top)]]) this.beds[k]?.gain.setTargetAtTime(g, t, 0.9); this.zone = q.filter((k) => k > 0.5).length;
    }
    if (t >= this.nextBubble) { this.nextBubble = t + rnd(3.5, 9); this.play('trail', { x: v.cx + rnd(-0.6, 0.6) * v.w, y: v.cy, size: rnd(0.35, 0.9) }, rnd(0.5, 1)); }
    if (this.zone === 2 && t >= this.nextHull) { this.nextHull = t + rnd(16, 38); this.play('hull', { x: 14, y: v.cy }, rnd(0.6, 1)); }
  }
  plop(o) { this.play('plop', o); }
  splash(o) { this.play('splash', o, clamp(0.45 + 0.6 * (o?.size || 0.6), 0.5, 1.3)); }
  bite(o) { this.play('bite', o); }
  chew(o) { this.play('chew', o); }
  flick(o) { this.play('flick', o); }
  happy(o) { this.play('happy', o); }
  refuse(o) { this.play('refuse', o); }
  hungry(o) { this.play('hungry', o); }
  grow(o) { this.play('grow', o); }
  gulp(o) { this.play('bite', o, 0.7); this.play('gulp', o, 1, 0.07); }
  burp(o) { this.play('burp', o); }
  spit(o) { this.play('spit', o); }
  /** Con nhỏ quẫy đuôi một cái, con lớn cuốn cả dòng nước. */
  dash(o) { (o?.size || 0.6) < 0.4 ? this.play('flick', o) : this.play('dash', o); }
  rustle(o) { this.play('rustle', o); }
  danger(o) { this.play('danger', o ? { x: o.x, y: o.y } : null); }
  wrap(o) { this.play('wrap', o); }
  pop(o) { this.play('pop', o); }
  hatch(o) { this.play('hatch', o); }
  thud(o) { this.play('thud', o); }
  /** Một miếng gặm nhỏ: cạo đá, sàng cát, giật lá hay hớp nước tuỳ chỗ kiếm ăn. */
  nip(o) { this.play({ rock: 'scrape', sand: 'sift', leaf: 'tear' }[o?.sp?.feed?.on] || 'sip', o); }
  /** Khách ghé biển: một dòng nước lướt qua. */
  arrive(o) { this.play('arrive', o); }
  ink(o) { this.play('ink', o); }
  breath(o) { this.play('breath', o); }
  tap(k) { this.play(k === 'shell' ? 'shell' : 'tap', null); }
}
