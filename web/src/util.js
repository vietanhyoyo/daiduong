export const $ = (s) => document.querySelector(s), rnd = (a, b) => a + Math.random() * (b - a), clamp = (x, a, b) => Math.min(b, Math.max(a, x)), ease = (dt, k) => 1 - Math.exp(-dt * k);
export const curve = (x, p) => { let i = 1; while (i < p.length - 1 && x > p[i][0]) i++; const [a, u] = p[i - 1], [b, v] = p[i]; return u + (v - u) * clamp((x - a) / (b - a), 0, 1); };
export const seeded = (s) => () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
export const mul = (a, b) => { const o = new Float32Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3]; return o; };
/** Như mat nhưng kéo giãn riêng từng trục. */
export const mats = (x, y, z, sx, sy, sz, yaw = 0, pitch = 0, roll = 0) => { const m = mat(x, y, z, 1, yaw, pitch, roll); for (let i = 0; i < 3; i++) { m[i] *= sx; m[4 + i] *= sy; m[8 + i] *= sz; } return m; };
/** Ry(-yaw) * Rz(pitch) * Rx(roll), mũi cá hướng +X. */
export const mat = (x, y, z, s, yaw = 0, pitch = 0, roll = 0) => {
  const cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch), cr = Math.cos(roll), sr = Math.sin(roll);
  const R = [cp, -sp * cr, sp * sr, sp, cp * cr, -cp * sr, 0, sr, cr], r = (c) => [cy * R[c] - sy * R[6 + c], R[3 + c], sy * R[c] + cy * R[6 + c]];
  const a = r(0), b = r(1), c = r(2); return new Float32Array([...a.map((v) => v * s), 0, ...b.map((v) => v * s), 0, ...c.map((v) => v * s), 0, x, y, z, 1]);
};
