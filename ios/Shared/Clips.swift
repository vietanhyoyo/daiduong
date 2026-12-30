// Sinh tự động bởi tools/make_sprites.py, đừng sửa tay.
import CoreGraphics

struct Clip: Hashable, Sendable {
    let name: String
    let frames: Int
    let loops: Bool
    /// Kích thước khung đã cắt và độ lệch so với tâm cá, tính bằng point.
    let size: CGSize
    let offset: CGSize

    /// Tốc độ của bộ ảnh. 30 chia hết 60 Hz nên mỗi khung hiện đều nhau.
    static let fps = 30
    func image(_ index: Int) -> String { name + (index < 10 ? "_0" : "_") + String(index) }

    static let swim = Clip(name: "Swim", frames: 30, loops: true, size: CGSize(width: 97, height: 76), offset: CGSize(width: -7.33, height: -0.50))
    static let chase = Clip(name: "Chase", frames: 15, loops: true, size: CGSize(width: 97, height: 71), offset: CGSize(width: -6.33, height: -0.33))
    static let turn = Clip(name: "Turn", frames: 30, loops: false, size: CGSize(width: 107, height: 78), offset: CGSize(width: 5.33, height: -0.83))
    static let eat = Clip(name: "Eat", frames: 50, loops: false, size: CGSize(width: 105, height: 78), offset: CGSize(width: -3.67, height: 0.50))
    static let happy = Clip(name: "Happy", frames: 60, loops: false, size: CGSize(width: 112, height: 110), offset: CGSize(width: -0.83, height: -2.83))
}
