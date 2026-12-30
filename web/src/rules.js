// Luật chơi, theo PLAN.md. Không đụng tới hình ảnh nên kiểm tra riêng được.
export const HOUR = 3600e3;
export const RULES = { drainPerHour: 8, watch: { perMinute: 3, downTo: 20, gap: 15e3 }, nibble: 0.5, greed: [-1, 14], visit: [28, 46], room: 6, guests: 2, maxFish: 46, maxAnchovy: 240, schoolMax: 120, schoolMin: 10, bigger: 1.5, hatch: 1.5 * 60e3, maxPets: 3, maxDecor: 60, stages: [[0, 'Còn nhỏ'], [15, 'Đang lớn'], [60, 'Trưởng thành']] };
/**
 * Mỗi loài đói no một kiểu, không ai phải cho ăn. drain: đói nhanh gấp mấy lần cá nóc. hungry: dưới mức này là đói. full: từ mức này là no, thôi kiếm ăn.
 * feed: tự kiếm ăn ở đâu (rock: rỉa rêu trên đá và san hô, leaf: gặm rong, sand: bới cát, water: đớp phù du, drift: lọc phù du khi trôi), mỗi miếng no thêm bao nhiêu.
 * hunts: ăn thịt được loài nào, mỗi con no thêm bao nhiêu (0 = cắn thử rồi nhả ra). sight: tầm săn, mồi lọt vào là bị rượt. start: mới xuống biển còn bao nhiêu điểm nữa là đói.
 * graze: lúc đóng game không đói quá mức này. most: khách tự ghé chỉ tới khi loài đó còn ít hơn ngần này con.
 * short: tên ngắn trên biển gỗ. wish: con mồi hiện trong bong bóng khi kẻ săn đói.
 * way: cách di chuyển riêng (drift: sứa, perch: cá ngựa, low: sống sát đáy, deep: chỉ ở vực sâu, air: phải ngoi lên thở, groom: rỉa rêu cho rùa, floor: đi lại trên nền cát).
 * crawl: chân luôn chạm đất, không bơi (cua, sao biển). side: đi ngang, mặt hướng ra người xem. stride: một giây ở nhịp thường chân bước được bao xa so với cỡ. bury: vùi mình sâu bao nhiêu so với cỡ.
 * size: cỡ khi mới nở tới khi trưởng thành. Tính từ chiều dài thật ngoài biển (cm ghi ở LONG), nén lại theo luỹ thừa 0,62 cho cá mập còn lọt màn hình; Mít làm mốc.
 * tall: nửa bề cao so với cỡ. rise: bơi cao tới đâu trên đáy. bite: miệng nằm ở đâu so với tâm thân. upright: thân dựng đứng, chỉ nghiêng chừng này khi lên xuống.
 */
