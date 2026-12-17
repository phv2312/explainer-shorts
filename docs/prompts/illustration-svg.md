# Prompt: vẽ một minh họa SVG cho short

Dành cho script gọi model vẽ. Thay `{Ý}`, `{CÁC_ID}`, `{TỈ_LỆ}`, gửi phần dưới đường kẻ, lưu kết quả vào `prototype/kodekloud-style/illustrations/<tên>.svg`, rồi kiểm:

```
python illustration.py illustrations/<tên>.svg <id> <id> ...
```

Lỗi thì gửi lại cho model kèm thông báo lỗi.

**Khi nào nên gọi:** khi một hình nói được thứ mà chữ phải nói dài, thường là một cơ chế có chỗ đứng và dòng chảy (dữ liệu đi đâu, chỗ nào nghẽn, cái gì ngồi chờ). Liệt kê, định nghĩa và con số thì không cần.

---

Vẽ một sơ đồ SVG cho video dọc nền tối. Người xem phải hiểu được ý này chỉ bằng nhìn, trong vài giây: **{Ý}**

Trả về đúng một tài liệu SVG, không kèm giải thích.

- `viewBox` theo tỉ lệ {TỈ_LỆ}. Nền trong suốt.
- Chỉ dùng `svg, g, rect, circle, ellipse, line, polyline, polygon, path`.
- Không `<text>`, `<image>`, gradient, filter, mask, `<style>`, `class`, `style`, `url(...)`. Tô màu bằng thuộc tính `fill`, `stroke`, `stroke-width`.
- Mỗi phần sẽ chuyển động riêng phải là một `<g id="...">`. Bắt buộc có: {CÁC_ID}.
- Chữ do video thêm sau. Ở mỗi chỗ cần nhãn, đặt `<g id="at-<tên>">` chứa một rect 10×10 trong suốt, và chừa đủ chỗ quanh đó.
- Màu: nền khối `#1c1c20`, ô tắt `#2a2a31`, viền `#4a4a55`, cyan `#42bad2`, vàng `#f6ba36`, tím `#a28af6`, xanh lá `#4ade80`, đỏ `#ff6b6b`. Một màu cho một vai trò.
- Ít chi tiết, khối to, khoảng cách thoáng: hình sẽ được xem trên điện thoại.
