// Lưu chung giữa các máy khi game chạy trên claude.ai. Mở bằng file hay nơi khác thì không có kho này, game vẫn lưu trên máy.
// Nguyên tắc: chưa đọc được bản đã lưu thì không ghi gì, để máy mới không đè mất cá đã lớn.
export class Sync {
  /** game: { load(remote) thay trạng thái, state() lấy trạng thái, replay(events) cho ăn lại những lần vừa ăn } */
  constructor(game) { this.game = game; this.loadedAct = game.state().act || 0; this.pending = []; this.ready = false; this.busy = false; this.dirty = false; }
  async connect(claude) {
    if (!claude?.use) return; const [db, user] = await Promise.all([claude.use('db'), claude.use('user')]); const id = db && user && await user.id(); if (!id) return;
    this.doc = db.doc(`data/users/${id}/ocean`); this.old = db.doc(`data/users/${id}/fish`); // bản 1 lưu ở đây, chỉ đọc, không ghi đè
    this.doc.onSnapshot((s) => this.receive(s).catch((e) => console.warn('Chưa đọc được bản lưu', e)), (e) => console.warn('Không đọc được bản lưu chung', e));
  }
  async receive(snap) {
    if (snap.metadata?.fromCache) return; let r = snap.exists ? snap.data() : null;
    if (!this.ready) {
      if (!r) { const o = await this.old.get(); if (o.metadata?.fromCache && !o.exists) return; if (o.exists) r = o.data(); }
      if (this.ready) return; this.ready = true; const st = this.game.state();
      if (r && r.act > this.loadedAct) { this.game.load(r); this.game.replay(this.pending); this.push(); } else if ((st.act || 0) > (r ? r.act : 0) || (r && !snap.exists)) this.push(); this.pending = [];
    } else if (r && r.act > (this.game.state().act || 0)) this.game.load(r);
  }
  /** Gọi sau mỗi hành động của người chơi. */
  changed(event) { if (!this.ready) { if (event) this.pending.push(event); return; } this.push(); }
  async push() {
    this.dirty = true; if (this.busy) return; this.busy = true;
    try { while (this.dirty) { this.dirty = false; await this.doc.set(JSON.parse(JSON.stringify(this.game.state()))); } } catch (e) { console.warn('Chưa lưu chung được', e); } finally { this.busy = false; }
  }
}