/** Chiều dài thật khi trưởng thành, tính bằng cm: để so tỉ lệ giữa các loài, và để bài kiểm tra canh thứ tự lớn bé. */
export const LONG = { anchovy: 10, clown: 10, seahorse: 15, prawn: 18, tang: 22, seastar: 25, crab: 32, squid: 34, lantern: 45, jelly: 45, puffer: 50, grouper: 58, octopus: 66, ray: 78, turtle: 110, hammer: 380, shark: 450 };
const from = (a, b) => (g) => a + (b - a) * Math.min(1, g / 60);
export const SPECIES = {
  puffer: { label: 'Cá nóc mít', short: 'Cá nóc', note: 'Rỉa ốc trên đá, bị cắn thì phồng gai', feed: { on: 'rock', gain: 6 }, drain: 1, hungry: 30, full: 95, graze: 26, most: 3, size: (g) => 0.36 + 0.20 * Math.min(1, g / 60) + 0.05 * Math.min(1, Math.max(0, g - 60) / 140) },
  clown: { label: 'Cá hề', short: 'Cá hề', note: 'Đớp phù du, trốn vào hải quỳ', feed: { on: 'water', gain: 7 }, drain: 1.6, hungry: 40, full: 88, graze: 34, most: 8, small: true, size: from(0.14, 0.215) },
  grouper: { label: 'Cá mú', short: 'Cá mú', wish: 'clown', note: 'Rình ở rạn, nuốt cá nhỏ, tôm, cua', hunts: { anchovy: 8, clown: 24, prawn: 20, crab: 28, tang: 28, seahorse: 20, squid: 28, octopus: 36 }, drain: 2, hungry: 50, full: 95, graze: 24, most: 4, start: 12, sight: 8.5, dash: { from: 4.4, v: 3.0, time: 5, creep: 1.2, jaw: 0.27, rest: [4, 8] }, size: from(0.42, 0.65) },
  shark: { label: 'Cá mập trắng', short: 'Cá mập', wish: 'grouper', note: 'Săn gần hết mọi loài nhỏ hơn', hunts: { anchovy: 5, clown: 10, tang: 14, jelly: 12, squid: 22, grouper: 36, ray: 34, octopus: 32, puffer: 0 }, drain: 1.8, hungry: 48, full: 95, graze: 20, most: 2, start: 12, sight: 14, wander: 18, reach: 1.8, heavy: 0.66, pace: 1.45, tall: 0.62, dash: { from: 7, v: 3.2, time: 5.5, creep: 1.4, jaw: 0.17, rest: [5, 9] }, size: from(0.98, 1.70) },
  hammer: { label: 'Cá mập đầu búa', short: 'Đầu búa', wish: 'ray', note: 'Rà sát cát tìm cá đuối, mực, cua', hunts: { anchovy: 5, prawn: 9, crab: 16, tang: 14, squid: 22, octopus: 30, grouper: 32, ray: 36, puffer: 0 }, drain: 1.8, hungry: 48, full: 95, graze: 20, most: 2, start: 12, sight: 13, wander: 18, reach: 1.8, heavy: 0.72, pace: 1.4, tall: 0.46, rise: 2.0, bite: [0.72, -0.12], dash: { from: 6, v: 3.1, time: 5.5, creep: 1.35, jaw: 0.18, rest: [5, 9] }, size: from(0.90, 1.55) },
  tang: { label: 'Cá đuôi gai xanh', short: 'Đuôi gai', note: 'Rỉa rêu trên đá và lưng rùa', feed: { on: 'rock', gain: 6 }, drain: 1.4, hungry: 38, full: 90, graze: 32, most: 7, small: true, fleet: 1.1, way: 'groom', tall: 0.8, size: from(0.21, 0.34) },
  seahorse: { label: 'Cá ngựa', short: 'Cá ngựa', note: 'Quấn đuôi vào rong, đổi màu', feed: { on: 'water', gain: 7 }, drain: 1.2, hungry: 35, full: 90, graze: 30, most: 5, small: true, fleet: 0.55, pace: 0.6, way: 'perch', tall: 0.92, rise: 2.2, bite: [0.46, 0.62], upright: 0.25, size: from(0.20, 0.31) },
  jelly: { label: 'Sứa tím', short: 'Sứa', wish: 'anchovy', note: 'Tua bắt cá cơm và tôm, tự phát sáng', feed: { on: 'drift', gain: 0.5 }, hunts: { anchovy: 10, prawn: 20 }, drain: 1.3, hungry: 42, full: 92, graze: 30, most: 5, start: 18, sight: 6, calm: true, shy: 0, pace: 0.62, way: 'drift', tall: 1.45, wide: 1.8, rise: 6, bite: [0, -0.32], upright: 0.30, dash: { from: 1.0, v: 0.95, time: 3.5, creep: 0.48, jaw: 0.42, rest: [12, 20] }, size: from(0.36, 0.60) },
  squid: { label: 'Mực lá', short: 'Mực', wish: 'prawn', note: 'Phóng tua bắt tôm cá, phun mực, bơi lùi', feed: { on: 'water', gain: 3 }, hunts: { anchovy: 8, prawn: 22, clown: 22 }, drain: 2, hungry: 48, full: 93, graze: 28, most: 5, start: 14, sight: 7, back: true, ink: true, fleet: 1.2, pace: 1.1, tall: 0.55, rise: 4.2, bite: [0.98, -0.03], dash: { from: 3, v: 2.9, time: 3, creep: 0.9, jaw: 0.34, rest: [5, 9] }, size: from(0.28, 0.46) },
  octopus: { label: 'Bạch tuộc', short: 'Bạch tuộc', wish: 'crab', note: 'Mê cua và tôm, phun mực, trốn vào bình', feed: { on: 'sand', gain: 3 }, hunts: { anchovy: 8, clown: 22, prawn: 20, crab: 32, seahorse: 18 }, drain: 1.9, hungry: 48, full: 93, graze: 26, most: 4, start: 14, sight: 7, back: true, ink: true, fleet: 1.15, way: 'low', tall: 0.72, rise: 1.5, bite: [0.55, -0.26], upright: 0.4, dash: { from: 3.2, v: 2.9, time: 3.6, creep: 0.95, jaw: 0.30, rest: [5, 9] }, size: from(0.42, 0.72) },
  ray: { label: 'Cá đuối chấm xanh', short: 'Cá đuối', wish: 'crab', note: 'Bới cát bắt tôm cua, vùi mình rình mồi', feed: { on: 'sand', gain: 3 }, hunts: { anchovy: 8, prawn: 20, crab: 28, clown: 20, seahorse: 18 }, drain: 1.8, hungry: 46, full: 93, graze: 26, most: 4, start: 14, sight: 6, way: 'low', tall: 0.40, wide: 2, rise: 1.4, bite: [0.62, -0.03], dash: { from: 3, v: 2.9, time: 3, creep: 0.9, jaw: 0.32, rest: [5, 9] }, size: from(0.46, 0.72) },
  turtle: { label: 'Rùa biển', short: 'Rùa biển', wish: 'jelly', note: 'Ăn sứa, mực, cua và rong, ngoi lên thở', feed: { on: 'leaf', gain: 5 }, hunts: { jelly: 32, squid: 20, crab: 18 }, drain: 1.2, hungry: 42, full: 92, graze: 26, most: 2, start: 18, sight: 11, wander: 15, reach: 1.6, heavy: 0.68, pace: 1.15, shy: 0, calm: true, way: 'air', tall: 0.50, wide: 1.6, rise: 5, dash: { from: 3.8, v: 2.0, time: 6, creep: 1.2, jaw: 0.20, rest: [8, 14] }, size: from(0.66, 1.16) },
  lantern: { label: 'Cá lồng đèn', short: 'Lồng đèn', wish: 'tang', note: 'Dưới vực sâu, dùng đèn dụ mồi', hunts: { anchovy: 10, prawn: 24, clown: 28, squid: 30, tang: 30, seahorse: 24 }, drain: 1.2, hungry: 44, full: 94, graze: 22, most: 3, start: 14, sight: 8, wander: 8, pace: 0.7, calm: true, shy: 0, way: 'deep', tall: 0.85, rise: 2.6, bite: [0.52, 0.12], dash: { from: 1.3, v: 3.4, time: 1.0, creep: 0.26, jaw: 0.34, rest: [8, 14] }, size: from(0.33, 0.52) },
  crab: { label: 'Cua đá', short: 'Cua', wish: 'prawn', note: 'Đi ngang, kẹp tôm, vùi mình dưới cát', feed: { on: 'sand', gain: 5 }, hunts: { prawn: 20 }, drain: 1.6, hungry: 42, full: 90, graze: 30, most: 6, start: 20, small: true, sight: 3, fleet: 0.62, pace: 0.55, way: 'floor', crawl: true, side: true, stride: 0.69, bury: 0.40, tall: 0.40, wide: 1.6, rise: 0, bite: [0, 0.10], dash: { from: 1.8, v: 1.5, time: 2.4, creep: 0.35, jaw: 0.42, rest: [6, 11] }, size: from(0.23, 0.38) },
  prawn: { label: 'Tôm sú', short: 'Tôm', note: 'Nhặt vụn trên cát, búng đuôi bỏ chạy', feed: { on: 'sand', gain: 7 }, drain: 1.6, hungry: 40, full: 88, graze: 34, most: 8, small: true, fleet: 1.0, pace: 0.6, back: true, way: 'floor', stride: 0.36, tall: 0.42, wide: 1.7, rise: 1.3, bite: [0.62, -0.20], size: from(0.16, 0.26) },
  seastar: { label: 'Sao biển', short: 'Sao biển', note: 'Bò rất chậm, nhặt vụn thức ăn trên cát', feed: { on: 'sand', gain: 4 }, drain: 0.6, hungry: 34, full: 90, graze: 30, most: 4, small: true, shy: 0, fleet: 0.06, pace: 0.10, way: 'floor', crawl: true, stride: 0, bury: 0.16, tall: 0.10, wide: 1.4, rise: 0, bite: [0, 0], size: from(0.24, 0.38) },
  anchovy: { label: 'Cá cơm', short: 'Cá cơm', note: 'Cả đàn cùng lọc phù du', feed: { on: 'water', gain: 1.4 }, drain: 2.4, hungry: 40, full: 78, graze: 36, most: 6, school: true, batch: 12, size: () => 0.23 },
};
const NAMES = { puffer: ['Mướp', 'Bí', 'Na', 'Gai', 'Ổi', 'Khoai', 'Bơ', 'Dừa', 'Mận', 'Chôm', 'Lựu', 'Sung'], clown: ['Cam', 'Bông', 'Nắng', 'Kẹo', 'Tí', 'Quýt', 'Sọc', 'Hề', 'Đốm', 'Bưởi', 'Lửa', 'Gừng', 'Nghệ', 'Mật', 'Mứt', 'Cốm'], grouper: ['Bự', 'Môi', 'Đá', 'Gạch', 'Cau', 'Lì', 'Ớt', 'Đô'], shark: ['Răng', 'Sấm', 'Bão', 'Xám', 'Tàu', 'Lướt'], tang: ['Biển', 'Lam', 'Chì', 'Chàm', 'Sóng', 'Mây', 'Ngọc', 'Bút', 'Trời', 'Khói'], seahorse: ['Xoắn', 'Cong', 'Ngựa', 'Vương', 'Tơ', 'Mía', 'Hoàng', 'Lò Xo', 'Gióng', 'Tua'], jelly: ['Thạch', 'Rung', 'Dù', 'Tím', 'Sương', 'Lụa', 'Mơ', 'Nấm'], octopus: ['Tám', 'Dẻo', 'Bám', 'Nhớt', 'Quấn', 'Sáng Dạ', 'Xoài', 'Đầu To'], ray: ['Diều', 'Chấm', 'Bánh Đa', 'Lượn', 'Phẳng', 'Quạt', 'Chiếu', 'Cánh'], turtle: ['Cụ', 'Mai', 'Rùa Con', 'Thong Thả', 'Bà Ngoại', 'Mốc', 'Trăm Tuổi', 'Núi'], lantern: ['Đèn', 'Đuốc', 'Đom Đóm', 'Nến', 'Răng Khểnh', 'Khuya', 'Lập Lòe'], squid: ['Ống', 'Nang', 'Lá', 'Phụt', 'Râu', 'Nháy', 'Kẹo Dẻo', 'Bút Lông'], crab: ['Càng', 'Gạch Son', 'Kẹp', 'Ngang', 'Đồng', 'Yếm', 'Mai Đỏ', 'Bấy'], prawn: ['Búng', 'Tép', 'Râu Dài', 'Rằn', 'Nhảy', 'Càng Xanh', 'Cong', 'Lột', 'Tí Tách', 'Bóc'], seastar: ['Sao Mai', 'Năm Cánh', 'Sao Hôm', 'Tinh Tú', 'Lấp Lánh', 'Bắc Đẩu'], hammer: ['Búa', 'Đe', 'Rìu', 'Chữ T', 'Đinh', 'Thợ Rèn'], anchovy: [] };
const CLOWNS = [['Cam', 66, -39.2], ['Bông', 34, -39.2], ['Nắng', 18, -38.2], ['Kẹo', 5, -47.5], ['Tí', 0, -31.5]], SCHOOLS = [[72, -40], [36, -11], [24, 20]];
export const newGame = (now) => ({ v: 2, fish: [
  { id: 'mit', sp: 'puffer', name: 'Mít', food: 45, grow: 0, pace: 1, x: -41, pet: true },
  ...CLOWNS.map(([name, grow, x], i) => ({ id: `he${i + 1}`, sp: 'clown', name, food: 50 + 9 * i, grow, pace: 0.88 + 0.06 * i, x })),
  ...SCHOOLS.map(([n, x], i) => ({ id: `dan${i + 1}`, sp: 'anchovy', name: 'Đàn cá cơm', n, food: 58 + 7 * i, grow: 0, pace: 1, x })),
], eggs: [], decor: [], at: now, born: now, sound: true, act: 0 });
const solo = (s) => s.fish.filter((f) => !SPECIES[f.sp].school).length + s.eggs.filter((e) => !SPECIES[e.sp].school).length;
/** Cá của bạn, tính cả trứng, không tính khách tự ghé. */
export const own = (s) => solo(s) - s.fish.filter((f) => f.wild).length;
/** Thả thêm một con (cá cơm thì thêm một nhóm nhỏ, nhập vào đàn gần đó). Trả về bản ghi, hoặc null nếu biển đã đông. */
export function addFish(s, sp, x, id, roll = Math.random, guest = false) {
  const S = SPECIES[sp], same = s.fish.filter((f) => f.sp === sp);
  if (S.school) {
    if (same.reduce((a, f) => a + f.n, 0) + S.batch > RULES.maxAnchovy) return null;
    const near = same.filter((f) => Math.abs(f.x - x) < 12 && f.n + S.batch <= RULES.schoolMax).sort((a, b) => Math.abs(a.x - x) - Math.abs(b.x - x))[0]; if (near) { near.food = (near.food * near.n + 60 * S.batch) / (near.n + S.batch); near.n += S.batch; return near; }
  } else if (solo(s) >= RULES.maxFish + RULES.guests || (!guest && own(s) >= RULES.maxFish)) return null; // 40 chỗ là của bạn, khách được vượt thêm vài con
  const free = NAMES[sp].filter((n) => !same.some((f) => f.name === n)), r = { id, sp, name: S.school ? 'Đàn cá cơm' : free.length ? free[Math.floor(roll() * free.length)] : `${S.label} ${same.length + 1}`, food: S.start ? S.hungry + 2 + S.start * roll() : 45 + 35 * roll(), grow: 0, pace: 0.85 + 0.3 * roll(), x }; if (S.school) r.n = S.batch; s.fish.push(r); return r;
}
/** Biển đã đông: chừa ngần này chỗ để bạn còn thả thêm, khách mới tới thì một khách cũ ở khuất tầm mắt bơi đi. Biển toàn cá của bạn thì vẫn đón tối đa 2 khách cùng lúc. */
export const crowded = (s) => { const n = solo(s); return n >= RULES.maxFish + RULES.guests || (n >= RULES.maxFish - RULES.room && s.fish.filter((f) => f.wild).length >= RULES.guests); };
/** Khoảng mỗi phút có một loài ngẫu nhiên tự ghé biển. Loài đang vắng dễ tới hơn, biển đông rồi thì thôi để còn chỗ cho bạn thả. Trả về tên loài hoặc null. */
export function visitor(s, roll = Math.random) {
  const room = !crowded(s), l = Object.entries(SPECIES).map(([k, S]) => { const n = S.school ? s.fish.reduce((a, f) => a + (f.sp === k ? f.n : 0), 0) / 36 : s.fish.filter((f) => f.sp === k).length + s.eggs.filter((e) => e.sp === k).length; return [k, (S.school || room) && n < S.most ? (1 - n / S.most) * (S.small || S.school ? 1.6 : 1) : 0]; });
  let q = roll() * l.reduce((a, o) => a + o[1], 0); for (const [k, w] of l) if (w > 0 && (q -= w) <= 0) return k; return null;
}
/** Kẻ săn này có được ăn con kia không: chưa no, đúng loài, to gấp rưỡi trở lên, không phải cá cưng. Đàn còn ít thì tha cho đàn. */
export const canHunt = (p, q) => { const P = SPECIES[p.sp], Q = SPECIES[q.sp]; return !!P.hunts && q.sp in P.hunts && p.food < P.full && !q.pet && (Q.school ? q.n > RULES.schoolMin : P.size(p.grow) >= RULES.bigger * Q.size(q.grow)); };
/** Nuốt: con mồi mất, để lại một quả trứng ngay chỗ đó (cá cơm bị ăn gần nhau thì chung một ổ). Khách tự ghé (wild) thì mất hẳn, không để trứng, nhường chỗ cho khách mới. */
export function devour(s, pid, qid, x, now) {
  const p = s.fish.find((f) => f.id === pid), q = s.fish.find((f) => f.id === qid); if (!p || !q || q.pet) return null; const S = SPECIES[q.sp]; p.food = Math.min(100, p.food + (SPECIES[p.sp].hunts?.[q.sp] || 0)); p.grow += S.school ? 1 : 3;
  if (S.school) { q.n--; const e = s.eggs.find((o) => o.sp === q.sp && Math.abs(o.x - x) < 5); if (e) { e.n++; return e; } } else { s.fish.splice(s.fish.indexOf(q), 1); if (q.wild) return { name: q.name, sp: q.sp }; }
  const e = { id: `t${now.toString(36)}${Math.floor(Math.random() * 1e6).toString(36)}`, sp: q.sp, name: q.name, x, at: now + RULES.hatch, n: 1 }; s.eggs.push(e); return e;
}
/** Trứng tới giờ thì nở thành cá con cùng loài. Trả về [trứng, cá con]. */
export function hatch(s, now) {
  const out = []; for (const e of s.eggs.filter((o) => o.at <= now)) {
    s.eggs.splice(s.eggs.indexOf(e), 1); const S = SPECIES[e.sp]; let r;
    if (S.school) { r = s.fish.filter((f) => f.sp === e.sp && f.n + e.n <= RULES.schoolMax).sort((a, b) => Math.abs(a.x - e.x) - Math.abs(b.x - e.x))[0]; if (r) r.n += e.n; }
    if (!r) { r = { id: `${e.id}n`, sp: e.sp, name: S.school ? e.name : `${e.name.replace(/ con$/, '')} con`, food: S.hungry + 25, grow: 0, pace: 0.85 + 0.3 * Math.random(), x: e.x }; if (S.school) r.n = e.n; s.fish.push(r); } out.push([e, r]);
  } return out;
}
/** Cá cưng: tối đa 3 con, không bao giờ bị ăn. Mít luôn là cá cưng. Khách ghé mà được đánh dấu thì ở lại hẳn. */
export function setPet(s, id, on) { const f = s.fish.find((q) => q.id === id); if (!f || SPECIES[f.sp].school || (id === 'mit' && !on) || (on && s.fish.filter((q) => q.pet).length >= RULES.maxPets)) return false; f.pet = on; if (on) delete f.wild; return true; }
/**
 * Tính bù thời gian đã trôi qua, kể cả lúc đóng trang. Đồng hồ bị chỉnh lùi thì bỏ qua.
 * Đang xem biển (gọi liên tục, cách nhau dưới 15 giây) thì đói nhanh để thấy được, tới mức 20 thì chậm lại cho khỏi lả ngay.
 * Đóng trang thì đói chậm.
 */
