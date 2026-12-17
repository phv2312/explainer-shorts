# Chuẩn minh họa: lời nói thành hình thế nào

Đọc cùng [kodekloud-script.md](./kodekloud-script.md) (kịch bản) và [kodekloud-shorts.md](./kodekloud-shorts.md) (thông số, màu, thành phần).

Học cách minh họa. Không chép sơ đồ, nhân vật hay ví dụ của KodeKloud.

## 0. Căn cứ

21 video được xem qua khung hình lấy mỗi 6–8 giây; 19 trong số đó có cả bản chép lời để đối chiếu. Chuyển động giữa hai khung hình không quan sát được.

Video dùng làm ví dụ được ghi bằng chủ đề trong ngoặc vuông.

## 1. Nguyên tắc gốc

**Hình là mô hình đang chạy của tình huống, không phải minh họa cho câu nói.** Mỗi vật được nhắc tên là một vật trên màn hình, có trạng thái, và trạng thái đó đổi khi lời nói kể điều gì xảy ra với nó.

## 2. Từ loại lời sang loại hình

| Lời đang làm gì | Hình làm gì | Thấy ở |
|---|---|---|
| Đặt câu hỏi mở đầu | Câu hỏi to, kèm hai ba icon hoặc ảnh thu nhỏ của thứ được hỏi | [cây/trie], [game], [compose/k8s] |
| Dựng tình huống | Đưa từng đối tượng vào, có tên và nhãn | [Zoom], [7 user], [hóa đơn] |
| Đưa con số | Số phóng to; hoặc ô và thanh đúng tỉ lệ | [DDoS], [GPU] |
| So số với giới hạn | Hai thanh ô đặt cạnh nhau, phần tràn tô đỏ | [quantization: 32 GB và 16 GB] |
| Làm phép tính | Phép tính hiện từng vế: `400 GB ÷ 8 = 50 GB` | [GPU], [hashmap], [quantization] |
| Đi qua thuật toán | Một "vật mẫu" đi từng bước, đường đã đi tô vàng, đích có dấu ✓ | [tree], [trie], [từ đi qua 80 layer] |
| Dữ liệu di chuyển | Gói tin nhỏ có nhãn chạy trên đường nối | [QUIC], [NAT], [IDOR] |
| Nhìn vào bên trong | Mở hộp: server thành danh sách bước kiểm tra, router thành bảng | [IDOR], [Rust], [NAT] |
| Phóng vào một phần tử | Thu cả hệ thống lại, phóng to một phần tử, xong thì quay về | [một weight], [một trung tâm dữ liệu] |
| Cách ngây thơ vỡ | Đỏ: viền đỏ, dấu ✕, biểu tượng tắt nguồn, buffer cạn | [server chết], [buffer], [cây thành một đường] |
| "Vậy nếu…?" | Câu hỏi trong bong bóng, sơ đồ giữ nguyên bên dưới | [Zoom], [quantization] |
| Đặt tên thuật ngữ | Tên hiện **sau** khi cơ chế đã chạy xong, chữ màu hoặc pill | [tensor parallelism], [adaptive bitrate], [8-bit] |
| So hai phương án | Chia hai cột hoặc hai hàng, cùng đầu vào | [tree/trie], [compose/k8s] |
| Chốt | Bảng tóm tắt có ✓ ✕, hoặc hai dòng "A → …, B → …" | [quantization], [GPU], [compose/k8s] |
| Dẫn sự việc có thật | Thẻ tên tổ chức, năm, con số | [IDOR], [Rust] |

## 3. Vòng đời của một sơ đồ

Lấy ví dụ video có 3 vòng "cách làm → vỡ → cách tốt hơn":

1. **Dựng**: đối tượng xuất hiện lần lượt, chừa sẵn chỗ (ô trống nét đứt) cho thứ sẽ đến.
2. **Chạy**: dữ liệu đi qua sơ đồ.
3. **Vỡ**: chỉ chỗ hỏng bằng đỏ, ngay tại vị trí đó.
4. **Sửa**: thay đúng phần hỏng; phần còn lại đứng yên.
5. **Gói**: thu nhỏ toàn bộ, đặt cạnh phương án khác.

Người xem không bao giờ phải tìm lại một đối tượng: nó ở nguyên chỗ cũ.

## 4. Kỹ thuật lặp lại

