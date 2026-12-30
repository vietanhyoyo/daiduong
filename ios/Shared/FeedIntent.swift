import AppIntents
import AVFoundation

/// Nút "Cho ăn". `AudioPlaybackIntent` khiến iOS chạy nó trong tiến trình của app, nơi được phép phát tiếng.
struct FeedIntent: AudioPlaybackIntent {
    static let title: LocalizedStringResource = "Cho cá ăn"
    static let isDiscoverable = false

    @MainActor
    func perform() async throws -> some IntentResult {
        let begin = Date()
        guard let feeding = Feeding.start(begin, after: FeedCache.current) else {
            TestEvent.log("Bấm cho ăn: cá còn đang ăn, bỏ qua")
            return .result()
        }
        let sound = SoundPlayer.shared.playFeed()
        SharedStore.feeding = feeding
        FeedCache.current = feeding
        let ms = Int(Date().timeIntervalSince(begin) * 1000)
        let age = begin.timeIntervalSince(TestEvent.processStart)
        TestEvent.log("Bấm cho ăn: âm thanh \(sound), xử lý \(ms) ms, app \(age < 2 ? "vừa được bật dậy" : "đang chạy sẵn")")
        return .result()
    }
}

/// Bản nhớ trong app, để vẽ hình không phải đọc Keychain ở mỗi khung.
@MainActor
enum FeedCache {
    static var current: Feeding? = SharedStore.feeding
}

@MainActor
final class SoundPlayer {
    static let shared = SoundPlayer()
    private var player: AVAudioPlayer?

    func playFeed() -> String {
        do {
            let session = AVAudioSession.sharedInstance()
            // .playback phát được khi app chạy nền; mixWithOthers để không ngắt nhạc đang nghe.
            try session.setCategory(.playback, options: [.mixWithOthers])
            try session.setActive(true)
            if player == nil {
                guard let url = Bundle.main.url(forResource: "feed", withExtension: "caf") else { return "THIẾU FILE" }
                player = try AVAudioPlayer(contentsOf: url)
            }
            player?.currentTime = 0
            let ok = player?.play() ?? false
            return ok ? "OK (âm lượng máy \(Int(session.outputVolume * 100))%)" : "KHÔNG PHÁT"
        } catch {
            return "LỖI \((error as NSError).code)"
        }
    }
}
