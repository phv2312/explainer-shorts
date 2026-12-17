# Chuẩn phong cách: KodeKloud Shorts

Mô tả video mà repo này cần sinh ra. Dùng để viết prompt, thiết kế thành phần Manim và chấm video đầu ra.

Chỉ học **cách giải thích và cách dựng hình**. Không dùng logo, hình, nhân vật, lời thoại hay sơ đồ của KodeKloud trong sản phẩm.

## 0. Căn cứ

10 Shorts trong `videos/kodekloud-shorts/`:

- Hình: xem khung hình lấy mỗi 6 giây của cả 10 video.
- Số đo (màu, bố cục, chuyển động, khoảng lặng): đo tự động trên 10 video này.
- Chưa nghe âm thanh. Giọng đọc, nhạc và hiệu ứng âm thanh chưa được đánh giá.

Kịch bản và cách minh họa được hiệu chỉnh trên tập rộng hơn, ở hai tài liệu riêng:

- [kodekloud-script.md](./kodekloud-script.md): kịch bản (20 bản chép lời).
- [kodekloud-illustration.md](./kodekloud-illustration.md): cách minh họa (21 video).

## 1. Thông số

| Mục | KodeKloud | Đích cho repo |
|---|---|---|
| Khung | 9:16, bản tải về 720×1280, 30 fps | 1080×1920, 30 fps |
| Độ dài | 1:56–2:58, trung vị 2:54 | 2–3 phút |
| Nền | `#090909` (một số video `#0c0c11`), phẳng | `#090909` |
| Tốc độ lời | 200–220 từ/phút (7 video, tiếng Anh) | tiếng Việt cần đo lại |
| Ngắt nghỉ | 26–41 khoảng lặng ≥0,35 giây mỗi video, khoảng 10% thời lượng | có nghỉ giữa các ý |
| Phụ đề trên hình | không thấy | tắt mặc định, xuất SRT riêng |

## 2. Bố cục

- Nội dung chính nằm khoảng **10%–75% chiều cao**. Phần dưới để trống cho giao diện Shorts.
- Góc trên phải dành cho logo kênh.
- Tiêu đề, nếu có, ở trên cùng, căn giữa. Tiêu đề đổi theo phần: `PULL CDN` → `PUSH CDN`, `Without anycast` → `With anycast`.
- Sơ đồ xếp **theo chiều dọc**: nguồn ở trên, đích ở dưới. Khi so sánh hai thứ thì chia hai cột.
- Vị trí đối tượng giữ cố định suốt video, để người xem nhớ "cái gì nằm ở đâu".

## 3. Màu

| Vai trò | Màu | Nguồn |
|---|---|---|
| Nhấn 1 (cyan) | `#42bad2` | đo |
| Nhấn 2 (vàng) | `#f6ba36` | đo |
| Nhấn 3 (tím) | `#a28af6` | đo |
| Cam | `#f67e1e` | đo |
| Xanh dương | `#0696f6` | đo |
| Hồng (nhân vật, app) | khoảng `#ff6b9d` | ước lượng |
| Đỏ (lỗi, mất, xung đột) | khoảng `#ff6b6b` | ước lượng |
| Xanh lá (đúng, xong) | khoảng `#4ade80` | ước lượng |
| Thẻ, khung | khoảng `#1c1c20` | ước lượng |
| Chữ chính | trắng ngà | ước lượng |

Quy tắc:

- **Mỗi đối tượng giữ một màu** suốt video (Redis vàng, Postgres cyan).
- Đỏ và xanh lá chỉ dùng cho trạng thái.
- Một cảnh có 2–3 màu nhấn, còn lại là xám.

## 4. Chữ

- Kiểu bút dạ viết tay, chủ yếu viết hoa cỡ nhỏ (trông giống *Permanent Marker*, chưa xác nhận).
- Chữ đơn cách (monospace) cho dữ liệu: IP, SQL, lệnh, số liệu.
- Nhãn dài 1–3 từ. Câu hoàn chỉnh chỉ dùng cho câu hỏi hoặc câu chốt, tối đa 2 dòng.
- Con số quan trọng được phóng to đứng riêng (`31,000+`, `10,000+ KM`, `≈23 steps`).

## 5. Thành phần cần có

