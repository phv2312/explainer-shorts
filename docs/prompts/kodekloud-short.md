# Prompt: làm một short giải thích kỹ thuật

Cách dùng: đưa toàn bộ phần dưới đường kẻ cho một agent đọc và chạy được code trong repo này, sau khi thay `{CHỦ_ĐỀ}`. `{GHI_CHÚ}` để trống cũng được.

---

Làm một video short dọc giải thích **{CHỦ_ĐỀ}** bằng tiếng Việt, theo phong cách KodeKloud Shorts.
Ghi chú thêm: {GHI_CHÚ}

Người xem là lập trình viên biết cơ bản, chưa biết chủ đề này. Xem xong họ phải tự nói lại được: vì sao cần nó, nó làm gì, cái giá là gì.

Đọc trước: `docs/style/kodekloud-script.md`, `docs/style/kodekloud-illustration.md`, `prototype/kodekloud-style/kit.py`, và một video mẫu như `quantization.py` cùng thư mục.

Làm theo hai bước. **Viết xong kịch bản thì dừng, chờ tôi duyệt**, rồi mới viết code.

## Bước 1: Kịch bản

Một short chỉ trả lời **một** câu hỏi, đi trên **một** ví dụ có con số tính được, dùng ví dụ đó từ đầu đến cuối.

Ba phần bắt buộc:

1. **Vì sao**: mở bằng một câu hỏi cụ thể trong 8 giây đầu, rồi cho thấy không có công nghệ này thì hỏng ở đâu.
2. **Làm thế nào**: thử cách đơn giản nhất, cho nó vỡ, rồi đến cách thật, đi từng bước. Giải thích xong mới gọi tên thuật ngữ. Thêm một câu "vậy nếu… thì sao?" về giới hạn hoặc cái giá.
3. **Tóm lại**: 3 thẻ ngắn (vì sao, làm sao, cái giá hoặc điều cần nhớ).

So sánh với công nghệ khác là tùy chọn. Chỉ thêm khi nó giúp hiểu cách làm; mặc định là không.

Lời đọc:

- Câu ngắn, từ thường ngày, nói với "bạn". Mỗi đoạn một ý, một đến ba câu.
- Video dài vừa đủ để hiểu trọn, tối đa khoảng 3 phút, tối đa 12 cảnh. Đừng kéo dài cho đủ, không đọc nhanh hơn.
- Số viết kiểu Việt: 4,5 và 500.500.

Sự thật:

- Con số tính được thì chạy thử để kiểm, và ghi phép tính.
- Thông tin về sản phẩm, model, paper thật phải tra nguồn và ghi link. Không tra được thì nói rõ.
- Ví dụ dựng ra (token, trọng số, hội thoại) phải ghi là minh họa.

Trình bày kịch bản thành bảng: số thứ tự, lời đọc, hình trên màn, cái gì chuyển động. Kèm danh sách nguồn và phép tính.

## Bước 2: Dựng hình

Viết `prototype/kodekloud-style/<tên>.py`, một class kế thừa `Short` trong `kit.py`:

- `srt = "<tên>.srt"`; mỗi đoạn lời bắt đầu bằng `self.say(...)`, sau đó là hoạt hình của đoạn đó; kết thúc bằng `self.finish()`.
- Dùng sẵn `title`, `pill`, `card`, `chip`, `model`, `marching`, `swap`, `clear_all`, và `self.stack(tiêu_đề, [(nhãn, màu, [dòng])])` cho màn tóm tắt. `stack` tự xóa màn; đoạn sau nó phải tự `clear_all()`.
- Docstring ghi nguồn và phép tính.

Luật hình:

- Hình kể chuyện, chữ chỉ gắn nhãn. Mỗi câu lời có một thay đổi hình tương ứng.
- Một vật giữ nguyên hình và màu suốt video. Biến đổi vật đang có thay vì xóa rồi vẽ lại.
- Nội dung nằm trong khoảng 10% đến 75% chiều cao. Không phụ đề trên hình.
- Không đứng yên quá 5 giây.
- Số đếm thay bằng `swap`, không morph chữ số. Không dùng `Indicate` trên nhóm thẻ (nó tô thành khối đặc).
- Chỉ mượn phong cách: không dùng logo, tên hay hình vẽ của KodeKloud.

## Kiểm tra trước khi giao

1. Render nháp: `python -m manim -qm -r 540,960 --fps 30 <tên>.py <Class>` (Manim 0.22.1). Môi trường chưa có thì tạo venv và cài.
2. Xuất khung hình ở cuối mỗi đoạn lời (theo mốc trong `.srt`) và **nhìn từng khung**: chữ tràn, vật đè nhau, thiếu ngữ cảnh.
3. Đo quãng đứng yên dài nhất.
4. Sửa xong mới render bản cuối: `-qh -r 1080,1920 --fps 30`, đặt `.mp4` cạnh file `.py`.

Khi giao, nói ngắn gọn: video dài bao nhiêu, đã kiểm gì, chỗ nào chưa kiểm, sự thật nào chưa chắc.
