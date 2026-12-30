# Plan: Đại dương của Mít (bản 2)

Cập nhật ngày 29/12/2026. **Bước 1 đến 5 đã xong**, xem phần 10. **Đây là game web**, thiết kế cho màn hình máy tính trước, rồi tối ưu cho điện thoại. Bản 1 (một bể, một con cá nóc) đã xong, ghi ở `web/ban-1/PLAN.md`. Các con số cân bằng là đề xuất, chỉnh sau khi chơi thử.

## 1. Khác gì bản 1

| | Bản 1 | Bản 2 |
|---|---|---|
| Không gian | 1 màn hình | 4 vùng biển nối liền, kéo để khám phá, cuộn chuột hoặc chụm tay để phóng to |
| Cá | 1 con cá nóc | 17 loài, tự chọn loài để thả, nhiều con cùng lúc |
| Quan hệ | Chỉ ăn mồi | Săn, trốn, đi đàn, cộng sinh, **ăn lẫn nhau** |
| Giao diện | Bảng và nút phẳng | Toàn bộ là vật thể 3D trong nước |
| Âm thanh | Tiếng riêng lẻ | Làm lại hết theo tiếng tự nhiên: tiếng nền theo vùng, tiếng động có vị trí |
| Trang trí | Rong, sỏi | San hô, sao biển, hải quỳ, tàu đắm... tự đặt được |

**Giữ nguyên từ góp ý trước:** chuyển động phải mượt, cá luôn bơi chứ không đứng yên, cá không nhảy chỗ, mọi thứ đều là 3D. Mít và số điểm đã nuôi được chuyển sang, không mất.

**Góp ý mới, đã làm ở bước 1:**

- Game không bám theo một con cá nào. Bạn tự do ngắm cả biển. Bấm vào cá mới hiện thẻ của con đó, muốn theo thì bấm "Bơi theo".
- Mỗi loài đói và no theo mức riêng.
- Khay thả cá ở góc trên bên phải: bấm một loài là cá rơi từ mặt nước xuống rồi bơi đi.

**Góp ý mới, đã làm sau bước 5:**

- Bỏ hẳn việc cho ăn và thả tôm. Mọi loài tự kiếm ăn.
- Mồi lọt vào tầm săn của loài to hơn là bị rượt theo và ăn.
- Khoảng mỗi phút có một loài ngẫu nhiên tự ghé biển.

### Hướng hình ảnh: tả thật (đổi ngày 29/12/2026)

Theo góp ý, toàn bộ cá và biển chuyển từ kiểu dễ thương sang tả thật. Bộ sưu tập Aqua trên Sketchfab chỉ để tham khảo dáng và màu, mọi mẫu đều tự dựng trong Blender. Bản dễ thương còn nguyên ở `web/ban-3/`.

- **Cá:** thân dựng theo đường cong của cá thật, có miệng mở được, vây mỏng xuyên sáng có tia, vảy và da vẽ riêng từng loài.
- **Biển:** nước hút màu theo độ sâu và độ xa, tia nắng toả từ trên xuống, vân nắng chạy trên cát và đá, mặt nước nhìn từ dưới lên.
- **Đáy:** cát có gợn sóng và hạt, đá nứt phủ rêu, bóng ở chỗ đá chạm cát.
- **Cây:** rong bẹ có phao khí, cỏ biển, tảo lá rộng, tảo đỏ, rau diếp biển, hải quỳ. Sóng chạy dọc thân từ gốc lên ngọn.

Bảy loài và đồ trang trí ở bước 4, 5 cũng đã làm theo hướng này.

### Web trước, điện thoại cũng vừa vặn

Cùng một link, cùng một game. Bố cục tự đổi theo kích thước trình duyệt.

| | Web trên máy tính (chính) | Trình duyệt điện thoại |
|---|---|---|
| Khung nhìn | Ngang, phủ kín cửa sổ, thấy nhiều cá cùng lúc | Dọc hoặc ngang, camera gần hơn để cá không bị bé |
| Di chuyển | Kéo chuột, phím mũi tên, cuộn để phóng to | Vuốt, chụm hai ngón |
| Xem một con cá | Bấm vào cá. Đàn cá cơm dạt ra theo con trỏ | Chạm vào cá |
| Giao diện 3D | Khay trải ngang mép dưới, biển gỗ ở góc | Khay gọn trong vỏ con trai, biển gỗ thu nhỏ |
| Hình ảnh | Độ nét cao nhất, tối đa 40 cá và 240 cá cơm | Cùng số cá, đàn cá cơm vẽ thưa còn 4 phần 10 |