export function advance(s, now) {
  const dt = Math.max(0, now - s.at), w = RULES.watch; s.at = now;
  for (const f of s.fish) {
    const S = SPECIES[f.sp], k = S.drain * f.pace, fast = dt <= w.gap ? Math.min(dt / 60e3 * w.perMinute * k, Math.max(0, f.food - w.downTo)) : 0;
    f.food = Math.max(Math.min(f.food, S.graze), f.food - fast - (dt - fast / (w.perMinute * k) * 60e3) / HOUR * RULES.drainPerHour * k);
  }
  return s;
}
export const mood = (f) => { const h = SPECIES[f.sp].hungry; return f.food <= 0 ? 'weak' : f.food < h ? 'hungry' : f.food < h + 30 ? 'ok' : 'happy'; };
export const isFull = (f) => f.food >= SPECIES[f.sp].full;
export const stage = (g) => RULES.stages.reduce((a, [min], i) => g >= min ? i : a, 0);
/** Tự kiếm được một miếng: no thêm, lớn thêm chút. Trả về true nếu vừa lên giai đoạn mới. */
export function nibble(f) { const a = stage(f.grow); f.food = Math.min(100, f.food + (SPECIES[f.sp].feed?.gain || 0)); f.grow += RULES.nibble; return stage(f.grow) > a; }
/** Đặt, dời hoặc cất một món trang trí. d: { k, x, z, a }, null là cất. Trả về false nếu đã đặt quá nhiều. */
export function setDecor(s, id, d) { const i = s.decor.findIndex((o) => o.id === id); if (!d) { if (i >= 0) s.decor.splice(i, 1); return i >= 0; } if (i < 0 && s.decor.length >= RULES.maxDecor) return false; const o = { id, k: d.k, x: +d.x.toFixed(2), z: +d.z.toFixed(2), a: +d.a.toFixed(2) }; if (i >= 0) s.decor[i] = o; else s.decor.push(o); return true; }
const num = (o, ks) => ks.every((k) => Number.isFinite(o[k]));
/** Bản 1 chỉ có một mình Mít: chuyển nguyên độ no, điểm lớn sang đại dương. */
export function migrate(o, now) {
  if (!o || o.v !== 1 || !num(o, ['food', 'grow', 'at'])) return null;
  const s = { ...newGame(now), at: o.at, born: o.born ?? now, sound: o.sound !== false, act: o.act || 0 }; Object.assign(s.fish[0], { food: o.food, grow: o.grow, name: o.name || 'Mít' }); return s;
}
/** Đọc một bản lưu, bản 1 hay bản 2 đều được. Hỏng thì trả về null. */
export function revive(o, now) {
  if (o?.v === 1) return migrate(o, now); if (o?.v !== 2 || !Array.isArray(o.fish) || !num(o, ['at'])) return null;
  const fish = o.fish.filter((f) => f && SPECIES[f.sp] && num(f, ['food', 'grow']) && (!SPECIES[f.sp].school || f.n > 0)).map((f) => ({ ...f, pace: f.pace > 0 ? f.pace : 1, x: Number.isFinite(f.x) ? f.x : -41 })); const eggs = (Array.isArray(o.eggs) ? o.eggs : []).filter((e) => e && SPECIES[e.sp] && num(e, ['x', 'at', 'n'])), mit = fish.find((f) => f.id === 'mit'); if (mit) mit.pet = true; const decor = (Array.isArray(o.decor) ? o.decor : []).filter((d) => d && typeof d.k === 'string' && num(d, ['x', 'z', 'a'])).slice(0, RULES.maxDecor); if (!mit) return null; const { shrimp, shrimpAt, ...rest } = o; return { ...newGame(now), ...rest, fish, eggs, decor }; // tôm của bản cũ không dùng nữa
}
/** Thử lần lượt các bản lưu, lấy bản đầu tiên còn dùng được. */
export function parse(texts, now) { for (const t of texts) { try { const s = revive(JSON.parse(t), now); if (s) return s; } catch {} } return newGame(now); }
