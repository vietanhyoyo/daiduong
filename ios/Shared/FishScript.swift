import Foundation

/// Nơi cá ở trong bể: x = 0...1 từ mép trái tới mép phải cá tới được, y theo bề cao bể.
struct FishSpot: Hashable, Sendable {
    var x: Double
    var y: Double

    /// Cá nhỏ lại trong widget 2x2 để có chỗ bơi.
    static func scale(in size: CGSize) -> CGFloat { size.width < 200 ? 0.8 : 1 }

    func point(in size: CGSize) -> CGPoint {
        let margin = 53 * Self.scale(in: size)
        return CGPoint(x: margin + (size.width - 2 * margin) * x, y: size.height * y)
    }

    func mixed(_ other: FishSpot, _ k: Double) -> FishSpot {
        let k = min(max(k, 0), 1)
        return FishSpot(x: x + (other.x - x) * k, y: y + (other.y - y) * k)
    }
}

/// Mồi rơi xuống đúng chỗ miệng cá sẽ tới. `height` 1 là trên mặt nước, 0 là chạm miệng.
struct FoodDrop: Hashable, Sendable {
    let bite: FishSpot
    let flipped: Bool
    var height: Double

    func point(in size: CGSize) -> CGPoint {
        let s = FishSpot.scale(in: size), fish = bite.point(in: size)
        let sway = 7 * sin(height * 9) * height
        return CGPoint(x: fish.x + (flipped ? -38 : 38) * s + sway, y: (fish.y + 10 * s) * (1 - height) - 14 * height)
    }
}

/// Một chặng của cá. Widget không có vòng lặp game, nên mọi chuyển động được tính sẵn thành các chặng theo giờ.
struct FishStep: Hashable, Sendable {
    let id: Int
    /// Giây bắt đầu, tính từ đầu vòng bơi hoặc từ lúc bấm cho ăn.
    let at: TimeInterval
    let duration: TimeInterval
    let clip: Clip
    /// Ảnh gốc nhìn sang phải; lật để nhìn sang trái.
    let flipped: Bool
    let from: FishSpot
    let to: FishSpot
    /// Clip đã chạy sẵn bao lâu khi chặng bắt đầu (cá đang quay đầu dở thì quay nốt).
    var clipLead: TimeInterval = 0
    /// Vị trí mồi khi hết chặng.
    var food: FoodDrop?

    /// Vòng bơi qua lại 10 giây, không có chặng nào đứng yên.
    /// Đổi các chặng này thì phải chạy lại tools/make_swim_fonts.sh, vì widget nhúng sẵn đường bơi trong font.
    static let roamPeriod: TimeInterval = 10
    static let roaming: [FishStep] = {
        let legs: [(TimeInterval, TimeInterval, Clip, Bool, Double, Double)] = [
            (0, 2, .swim, false, 0.50, 0.43), (2, 1.8, .swim, false, 0.95, 0.50), (3.8, 1, .turn, false, 1.00, 0.53),
            (4.8, 2, .swim, true, 0.50, 0.57), (6.8, 1.8, .swim, true, 0.05, 0.49), (8.6, 1, .turn, true, 0.00, 0.46),
            (9.6, 0.4, .swim, false, 0.10, 0.45),
        ]
        return legs.enumerated().map { i, l in
            let p = legs[(i + legs.count - 1) % legs.count]
            return FishStep(id: 100 + i, at: l.0, duration: l.1, clip: l.2, flipped: l.3, from: FishSpot(x: p.4, y: p.5), to: FishSpot(x: l.4, y: l.5))
        }
    }()

    static func roam(phase: TimeInterval) -> FishStep { roaming.last { $0.at <= phase } ?? roaming[0] }
    func spot(at t: TimeInterval) -> FishSpot { from.mixed(to, (t - at) / duration) }
}

/// Một lần cho ăn. `phase` là chỗ cá đang bơi tới lúc bấm, nhờ đó cá đuổi mồi từ đúng chỗ ấy.
struct Feeding: Codable, Hashable, Sendable {
    let date: Date
    let phase: TimeInterval

    static let length: TimeInterval = 7
    private static let biteAt: TimeInterval = 3

    /// Trả về nil nếu cá còn đang ăn viên trước.
    static func start(_ now: Date, after previous: Feeding?) -> Feeding? {
        if let previous, case let t = now.timeIntervalSince(previous.date), t >= 0, t < length { return nil }
        return Feeding(date: now, phase: FishMoment.roamPhase(now, feeding: previous))
    }