Cỡ dùng để thử: 1920x1080, 1440x900, 1280x720, máy tính bảng 768x1024, điện thoại 390x844 dọc và ngang.

## 2. Bản đồ

Một thế giới liền mạch, đáy biển dốc dần từ trái sang phải. Rộng khoảng 14 màn hình máy tính (22 màn hình điện thoại dọc), sâu khoảng 4 đến 7 màn hình.

| Vùng | Cảm giác | Có gì |
|---|---|---|
| 1. Rạn san hô nắng | Rực rỡ, tia nắng, vân sáng | San hô nhiều màu, hải quỳ, sao biển. Nhà của Mít |
| 2. Rừng rong bẹ | Xanh lục, rong cao vút đung đưa | Chỗ trốn tốt nhất cho cá nhỏ |
| 3. Tàu đắm | Xanh thẫm, hơi bí ẩn | Tàu gỗ, rương, mỏ neo, bình cổ. Cá chui qua ô cửa được |
| 4. Vực sâu | Gần như tối đen | Mọi thứ tự phát sáng: sứa, san hô, cá lồng đèn |

## 3. Mười bảy loài

Thả loài nào cũng được **ngay từ đầu**, không phải cày để mở khóa. Cả mười bảy loài đã có trong game. Cá thả ở đâu thì sống quanh vùng đó. Cá hề ở gần hải quỳ sẽ nhận hải quỳ làm nhà, cá cơm nhập vào đàn gần nhất, cá lồng đèn tự bơi xuống vực sâu.

| Loài | Dài thật | Trong game | Tự kiếm ăn | Săn loài | Nét riêng |
|---|---|---|---|---|---|
| Cá cơm | 10 cm | 0,24 | Phù du | Không | Cả đàn tách ra, khép lại khi có kẻ săn |
| Cá hề | 10 cm | 0,5 | Phù du | Không | Chui vào hải quỳ là an toàn |
| Cá ngựa | 15 cm | 0,6 | Phù du | Không | Quấn đuôi vào rong, đổi màu để trốn |
| Tôm sú | 18 cm | 0,6 | Vụn trên cát | Không | Đi trên cát, búng đuôi bắn lùi khi bị rượt |
| Cá đuôi gai xanh | 22 cm | 0,8 | Rêu trên đá | Không | Rỉa sạch rêu trên lưng rùa |
| Sao biển | 25 cm | 0,8 | Vụn trên cát | Không | Bò rất chậm, không ai ăn |
| Cua đá | 32 cm | 1,0 | Bới cát | Tôm con | Đi ngang, vùi mình xuống cát chỉ chừa hai mắt |
| Mực lá | 34 cm | 0,9 | Phù du | Cá cơm, tôm, cá hề | Bơi lùi, phun mực |
| Cá lồng đèn | 45 cm | 1,35 | Không | Cá cơm, tôm, cá hề, đuôi gai, cá ngựa, mực con | Dùng đèn dụ mồi, chỉ ở vực sâu |
| Sứa | 45 cm | 1,2 | Lọc phù du | Cá cơm, tôm | Trôi theo nhịp bóp chuông, tự phát sáng |
| Cá nóc mít | 50 cm | 1,3 | Ốc và rêu trên đá | Không | Phồng gai, cá mập cắn thử rồi **nhả ra** |
| Cá mú | 58 cm | 1,6 | Không | Cá cơm, cá hề, tôm, cua, đuôi gai, cá ngựa, mực con, bạch tuộc con | Lao ra từ xa |
| Bạch tuộc | 66 cm | 1,4 | Bới cát | Cua, tôm, cá cơm, cá hề, cá ngựa | Phun mực, đổi màu, chui vào bình |
| Cá đuối | 78 cm | 1,9 | Bới cát | Cua, tôm, cá cơm, cá hề, cá ngựa | Vùi mình dưới cát |
| Rùa biển | 110 cm | 2,1 | Gặm rong | Sứa, mực, cua | Thỉnh thoảng ngoi lên thở |
| Cá mập đầu búa | 380 cm | 4,2 | Không | Cá đuối, mực, bạch tuộc, cá mú, cua, tôm, đuôi gai, cá cơm | Rà sát cát |
| Cá mập trắng | 450 cm | 4,5 | Không | Cá mú, cá đuối, bạch tuộc, mực, sứa, đuôi gai, cá hề, cá cơm | Tầm săn xa nhất |

