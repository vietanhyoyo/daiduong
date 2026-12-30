import SwiftUI
import WidgetKit

@main
struct NuoiCaApp: App {
    init() { _ = TestEvent.processStart }
    var body: some Scene { WindowGroup { TestView() } }
}

/// Màn hình của bản thử: nghe thử tiếng và đọc số đo.
struct TestView: View {
    @Environment(\.scenePhase) private var phase
    @State private var events: [TestEvent] = []

    var body: some View {
        NavigationStack {
            List {
                Section {
                    TimelineView(.animation(minimumInterval: 1 / Double(Clip.fps))) { t in
                        AppTank(now: t.date, feeding: FeedCache.current)
                    }
                    .frame(height: 200)
                    .listRowInsets(EdgeInsets())
                    Button(intent: FeedIntent()) { Label("Cho ăn (có tiếng)", systemImage: "speaker.wave.2.fill") }
                }
                Section("Cách thử widget") {
                    Text("1. Giữ màn hình chính, bấm Sửa, Thêm tiện ích, tìm Nuôi Cá.")
                    Text("2. Bấm nút viên thức ăn trên widget và nghe tiếng.")
                    Text("3. Giữ widget, chọn Sửa tiện ích để đổi giữa cách A, B, C.")
                }
                Section("Số đo") {
                    if events.isEmpty { Text("Chưa có").foregroundStyle(.secondary) }
                    ForEach(events) { e in
                        VStack(alignment: .leading) {
                            Text(e.text).font(.footnote)
                            Text(e.date, format: .dateTime.hour().minute().second()).font(.caption2).foregroundStyle(.secondary)
                        }
                    }
                }
            }
            .navigationTitle("Nuôi Cá: bản thử")
            .refreshable { reload() }
        }
        .onChange(of: phase, initial: true) { reload() }
    }

    private func reload() {
        events = TestEvent.all()
        // Ghi ra file để đọc được từ máy Mac.
        let text = events.map { "\($0.date.ISO8601Format()) \($0.text)" }.joined(separator: "\n")
        try? text.write(to: .documentsDirectory.appending(path: "log.txt"), atomically: true, encoding: .utf8)
    }
}

/// App vẽ thẳng theo đồng hồ, không cần mẹo của widget.
private struct AppTank: View {
    let now: Date
    let feeding: Feeding?

    var body: some View {
        let moment = FishMoment.at(now, feeding: feeding)
        let step = moment.step, clip = step.clip, t = now.timeIntervalSinceReferenceDate
        let n = Int((clip.loops ? t : now.timeIntervalSince(moment.clipStart)) * Double(Clip.fps))
        let fed = feeding.map { now.timeIntervalSince($0.date) } ?? -1
        GeometryReader { g in
            Image(name("Tank", t, fps: 20, frames: 40)).resizable().scaledToFill()
                .frame(width: g.size.width, height: g.size.height).clipped()
            Image(clip.image(clip.loops ? n % clip.frames : min(max(n, 0), clip.frames - 1)))
                .offset(clip.offset)
                .scaleEffect(x: step.flipped ? -FishSpot.scale(in: g.size) : FishSpot.scale(in: g.size), y: FishSpot.scale(in: g.size))
                .position(moment.spot(now).point(in: g.size))
            // Mồi rơi 3 giây rồi nằm ở miệng cá tới lúc cá đớp.
            if fed >= 0, fed < 3.4, var food = feeding?.steps[0].food {
                let _ = food.height = max(0, 1 - fed / 3)
                Image(name("Food", t, fps: 15, frames: FoodPellet.frames)).resizable().frame(width: 26, height: 26).position(food.point(in: g.size))
            }
        }
        .clipped()
    }

    private func name(_ base: String, _ t: TimeInterval, fps: Double, frames: Int) -> String {
        let i = Int(t * fps) % frames
        return base + (i < 10 ? "_0" : "_") + String(i)
    }
}
