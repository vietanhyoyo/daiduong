# Lưu trữ: phương án widget iPhone (đã dừng 29/12/2026 vì quá lag)

Bản nháp ngày 29/12/2026. Các con số cân bằng game là đề xuất, chỉnh được sau khi chơi thử.

## 1. Mục tiêu bản đầu tiên

- Widget màn hình chính cỡ **2x2** và **2x4** (2 hàng x 4 cột), hiện một bể cá với **một con cá** đang nuôi.
- Hai loại cá để chọn: **cá nóc mít** (làm trước) và **cá hề**.
- Hai loại mồi: **thức ăn viên** và **tôm nhỏ**. Thả tôm thì tôm bơi, cá đuổi theo rồi ăn.
- Ăn đủ thì cá lớn. Lâu không ăn thì cá có biểu hiện đói.
- Bể có rong biển, bọt khí, cát. Cá có đủ animation và âm thanh.

Chưa làm ở bản này: nhiều cá cùng bể, mua bán, đồng bộ iCloud, thông báo nhắc cho ăn, bản Android.

## 2. Giới hạn của widget iOS và cách xử lý

Widget không phải một app chạy liên tục. iOS chụp sẵn giao diện rồi hiển thị theo lịch, nên có vài điểm phải thiết kế theo.

| Bạn muốn | iOS cho phép | Cách làm |
|---|---|---|
| Bấm cho ăn ngay trên widget | Có, từ iOS 17. Máy đang khóa thì nút không hoạt động | Hai nút trên widget, dùng App Intents |
| Cá bơi liên tục | Animation chính thức dài tối đa **2 giây**, chỉ chạy khi nội dung thay đổi | Dùng kỹ thuật "font đồng hồ" (bên dưới), có phương án lùi |
| Tôm bơi, cá đuổi theo | Không có vòng lặp game trong widget | Lúc bấm thì tính sẵn kịch bản 4-6 giây, phát theo từng đoạn ngắn |
| Âm thanh | Widget không tự phát được. Chỉ phát **khi người chơi bấm**, qua `AudioPlaybackIntent` (chạy trong app) | Tiếng thả mồi, tiếng ăn phát khi bấm. Tiếng nước nền chỉ có trong app |
| Cá đói dần khi không mở máy | Mỗi ngày khoảng 40-70 lần làm mới | Độ đói tính theo giờ ăn cuối, lên lịch sẵn các mốc đổi trạng thái nên gần như không tốn lượt |

**Kỹ thuật "font đồng hồ".** iOS cho chữ đếm giờ tự cập nhật trong widget. Ta xếp chồng các khung hình cá, mỗi khung bị che bởi một chữ đếm giờ dùng font riêng, để mỗi lúc chỉ một khung lộ ra. Mẫu mã nguồn mở của Bryce Bostwick chạy 8 khung/giây.

- Chỉ dùng API công khai, nhưng Apple **không khuyến khích**: có thể tốn pin hơn, và chưa có gì bảo đảm qua được duyệt App Store.
- **Không** dùng `clockHandRotationEffect` mà nhiều mẫu trên mạng dùng: đó là API riêng của Apple.
- Phương án lùi: cá đứng yên giữa các lần tương tác, đổi vị trí và tư thế mượt trong 2 giây. Kích hoạt bằng một công tắc trong mã, không phải làm lại hình.

**Vì sao cần cả app.** iOS bắt buộc widget phải đi kèm một app. App là nơi chọn cá, bật tắt âm thanh, và xem bể cá chuyển động mượt với tiếng nước nền.

## 3. Lối chơi

**Độ no (0-100)** giảm 8 điểm mỗi giờ.

| Độ no | Trạng thái | Biểu hiện |
|---|---|---|
| 60-100 | Vui | Bơi nhanh, mắt long lanh |
| 30-59 | Bình thường | Bơi thong thả |
| 1-29 (sau khoảng 9 giờ) | Đói | Bơi chậm, mắt cụp, bụng hóp, bong bóng hình thức ăn |
| 0 (sau khoảng 12,5 giờ) | Lả | Màu nhạt đi, nằm gần đáy, thở chậm |

Cá **không chết**. Cho ăn là hồi lại.

| Mồi | Độ no | Điểm lớn | Giới hạn |
|---|---|---|---|
| Thức ăn viên | +15 | +1 | Độ no trên 95 thì cá quay đi, không ăn |
| Tôm nhỏ | +35 | +3 | Giữ tối đa 3 con, 4 giờ hồi 1 con |

**Lớn lên:** cá con → cá nhỡ (15 điểm) → trưởng thành (60 điểm). Cho ăn khoảng 3 lần mỗi ngày thì trưởng thành sau chừng một tuần.