**Tỉ lệ kích thước** tính từ chiều dài thật khi trưởng thành, lấy Mít làm mốc, rồi nén lại (luỹ thừa 0,62). Để nguyên tỉ lệ thật thì cá mập dài gấp 45 lần cá hề: hoặc cá mập tràn màn hình, hoặc cá hề còn vài điểm ảnh. Sau khi nén, cá mập dài gần gấp 9 lần cá hề (bản trước 4 lần) và thứ tự lớn bé giống ngoài biển. `web/test.mjs` canh thứ tự này.

## 4. Ăn lẫn nhau

- **Mồi lọt vào tầm săn là bị rượt.** Kẻ săn chỉ thôi khi đã no hoặc vừa ăn xong đang nghỉ. Nó chỉ ăn được con nhỏ hơn hẳn (to gấp 1,5 lần trở lên), nên cá mập con chưa ăn được cá đuối lớn. **Càng đói càng hăng:** nghỉ ngắn hơn, nhìn xa hơn, rượt dai hơn.
- Con mồi phải chạy một đoạn rồi mới chui vào chỗ nấp được, và càng chạy càng mệt. Cuộc rượt nhờ vậy đủ dài để xem, mồi vẫn có cơ hội thoát thật.
- Bị ăn theo kiểu hoạt hình: nuốt "ực", bụng kẻ săn căng tròn, ợ bong bóng. **Không có máu.**
- **Bạn can thiệp được:** chạm vào con đang bị săn (biển gỗ báo tên nó, quanh mình nó không có vòng tròn) để bọc bong bóng 9 giây cứu nó.
- Con do bạn thả mà bị ăn thì để lại một quả trứng, 1,5 phút sau nở ra cá con cùng loài. Khách tự ghé bị ăn thì mất hẳn.
- **Cá cưng:** đánh dấu tối đa 3 con, không bao giờ bị ăn. Mít được đánh dấu sẵn.
- Đàn cá cơm luôn giữ lại ít nhất 10 con. Camera không tự nhảy tới cuộc săn.
- **Khi bạn đóng game không con nào bị ăn**, chỉ đói dần. Bạn không bao giờ mở ra thấy biển trống.

Mô phỏng sáu lần, mỗi lần 1 giờ chơi, ba kiểu biển, không ai can thiệp: 330 đến 513 con bị ăn mỗi giờ (bản trước 89 đến 162), 18 đến 28% số lần lao ra là bắt hụt, không loài nào bị quét sạch, không kẻ săn nào lả đói, Mít không đói quá 1% thời gian. Cua, tôm, cá ngựa, đuôi gai có lúc cả loài chỉ còn trứng, rồi trứng nở lại.

### Khách tự ghé

- Cứ 28 đến 46 giây, lúc đang mở game, một loài ngẫu nhiên bơi vào từ ngoài mép màn hình. Loài đang vắng dễ tới hơn.
- Biển đông tới 40 con thì khách cũ nhất ở khuất tầm mắt bơi đi, nhường chỗ cho khách mới. Dù biển đã đủ 46 con của bạn thì vẫn đón thêm tối đa 2 khách cùng lúc. Bạn thả thêm mà hết chỗ thì khách nhường chỗ. Cá của bạn không bao giờ tự bỏ đi.
- Đánh dấu trái tim cho khách thì nó ở lại hẳn.

### Đói từ từ