- **Ô vuông làm đơn vị.** RAM, GPU, bit, slot, buffer đều là dãy ô. Đầy, trống, tràn nhìn là thấy.
- **Bản sao thu nhỏ.** 32 điện thoại, 1.000 request, 10 triệu tên được vẽ thành lưới hoặc chồng gạch.
- **Dữ liệu thật.** URL, địa chỉ IP, dòng trong bảng, đoạn YAML, câu `SELECT`, thay vì hộp ghi "data".
- **Khung nét đứt** đi theo lời: nói tới đâu, khung tới đó.
- **Màu theo đối tượng** từ đầu đến cuối; ví dụ tree luôn cyan, trie luôn tím.
- **Trạng thái nhỏ gắn vào đối tượng**: ✓, ✕, đồng hồ, `3/3`, `2/3`.

## 5. Những gì họ không làm

- Không có slide gạch đầu dòng giữa video. Danh sách ngắn chỉ xuất hiện ở đoạn chốt.
- Không chép lời đọc lên màn hình.
- Không dùng hình trang trí không mang thông tin.
- Ảnh chụp chỉ dùng khi chính nó là đối tượng (ảnh game, trình phát video, chân dung nhà toán học).

## 6. Ví dụ tự viết: consistent hashing

Nội dung gốc của repo, dùng để thử chuẩn này.

Số liệu: 12 khóa có giá trị băm 0–11. Vòng tròn như mặt đồng hồ, server A ở 4, B ở 8, C ở 0. Khóa thuộc server đầu tiên theo chiều kim đồng hồ, tính cả vị trí của chính nó.

| # | Vai trò | Lời đọc | Hình |
|---|---|---|---|
| 1 | hook | Thêm một server cache, vì sao gần như cả cache biến mất? | 3 server, 12 ô khóa; câu hỏi phía trên |
| 2 | setup | Bạn có 12 khóa và ba server. | Khóa 0–11 rơi vào ba cột A, B, C |
| 3 | naive | Cách đơn giản: lấy khóa chia 3, dư bao nhiêu thì vào server đó. | Công thức `key % 3`; một khóa đi vào đúng cột |
| 4 | break | Giờ thêm server thứ tư. Công thức thành chia 4. | Cột D hiện ra; `% 3` đổi thành `% 4` |
| 5 | break | Chín trong mười hai khóa đổi chỗ. Chín lần cache miss cùng lúc. | 9 ô đỏ bay sang cột khác; đếm `9/12` |
| 6 | solution | Vậy đừng chia. Hãy đặt cả server và khóa lên một vòng tròn. | Ba cột uốn thành vòng; màu server giữ nguyên |
| 7 | solution | Mỗi khóa đi theo chiều kim đồng hồ đến server đầu tiên. | Một khóa chạy trên vòng, rồi cả 12 khóa đổi màu |
| 8 | solution | Thêm D vào vị trí 2: chỉ khóa 1 và 2 đổi chủ. | D chèn vào; đúng 2 ô đổi màu; `2/12` cạnh `9/12` |
| 9 | followup | Nhưng nhìn xem: A và D mỗi server chỉ có 2 khóa, B và C có 4. | 4 thanh ô lệch nhau |
| 10 | followup | Cho mỗi server nhiều điểm trên vòng, tải sẽ đều hơn. | Mỗi màu tách thành nhiều chấm; thanh gần bằng nhau |
| 11 | recap | Chia lấy dư gắn khóa với số server. Vòng tròn gắn khóa với vị trí. | Hai cột: `% N` và vòng tròn |

## 7. Chấm phần minh họa

- [ ] Mỗi beat có ít nhất một thay đổi trạng thái, không chỉ thêm chữ.
- [ ] Mọi vật được nhắc trong lời đều có trên hình.
- [ ] Đối tượng giữ nguyên vị trí và màu giữa các beat.
- [ ] Con số trong lời khớp với số ô, số vật trên hình.
- [ ] Chỗ "vỡ" nhìn thấy được khi tắt tiếng.
- [ ] Thuật ngữ hiện sau cơ chế.

## 8. Kéo theo cho thiết kế repo

Kịch bản không nên chỉ là danh sách câu. Mỗi beat cần mô tả **thao tác trên đối tượng có tên**:

```json
{
  "say": "Thêm D vào vị trí 2: chỉ khóa 1 và 2 đổi chủ.",
  "role": "solution",
  "ops": [
    {"op": "add", "id": "server_D", "at": 2},
    {"op": "recolor", "ids": ["key_1", "key_2"], "color": "server_D"},
    {"op": "count", "id": "moved", "value": "2/12"}
  ]
}
```

Đối tượng sống xuyên các beat, vì vậy bộ sinh mã phải giữ trạng thái cảnh, và bộ kiểm tra có thể so số liệu trong `say` với `ops`.