**Đổi cá:** mỗi loài lưu tiến độ riêng. Con đang cất đi thì ngừng đói.

## 4. Bố cục widget

- **2x2:** bể cá phủ kín, hai nút tròn nhỏ ở góc dưới (viên, tôm), một vạch độ no mảnh phía trên.
- **2x4:** bể rộng để thấy rõ cảnh rượt đuổi. Bên phải là tên cá, độ no, giai đoạn lớn, hai nút mồi và số tôm còn lại.
- Chạm chỗ khác thì mở app.
- Kiểm tra cả chế độ icon trong suốt và nhuộm màu của iOS, giữ cá đúng màu bằng `widgetAccentedRenderingMode(.fullColor)`.

## 5. Hình ảnh 3D trong Blender

Phong cách: hoạt hình dễ thương, khối tròn, màu tươi, dễ nhận ra ở cỡ nhỏ.

**Cá nóc mít:** thân tròn mập, lưng vàng xanh có đốm nâu, bụng trắng, gai mềm ngắn như vỏ mít, mắt to, răng thỏ. Động tác riêng: **phồng tròn, gai dựng lên**.

**Cá hề:** thân cam, ba sọc trắng viền đen, vây tròn. Động tác riêng: **lắc mình, chui vào rong**.

**Cảnh:** bể nước, cát, 2-3 cụm rong biển đung đưa, bọt khí, tia sáng. **Mồi:** viên thức ăn, tôm nhỏ có chu kỳ bơi.

Animation cho mỗi loài, ở cả 3 giai đoạn lớn:

| Animation | Số khung dự kiến | Lặp |
|---|---|---|
| Bơi | 12 | Có |
| Quay đầu | 6 | Không |
| Đuổi mồi | 8 | Có |
| Há miệng, đớp, nhai | 10 | Không |
| Vui (phồng hoặc lắc mình) | 12 | Không |
| Đói | 12 | Có |
| Lả | 8 | Có |
| Từ chối ăn | 6 | Không |

Mỗi loài một file Blender, dùng chung khung xương và ánh sáng. Ba giai đoạn lớn là cùng một mô hình đổi tỉ lệ (cá con đầu to, mắt to), không dựng lại từ đầu.

Xuất ra ảnh PNG nền trong suốt. Widget dùng bản nhỏ vì bộ nhớ hạn chế (các báo cáo trên diễn đàn Apple nêu mức khoảng 30 MB). App dùng bản lớn hơn từ cùng nguồn.

## 6. Âm thanh

| Âm thanh | Ở đâu |
|---|---|
| Thả viên thức ăn, thả tôm | Widget và app |
| Cá đớp, nhai | Widget và app |
| Cá vui, cá từ chối | Widget và app |
| Cá lớn lên | App |
| Tiếng nước và bọt khí nền | App |

Tự tổng hợp bằng Python và ffmpeg, không tốn phí. Nếu chưa hay thì dùng ElevenLabs (có sẵn kết nối, **tốn credit**, sẽ hỏi trước). Có công tắc tắt âm.

## 7. Công cụ

| Công cụ | Trên máy | Dùng để |
|---|---|---|
| Blender 5.3.1 | Có, đã thử render ngầm | Dựng và render cá, tôm, cảnh |
| Blender MCP | Có, cần mở phiên Claude Code mới để dùng | Chỉnh trực tiếp trong Blender |
| 95 Blender skill | Có | creature-artist, rigging, animation, stylized-style, lighting, rendering |
| Xcode 27.1, Swift 6.4 | Có | Viết app và widget |
| XcodeGen, SwiftLint, xcbeautify | Có | Tạo dự án, kiểm tra mã |
| iPhone 15, iOS 27.2.1 | Đã ghép đôi, đã bật Developer Mode, **hiện chưa kết nối** | Chạy thử thật |
| Chứng chỉ Apple Development | Có, hồ sơ ký hạn 1 năm, đã có loại dùng App Groups | Cài lên iPhone |
| ffmpeg, afconvert | Có | Xử lý âm thanh |
| Python qua uv (numpy, fonttools, Pillow) | Có | Tạo âm thanh, tạo font, ghép ảnh |
| Photoshop, Figma | Có, không bắt buộc | Chỉnh icon, bố cục |
| Simulator iOS 27 | **Thiếu** | Xem thử nhanh, không cần cầm máy. Phải tải thêm nhiều GB |

Godot có trên máy nhưng không dùng: nó không làm được widget iOS.

## 8. Cấu trúc