    /// Ăn xong cá bơi tiếp từ chỗ đớp mồi, theo đúng hướng đang nhìn.
    var endPhase: TimeInterval { Self.bitePhase(flipped: steps[steps.count - 1].flipped) }

    /// Lúc vòng bơi đi qua chỗ đớp: 80% bể khi bơi sang phải, 20% khi bơi sang trái.
    private static func bitePhase(flipped: Bool) -> TimeInterval {
        let leg = FishStep.roaming[flipped ? 4 : 1], x = flipped ? 0.2 : 0.8
        return leg.at + leg.duration * (x - leg.from.x) / (leg.to.x - leg.from.x)
    }

    var steps: [FishStep] {
        var out: [FishStep] = []
        let now = FishStep.roam(phase: phase)
        var spot = now.spot(at: phase), flipped = now.flipped, t: TimeInterval = 0
        var turning: (duration: TimeInterval, lead: TimeInterval)?
        if now.clip == .turn {
            // Đang quay đầu dở: quay cho xong.
            let left = now.at + now.duration - phase
            if left > 0.1 { turning = (left, now.duration - left) } else { flipped.toggle() }
        } else if flipped ? spot.x < 0.45 : spot.x > 0.55 {
            // Phía trước hết chỗ: mồi rơi phía sau, cá quay lại tìm.
            turning = (1, 0)
        }
        let facing = turning == nil ? flipped : !flipped
        let phase = Self.bitePhase(flipped: facing), bite = FishStep.roam(phase: phase).spot(at: phase)
        func food(_ time: TimeInterval) -> FoodDrop { FoodDrop(bite: bite, flipped: facing, height: 1 - time / Self.biteAt) }
        func add(_ length: TimeInterval, _ clip: Clip, _ to: FishSpot, _ flip: Bool, lead: TimeInterval = 0, drop: FoodDrop?) {
            out.append(FishStep(id: out.count + 1, at: t, duration: length, clip: clip, flipped: flip, from: spot, to: to, clipLead: lead, food: drop))
            spot = to
            t += length
        }
        if let turning {
            let drift = FishSpot(x: min(max(spot.x + (facing ? -0.03 : 0.03), 0), 1), y: spot.y)
            add(turning.duration, .turn, drift, flipped, lead: turning.lead, drop: food(turning.duration))
        }
        let half = (Self.biteAt - t) / 2
        var middle = spot.mixed(bite, 0.45)
        middle.y -= 0.05
        add(half, .chase, middle, facing, drop: food(t + half))
        add(half, .chase, bite, facing, drop: food(Self.biteAt))
        let ahead = facing ? -0.03 : 0.03
        add(2, .eat, FishSpot(x: bite.x + ahead, y: bite.y - 0.02), facing, drop: nil)
        add(2, .happy, bite, facing, drop: nil)
        return out
    }
}

/// Cá đang ở chặng nào vào một thời điểm. App và widget cùng dùng nên luôn khớp nhau.
struct FishMoment: Sendable {
    let step: FishStep
    let start: Date

    static func at(_ now: Date, feeding: Feeding?) -> FishMoment {
        if let feeding, case let t = now.timeIntervalSince(feeding.date), t >= 0, t < Feeding.length {
            let steps = feeding.steps, s = steps.last { $0.at <= t } ?? steps[0]
            return FishMoment(step: s, start: feeding.date + s.at)
        }
        let t = roamPhase(now, feeding: feeding), s = FishStep.roam(phase: t)
        return FishMoment(step: s, start: now + (s.at - t))
    }

    static func roamPhase(_ now: Date, feeding: Feeding?) -> TimeInterval {
        var t = now.timeIntervalSinceReferenceDate
        if let feeding, now >= feeding.date { t = now.timeIntervalSince(feeding.date) - Feeding.length + feeding.endPhase }
        return t.truncatingRemainder(dividingBy: FishStep.roamPeriod)
    }

    /// Mọi chặng bắt đầu trong khoảng `now ..< end`; chặng đầu là chặng đang diễn ra.
    static func upcoming(from now: Date, until end: Date, feeding: Feeding?) -> [(date: Date, moment: FishMoment)] {
        var out: [(date: Date, moment: FishMoment)] = []
        var t = now
        while t < end {
            // Cộng 1 ms để sai số làm tròn không khiến mốc giờ rơi lại chặng trước.
            let m = at(t + 0.001, feeding: feeding)
            out.append((t, m))
            t = m.start + m.step.duration
        }
        return out
    }

    func spot(_ now: Date) -> FishSpot { step.spot(at: step.at + now.timeIntervalSince(start)) }
    var clipStart: Date { start - step.clipLead }
}
