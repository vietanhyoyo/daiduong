"""8 animation của cá nóc mít, 24 khung/giây. Được build_puffer.py nạp vào (dùng chung ARM, math, bpy).

Mỗi action tự đặt đủ mọi kênh, nên phát riêng hay ghép trên NLA đều cho cùng kết quả.
Vòng lặp: khung cuối trùng khung đầu, khoảng phát là [0, T).
"""
BONES = ["root", "body", "tail_01", "tail_02", "tailfin_01", "tailfin_02", "dorsal_01", "dorsal_02", "anal_01", "anal_02",
         "pec_01_L", "pec_02_L", "pec_01_R", "pec_02_R"]
AX = {"x": 0, "y": 1, "z": 2}


class Act:
    def __init__(self, name, T, loop, label):
        self.T, self.loop = T, loop
        ARM.animation_data_create()
        self.a = bpy.data.actions.new(name)
        self.a.use_fake_user = True
        ARM.animation_data.action = self.a
        self.a["label"], self.a["loop"], self.a["frames"] = label, loop, T
        for b in BONES:
            pb = ARM.pose.bones[b]
            pb.rotation_euler = (0, 0, 0)
            pb.keyframe_insert("rotation_euler", frame=0)
            if b in ("root", "body"):
                pb.location = (0, 0, 0)
                pb.keyframe_insert("location", frame=0)
        for k in SLIDERS:
            self.prop(k, {0: 0.0})

    def rot(self, b, ax, keys):
        pb = ARM.pose.bones[b]
        for f, v in keys.items():
            pb.rotation_euler[AX[ax]] = math.radians(v)
            pb.keyframe_insert("rotation_euler", index=AX[ax], frame=f)

    def loc(self, b, ax, keys):
        pb = ARM.pose.bones[b]
        for f, v in keys.items():
            pb.location[AX[ax]] = v
            pb.keyframe_insert("location", index=AX[ax], frame=f)

    def prop(self, k, keys):
        for f, v in keys.items():
            ARM[k] = float(v)
            ARM.keyframe_insert(f'["{k}"]', frame=f)

    def wave(self, fn, tgt, amp, phase=0.0, cycles=1, base=0.0, env=None):
        """Dao động hình sin. Đặt khóa tràn ra hai đầu để chỗ nối vòng lặp mượt."""
        T = self.T
        step = max(1, round(T / cycles / 8))
        pad = step * 2 if self.loop else 0
        frames = sorted(set(list(range(-pad, T + pad + 1, step)) + [0, T]))
        w = lambda f: base + amp * (env(f) if env else 1) * math.sin(2 * math.pi * cycles * f / T + math.radians(phase))
        keys = {f: w(f) for f in frames}
        fn(*tgt, keys)

    def swim(self, amp=1.0, cycles=1, fins=1.0, fin_cycles=2, env=None, body=True, pec_base=0.0, droop=0.0):
        """Sóng truyền từ thân ra đuôi, vây ngực quạt, vây lưng và vây hậu môn đung đưa."""
        if body:
            self.wave(self.rot, ("body", "z"), 4.5 * amp, 165, cycles, env=env)
            self.wave(self.rot, ("body", "x"), 2.5 * amp, 90, cycles, env=env)
        for b, a, ph in (("tail_01", 13, 0), ("tail_02", 17, -50), ("tailfin_01", 22, -95), ("tailfin_02", 20, -145)):
            self.wave(self.rot, (b, "z"), a * amp, ph, cycles, env=env)
        for b, a, ph in (("dorsal_01", 13, 0), ("dorsal_02", 16, -70), ("anal_01", -13, 0), ("anal_02", -16, -70)):
            self.wave(self.rot, (b, "x"), a * fins, ph, fin_cycles)
        for s, sg in (("L", -1), ("R", 1)):
            self.wave(self.rot, (f"pec_01_{s}", "z"), 26 * fins * sg, 0, fin_cycles, base=(-6 + pec_base) * sg)
            self.wave(self.rot, (f"pec_02_{s}", "z"), 24 * fins * sg, -75, fin_cycles)
            self.wave(self.rot, (f"pec_01_{s}", "x"), 10 * fins * sg, 90, fin_cycles, base=-droop * sg)


