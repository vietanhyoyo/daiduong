import Foundation
import Security

/// Kho nhỏ dùng chung giữa app và widget.
/// Bản thử dùng Keychain chung thay App Group để không phải đăng ký thêm gì trên tài khoản Apple Developer.
enum SharedStore {
    private static let group = Bundle.main.object(forInfoDictionaryKey: "SharedKeychainGroup") as? String ?? ""

    private static func query(_ key: String) -> [CFString: Any] {
        [kSecClass: kSecClassGenericPassword, kSecAttrService: "nuoica.shared", kSecAttrAccount: key, kSecAttrAccessGroup: group]
    }

    static func data(_ key: String) -> Data? {
        var q = query(key)
        q[kSecReturnData] = true
        var out: CFTypeRef?
        return SecItemCopyMatching(q as CFDictionary, &out) == errSecSuccess ? out as? Data : nil
    }

    @discardableResult
    static func set(_ data: Data, for key: String) -> OSStatus {
        let status = SecItemUpdate(query(key) as CFDictionary, [kSecValueData: data] as CFDictionary)
        guard status == errSecItemNotFound else { return status }
        var q = query(key)
        q[kSecValueData] = data
        q[kSecAttrAccessible] = kSecAttrAccessibleAfterFirstUnlock
        return SecItemAdd(q as CFDictionary, nil)
    }

    static var feeding: Feeding? {
        get { data("feeding").flatMap { try? JSONDecoder().decode(Feeding.self, from: $0) } }
        set { if let newValue, let d = try? JSONEncoder().encode(newValue) { set(d, for: "feeding") } }
    }
}

/// Nhật ký đo đạc của bản thử. Mỗi tiến trình ghi một khóa riêng để không giẫm lên nhau.
struct TestEvent: Codable, Hashable, Identifiable {
    var id = UUID()
    var date = Date()
    let text: String

    static let processStart = Date()
    private static let isWidget = Bundle.main.bundlePath.hasSuffix(".appex")

    static func log(_ text: String) {
        let key = isWidget ? "log.widget" : "log.app"
        let events = (read(key) + [TestEvent(text: text)]).suffix(30)
        if let d = try? JSONEncoder().encode(Array(events)) { SharedStore.set(d, for: key) }
    }

    static func all() -> [TestEvent] { (read("log.app") + read("log.widget")).sorted { $0.date > $1.date } }

    private static func read(_ key: String) -> [TestEvent] {
        SharedStore.data(key).flatMap { try? JSONDecoder().decode([TestEvent].self, from: $0) } ?? []
    }
}