| Thành phần | Dùng để | Gặp ở |
|---|---|---|
| Thẻ đối tượng (icon + tên, viền màu) | server, database, dịch vụ | hầu hết |
| Thiết bị (điện thoại, laptop) có màn hình giả | phía người dùng | uber, nat, quic, cdn |
| Nhân vật có tên (`You`, `Alan`) | biến khái niệm thành tình huống | uber, zoom, game |
| Đường nối liền / nét đứt | quan hệ, đường đi | hầu hết |
| Gói tin chạy trên đường nối | dữ liệu di chuyển | quic, ddos, uber |
| Bảng nhỏ (key/value, hàng dữ liệu) | trạng thái bên trong | cache, recover-users, nat |
| Thanh ô (RAM, slot, tải) | dung lượng, mức đầy | cache, hashmap, ddos |
| Cửa sổ terminal / trình duyệt | lệnh và kết quả | cache, recover-users, ddos |
| Nhãn nền màu (pill) | tên trạng thái, cảnh báo | hầu hết |
| Khung nét đứt | "nhìn vào đây" | hầu hết |
| Bản đồ, quả địa cầu | khoảng cách địa lý | zoom, cdn, ddos |

## 6. Chuyển động

Số đo trên 10 video:

- Có gì đó chuyển động trong **46%–96%** thời lượng.
- Đoạn đứng yên điển hình **0,4–1,1 giây**, dài nhất **4,6 giây**.
- Gần như không có cắt cảnh toàn khung. Ngoại lệ duy nhất là cảnh bản đồ 3D của video Uber.

Quy tắc:

1. **Một sơ đồ sống**: thêm, bớt, biến đổi trên sơ đồ đang có thay vì xóa rồi vẽ lại.
2. Phần đang nói sáng rõ, phần còn lại mờ đi (khoảng 30%).
3. Phần tử xuất hiện **đúng lúc lời đọc nhắc tới**.
4. Không để màn hình đứng yên quá 4–5 giây.
5. Quá trình thì cho thấy từng bước: gói tin chạy, ký tự được cộng từng chữ, hàng bị xóa.
6. Khi đổi phần lớn: làm mờ, thu gọn đối tượng cũ vào một góc, rồi mở phần mới.

## 7. Cấu trúc kịch bản

Xem [kodekloud-script.md](./kodekloud-script.md).

## 8. Danh sách chấm video

Tự động được:

- [ ] 9:16, dài 2–3 phút.
- [ ] Không chữ hay đối tượng nào ra ngoài khung hoặc đè lên nhau.
- [ ] Nội dung không lấn xuống dưới 75–78% chiều cao.
- [ ] Không đoạn nào đứng yên quá 5 giây.
- [ ] Không quá 3 màu nhấn trong một cảnh.
- [ ] Nhãn không quá 3 từ (trừ câu hỏi, câu chốt).

Cần người hoặc model xem:

- [ ] 3 giây đầu có câu hỏi, đối đầu, sự cố hoặc con số.
- [ ] Có ví dụ cụ thể với tên và số.
- [ ] Hình xuất hiện khớp lời.
- [ ] Tắt tiếng vẫn đoán được đang nói gì.
- [ ] Tắt hình vẫn hiểu được lập luận.
- [ ] Kết bằng một câu mô hình tư duy.

## 9. Ảnh hưởng đến repo

| Hiện có | Cần đổi |
|---|---|
| Khung 16:9 | 9:16 (`pixel_width=1080`, `pixel_height=1920`, `frame_width=9`, `frame_height=16`) |
| Giải thích bằng câu chữ trên màn hình | Giọng đọc (TTS), lấy thời lượng audio để định thời hoạt cảnh |
| Mỗi cảnh tự vẽ hình | Thư viện thành phần dùng chung (mục 5) và bảng màu (mục 3) |
| Cảnh độc lập, xóa rồi vẽ mới | Giữ đối tượng xuyên các beat |

Thứ tự nên làm: (1) dựng 20–30 giây không tiếng để kiểm tra hình; (2) thêm TTS và đồng bộ; (3) tách thành thư viện thành phần; (4) viết prompt theo mục 6 và tài liệu kịch bản.

## 10. Chưa biết

- KodeKloud dùng công cụ gì để dựng.
- Giọng đọc là người hay TTS; có nhạc nền hay không.
- Cảnh bản đồ 3D: nên bỏ qua ở giai đoạn đầu.