# 1. BƠI ------------------------------------------------------------- lặp, 1 giây
A = Act("AN_Puffer_Swim", 24, True, "Bơi")
A.swim()
A.wave(A.loc, ("root", "z"), 0.035, 0)
A.wave(A.rot, ("root", "y"), 2.0, 70)
A.wave(A.prop, ("puff",), 0.025, 30, base=0.02)

# 2. QUAY ĐẦU --------------------------------------------------------- từ nhìn phải sang nhìn trái
A = Act("AN_Puffer_Turn", 18, False, "Quay đầu")
END = -(180 - 2 * (90 - 0) + 2 * (90 - VIEW_YAW))  # đối xứng qua hướng nhìn thẳng vào camera
A.swim(amp=0.0, fins=0.9, fin_cycles=3, body=False)
A.rot("root", "z", {0: 0, 3: 7, 14: END - 7, 18: END})
A.rot("root", "x", {0: 0, 4: -4, 9: -13, 15: 3, 18: 0})
A.loc("root", "z", {0: 0, 4: -0.03, 10: 0.07, 18: 0})
for b, k, d in (("tail_01", 24, 0), ("tail_02", 28, 1), ("tailfin_01", 30, 2), ("tailfin_02", 28, 3)):
    A.rot(b, "z", {0: 0, 2 + d: -k * 0.5, 7 + d: k, 13 + min(d, 2): -k * 0.45, 18: 0})
A.prop("look_yaw", {0: 0, 3: -18, 10: -14, 16: 0, 18: 0})
A.prop("lid_up", {0: 0, 5: 0.0, 7: 0.62, 9: 0.62, 12: 0.0, 18: 0})
A.prop("lid_lo", {0: 0, 5: 0.0, 7: 0.25, 9: 0.25, 12: 0.0, 18: 0})
A.prop("puff", {0: 0.02, 9: 0.06, 18: 0.02})

# 3. ĐUỔI MỒI --------------------------------------------------------- lặp, nửa giây
A = Act("AN_Puffer_Chase", 12, True, "Đuổi mồi")
A.swim(amp=1.55, cycles=1, fins=0.75, fin_cycles=2, pec_base=22)
A.wave(A.loc, ("root", "x"), 0.03, 90, base=0.08)
A.wave(A.loc, ("root", "z"), 0.02, 0, 2)
A.wave(A.rot, ("root", "y"), 1.5, 0, base=-3)
A.wave(A.prop, ("mouth_open",), 0.10, 0, base=0.50)
A.prop("thin", {0: 0.25})
A.prop("lid_up", {0: 0.17})
A.prop("lid_lo", {0: 0.10})
A.prop("lid_tilt", {0: -0.75})
A.prop("look_yaw", {0: -6})

# 4. ĂN --------------------------------------------------------------- lấy đà, đớp, nhai, nuốt
A = Act("AN_Puffer_Eat", 40, False, "Ăn")
A.swim(amp=0.8, cycles=2, fins=0.8, fin_cycles=4, body=False)
A.loc("root", "x", {0: 0, 5: -0.13, 9: 0.26, 12: 0.20, 28: 0.02, 40: 0})
A.loc("root", "z", {0: 0, 5: -0.03, 9: 0.03, 14: 0.0, 33: 0.03, 40: 0})
A.rot("root", "y", {0: 0, 5: 6, 9: -9, 12: 3, 16: 0, 34: -4, 40: 0})
A.rot("body", "z", {0: 0, 5: -4, 9: 0, 40: 0})
A.prop("mouth_open", {0: 0, 5: 0.25, 8: 1.12, 10: 0.95, 12: 0.0, 15: 0.42, 18: 0.0, 21: 0.38, 24: 0.0, 27: 0.28, 30: 0.0, 40: 0})
A.prop("puff", {0: 0.02, 5: -0.03, 9: 0.03, 12: 0.17, 15: 0.09, 18: 0.17, 21: 0.09, 24: 0.16, 27: 0.08, 30: 0.13, 34: 0.05, 40: 0.02})
A.prop("lid_up", {0: 0, 8: 0.0, 11: 0.50, 14: 0.24, 33: 0.24, 40: 0})
A.prop("lid_lo", {0: 0, 8: 0.0, 11: 0.36, 14: 0.58, 33: 0.58, 40: 0})
A.prop("look_yaw", {0: -6, 9: -4, 16: 0})

