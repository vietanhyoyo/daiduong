import AppIntents
import SwiftUI
import WidgetKit

extension Technique: AppEnum {
    static let typeDisplayRepresentation: TypeDisplayRepresentation = "Cách chuyển động"
    static let caseDisplayRepresentations: [Technique: DisplayRepresentation] = [
        .swim: "Bơi liên tục", .official: "Tĩnh (tiết kiệm)",
    ]
}

struct FishConfig: WidgetConfigurationIntent {
    static let title: LocalizedStringResource = "Bể cá thử"
    @Parameter(title: "Cách chuyển động", default: .swim) var technique: Technique
}

struct FishEntry: TimelineEntry {
    let date: Date
    let moment: FishMoment
    let loopStart: Date
    let technique: Technique

    static func now(_ technique: Technique) -> FishEntry {
        FishEntry(date: .now, moment: .at(.now, feeding: nil), loopStart: .now, technique: technique)
    }
}

struct FishProvider: AppIntentTimelineProvider {
    func placeholder(in context: Context) -> FishEntry { .now(.official) }
    func snapshot(for config: FishConfig, in context: Context) async -> FishEntry { .now(config.technique) }

    func timeline(for config: FishConfig, in context: Context) async -> Timeline<FishEntry> {
        let now = Date()
        let feed = SharedStore.feeding
        // Bơi qua lại chỉ cần MỘT cảnh lặp mãi; chỉ lúc cho ăn mới cần vài cảnh. Vẽ nhiều cảnh từng làm widget quá tải CPU.
        let all = FishMoment.upcoming(from: now, until: now + Feeding.length + 1, feeding: feed)
        let roam = all.firstIndex { $0.moment.step.id >= 100 } ?? 0
        let entries = all.prefix(roam + 1)
            .map { FishEntry(date: $0.date, moment: $0.moment, loopStart: now, technique: config.technique) }
        let cause = entries[0].moment.step.id >= 100 ? "nạp lại" : "nhận lệnh sau \(Int(now.timeIntervalSince(feed?.date ?? now) * 1000)) ms"
        TestEvent.log("Widget \(cause), \(context.family), \(entries.count) chặng, cách \(config.technique.rawValue)")
        return Timeline(entries: entries, policy: .never)
    }
}

struct FishWidgetView: View {
    @Environment(\.widgetFamily) private var family
    let entry: FishEntry

    var body: some View {
        TankView(
            step: entry.moment.step, stepStart: entry.moment.clipStart, loopStart: entry.loopStart,
            travel: max(0.1, entry.moment.step.duration - entry.date.timeIntervalSince(entry.moment.start)), technique: entry.technique
        )
            .overlay(alignment: .bottomTrailing) {
                Button(intent: FeedIntent()) {
                    FoodPellet()
                        .frame(width: 34, height: 34)
                        .background(.white.opacity(0.85), in: Circle())
                }
                .buttonStyle(.plain)
                .padding(10)
                .accessibilityLabel("Cho ăn")
            }
            .containerBackground(for: .widget) { Image("TankW_00").resizable().scaledToFill() }
    }
}

@main
struct FishWidget: Widget {
    var body: some WidgetConfiguration {
        AppIntentConfiguration(kind: "FishWidget", intent: FishConfig.self, provider: FishProvider()) { FishWidgetView(entry: $0) }
            .configurationDisplayName("Nuôi Cá (bản thử)")
            .description("Cá nóc bơi, một nút cho ăn, một âm thanh.")
            .supportedFamilies([.systemSmall, .systemMedium])
            .contentMarginsDisabled()
    }
}