| Lúc nào | Độ no giảm (tính cho cá nóc) | Nghĩa là |
|---|---|---|
| Đang mở game | 3 điểm mỗi phút | No căng thì khoảng 22 phút sau là đói |
| Đã đóng game | 8 điểm mỗi giờ | Dừng lại ở mức đói nhẹ, không con nào lả |

**Mỗi loài một kiểu đói no.** Từng con trong cùng loài cũng chênh nhau tới 15%, nên cả bầy không đói cùng lúc. Thời gian từ no tới đói khi đang mở game:

| Loài không săn | Phút | Kẻ săn | Phút |
|---|---|---|---|
| Cá cơm | 5 | Cá mú, mực, bạch tuộc | 8 |
| Cá hề, tôm | 10 | Cá mập trắng, đầu búa, cá đuối | 9 |
| Cá đuôi gai xanh | 12 | Cua | 10 |
| Cá ngựa | 15 | Sứa | 13 |
| Cá nóc | 22 | Rùa biển, cá lồng đèn | 14 |
| Sao biển | 31 | | |

Kẻ săn nay đói nhanh gấp khoảng 2 đến 3 lần bản trước.

Sắp đói thì cá tự đi tìm chỗ ăn rồi gặm từng miếng tới khi no, mỗi miếng lớn thêm một chút. Biểu hiện đói đến từ từ: trong 30 điểm cuối trước ngưỡng đói, cá bơi chậm dần, bụng hóp dần, mặt buồn dần, nhạt màu dần. Kẻ săn đói thì hiện bong bóng nghĩ tới con mồi và bơi xa hơn để tìm.

## 5. Những điều bất ngờ

1. **Bóng cá voi.** Thỉnh thoảng nắng tối dần, tiếng hát trầm vọng tới, rồi một con cá voi lưng gù khổng lồ bơi ngang cả màn hình. Chạm vào để cưỡi theo nó qua cả đại dương.
2. **Đêm phát sáng.** Biển sáng tối theo giờ thật của bạn. Ban đêm, vuốt tay đến đâu nước lóe sáng xanh đến đó.
3. **Đàn cá nghe lời bạn.** Giữ ngón tay, hàng trăm con cá cơm xoáy quanh thành quả cầu. Vẽ một hình tim, chúng xếp thành hình tim rồi tan ra.
4. **Mít đánh bại cá mập.** Cá mập đớp Mít, Mít phồng lên, cá mập trợn mắt, má phình to rồi nhổ ra và bỏ chạy.
5. **Những tình bạn tự nảy ra.** Cá hề nhận một cây hải quỳ làm nhà, cá đuôi gai theo rùa để rỉa rêu. Không ai ra lệnh, chỉ cần thả đúng cặp gần nhau.
6. **Rương trong tàu đắm.** Mỗi ngày mở một lần, bên trong là một món trang trí ngẫu nhiên có biến thể hiếm: san hô bảy màu, sao biển vàng.
7. **Sổ khám phá.** Vỏ sò lớn mở ra, mỗi khoảnh khắc lần đầu bạn thấy hiện thành một mô hình nhỏ xoay được.

## 6. Giao diện 3D

Không còn bảng và nút phẳng. Mọi thứ dựng trong Blender và nằm trong cùng cảnh nước, có ánh sáng và bóng thật.

| Phần | Vật thể 3D |
|---|---|
| Khay chọn cá | Con trai ở góc trên bên phải, chạm thì mở miệng, các bong bóng bay ra |
| Chọn cá để thả | Mỗi loài là một con cá thật đang bơi trong bong bóng. Bấm thì cá rơi từ trên xuống, kéo thì thả đúng chỗ |
| Trang trí | Rương gỗ có 16 món. Kéo thả để đặt, kéo lại để dời, thả vào rương để cất |
| Thông tin cá | Biển gỗ treo dây, đung đưa theo nước. Độ no là ống nước dâng, điểm lớn là chuỗi ngọc trai |
| Cá đang nghĩ gì | Bong bóng 3D có món nó thèm bên trong |
| Bản đồ nhỏ | La bàn đồng. Chạm vào một vùng để bơi tới |
| Âm thanh | Con ốc xà cừ: thổi là bật, úp xuống là tắt |

