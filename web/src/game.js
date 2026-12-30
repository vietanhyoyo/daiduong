import { Renderer, unmix } from './gl.js';
import { Sound } from './sound.js';
import { Sync } from './sync.js';
import { HOUR, RULES, SPECIES, addFish, advance, devour, isFull, mood, parse, revive, setDecor, setPet, stage } from './rules.js';
import { $, clamp, ease, mat, rnd } from './util.js';
import { EDGE, ZONES, buildGround, buildPlants, ground } from './world.js';
import { DECOR, Decor, GLOW } from './decor.js';
import { Fx } from './fx.js';
import { Life } from './life.js';
import { Letters, UI } from './ui.js';

// ---------------------------------------------------------------- lưu và khôi phục
const KEY = 'nuoica.v2', OLD = 'nuoica.v1'; // bản 1 chỉ đọc, để nguyên phòng khi cần quay lại
const read = (k) => { try { return localStorage.getItem(k); } catch { return null; } };
let state = advance(parse([read(KEY), read(OLD)], Date.now()), Date.now());
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch {} };
const sound = new Sound(state.sound), rec = (id) => state.fish.find((f) => f.id === id);
const apply = ([kind, id, sp, x, grow]) => { if (kind === 'gone') devour(state, sp, id, x, Date.now()); else if (kind === 'left') { const i = state.fish.findIndex((f) => f.id === id && f.wild); if (i >= 0) state.fish.splice(i, 1); } else if (kind === 'pet') setPet(state, id, sp); else if (kind === 'put') setDecor(state, id, sp); else if (kind === 'add') { const r = addFish(state, sp, x, id, Math.random, grow !== undefined); if (r && grow !== undefined && r.id === id && !SPECIES[sp].school) Object.assign(r, { wild: true, grow }); } };
const sync = new Sync({ state: () => state, load: (r) => { const s = revive(JSON.parse(JSON.stringify(r)), Date.now()); if (!s) return; state = { ...advance(s, Date.now()), sound: state.sound }; save(); redecorate(); life.populate(); if (sel && !rec(sel.id)) sel = null; hud(); }, replay: (ev) => { ev.forEach(apply); if (ev.length) state.act = Date.now(); save(); redecorate(); life.populate(); hud(); } });
let watched = 0; // đã xem bao lâu kể từ lần ghi kho chung gần nhất, để máy khác thấy cùng độ đói
const share = () => { watched = 0; acted(); };
/** Người chơi vừa làm gì đó: ghi trên máy và lên kho chung. */
const acted = (event) => { state.act = Date.now(); save(); sync.changed(event); };

