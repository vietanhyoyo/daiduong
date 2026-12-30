import Foundation
// In đường bơi từng khung (20 khung/giây) từ chính FishScript.swift, để font luôn khớp với app.
for (name, w) in [("M", 338.0), ("S", 158.0)] {
    let size = CGSize(width: w, height: 158)
    for k in 0..<200 {
        let t = (Double(k) + 0.5) / 20, s = FishStep.roam(phase: t), p = s.spot(at: t).point(in: size)
        let f = s.clip == .turn ? min(19, Int((t - s.at) * 20)) : k % 20
        print(name, k, s.clip.name, f, s.flipped ? 1 : 0, p.x, p.y, FishSpot.scale(in: size))
    }
}