Tên và số là chữ nổi 3D, có đủ dấu tiếng Việt. Chữ dài hơn in lên biển gỗ. Vùng chạm tối thiểu cỡ đầu ngón tay để dễ bấm trên điện thoại. Trên máy tính, rê chuột vào thì vật thể nhích lên và sáng nhẹ.

## 7. Đồ trang trí

16 món đã có, đặt được tối đa 60 món: san hô sừng hươu, san hô tím, san hô não, san hô bàn, quạt biển, hải miên, san hô mềm, hải quỳ, sao biển, nhím biển, rong lá, cây phát sáng, rương báu, bình cổ, mỏ neo, cột cổ. Danh sách ý tưởng ban đầu:

- **San hô:** sừng hươu, não, quạt, ống, nấm, mềm. Mỗi loại nhiều màu.
- **Sinh vật đáy:** sao biển biết bò chậm, nhím biển, hải quỳ, trai biển, ốc mượn hồn.
- **Rong:** rong bẹ cao, rong lá, cỏ biển.
- **Đồ vật:** tàu đắm, mỏ neo, rương, bình cổ, vòm đá, cột đền cổ.

Trang trí có tác dụng thật: hải quỳ che cho cá hề, bình là nhà bạch tuộc, rong giấu cá ngựa.

## 8. Âm thanh gần tự nhiên

Không có nốt nhạc nào. Mọi tiếng được dựng ngay trong game theo cách nước phát ra tiếng thật, không cần file và không tốn phí (`web/src/sound.js`).

- **Tiếng nền theo vùng:** ba lớp là sóng xô, khối nước trầm, và tiếng lách tách của tôm gõ mõ (tiếng đặc trưng của rạn san hô thật). Rạn lách tách nhiều, vực sâu trầm đục, xác tàu lâu lâu có tiếng thân tàu gõ khẽ.
- **Âm thanh có vị trí:** con bên trái kêu bên trái, ngoài khung hình thì nhỏ và đục dần. Con to thì tiếng trầm hơn.
- **Tiếng động:** cắn, nuốt, nhai, quẫy đuôi, phun mực, rùa thở, bụng sôi, bong bóng vỡ. Gặm rêu kêu cạo đá, bới cát kêu sàng cát, gặm rong kêu giật lá.
- **Nút bấm** kêu theo chất liệu: gỗ và vỏ sò.

Tôi không nghe được bằng tai, chỉ kiểm bằng phổ âm và độ to đo trong trình duyệt. Tiếng nào nghe chưa ưng thì chỉ tên để chỉnh. Nếu muốn dùng tiếng thu âm thật thì cần ElevenLabs, **tốn credit, tôi sẽ hỏi trước**.

## 9. Giữ cho mượt

Bản widget đã hỏng vì lag, nên tôi đo trước. Kết quả trên MacBook M1, khung 988x1624:

| Vẽ cùng lúc | Thời gian mỗi khung |
|---|---|
| 1 cá nóc nét cao nhất (70.332 tam giác) | 1,3 ms |
| 40 cá nóc nét cao nhất | 7,6 ms |
| 300 con nhỏ nhẹ (5.920 tam giác mỗi con) | 4,7 ms |

60 khung/giây cho phép 16,7 ms. Con số này chỉ tính phần vẽ, chưa tính phần cá suy nghĩ và săn mồi. 

Đo lại ở bước 1, cùng máy, cảnh thật có đủ cá suy nghĩ và đi đàn:

| Cảnh | Khung hình |
|---|---|
| Lúc mới mở, 1920x1080 vẽ ở độ nét 4K | 60 khung/giây, không rớt khung |
| 40 cá và 240 cá cơm, 1920x1080 vẽ ở độ nét 4K | 60 khung/giây, không rớt khung |
| Khổ điện thoại 390x844, trên máy Mac | 60 khung/giây |
| Bản tả thật: 37 cá và 240 cá cơm, 1920x1080, đo ở ba vùng | 60 khung/giây, không rớt khung |
| Đủ 12 loài và khách ghé, 1920x1080, đo ở cả bốn vùng | 60 khung/giây, không rớt khung |

**Chưa đo trên điện thoại thật.**