# 5. VUI --------------------------------------------------------------- phồng tròn, gai dựng, lắc lư
A = Act("AN_Puffer_Happy", 60, False, "Vui: phồng tròn")
flutter = lambda f: 0.35 + 0.65 * sstep(8, 16, f) * (1 - sstep(48, 58, f))
A.swim(amp=0.55, cycles=3, fins=0.85, fin_cycles=10, body=False)
A.prop("puff", {0: 0.02, 6: -0.10, 14: 1.10, 18: 0.94, 22: 1.03, 26: 0.99, 42: 1.0, 45: 1.05, 53: -0.06, 60: 0.02})
A.prop("thin", {0: 0, 6: 0.35, 11: 0, 60: 0})
A.prop("mouth_open", {0: 0, 5: 0.55, 9: 0.30, 13: 0, 43: 0, 46: 0.42, 51: 0.30, 56: 0, 60: 0})
A.prop("lid_up", {0: 0, 4: 0, 7: 0.50, 12: 0.22, 42: 0.22, 50: 0.0, 60: 0})
A.prop("lid_lo", {0: 0, 4: 0.0, 7: 0.34, 12: 0.61, 42: 0.61, 50: 0.10, 60: 0})
A.loc("root", "z", {0: 0, 6: -0.07, 15: 0.09, 24: 0.05, 34: 0.10, 43: 0.07, 53: -0.02, 60: 0})
A.rot("root", "x", {0: 0, 14: 0, 19: 9, 25: -9, 31: 8, 37: -7, 43: 0, 60: 0})
A.rot("root", "z", {0: 0, 14: 0, 22: -8, 31: 6, 40: -4, 48: 0, 60: 0})
A.loc("root", "x", {0: 0, 45: 0, 52: -0.10, 60: 0})

# 6. ĐÓI --------------------------------------------------------------- lặp, 2 giây
A = Act("AN_Puffer_Hungry", 48, True, "Đói")
A.swim(amp=0.55, cycles=1, fins=0.5, fin_cycles=2, droop=10)
A.wave(A.loc, ("root", "z"), 0.03, 0, base=-0.07)
A.wave(A.rot, ("root", "y"), 2.0, 60, base=7)
A.wave(A.prop, ("thin",), 0.12, 0, base=0.92)
A.prop("mouth_sad", {-6: 1.0, 0: 1.0, 20: 1.0, 27: 0.4, 34: 1.0, 48: 1.0, 54: 1.0})
A.prop("mouth_open", {-6: 0.0, 0: 0.0, 20: 0.0, 27: 0.38, 34: 0.0, 48: 0.0, 54: 0.0})
A.prop("lid_up", {-6: 0.24, 0: 0.24, 8: 0.24, 11: 0.62, 14: 0.26, 36: 0.20, 48: 0.24, 54: 0.24})
A.prop("lid_lo", {-6: 0.05, 0: 0.05, 8: 0.05, 11: 0.25, 14: 0.05, 48: 0.05, 54: 0.05})
A.prop("lid_tilt", {0: 1.0})
A.prop("look_pitch", {-6: 6, 0: 6, 14: 6, 24: 17, 36: 15, 48: 6, 54: 6})
A.prop("look_yaw", {0: -14})
A.prop("pale", {0: 0.22})