```
3d-blender-project/
  PLAN.md
  blender/        file .blend và script dựng, render
  assets/         ảnh và âm thanh đã xuất
  tools/          script tạo font, âm thanh, ghép ảnh
  ios/
    project.yml   cấu hình XcodeGen
    Shared/       luật chơi, trạng thái cá, App Intents
    App/          chọn cá, bể cá lớn (SpriteKit), cài đặt
    Widget/       widget 2x2 và 2x4
    Tests/        kiểm tra luật chơi
```

App và widget dùng chung trạng thái qua App Group. Hỗ trợ từ iOS 18.

## 9. Các bước

1. **Cá nóc mít trong Blender.** Dựng mô hình, màu, khung xương, animation bơi và phồng.
   *Xong khi:* có video xem thử và ảnh cá ở đúng cỡ widget để bạn duyệt kiểu dáng.
   **Trạng thái: đã dựng, đủ 8 animation.** Ba giai đoạn lớn để ở bước 4.
2. **Thử kỹ thuật trên iPhone.** Widget tối giản với cá nóc bơi, một nút bấm, một âm thanh.
   *Xong khi:* biết chắc trên máy thật: cá có bơi liên tục không, cảnh rượt đuổi có mượt không, âm thanh có phát không. Chọn cách chính hoặc phương án lùi.
   **Trạng thái: đã viết và build được, đã cài lên iPhone 15, đang chờ bạn xác nhận độ mượt**. Xem mục 12.
3. **Luật chơi.** Độ no, lớn lên, mồi, đổi cá, kèm test.
   *Xong khi:* test qua hết, kể cả mốc đói theo giờ.
4. **Hoàn thiện hình cá nóc, tôm, viên thức ăn, bể cá.** Đủ animation ở mục 5, cả 3 giai đoạn.
5. **Âm thanh.** Đủ danh sách ở mục 6.
6. **Widget hoàn chỉnh** cỡ 2x2 và 2x4, có rượt đuổi tôm và biểu hiện đói.
7. **App** chọn cá, bể lớn, âm thanh nền, cài đặt.
8. **Cá hề**, dùng lại toàn bộ quy trình của cá nóc.
9. **Kiểm tra trên iPhone:** pin, bộ nhớ, chế độ màu, khóa máy, đổi múi giờ.

Bước 2 đứng sớm vì kết quả của nó quyết định cỡ ảnh và số khung cần render ở bước 4.

## 10. Rủi ro

| Rủi ro | Xử lý |
|---|---|
| "Font đồng hồ" bị giật, tốn pin hoặc bị App Store từ chối | Công tắc chuyển sang phương án lùi |
| iOS gộp các đoạn animation sát nhau, rượt đuổi bị nhảy hình | Đo ở bước 2. Nếu bị thì dựng sẵn cả cảnh thành một chuỗi khung |
| Âm thanh từ widget chậm ở lần bấm đầu, hoặc vẫn kêu khi để im lặng | Đo ở bước 2, có công tắc tắt âm |
| Widget quá bộ nhớ, hiện khung trống | Ảnh nhỏ, cắt sát viền, đo bộ nhớ trên máy thật |

## 11. Nguồn