- Mỗi loài có 3 độ nét. Cá ở xa hoặc nhỏ dùng bản nhẹ. Chỉ vẽ những gì trong khung nhìn.
- Mức tối đa: 40 cá, cộng 240 cá cơm. Chỉ 2 con to nhất trên màn hình dùng bản nét nhất.
- Mỗi vùng tải riêng khi bạn bơi tới gần, để mở game vẫn nhanh.
- Máy yếu thì tự giảm độ nét và số cá trong đàn, không giảm độ mượt.

Hiện cả game là một file 15 MB, trên máy Mac mở khoảng 1 giây (đo bằng nhân Safari). Giới hạn của link là 16 MB, nên muốn thêm loài nữa thì phải giảm bớt dung lượng ảnh hoặc hình khối.

## 10. Các bước

Sau mỗi bước bạn đều có bản chơi được ở cùng link cũ.

| Bước | Làm gì | Xong khi |
|---|---|---|
| 1. Nền đại dương **(xong)** | Bản đồ rộng, camera, 3 độ nét, đi đàn. Có Mít, cá hề, cá cơm. Bố cục web và điện thoại. Chuyển tiến độ cũ sang. Thêm theo góp ý: camera tự do, đói no theo loài, khay thả cá | **Bạn mở web trên máy tính thấy mượt**, mở trên điện thoại cũng ổn |
| 2. Săn mồi **(xong)** | Cá mú, cá mập. Rình, đuổi, trốn, nuốt, bọc bong bóng, trứng, cá cưng | Chạy mô phỏng nhiều giờ: không loài nào quét sạch cả biển |
| 3. Giao diện 3D **(xong)** | Con trai, bong bóng chọn cá, biển gỗ, la bàn, chữ nổi (xô và lọ tôm đã bỏ). Bấm để thả từ trên xuống, kéo để thả đúng chỗ | Không còn phần tử phẳng nào trên màn hình |
| 4. Bốn vùng và trang trí **(xong)** | San hô, sao biển, tàu đắm, vực sâu. Kéo thả để đặt | Bơi từ đầu này sang đầu kia không khựng |
| 5. Bảy loài còn lại **(xong)** | Đuôi gai, ngựa, sứa, bạch tuộc, đuối, rùa, lồng đèn. Thêm theo góp ý: bỏ cho ăn, tự kiếm ăn, rượt mồi trong tầm săn, khách tự ghé | Đủ 12 loài, mỗi loài có nét riêng |
| 6. Âm thanh, tỉ lệ, thêm loài **(xong, chờ bạn nghe)** | Tiếng gần tự nhiên, cỡ theo ngoài biển, kẻ săn mau đói, thêm mực, tôm, cua, sao biển, cá mập đầu búa | Bạn nghe và ưng |
| 7. Điều bất ngờ | Cá voi, đêm phát sáng, đàn cá xếp hình, rương, sổ khám phá | Đủ 7 mục ở phần 5 |
| 8. Thử tổng thể | Chrome, Safari, Edge, Firefox trên máy tính. Safari trên iPhone. Hai máy nuôi chung | 60 khung/giây trên máy tính, không giật trên iPhone 15 |

Trước bước 1, tôi sao lưu bản 1 vào `web/ban-1/` để lúc nào cũng quay lại được. Bản ngay trước bước 6 nằm ở `web/ban-4/`.

## 11. Rủi ro

| Rủi ro | Xử lý |
|---|---|
| Điện thoại không kham nổi | Cần bạn mở thử trên iPhone thật. Nếu giật thì giảm độ nét hoặc số cá |
| Kẻ săn ăn hết cá nhỏ | No thì thôi săn, có chỗ trốn, có trứng, có khách mới ghé. Đã thử bằng mô phỏng |
| 17 loài tốn công dựng | 7 loài thân cá dùng chung một khung xương và bộ chuyển động gốc |
| Chữ 3D khó đọc trên màn hình nhỏ | Chữ dài in lên biển gỗ, thử ở khổ điện thoại dọc |
| Mất tiến độ khi nâng cấp | Có kiểm thử chuyển dữ liệu bản 1 sang bản 2 |

## 12. Chưa làm ở bản này

Nhiều người cùng một đại dương, mua bán, thông báo.