# 7. LẢ ---------------------------------------------------------------- lặp, 2,5 giây
A = Act("AN_Puffer_Weak", 60, True, "Lả vì đói lâu")
A.swim(amp=0.22, cycles=1, fins=0.22, fin_cycles=1, droop=24, pec_base=10)
A.wave(A.loc, ("root", "z"), 0.025, 0, base=-0.20)
A.wave(A.rot, ("root", "x"), 3.0, 40, base=-15)
A.wave(A.rot, ("root", "y"), 1.5, 100, base=6)
A.wave(A.prop, ("thin",), 0.10, 0, base=1.02)
A.prop("mouth_sad", {0: 0.8})
A.wave(A.prop, ("mouth_open",), 0.12, -90, base=0.14)
A.prop("lid_up", {-6: 0.40, 0: 0.40, 20: 0.42, 27: 0.62, 38: 0.62, 46: 0.41, 60: 0.40, 66: 0.40})
A.prop("lid_lo", {-6: 0.12, 0: 0.12, 20: 0.12, 27: 0.25, 38: 0.25, 46: 0.12, 60: 0.12, 66: 0.12})
A.prop("lid_tilt", {0: 0.9})
A.prop("look_pitch", {0: -10})
A.prop("look_yaw", {0: -8})
A.prop("pale", {0: 0.60})

# 8. TỪ CHỐI ----------------------------------------------------------- nhắm mắt, lắc đầu
A = Act("AN_Puffer_Refuse", 40, False, "Từ chối ăn")
A.swim(amp=0.5, cycles=2, fins=0.6, fin_cycles=4, body=False)
A.rot("root", "z", {0: 0, 5: 4, 9: -22, 14: 20, 19: -20, 24: 16, 29: -6, 35: 0, 40: 0})
A.rot("root", "y", {0: 0, 6: -8, 28: -8, 36: 0, 40: 0})
for b, k, d in (("tail_01", 12, 1), ("tail_02", 14, 2), ("tailfin_01", 16, 3)):
    A.rot(b, "z", {0: 0, 9 + d: k, 14 + d: -k, 19 + d: k, 24 + d: -k * 0.7, 33: 0, 40: 0})
A.loc("root", "x", {0: 0, 7: -0.08, 28: -0.08, 38: 0, 40: 0})
A.prop("puff", {0: 0.02, 6: 0.22, 28: 0.20, 36: 0.02, 40: 0.02})
A.prop("lid_up", {0: 0, 4: 0.60, 26: 0.60, 30: 0.0, 40: 0})
A.prop("lid_lo", {0: 0, 4: 0.33, 26: 0.33, 30: 0, 40: 0})
A.prop("lid_tilt", {0: 0, 4: -0.25, 26: -0.25, 31: 0, 40: 0})
A.prop("mouth_sad", {0: 0, 5: 1.0, 27: 1.0, 35: 0, 40: 0})

# ---------------------------------------------------------------------- xếp lên NLA để bấm Space là xem lần lượt
ORDER = [("Swim", 3), ("Turn", 1), ("Chase", 5), ("Eat", 1), ("Happy", 1), ("Hungry", 2), ("Weak", 2), ("Refuse", 1)]
ARM.animation_data.action = None
track = ARM.animation_data.nla_tracks.new()
track.name = "Xem thử tất cả"
at = 1
for nm, rep in ORDER:
    act = bpy.data.actions[f"AN_Puffer_{nm}"]
    T = act["frames"]
    st = track.strips.new(nm, at, act)
    if st.action_slot is None:
        st.action_slot = act.slots[0]
    st.action_frame_start, st.action_frame_end = 0, T
    st.repeat = rep
    st.extrapolation = "NOTHING"
    st.frame_start, st.frame_end = at, at + T * rep
    act.use_frame_range = True
    act.frame_start, act.frame_end = 0, T
    act.use_cyclic = bool(act["loop"])
    bpy.context.scene.timeline_markers.new(act["label"], frame=at)
    at += T * rep + (6 if nm != ORDER[-1][0] else 0)
bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, at
bpy.context.scene.frame_set(1)