- [Apple: animation trong widget, tối đa 2 giây](https://developer.apple.com/documentation/widgetkit/animating-data-updates-in-widgets-and-live-activities)
- [Apple: lượt làm mới widget mỗi ngày](https://developer.apple.com/documentation/widgetkit/keeping-a-widget-up-to-date)
- [Apple: nút bấm trong widget và AudioPlaybackIntent](https://developer.apple.com/documentation/widgetkit/adding-interactivity-to-widgets-and-live-activities)
- [Mẫu animation bằng font đồng hồ, Bryce Bostwick](https://github.com/brycebostwick/WidgetAnimation)
- [Diễn đàn Apple: giới hạn cỡ ảnh trong widget](https://developer.apple.com/forums/thread/773785)
- [Diễn đàn Apple: giới hạn bộ nhớ 30 MB](https://developer.apple.com/forums/thread/650204)

## 12. Nhật ký bước 2 (29/12/2026)

**Đã có:** app và widget 2x2, 2x4 với cá nóc bơi, một nút cho ăn, một âm thanh 5,2 giây. Bấm nút thì mồi rơi, cá đuổi 3 giây, đớp, phồng vui, rồi bơi tiếp. Widget đổi được giữa ba cách chuyển động:

| Cách | Ý tưởng | Kết quả trên Mac |
|---|---|---|
| A. Font đồng hồ | 20 lớp, mỗi lớp bị che bởi 2 chữ đếm giây | Đúng khung. Phải cho hai khung gối nhau 30 ms, nếu không cá nhấp nháy (1,6% số lần chụp) |
| B. Phần mười giây | 10 lớp, mỗi lớp 1 đồng hồ bấm giờ (iOS 18+) | Đúng khung, nhẹ bằng một phần tư cách A. Chưa biết widget có cho cập nhật nhanh vậy không |
| C. Chính thức | Cá đứng yên, đổi vị trí và tư thế mượt | Phương án lùi |

Đo trên Mac chỉ chứng minh phép che khung là đúng. Nó **không** chứng minh widget trên iPhone chạy được.

**Còn phải thử trên iPhone:** cá có bơi liên tục không (A, B), rượt đuổi có mượt không, bấm nút có ra tiếng không và trễ bao lâu, có kêu khi gạt im lặng không, bộ nhớ và pin.

**Khác với plan ban đầu:** bản thử dùng Keychain chung thay cho App Group. Chứng chỉ trên máy thuộc một nhóm phát triển dùng chung, nên bản thử chỉ dùng hồ sơ ký có sẵn và không đăng ký gì thêm lên nhóm đó. Trước khi phát hành cần chọn tài khoản Apple Developer cho game.

### Thử trên iPhone 15, iOS 27.2.1 (29/12/2026)

- Bản đầu, 10 khung/giây: bạn thấy cá bơi **giật**. Nút cho ăn chạy, iOS báo phát âm thanh được, widget nhận lệnh sau 34 ms (một lần đo).
- Yêu cầu mới: cá phải **tự bơi qua lại như cá thật**, không đứng yên.
- Bản hai: ảnh 30 khung/giây (A1), có mức 15 (A2) để so sánh. Cá bơi hết bể, quay đầu, bơi về, vòng 12 giây. Trong widget 2x2 cá nhỏ còn 80% để có chỗ bơi.
- Trong widget, việc di chuyển ghép từ các chặng 1 đến 2,5 giây, mỗi lần nạp được 5 phút (khoảng 176 chặng). **Rủi ro cần đo:** Apple khuyên các chặng cách nhau khoảng 5 phút và giới hạn số lần nạp mỗi ngày. Khi hết chặng mà iOS chưa cho nạp lại, cá vẫn quẫy tại chỗ nhưng không bơi qua lại.
- Chưa có kết quả: độ mượt của bản hai, cách B và C, chế độ im lặng, bộ nhớ, pin.

### Bản ba: bể 3D và cho ăn liền mạch (29/12/2026)

- Bể dựng trong Blender (`blender/tank.blend`): mặt nước, vân sáng, tia nắng, cát gợn sóng, rong đung đưa, sỏi, bọt khí, viên thức ăn. Vòng lặp 2 giây khép kín.
- App dùng 40 khung nét đủ. Widget dùng 20 khung ở nửa độ nét, 10 khung/giây, để nhẹ bộ nhớ.
- Cho ăn: cá đuổi mồi từ đúng chỗ đang bơi, phía trước hết chỗ thì quay đầu, ăn xong bơi tiếp từ chỗ đớp. Bấm khi cá đang ăn thì bỏ qua. Thử 480 lần bấm trên Mac: không nhảy chỗ, không lật hình đột ngột.

### Bản bốn: vòng bơi nhúng trong font (29/12/2026)

- Vấn đề đo được ở bản hai: mỗi lần nạp, widget vẽ 177 cảnh, tốn 16 giây CPU. iOS ghi báo cáo `cpu_resource`, có lần nhận lệnh trễ 5,2 giây.
- Cách mới, dùng làm **cách chính** nếu bạn thấy mượt: 40 font màu chứa sẵn hình cá đúng vị trí. Chữ số của đồng hồ chọn hình, nên cả vòng bơi 10 giây là **một cảnh lặp mãi, không cần nạp lại**. Cho ăn cần tối đa 6 cảnh. Khoảng 100 đồng hồ chạy cùng lúc.
- Số đo trên iPhone 15: 6 cảnh, widget nhận lệnh sau 0,1 đến 0,6 giây; lần đầu ngay sau khi cài là 3,8 giây. Chưa có báo cáo CPU mới (mới theo dõi ít phút).
- Trong widget cá bơi 20 khung/giây, nước và rong 10 khung/giây. Trong app cá 30, nước 20.
- Đổi đường bơi trong `FishScript.swift` thì phải chạy lại `tools/make_swim_fonts.sh`.
- Phương án lùi: "Tĩnh (tiết kiệm)" trong phần sửa widget. Các cách A1, A2, B cũ đã bỏ.
- Còn chờ: bạn xác nhận độ mượt trên máy, chế độ im lặng, pin và bộ nhớ khi chạy lâu.
