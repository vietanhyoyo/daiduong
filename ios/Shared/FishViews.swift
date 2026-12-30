import SwiftUI
import WidgetKit

enum Technique: String, CaseIterable, Sendable {
    /// Cá bơi mãi trong một cảnh, nhờ font màu và đồng hồ đếm giây.
    case swim
    /// Chỉ dùng animation chính thức: cá và bể đứng yên giữa các bước. Phương án lùi.
    case official
}

/// Trọn vòng bơi 10 giây trong một cảnh. Font thứ s vẽ sẵn cá ở giây s/20 của mỗi 2 giây, đúng vị trí trong bể;
/// chữ số cuối của đồng hồ chọn đang ở 2 giây thứ mấy. Tạo font bằng tools/make_swim_fonts.sh.
struct SwimLoop: View {
    /// Lúc vòng bơi ở giây 0.
    let start: Date
    private let fps = 20.0

    var body: some View {
        GeometryReader { g in
            let family = g.size.width < 200 ? "S" : "M"
            ZStack {
                ForEach(0..<40, id: \.self) { s in
                    let on = start - 600 + Double(s) / fps
                    BlinkMask(start: on, side: g.size.width, font: "Swim" + family + (s < 10 ? "0" : "") + String(s))
                        // Gối 15 ms để không có khe trống giữa hai khung.
                        .mask { BlinkMask(start: on + 1 / fps + 0.015 - 1, side: g.size.width) }
                }
            }
            .frame(width: g.size.width, height: g.size.height)
            .clipped()
        }
    }
}

/// Ô vuông hiện 1 giây, ẩn 1 giây, tính từ `start`.
struct BlinkMask: View {
    let start: Date
    let side: CGFloat
    var font = "FishBlink"
    var body: some View {
        Text(start, style: .timer)
            .font(.custom(font, fixedSize: side))
            .lineLimit(1)
            .multilineTextAlignment(.center)
            .frame(width: side, height: side)
    }
}

/// Con cá đang phát một clip. `start` là lúc clip bắt đầu.
struct FishSprite: View {
    let clip: Clip
    let start: Date
    /// Mốc chung cho clip lặp, giữ nguyên qua các chặng để cá không khựng khi đổi chặng.
    let loopStart: Date
    let technique: Technique

    private var side: CGFloat { max(clip.size.width, clip.size.height).rounded(.up) }
    /// Clip một lần (đớp, phồng) giữ 10 khung/giây trong widget để tiết kiệm bộ nhớ.
    private var fps: Int {
        if clip == .turn { return 15 }
        guard clip.loops else { return 10 }
        return 15
    }
    private var stride: Int { Clip.fps / fps }
    private var frameTime: TimeInterval { 1 / Double(fps) }
    /// Hai khung liền nhau gối lên nhau 30 ms. Không gối thì các đồng hồ lệch vài ms làm cá nhấp nháy biến mất (đo trên Mac: 1,6% số lần chụp).
    /// Quay đầu đổi hình nhanh, gối lâu sẽ lộ hai con cá, nên chỉ gối 8 ms.
    private var overlap: TimeInterval { clip == .turn ? 0.008 : 0.03 }
    /// Lùi 10 phút để mọi đồng hồ đều đang đếm lên; 600 giây chẵn nên không lệch pha.
    private var epoch: Date {
        let t = clip.loops ? (loopStart.timeIntervalSinceReferenceDate / 2).rounded(.down) * 2 : start.timeIntervalSinceReferenceDate
        return Date(timeIntervalSinceReferenceDate: t - 600)
    }

    var body: some View {
        ZStack {
            switch technique {
            case .swim:
                clock
            case .official:
                image(clip.loops ? 3 : clip.frames / 2)
            }
        }
        .frame(width: clip.size.width, height: clip.size.height)
        .offset(clip.offset)
    }

    private var clock: some View {
        ForEach(0..<(2 * fps), id: \.self) { slot in
            let on = Double(slot) * frameTime
            image(clip.loops ? slot * stride % clip.frames : min(slot * stride, clip.frames - 1))
                .mask { BlinkMask(start: epoch + on, side: side) }
                .mask { BlinkMask(start: epoch + on + frameTime + overlap - 1, side: side) }
        }
    }

    private func image(_ index: Int) -> some View {
        Image(clip.image(index)).widgetAccentedRenderingMode(.fullColor)
    }
}

/// Cả bể 3D (nước, cát, rong, bọt khí) là 20 khung đặc phủ kín, lặp trong 2 giây.
/// Khung sau che hẳn khung trước nên mỗi khung chỉ cần một đồng hồ, không cần gối nhau.
struct TankLoop: View {
    static let frames = 20
    let loopStart: Date
    let animated: Bool

    var body: some View {
        GeometryReader { g in
            ZStack {
                frame(0, g.size)
                if animated {
                    let half = Self.frames / 2, side = g.size.width.rounded(.up), t0 = epoch
                    ForEach(1..<half, id: \.self) { i in
                        frame(i, g.size).mask { BlinkMask(start: t0 + Double(i) / 10, side: side) }
                    }
                    ZStack {
                        ForEach(half..<Self.frames, id: \.self) { i in
                            frame(i, g.size).mask { BlinkMask(start: t0 + Double(i) / 10, side: side) }
                        }
                    }
                    .mask { BlinkMask(start: t0 + 1, side: side) }
                }
            }
        }
    }

    private var epoch: Date { Date(timeIntervalSinceReferenceDate: (loopStart.timeIntervalSinceReferenceDate / 2).rounded(.down) * 2 - 600) }

    private func frame(_ i: Int, _ size: CGSize) -> some View {
        Image("TankW" + (i < 10 ? "_0" : "_") + String(i)).resizable().widgetAccentedRenderingMode(.fullColor)
            .scaledToFill().frame(width: size.width, height: size.height).clipped()
    }
}

struct FoodPellet: View {
    static let frames = 30
    var frame = 4
    var body: some View {
        Image("Food" + (frame < 10 ? "_0" : "_") + String(frame)).resizable().widgetAccentedRenderingMode(.fullColor)
            .frame(width: 26, height: 26)
    }
}

struct TankView: View {
    let step: FishStep
    let stepStart: Date
    let loopStart: Date
    /// Thời gian còn lại của chặng khi chặng này hiện ra.
    let travel: TimeInterval
    let technique: Technique

    private struct Pose: Hashable { let clip: Clip; let flipped: Bool }

    var body: some View {
        GeometryReader { g in
            TankLoop(loopStart: loopStart, animated: technique != .official)
            if step.id >= 100, technique == .swim {
                SwimLoop(start: stepStart - step.clipLead - step.at).transition(.identity)
            } else {
                FishSprite(clip: step.clip, start: stepStart, loopStart: loopStart, technique: technique)
                    .scaleEffect(x: step.flipped ? -FishSpot.scale(in: g.size) : FishSpot.scale(in: g.size), y: FishSpot.scale(in: g.size))
                    .id(Pose(clip: step.clip, flipped: step.flipped))
                    .transition(.identity)
                    .position(step.to.point(in: g.size))
                    .animation(.linear(duration: travel), value: step)
            }
            if let food = step.food {
                FoodPellet(frame: step.id * 7 % FoodPellet.frames)
                    .rotationEffect(.degrees(Double(step.id) * 70))
                    .position(food.point(in: g.size))
                    .transition(.asymmetric(insertion: .move(edge: .top), removal: .opacity.animation(.easeIn(duration: 0.12).delay(0.32))))
                    .animation(.linear(duration: travel), value: step)
            }
        }
    }
}