// ---------------------------------------------------------------- dữ liệu
const bytes = (b64) => Uint8Array.from(atob(b64.trim()), (c) => c.charCodeAt(0));
const unpack = (id) => new Response(new Blob([bytes($(id).textContent)]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
let R; const models = {};

// ---------------------------------------------------------------- camera
const cam = { x: -40.4, y: -4.2, zoom: 1.12, vx: 0, vy: 0, follow: false, goal: null }, keys = new Set();
const baseH = () => { const ar = R.resize(); return Math.max(4.4, 3.3 / ar); }, low = () => { const w = R.view ? R.view.w : 6; return (ground(cam.x - w / 4) + ground(cam.x + w / 4)) / 2; };
function frame() { // giữ khung trong biển: trên thấy chút mặt nước, dưới thấy cát
  const H = baseH() * cam.zoom, W = H * R.canvas.width / R.canvas.height, top = 0.13 * H - H / 2, bot = low() - 0.17 * H + H / 2; cam.x = clamp(cam.x, -EDGE + W / 2 - 1, EDGE - W / 2 + 1); cam.y = bot > top ? (bot + top) / 2 : clamp(cam.y, bot, top); return R.look(cam.x, cam.y, H);
}
function moveCamera(dt) {
  const v = R.view, sp = v.h * 1.1, kx = (keys.has('ArrowRight') || keys.has('d')) - (keys.has('ArrowLeft') || keys.has('a')), ky = (keys.has('ArrowUp') || keys.has('w')) - (keys.has('ArrowDown') || keys.has('s')); if (kx || ky) unfollow();
  if (cam.goal !== null) { // bấm la bàn: lướt êm tới vùng đã chọn, chạm vào biển là dừng
    const d = cam.goal - cam.x, v2 = clamp(d * 1.5, -15, 15); cam.vx += (v2 - cam.vx) * ease(dt, 5.5); cam.vy += ((low() + 0.34 * v.h - cam.y) * 1.6 - cam.vy) * ease(dt, 4); if (Math.abs(d) < 0.15) cam.goal = null;
  } else if (cam.follow && sel) { // chỉ khi bật "Bơi theo": cá bơi trong vùng giữa thì khung đứng yên, ra ngoài thì trôi theo thật êm
    const soft = (d, z) => Math.sign(d) * Math.max(0, Math.abs(d) - z), ex = soft(sel.x - cam.x, 0.17 * v.w), ey = soft(sel.y - cam.y, 0.11 * v.h), far = Math.abs(ex) > v.w ? 1.4 : 2.6; cam.vx += (ex * far - cam.vx) * ease(dt, 7); cam.vy += (ey * far - cam.vy) * ease(dt, 7);
  } else if (!drag.on) { cam.vx += (kx * sp - cam.vx) * ease(dt, kx ? 6 : 3); cam.vy += (ky * sp * 0.8 - cam.vy) * ease(dt, ky ? 6 : 3); }
  if (!drag.on || cam.follow) { cam.x += cam.vx * dt; cam.y += cam.vy * dt; }
}
const unfollow = () => { cam.goal = null; if (cam.follow) { cam.follow = false; hud(); } };
const select = (f) => { if (f !== sel) cam.follow = false; sel = f; if (f && ui.narrow && ui.open) openClam(false); if (f && ui.narrow && ui.deco) openChest(false); hud(); };
function zoomBy(k, px, py) { const a = R.toWorld(px, py); cam.zoom = clamp(cam.zoom * k, 0.5, 2.4); frame(); if (!cam.follow) { const b = R.toWorld(px, py); cam.x += a[0] - b[0]; cam.y += a[1] - b[1]; } }

// ---------------------------------------------------------------- biển
let sel = null, plants, decor, warned = -99, clock = 0; const points = [], shadows = new Float32Array(32), fx = new Fx();
sound.view = () => R?.view;
const life = new Life({
  state: () => state, now: () => Date.now(), models, get plants() { return plants; }, sound, fx, part: 1, sees: (x, y, z, r) => R.sees(x, y, z, r), acted: (e) => acted(e), say: (t) => say(t), changed: () => hud(), view: () => R.view,
  grown: (f, r) => setTimeout(() => { if (life.heard(f)) sound.grow(f); fx.sparkle(f, 26); say(`${r.name} đã lớn thêm: ${RULES.stages[stage(r.grow)][1].toLowerCase()}!`); }, 900),
  warn: (f, q) => { if (clock - warned < 14) return; warned = clock; sound.danger(q); const a = rec(f.id), b = rec(q.id); say(q.kind === 'anchovy' ? `${f.sp.label} ${a.name} đang săn đàn cá cơm. Chạm vào đàn để cứu` : `${f.sp.label} ${a.name} đang săn ${b.name}. Chạm vào ${b.name} để cứu`); },
});
const everyone = () => [...life.fishes, ...life.schools];
/** Thả cá từ trên xuống: từ trên mặt nước, hoặc từ mép trên khung nhìn nếu đang ở sâu. */
function release(sp, x, y) {
  sound.start(); const v = R.view, top = Math.min(0.55 + 0.5 * SPECIES[sp].size(0), v.top + 0.7); if (x === undefined) x = v.cx + rnd(-0.26, 0.26) * v.w; if (!life.release(sp, clamp(x, -EDGE + 1.5, EDGE - 1.5), y === undefined ? top : clamp(y, ground(x) + 0.8, top))) say(sp === 'anchovy' ? 'Cá cơm đông lắm rồi' : `Biển đã có ${RULES.maxFish} con, đông lắm rồi`);
}

/** Đồ trang trí vừa đổi: tính lại chỗ nấp, chỗ ở của cá hề. */
function redecorate() { if (!decor) return; decor.refresh(); life.rehome(); }
/** Đặt hoặc dời (d là { k, x, z, a }), cất đi (d là null). */
function arrange(id, d, drop = 0) {
  if (!setDecor(state, id, d)) { say(`Đã đặt ${RULES.maxDecor} món, cất bớt một món trước nhé`); return false; } if (d && drop) decor.sink(id, drop); else if (d) settle(d); redecorate(); acted(['put', id, d]); return true;
}
function settle(o) { const w = decor.top(o); fx.dust(o.x, ground(o.x, o.z), o.z, w); sound.thud({ x: o.x, size: w }); }
/** Bấm vào món trong rương: đặt luôn vào chỗ trống trong khung nhìn. */
function place(k) { const v = R.view, w = Math.min(v.w, 9); let best = null, far = -1; for (let i = 0; i < 14; i++) { const x = clamp(v.cx + rnd(-0.36, 0.36) * w, -EDGE + 2, EDGE - 2), z = rnd(-1.5, 0.2), d = Math.min(9, ...state.decor.map((o) => Math.hypot(o.x - x, o.z - z)), ...plants.spots.map((s) => Math.hypot(s[0] - x, s[1] - z) - s[2] * 0.6)); if (d > far) { far = d; best = { k, x, z, a: rnd(-0.4, 0.4) }; } } arrange(newId(), best, 1.6); }
const newId = () => 'd' + Date.now().toString(36) + Math.floor(Math.random() * 1e5).toString(36);

// ---------------------------------------------------------------- giao diện
let zone = -1, ui, info = null; const wishes = Array.from({ length: 6 }, () => ({ f: null, k: 0 })), ORDER = ['puffer', 'clown', 'tang', 'seahorse', 'anchovy', 'prawn', 'crab', 'seastar', 'squid', 'octopus', 'jelly', 'ray', 'turtle', 'lantern', 'grouper', 'hammer', 'shark'].filter((k) => SPECIES[k]);
function say(s) { $('#toast').textContent = s; ui.say(s); }
function openChest(v = !ui.deco) { ui.toggle('deco', v); $('#deco').setAttribute('aria-expanded', v); if (!v) return; if (ui.open) openClam(false); if (ui.narrow && sel) select(null); say(state.decor.length ? 'Kéo để dời, chạm để xoay, thả vào rương để cất' : 'Kéo món đồ xuống cát để đặt'); }
function openClam(v = !ui.open) { if (v && ui.deco) openChest(false); ui.toggle('open', v); $('#clam').setAttribute('aria-expanded', v); if (v && ui.narrow && sel) select(null); }
function openZones(v = !ui.zones) { ui.toggle('zones', v); $('#compass').setAttribute('aria-expanded', v); }
/** Cập nhật biển gỗ và lời cho trình đọc màn hình. Hình thì ui.js vẽ. */
function hud() {
  if (sel && !rec(sel.id)) { sel = null; cam.follow = false; } // con đang xem vừa bị ăn hoặc đã bơi về khơi
  $('#sound').setAttribute('aria-pressed', state.sound); $('#sound').setAttribute('aria-label', state.sound ? 'Tắt tiếng' : 'Bật tiếng'); const card = $('#card'); card.classList.toggle('on', !!sel); if (!sel) { info = null; return; }
  const f = rec(sel.id), S = SPECIES[f.sp], m = mood(f), i = stage(f.grow), next = RULES.stages[i + 1], from = RULES.stages[i][0], moodText = isFull(f) ? 'No căng' : { happy: 'Vui', ok: 'Bình thường', hungry: 'Đói', weak: 'Lả vì đói' }[m];
  info = { id: f.id, name: f.name, sub: S.school ? `${f.n} con` : `${S.label}${f.wild ? ' ghé chơi' : ''}, ${RULES.stages[i][1].toLowerCase()}`, mood: m, moodText, food: f.food, hungryAt: S.hungry, grow: next ? (f.grow - from) / (next[0] - from) : 1, growText: S.school ? '' : next ? `Còn ${Math.ceil(next[0] - f.grow)} điểm để lớn` : `${Math.floor(f.grow)} điểm`, note: S.note, school: !!S.school, pet: !!f.pet, follow: cam.follow };
  $('#about').textContent = `${info.name}, ${info.sub}. Độ no ${Math.round(f.food)}%, ${moodText}. ${info.growText}. ${S.note}`; $('#follow').setAttribute('aria-pressed', cam.follow); $('#pet').setAttribute('aria-pressed', info.pet); $('#pet').setAttribute('aria-label', f.pet ? 'Bỏ đánh dấu cá cưng' : 'Đánh dấu cá cưng'); $('#pet').disabled = info.school;
  if (card.classList.contains('short') !== info.school) { card.classList.toggle('short', info.school); ui.layout(); }
}
function pet() { const f = rec(sel.id); if (f.id === 'mit') return say('Mít luôn là cá cưng, không ai ăn được'); if (!setPet(state, f.id, !f.pet)) return say(`Chỉ có ${RULES.maxPets} cá cưng thôi. Bỏ bớt một con trước nhé`); say(f.pet ? `${f.name} là cá cưng, không ai ăn được` : `${f.name} không còn là cá cưng`); sound.tap(); acted(['pet', f.id, f.pet]); hud(); }
const drag = { on: false, pts: new Map() }, pointer = { x: 0, y: 0, r: 1.1, z: -1.3, on: 0 };
function tap(px, py) {
  let best = null, bd = 1e9; const reach = 22 / R.canvas.clientHeight * R.view.h; for (const f of life.fishes) { const [x, y] = R.toWorld(px, py, f.z), d = Math.hypot(x - f.x, y - f.y); if (d < Math.max(f.size * 1.05, reach) && d < bd) { best = f; bd = d; } }
  if (!best) for (const s of life.schools) if (s.seen) { const [x, y] = R.toWorld(px, py, s.z); for (let i = 0; i < s.n; i++) { const d = Math.hypot(x - s.X[i], y - s.Y[i]); if (d < reach * 0.8 && d < bd) { best = s; bd = d; } } }
  if (!best) { const [x, y] = R.toWorld(px, py); return life.poke(x, y); }
  if (life.hunters(best).length) { life.protect(best); return say(best.kind === 'anchovy' ? 'Cả đàn được bọc bong bóng' : `Đã bọc bong bóng cứu ${rec(best.id).name}`); }
  if (best.act === 'caught') return; select(best); const r = rec(best.id); if (best.act === 'swim' && !(best.bubble > 0) && !best.hunt && !best.hab && !best.meal) { if (r.food < best.sp.hungry) { sound.hungry(best); say(best.sp.hunts && !best.sp.feed ? `${r.name} đói bụng, đang tìm mồi` : `${r.name} đói bụng, sắp đi kiếm ăn`); } else life.act(best, 'happy'); }
}
function bindUI() {
  $('#release').innerHTML = ORDER.map((k) => `<button data-sp="${k}" aria-label="Thả ${SPECIES[k].label.toLowerCase()}"></button>`).join(''); $('#zones').innerHTML = ZONES.map((z, i) => `<button data-zone="${i}">${`<span class="sr">${z[1]}</span>`}</button>`).join('');
  $('#shelf').innerHTML = Object.entries(DECOR).map(([k, d]) => `<button data-k="${k}" aria-label="Đặt ${d.label.toLowerCase()}"></button>`).join(''); for (const id of ['clam', 'deco', 'sound', 'compass', 'card', 'close', 'pet', 'follow']) ui.add($(`#${id}`), id);
  /** Bấm thì thả ngay, giữ rồi kéo thì cầm món đó đi thả đúng chỗ. */
  const hold = (el, kind, click, put) => {
    let s = null, moved = false; el.addEventListener('pointerdown', (e) => { s = [e.clientX, e.clientY]; moved = false; try { el.setPointerCapture(e.pointerId); } catch {} }); el.addEventListener('pointermove', (e) => { if (!s || (!moved && Math.hypot(e.clientX - s[0], e.clientY - s[1]) < 10)) return; moved = true; ui.held = { kind, x: e.clientX, y: e.clientY, k: ui.held?.k || 0.6 }; });
    const end = (e) => { if (moved && s && e.type === 'pointerup' && Math.hypot(e.clientX - s[0], e.clientY - s[1]) > 50) put(...R.toWorld(e.clientX, e.clientY)); s = ui.held = null; }; el.addEventListener('pointerup', end); el.addEventListener('pointercancel', end); el.addEventListener('click', () => { if (moved) { moved = false; return; } click(); });
  };
  for (const b of document.querySelectorAll('#release button')) { const k = b.dataset.sp, o = ui.add(b, k); o.group = 'open'; hold(b, k, () => { release(k); ui.burst(o.x, o.y, 9, 30); }, (x, y) => release(k, x, y)); } for (const b of document.querySelectorAll('#zones button')) { const i = +b.dataset.zone, o = ui.add(b, `zone${i}`); Object.assign(o, { group: 'zones', zone: i, label: ZONES[i][1] }); b.onclick = () => { unfollow(); cam.goal = [-41, -13, 14, 42][i]; sound.start(); sound.tap(); if (ui.narrow) openZones(false); }; }
  /** Đang ở trên rương (hoặc trên kệ đồ) thì nhả ra là cất. */
  const onChest = (e) => { const o = ui.items.get('deco'); return Math.abs(e.clientX - o.x) < o.w * 0.6 && Math.abs(e.clientY - o.y) < o.h * 0.6; }, carry = (e, o) => { const back = onChest(e); ui.items.get('deco').over = back; decor.held = { ...o, ...decor.spot(e.clientX, e.clientY), lift: 0.10 }; };
  const settleDown = () => { const o = decor.held; decor.held = null; ui.items.get('deco').over = false; return { k: o.k, x: o.x, z: o.z, a: o.a }; };
  for (const b of document.querySelectorAll('#shelf button')) {
    const k = b.dataset.k, o = ui.add(b, 'decor-' + k); Object.assign(o, { group: 'deco', kind: k }); let s = null, moved = false, a = 0;
    b.addEventListener('pointerdown', (e) => { s = [e.clientX, e.clientY]; moved = false; a = rnd(-0.4, 0.4); try { b.setPointerCapture(e.pointerId); } catch {} }); b.addEventListener('pointermove', (e) => { if (!s || (!moved && Math.hypot(e.clientX - s[0], e.clientY - s[1]) < 10)) return; moved = true; carry(e, { id: 'moi', k, a }); });
    const end = (e) => { if (moved && s && decor.held) { const back = onChest(e) || e.type !== 'pointerup' || Math.hypot(e.clientX - s[0], e.clientY - s[1]) < 50, d = settleDown(); if (!back) { sound.start(); arrange(newId(), d); } } s = null; }; b.addEventListener('pointerup', end); b.addEventListener('pointercancel', end);
    b.addEventListener('click', () => { if (moved) { moved = false; return; } sound.start(); place(k); ui.burst(o.x, o.y, 9, 30); });
  }
  $('#deco').onclick = () => { sound.start(); sound.tap(); openChest(); };
  $('#clam').onclick = () => { sound.start(); sound.tap('shell'); openClam(); }; $('#compass').onclick = () => { sound.start(); sound.tap(); openZones(); }; $('#close').onclick = () => select(null); $('#pet').onclick = pet; $('#follow').onclick = () => { cam.goal = null; cam.follow = !cam.follow; hud(); }; $('#sound').onclick = () => { state.sound = !state.sound; sound.set(state.sound); save(); hud(); if (state.sound) sound.tap(); };
  const fit = () => { ui.narrow = innerWidth < 700; $('#release').style.setProperty('--cols', Math.min(ui.narrow && innerHeight >= 480 ? 4 : 6, ORDER.length)); $('#shelf').style.setProperty('--dc', ui.narrow ? 4 : clamp(Math.floor((innerWidth - 480) / 104), 4, 8)); ui.layout(); const q = $('#compass').getBoundingClientRect(); ui.foot = innerHeight - (ui.narrow ? Math.min(q.top, $('#deco').getBoundingClientRect().top) : q.bottom); }; addEventListener('resize', fit); fit(); ui.toggle('zones', false); ui.toggle('open', false); ui.toggle('deco', false); if (!ui.narrow) setTimeout(() => openClam(true), 700); customElements.whenDefined('claude-share').then(() => setTimeout(fit, 600));
  const c = R.canvas, P = drag.pts, mid = () => { const l = [...P.values()]; return [(l[0].x + l[1].x) / 2, (l[0].y + l[1].y) / 2, Math.hypot(l[0].x - l[1].x, l[0].y - l[1].y)]; };
  c.addEventListener('pointerdown', (e) => { sound.start(); try { c.setPointerCapture(e.pointerId); } catch {} P.set(e.pointerId, { x: e.clientX, y: e.clientY, sx: e.clientX, sy: e.clientY, t: performance.now() }); if (P.size === 1) { drag.moved = false; drag.item = ui.deco ? decor.at(e.clientX, e.clientY) : null; } else { drag.item = decor.held = null; drag.moved = true; drag.mid = mid(); } });
  c.addEventListener('pointermove', (e) => {
    const [wx, wy] = R.toWorld(e.clientX, e.clientY, pointer.z); if (e.pointerType === 'mouse' || P.has(e.pointerId)) { pointer.x = wx; pointer.y = wy; pointer.on = 0.4; } const p = P.get(e.pointerId); if (!p) return; const dx = e.clientX - p.x, dy = e.clientY - p.y, k = R.view.h / c.clientHeight, now = performance.now(); p.x = e.clientX; p.y = e.clientY;
    if (P.size >= 2) { const m = mid(); unfollow(); cam.x -= (m[0] - drag.mid[0]) * k; cam.y += (m[1] - drag.mid[1]) * k; zoomBy(drag.mid[2] / Math.max(1, m[2]), m[0], m[1]); drag.mid = m; drag.on = true; return; }
    if (!drag.moved && Math.hypot(p.x - p.sx, p.y - p.sy) < 9) return; if (drag.item) { drag.moved = true; carry(e, drag.item); return; } if (!drag.moved) { drag.moved = drag.on = true; unfollow(); cam.vx = cam.vy = 0; drag.last = now; }
    cam.x -= dx * k; cam.y += dy * k; const dt = Math.max(0.004, (now - drag.last) / 1000), a = Math.min(1, dt * 14); drag.last = now; cam.vx += (-dx * k / dt - cam.vx) * a; cam.vy += (dy * k / dt - cam.vy) * a;
  });
  const up = (e) => { const p = P.get(e.pointerId), it = drag.item; P.delete(e.pointerId); if (p && it) { drag.item = null; if (!drag.moved) { if (e.type === 'pointerup') { sound.tap(); arrange(it.id, { ...it, a: it.a + Math.PI / 4 }); } } else if (decor.held) { const back = onChest(e), d = settleDown(); if (e.type === 'pointerup') { arrange(it.id, back ? null : d); if (back) say(`Đã cất ${DECOR[it.k].label.toLowerCase()} vào rương`); } } return; } if (!P.size) { if (drag.on && performance.now() - (drag.last || 0) > 90) cam.vx = cam.vy = 0; drag.on = false; } if (p && !drag.moved && e.type === 'pointerup' && performance.now() - p.t < 600) tap(e.clientX, e.clientY); };
  c.addEventListener('pointerup', up); c.addEventListener('pointercancel', up);
  c.addEventListener('wheel', (e) => { e.preventDefault(); if (Math.abs(e.deltaX) > Math.abs(e.deltaY) && !e.ctrlKey) { unfollow(); cam.x += e.deltaX * R.view.h / c.clientHeight; return; } zoomBy(Math.exp(clamp(e.deltaY * (e.deltaMode ? 16 : 1), -90, 90) * (e.ctrlKey ? 0.008 : 0.0016)), e.clientX, e.clientY); }, { passive: false });
  const key = (e) => e.key.length === 1 ? e.key.toLowerCase() : e.key; addEventListener('keydown', (e) => { if (e.metaKey || e.ctrlKey || e.altKey) return; const k = key(e); if (/^(Arrow|[wasd]$)/.test(k)) { if (!keys.has(k)) { unfollow(); const p = R.view.h * 0.75, [x, y] = { ArrowLeft: [-1, 0], a: [-1, 0], ArrowRight: [1, 0], d: [1, 0], ArrowUp: [0, 1], w: [0, 1] }[k] || [0, -1]; cam.vx += x * p; cam.vy += y * p; } keys.add(k); e.preventDefault(); } if (k === '+' || k === '=') zoomBy(0.88, innerWidth / 2, innerHeight / 2); if (k === '-') zoomBy(1.14, innerWidth / 2, innerHeight / 2); if (k === 'f' && sel) { cam.goal = null; cam.follow = !cam.follow; hud(); } if (k === 'Escape') { select(null); openZones(false); if (ui.deco) openChest(false); } if (/^[0-9]$/.test(k)) release(ORDER[(+k + 9) % 10]); });
  addEventListener('keyup', (e) => keys.delete(key(e))); addEventListener('blur', () => keys.clear());
  document.addEventListener('visibilitychange', () => { sound.pause(document.hidden); keys.clear(); if (document.hidden) { if (watched > 30e3) share(); else save(); } else { watched = 0; advance(state, Date.now()); hud(); } });
  if (location.hash === '#thu') { // bảng thử nhanh cho người làm game
    const box = $('#lab'); box.hidden = false; const jump = (h) => { state.at -= h * HOUR; advance(state, Date.now()); life.fishes.forEach((f) => life.roam(f)); hud(); acted(); }, go = (i) => () => { unfollow(); cam.x = [-41, -13, 14, 42][i]; cam.y = low() + 2; };
    for (const [label, fn] of [['Qua 4 giờ', () => jump(4)], ['Qua 13 giờ', () => jump(13)], ['No hết', () => { state.fish.forEach((f) => { f.food = 100; }); hud(); acted(); }], ['Đói hết', () => { state.fish.forEach((f) => { f.food = SPECIES[f.sp].hungry - 2; }); life.fishes.forEach((f) => { f.rest = 0; }); hud(); }], ['+15 điểm lớn', () => { state.fish.forEach((f) => { f.grow += 15; }); hud(); acted(); }], ['Khách ghé', () => life.visit()], ...ZONES.map((z, i) => [z[1], go(i)])]) { const b = document.createElement('button'); b.textContent = label; b.onclick = fn; box.append(b); }
  }
}

// ---------------------------------------------------------------- vòng lặp
const stats = { frames: 0, slow: 0, ms: 0, cpu: 0 }; let last = 0, tick = 0, avg = 16, late = 0, trial = null, drawGround;
function step(dt) {
  clock += dt; pointer.on -= dt; life.step(dt, pointer.on > 0 ? pointer : null); for (const f of life.fishes) if (f.seen && Math.random() < dt * 0.3 && f.act === 'swim') { const q = life.mouth(f); fx.bubble(q[0], q[1], q[2], rnd(0.03, 0.07) * Math.min(f.size, 0.6)); }
  if (sel && !rec(sel.id)) select(null); for (const v of plants.vents) if (R.sees(v.x, v.y, v.z, 4)) fx.smoke(v, dt); decor.step(dt, settle); fx.update(dt, R); sound.ambient(); moveCamera(dt); frame(); ui.step(dt);
}
/** Độ nét theo cỡ trên màn hình. Bản nét nhất chỉ cho 2 con to nhất khi phóng gần, bản vừa cho 7 con kế. Có khoảng trễ để không chớp qua lại. */
function pickLods() {
  const list = life.fishes.filter((f) => f.seen).map((f) => ({ f, p: R.pixels(2 * f.size, f.z), l: f.lod })).sort((a, b) => b.p * (1.25 - 0.12 * b.l) - a.p * (1.25 - 0.12 * a.l));
  list.forEach(({ f, p, l }, i) => { f.lod = i < 2 && p > (l === 0 ? 430 : 500) ? 0 : i < 9 && p > (l <= 1 ? 150 : 175) ? 1 : 2; });
}
function render() {
  frame(); pickLods(); lights(); R.begin(clock); shadows.fill(0); let n = 0; const low8 = [...life.fishes.filter((f) => f.seen && f.act !== 'caught').map((f) => [f, f.size * 0.75, 0.55])].map((a) => [...a, a[0].y - ground(a[0].x, a[0].z)]).sort((a, b) => a[3] - b[3]).slice(0, 8);
  for (const [o, r, k, h] of low8) { const q = clamp(1 - h / 3.4, 0, 1); shadows.set([o.x + 0.25 * h, o.z - 0.1, r * (1.5 - 0.5 * q), k * q], n++ * 4); }
  R.batch(); plants.draw(clock); decor.draw(clock); R.solid(); plants.lids(clock); decor.lids(clock); drawGround((name) => R.draw(name, ID, { kind: 1, shadows, tile: 'ripple' })); R.batch(); plants.draw(clock, true); R.backdrop(); R.batch(); for (const s of life.schools) s.draw(R); let nb = 0; for (const f of life.fishes) if (f.food?.kind === 'anchovy' && f.act === 'eat') one.set([f.food.x, f.food.y, f.food.z, f.food.s * (1 - 0.8 * f.food.gulp), f.food.yaw, 0, clock * 14, 1], 8 * nb++); R.many('anchovy', one, nb, { kind: 3, tex: 'anchovy' }); R.solid();
  for (const n of life.nests.values()) if (R.sees(n.x, n.y, n.z, 0.3)) { const w = n.left < 20e3 ? Math.sin(clock * 9) * 0.28 * Math.max(0, Math.sin(clock * 1.7)) : 0; for (let i = 0; i < Math.max(1, Math.min(n.many, 7)); i++) R.draw('egg', mat(n.x + 0.085 * Math.sin(i * 2.4) * Math.sqrt(i), n.y, n.z + 0.085 * Math.cos(i * 2.4) * Math.sqrt(i), n.many ? 0.05 : 0.11, n.spin + i, w), { kind: 3 }); }
  for (const f of life.fishes.filter((q) => q.seen && q.mix.bones).sort((a, b) => a.z - b.z)) R.draw(f.kind + f.lod, mat(f.x, f.y, f.z, f.size * (1 - 0.8 * f.gulp) * (1 - 0.42 * f.tuck), f.ang, f.pitch, f.roll), { kind: 3, tint: guise(f), glow: f.kind === 'jelly' ? 0.12 : 0, alpha: clamp(1 - f.y * 3, 0, 1), bones: f.mix.bones, morph: f.mix.morph, tex: f.kind, pale: f.mix.pale }); points.length = 0; fx.draw(points, R.view); for (const l of lit) points.push(l.x, l.y, l.z + 0.25, 1.15 * l.s, 0.34 * l.w, l.c[0], l.c[1], 5); wraps(); R.end(points); ui.draw(marks());
}
/** Màu ngụy trang: cá ngựa ngả theo màu rong đang bám, bạch tuộc, cá đuối và cua ngả theo màu cát. */
const guise = (f) => f.cover < 0.02 ? null : f.kind === 'seahorse' ? (f.hab?.s?.red ? [1, 0.52, 0.50, 0.85 * f.cover] : [0.58, 0.90, 0.34, 0.85 * f.cover]) : f.kind === 'octopus' ? [0.80, 0.92, 0.72, 0.8 * f.cover] : f.kind === 'ray' || f.kind === 'crab' ? [1, 0.90, 0.74, 0.7 * f.cover] : null;
/** Sáu đèn sinh vật gần giữa khung nhất rọi sáng cát, đá và cá quanh đó. Chỗ nông thì nắng át hết nên bỏ qua. */
function lights() {
  const v = R.view, L = R.lamps; lit.length = 0; if (v.cy < -8) { const all = [...life.glows(), ...plants.lamps, ...decor.all().filter((o) => GLOW[DECOR[o.k].mesh]).map((o) => ({ x: o.x, y: decor.y(o) + 0.42, z: o.z + 0.1, s: DECOR[o.k].s, c: GLOW[DECOR[o.k].mesh] }))]; for (const l of all) if (R.sees(l.x, l.y, l.z, 2.6)) { const w = clamp((-l.y - 9) / 9, 0, 1); if (w > 0.02) lit.push({ ...l, w: w * (l.k || 1) * (0.86 + 0.14 * Math.sin(clock * 1.3 + l.x * 3)) }); } lit.sort((a, b) => Math.abs(a.x - v.cx) - Math.abs(b.x - v.cx)); }
  L.n = Math.min(6, lit.length); for (let i = 0; i < L.n; i++) { const l = lit[i]; L.at.set([l.x, l.y, l.z + 0.2, 1.5 * l.s * l.w], 4 * i); L.col.set(l.c, 3 * i); }
}
/** Vị trí trên màn hình của bong bóng ước món ăn và bảng tên con đang chọn. */
function marks() {
  const want = life.fishes.filter((f) => f.seen && f.sp.wish && f.act === 'swim' && !f.hunt && !f.meal && !(f.bubble > 0) && /hungry|weak/.test(mood(rec(f.id)))).sort((a, b) => rec(a.id).food - rec(b.id).food), out = { wishes: [] };
  for (const w of wishes) { // kẻ săn đói nghĩ tới con mồi nó thèm
    if (!want.includes(w.f)) { w.k = Math.max(0, w.k - 0.06); if (w.k === 0) w.f = want.find((q) => !wishes.some((o) => o.f === q)) || null; } else w.k = Math.min(1, w.k + 0.05); const f = w.f; if (!f || w.k === 0 || !f.seen) continue; const [x, y] = R.toScreen(f.x + 0.5 * f.size * (f.side || 0), f.y + (f.side ? Math.min(0.95, (f.sp.tall || 0.95) + 0.06) : 0.7) * f.size, f.z); out.wishes.push({ x, y, k: w.k, food: SPECIES[f.kind].wish });
  }
  if (sel && sel.seen) { const [x, y] = R.toScreen(sel.x, sel.y - (sel.side ? Math.min(1.05, (sel.sp?.tall || 0.95) + 0.1) : 0.7) * sel.size, sel.z); out.tag = { x, y: y + 16, name: rec(sel.id).name }; } return out;
}
/** Quầng sáng của sứa và đèn câu, cùng bong bóng bọc quanh con được cứu. Con đang bị săn không có dấu gì quanh mình. */
function wraps() {
  for (const g of life.glows()) points.push(g.x, g.y, g.z + 0.12, (g.lure ? 0.52 : 1.5) * g.s, g.k * (g.lure ? 0.50 : 0.42) * (0.25 + 0.75 * clamp((-g.y - 6) / 8, 0, 1)), g.c[0], g.c[1], 5);
  const ring = (x, y, z, r, a) => points.push(x, y, z, r, a, 0, 0, 0);
  for (const f of life.fishes) { if (f.bubble > 0) { const k = Math.min(1, (9 - f.bubble) * 4), j = 1 + 0.03 * Math.sin(clock * 5); ring(f.x, f.y, f.z + 0.1, 1.45 * f.size * k * j, 1); } }
  for (const s of life.schools) if (s.shield > 0 && s.seen) for (let i = 0; i < s.n; i++) ring(s.X[i], s.Y[i], s.Z[i], 0.62 * s.sz[i] * Math.min(1, (9 - s.shield) * 4), 0.34);
}
const lit = [], one = new Float32Array(8 * 24), ID = new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);
function loop(now) {
  requestAnimationFrame(loop); const raw = now - last; last = now; if (raw > 0 && raw < 250) { stats.frames++; stats.ms += raw; if (raw > 25) { stats.slow++; late++; } avg += (raw - avg) * 0.03; }
  // Máy yếu thì giảm độ nét để giữ mượt. Nếu giảm mà không nhanh hơn (trình duyệt tự giới hạn tốc độ) thì trả lại độ nét cũ.
  if (stats.frames % 120 === 119) { if (!stats.locked) { if (trial && avg > trial.avg * 0.9 && late > trial.late * 0.5) { R.quality = trial.q; stats.locked = true; } else if ((avg > 21 || late > 9) && R.quality > 0.5) { trial = { avg, late, q: R.quality }; R.quality *= 0.85; } else trial = null; } late = 0; }
  const t0 = performance.now(); let dt = Math.min(raw / 1000, 0.1); while (dt > 1e-5) { const d = Math.min(dt, 1 / 60); step(d); dt -= d; } render(); stats.cpu += (performance.now() - t0 - stats.cpu) * 0.05;
  if ((tick += raw) > 5000) {
    const hungry = state.fish.map((f) => mood(f)); watched += tick; tick = 0; advance(state, Date.now()); if (watched > 60e3) share(); else save(); hud();
    const l = state.fish.filter((f, i) => mood(f) === 'hungry' && hungry[i] !== 'hungry' && life.fishes.some((q) => q.id === f.id && q.seen)); if (l.length) say(l.length > 1 ? `${l.length} con bắt đầu đói, đi kiếm ăn` : `${l[0].name} bắt đầu đói, đi ${SPECIES[l[0].sp].hunts ? 'tìm mồi' : 'kiếm ăn'}`);
  }
  let z = 0; while (z < 3 && cam.x > ZONES[z + 1][0]) z++; if (z !== zone) { if (zone >= 0) say(ZONES[z][1]); zone = z; }
}
async function main() {
  const t0 = performance.now(), mark = (k) => { (stats.marks ||= {})[k] = Math.round(performance.now() - t0); };
  R = new Renderer($('#tank')); const names = [...Object.keys(SPECIES), 'flora', 'reef', 'sea', 'props', 'ui'], bins = await Promise.all(names.map((n) => unpack(`#d-${n}`))); mark('unpack');
  names.forEach((n, i) => {
    const meta = JSON.parse($(`#m-${n}`).textContent); unmix(meta, bins[i]); R.load(meta, bins[i]);
    if (meta.anim) { const rows = Math.max(...Object.values(meta.clips).map((c) => c.at + c.frames)) + 1; models[n] = { meta, anim: new Float32Array(bins[i], meta.anim, rows * meta.stride) }; }
  }); mark('mesh');
  // createImageBitmap thay cho Image.decode(): decode() có lúc treo tới 10 giây
  const pic = async (id, flip) => { const [head, body] = $(`#t-${id}`).textContent.split(','); return createImageBitmap(new Blob([bytes(body)], { type: head.slice(5, head.indexOf(';')) }), { imageOrientation: flip ? 'flipY' : 'none', colorSpaceConversion: 'none', premultiplyAlpha: 'none' }); };
  await Promise.all([...Object.keys(SPECIES), 'flora'].flatMap((n) => [[n, { srgb: true }], [`${n}_n`, { srgb: false }]]).concat(['ripple', 'grain', 'rock', 'polyp', 'wood'].map((n) => [n, { srgb: false, tile: true }])).map(async ([n, o]) => R.texture(n, await pic(n, !o.tile), o))); mark('texture');
  ui = new UI(R, new Letters(R, JSON.parse($('#m-font').textContent), await unpack('#d-font')), { models, camX: () => cam.x, info: () => info, sound: () => state.sound, zone: () => zone }); ui.W = innerWidth; ui.H = innerHeight;
  plants = buildPlants(R); decor = new Decor({ R, plants, list: () => state.decor.filter((o) => DECOR[o.k]) }); decor.refresh(); drawGround = buildGround(R, plants.spots); life.h.part = Math.min(innerWidth, innerHeight) < 600 ? 0.4 : 1; if (innerWidth < innerHeight) cam.x = -39.4; mark('world');
  frame(); life.populate(); bindUI(); hud(); document.body.classList.add('ready'); if (!read(KEY)) setTimeout(() => say(matchMedia('(pointer: coarse)').matches ? 'Vuốt để khám phá, chụm hai ngón để phóng to' : 'Kéo chuột để khám phá, cuộn để phóng to'), 1200); save();
  sync.connect(window.claude).catch((e) => console.warn(e)); requestAnimationFrame((t) => { last = t; mark('frame'); loop(t); });
  window.__game = { life, get fishes() { return life.fishes; }, get sel() { return sel; }, get school() { return life.schools; }, plants, decor, arrange, place, openChest, release, select, cam, stats, step, render, tap, unfollow, rec, R, ui, sound, ground, fx, get state() { return state; }, hud };
}
main().catch((e) => { console.error(e); $('#load').textContent = 'Trình duyệt này không hiển thị được biển 3D. Hãy thử Chrome, Safari hoặc Edge bản mới.'; });
