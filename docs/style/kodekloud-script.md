# Chuẩn kịch bản: KodeKloud Shorts

Phần quan trọng nhất của chuẩn đầu ra. Phần hình nằm ở [kodekloud-shorts.md](./kodekloud-shorts.md).

Học cấu trúc và cách giải thích. Không chép lời hay ví dụ của KodeKloud.

## 0. Căn cứ

Bản chép lời (phụ đề tự động) của 20 Shorts, đọc trên YouTube ngày 2026-12-17. Số video ghi ở mỗi mục là đếm tay từ 20 bản này.

Nhóm chủ đề: system design, cấu trúc dữ liệu, mạng, bảo mật, hạ tầng, AI. Chỉ gồm video mới của kênh, nên có thể không đại diện cho video cũ.

## 1. Độ dài và tốc độ

| Mục | Giá trị |
|---|---|
| Thời lượng | đa số 2:30–2:59 |
| Số từ (tiếng Anh) | 590–655 cho video khoảng 2:55 |
| Tốc độ | 200–220 từ/phút (đo trên 7 video) |

Tiếng Việt: chưa đo. Cần chạy TTS rồi chỉnh số từ theo thời lượng thật.

## 2. Khung bài

Mọi bài phải trả lời đủ ba phần (yêu cầu của dự án):

1. **Vì sao**: tại sao người xem cần công nghệ này (đoạn 1–4).
2. **Cái gì và làm thế nào**: cách hoạt động, đi trên đúng một ví dụ (đoạn 5–6).
3. **Tóm lại**: màn cuối gom 3 thẻ ngắn: vì sao, làm sao, cái giá hoặc điều cần nhớ (đoạn 7).

So sánh với công nghệ đã có trước là **tùy chọn**: chỉ thêm khi nó giúp hiểu cách làm. Short được phép chỉ tập trung giải thích một thứ.

| Đoạn | Thời điểm (video ~2:55) | Việc phải làm |
|---|---|---|
| 1. Móc | 0:00–0:08 | Một câu hỏi cụ thể |
| 2. Dựng tình huống | 0:05–0:20 | Người, vật, con số cụ thể |
| 3. Cách đơn giản nhất | 0:20–0:50 | Đề xuất giải pháp ngây thơ và cho nó chạy |
| 4. Nó vỡ ở đâu | tiếp theo | Chỉ ra bằng con số hoặc sự cố |
| 5. Cách thật | 0:50–2:10 | Đi từng bước qua đúng tình huống đó, đặt tên thuật ngữ **sau** khi đã hiểu |
| 6. Câu hỏi phản biện | 2:00–2:35 | "Vậy nếu… thì sao?": lỗi, trường hợp biên, cái giá phải trả |
| 7. Chốt | 2:35–2:52 | Quy tắc chọn hoặc một câu mô hình tư duy |
| 8. Kêu gọi | 3 giây cuối | Một câu cố định |

Đoạn 3–5 có thể lặp nhiều vòng: giải pháp → vỡ → giải pháp tốt hơn. Ví dụ, video Zoom đi qua ba vòng: gửi thẳng, server trộn hình, server chỉ chuyển tiếp.

## 3. Móc mở đầu

| Kiểu | Khuôn | Số video |
|---|---|---|
| Sản phẩm quen thuộc làm được điều khó | "Làm sao X làm được Y?" | 5 |
| Đối đầu | "A khác B thế nào, dùng cái nào?" | 4 |
| Định nghĩa | "X là gì và vì sao cần?" | 3 |
| Nghịch lý | "Đã có Y rồi, sao còn cần X?" | 3 |
| Niềm tin phổ biến | "Nhiều người nghĩ… nhưng vì sao?" | 1 |
| Quan sát hằng ngày | "Bạn có để ý…?" | 1 |
| Sự cố hoặc câu phỏng vấn | "Lỡ xóa 10 triệu user thì sao?" | 1 |
| Nêu vấn đề | "Model lớn không vừa một GPU" | 1 |
| Bối cảnh rồi hỏi | "Cả nhà chung một IP, router chia thế nào?" | 1 |

Câu hỏi nằm ngay trong một hai câu đầu. Không chào hỏi, không giới thiệu kênh, không nêu mục lục.

Với kiểu đối đầu hoặc định nghĩa, thường thêm **nghịch lý thứ hai** ngay sau đó để giữ người xem: "nếu A nhanh như vậy, sao vẫn cần B?".

## 4. Thủ pháp

**Một tình huống xuyên suốt.** Dựng một lần, dùng đến hết: cùng những người đó, cùng con số đó. Ví dụ: ba người họp ở ba thành phố; bảy cái tên, tìm một tên.

**Con số tính được.** Phép tính hiện ra trước mắt người xem: 9 bản × 1,5 Mbps = hơn 13 Mbps; 8 tỷ trọng số × 4 byte = 32 GB; 10 triệu tên thì cây sâu khoảng 23 tầng.

**Cho cách ngây thơ một cơ hội.** Nói rõ nó chạy được đến đâu ("cách này ổn với cuộc gọi nhỏ") rồi mới chỉ chỗ vỡ.

**Tự hỏi thay người xem.** Mỗi lần chuyển đoạn là một câu hỏi: "Giờ bạn có thể hỏi…", "Vậy ai ghép lưới hình?", "Nếu cả trung tâm dữ liệu sập thì sao?".

**Chỉ tay vào điểm then chốt.** "Để ý chỗ này…", dùng một hai lần mỗi video, ngay trước ý quan trọng nhất.

**Neo vào thực tế.** Tên sản phẩm, cấu hình, sự cố có thật: Netflix Open Connect, `recovery_target_time` của Postgres, TreeMap của Java. Phải kiểm chứng được.

**Nói cái giá.** Giải pháp nào cũng có mặt trái: tốn bộ nhớ, chậm hơn, phải tự quản lý, chất lượng giảm.

## 5. Giọng văn

- Câu ngắn, thì hiện tại, nói với "bạn".
- Nối câu bằng "Giờ", "Vậy", "Nhưng", "Giả sử".
- Mỗi câu một ý, mỗi ý ứng với **một thay đổi trên hình**.
- Thuật ngữ mới được giải thích bằng việc nó làm, rồi mới gọi tên ("…việc này gọi là cache miss").

## 6. Kết

| Kiểu | Khi dùng |
|---|---|
| Quy tắc chọn: "nếu… dùng A, nếu… dùng B" | đối đầu |
| Câu mô hình tư duy: "X làm việc này, Y làm việc kia" | khái niệm |
| Gói lại chuỗi giải pháp trong 2–3 câu | hệ thống |

Sau đó là một câu kêu gọi đăng ký, giống nhau ở mọi video.

## 7. Mẫu prompt sinh kịch bản

```
Chủ đề: {topic}. Người xem: {audience}. Thời lượng: {seconds} giây.

Viết kịch bản gồm các beat. Mỗi beat có:
- say: 1–2 câu lời đọc
- show: thay đổi trên sơ đồ khi câu đó được đọc
- role: hook | setup | naive | break | solution | followup | recap | cta

Ràng buộc:
- Beat đầu là một câu hỏi cụ thể, không chào hỏi.
- Một tình huống cụ thể có tên và số, dùng xuyên suốt.
- Có ít nhất một vòng naive → break → solution.
- Có ít nhất một followup dạng "nếu… thì sao?" và một cái giá phải trả.
- recap là quy tắc chọn hoặc một câu mô hình tư duy.
- Mọi con số tính được; phép tính phải đúng.
- Sự thật về sản phẩm thật phải kèm nguồn.
```

## 8. Chấm kịch bản

- [ ] Câu hỏi xuất hiện trong 8 giây đầu.
- [ ] Trả lời đúng **một** câu hỏi.
- [ ] Tình huống ở đầu vẫn được dùng ở cuối.
- [ ] Người xem thấy vì sao cách đơn giản không đủ.
- [ ] Không thuật ngữ nào dùng trước khi giải thích.
- [ ] Phép tính đúng, sự thật có nguồn.
- [ ] Mỗi câu lời đọc có một thay đổi hình tương ứng.
- [ ] Có câu chốt nhớ được.
- [ ] Đủ ba phần: vì sao, làm thế nào, tóm lại.
- [ ] Đoạn so sánh (nếu có) giúp hiểu cách làm; bỏ được thì bỏ.
