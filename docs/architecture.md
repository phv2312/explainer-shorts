# Kiến trúc của `animation`

Tài liệu này dành cho người muốn hiểu repo ở mức tổng thể, không cần đọc code trước. Đọc khoảng 10 phút.

`animation` nhận một **chủ đề** và cho ra một **video dọc dài tối đa 3 phút** giải thích chủ đề đó, có giọng đọc và phụ đề, theo phong cách [KodeKloud Shorts](style/kodekloud-shorts.md).

Ý tưởng chính gói trong một câu: **model viết kịch bản, vẽ hình và viết code Manim, còn chương trình chạy code đó, đo kết quả và bắt model sửa.**

## 1. Hành trình của một video

Bạn gọi hai pipeline từ script của mình (không có CLI, ví dụ trong [README](../README.md)). Giữa hai bước là chỗ để bạn đọc và sửa kịch bản.

```mermaid
flowchart TD
    topic(["Chủ đề: Speculative decoding"])

    subgraph c1["Bước 1: script_pipeline.write"]
        write["Viết kịch bản"]
    end

    review{{"Bạn đọc script.md, sửa script.yaml nếu cần"}}

    subgraph c2["Bước 2: build_pipeline.build"]
        direction TB
        voice["Đọc từng câu thành tiếng"]
        draw["Vẽ sơ đồ SVG cho cảnh cần hình"]
        scene["Dựng từng cảnh"]
        join["Ghép các cảnh, render cả video"]
        voice --> draw --> scene --> join
    end

    out(["video.mp4, subtitles.srt, manifest.json"])

    topic --> write --> review --> voice
    join --> out
```

Muốn bỏ qua bước duyệt thì gọi hai pipeline liền nhau.

Có ba từ sẽ gặp suốt tài liệu:

| Từ | Nghĩa |
|---|---|
| **Scene** (cảnh) | Một ý trọn vẹn, ví dụ "kiểm tra bản nháp". Là đơn vị được viết và viết lại |
| **Beat** | Một câu đọc kèm điều xảy ra trên màn trong lúc đọc câu đó. Một scene gồm vài beat |
| **Run** | Một thư mục trong `runs/`, chứa mọi thứ của một video |

Một đoạn kịch bản thật:

```yaml
- id: kiem_tra_ban_nhap            # scene
  beats:
  - id: gui_ca_day                 # beat
    say: Thay vào đó, bạn gửi cả dãy A, B, X cho mô hình lớn kiểm tra trong một lượt.
    on_screen: Từ màn trống, khối xanh dương hiện lên; cả dãy ô kem A, B, X trượt vào khối cùng lúc.
```

Giọng đọc được tạo **trước** khi viết cảnh. Độ dài thật của câu đọc quyết định mỗi beat kéo dài bao lâu, nên hình khớp với tiếng.

## 2. Ai làm việc gì

Có ba agent (dùng OpenAI Agents SDK, gọi Azure OpenAI). Chúng không nói chuyện với nhau. `pipeline` gọi run service của từng agent và chuyển kết quả sang bước sau.

```mermaid
flowchart LR
    pipeline["pipeline: điều phối"]

    script["Agent script"]
    illustration["Agent illustration"]
    scene["Agent scene"]

    pipeline -- "chủ đề" --> script
    script -- "kịch bản" --> pipeline
    pipeline -- "ý tưởng hình" --> illustration
    illustration -- "SVG" --> pipeline
    pipeline -- "cảnh, giọng đọc, SVG" --> scene
    scene -- "code của cảnh" --> pipeline
```

| Agent | Tool của nó | Khi nào dừng |
|---|---|---|
| `script` | `save_script`: kiểm và lưu kịch bản, trả về các lỗi cần sửa | Lưu được bản không lỗi, hoặc hết 4 lượt |
| `illustration` | `write_drawing`: ghi SVG ra file. `check_drawing`: kiểm file bằng Chrome, trả lỗi và ảnh. `save_drawing`: chốt file đã qua kiểm | Lưu được, hoặc hết 9 lượt |
| `scene` | `render_scene`: render thử. `view_frames`: xem ảnh từng beat. `save_scene`: chốt bản đã xem | Lưu được, hoặc hết 10 lượt |

Cả lệnh dùng chung một giới hạn số lần gọi model (mặc định 150). Tối đa 2 agent và 2 lần render chạy cùng lúc (`ANIMATION_CONCURRENCY`) để chi phí không chạy mất kiểm soát.

## 3. Trái tim của hệ thống: dựng một cảnh

Đây là phần đáng hiểu nhất. Model viết một method Python cho cảnh, rồi được **xem kết quả** và sửa.

```mermaid
sequenceDiagram
    participant M as Model
    participant T as Tool
    participant E as SceneEngine

    M->>T: render_scene(code)
    T->>T: kiểm tĩnh code
    alt code sai ngay từ đầu
        T-->>M: danh sách lỗi
    else code hợp lệ
        T->>E: render riêng cảnh này
        E-->>T: video, manifest, ảnh cuối mỗi beat
        T-->>M: danh sách lỗi đo được
    end
    M->>T: view_frames()
    T-->>M: ảnh của từng beat
    Note over M,E: còn lỗi hoặc nhìn chưa ổn thì sửa code và render lại
    M->>T: save_scene()
    T-->>M: đã lưu, hoặc lý do chưa lưu được
```

Có hai loại kiểm tra bổ sung cho nhau:

- **Máy đo** (từ `manifest.json`): chữ đè chữ, chữ quá mờ, tràn khỏi vùng an toàn, màn hình trống, hình đứng yên quá 5 giây, animation dài hơn câu đọc.
- **Model nhìn ảnh**: những thứ máy không đo được, ví dụ hình có đúng ý câu đọc không.

`save_scene` chỉ nhận bản đã render, đã xem ảnh, và không nhiều lỗi hơn một bản trước đó. Nếu hết lượt mà chưa lưu, hệ thống lấy bản **ít lỗi nhất**. Các cảnh được dựng song song (tối đa 2 cảnh cùng lúc), sau đó ghép thành một file code và render lại cả video.

### Vẽ sơ đồ

Agent `illustration` tự vẽ và tự kiểm, không nhờ agent khác:

1. `write_drawing(svg)` ghi SVG ra một file tạm và trả về đường dẫn.
2. `check_drawing(path)` kiểm thẻ, thuộc tính và `id` bắt buộc. Qua được thì mở file trong Chrome headless để đo tỉ lệ `viewBox`, phần nhỏ quá hoặc tràn khung, rồi chụp ảnh cho model xem.
3. `save_drawing(path)` chỉ nhận file đã qua bước 2 mà không còn lỗi.

Nếu hết lượt hoặc API lỗi, hệ thống lấy bản qua kiểm gần nhất; không có bản nào thì cảnh được dựng không hình. Hình vẽ xong được giữ trong `runs/<tên>/drawings/` và dùng lại ở lần build sau; muốn vẽ lại thì xóa file đó.

## 4. Code do model viết thì không được tin

Code cảnh là code lạ, nên nó chạy trong một hộp kín.

```mermaid
flowchart LR
    subgraph app["Ứng dụng (tin cậy)"]
        engine["LocalSceneEngine"]
    end

    subgraph box["sandbox-exec của macOS: không có mạng, không đọc được thư mục home"]
        direction TB
        tmp["Thư mục tạm: scene.py, SVG, audio, bản sao của kit"]
        manim["Manim"]
        tmp --> manim
    end

    engine -- "chép đầu vào" --> tmp
    manim -- "video.mp4, manifest.json" --> engine
```

Môi trường Python và thư mục font vẫn đọc được. Biến môi trường chỉ gồm vài giá trị tối thiểu, nên khóa API không lọt vào. Quá thời gian thì cả nhóm tiến trình bị dừng.

`kit` là thư viện hình nhỏ viết trên Manim (hộp, chữ, màu, nhịp theo beat). Model viết code bằng `kit`, nhờ vậy các video giữ cùng một phong cách, và chính `kit` ghi lại số đo vào manifest.

## 5. Bản đồ code

Mũi tên nghĩa là "dùng".

```mermaid
flowchart TD
    caller["script của bạn"] --> container["container.py: nối mọi thứ"]
    container --> pipeline["pipeline/: thứ tự các bước"]

    pipeline --> agents["agents/: script, illustration, scene"]
    pipeline --> iscene["SceneEngine"]
    pipeline --> ivoice["Voice"]
    pipeline --> istorage["FileStorage"]
    agents --> iscene

    iscene -. "bản chạy: LocalSceneEngine" .-> manim["Manim + kit"]
    ivoice -. "bản chạy: MacSayVoice" .-> say["lệnh say"]
    istorage -. "bản chạy: LocalStorage" .-> disk["thư mục runs/"]
```

Ba interface (`SceneEngine`, `Voice`, `FileStorage`) là chỗ để thay thế sau này: render trên container, giọng TTS khác, lưu lên cloud. Chỉ `container.py` biết đang dùng bản cài đặt nào.

| Thư mục trong `animation/` | Trách nhiệm |
|---|---|
| `pipeline/` | Ba pipeline, mỗi cái một thư mục (`script/`, `build/`, `render/`) gồm `models.py` và `services.py`; chỉ `build` được dùng `render`. Đọc ghi file của một run nằm ở `repositories.py` |
| `agents/` | Ba agent. Mỗi agent một thư mục, phần dùng chung nằm ở gốc (`runner.py`, `tool_errors.py`) |
| `browser/` | Chrome headless |
| `templating/` | Đọc và điền template Jinja2 |
| `scene/` | Engine render và hợp đồng dữ liệu với code sinh ra (`contract.py`) |
| `kit/` | Thư viện hình mà code sinh ra được dùng |
| `voice/` | Chữ thành tiếng |
| `storages/` | Lưu file theo key |

Bên trong mỗi agent, tên file luôn giống nhau:

| File | Chứa gì |
|---|---|
| `factories.py` | Khai báo agent: chỉ dẫn, tool, cài đặt |
| `tools.py` | Hàm model được gọi, gom trong một danh sách `*_TOOLS` |
| `prompts.py` | Điền prompt từ `templates/` |
| `runner.py` | Run service: khởi chạy agent. Đặt tên theo việc nó làm (`ScriptWriter`, `Illustrator`, `SceneWriter`) |
| `services.py` | Tùy chọn: chỉ thêm khi logic của tool đủ phức tạp. Hiện chưa agent nào cần |
| `context.py` | Trạng thái của một lần chạy |
| `models.py` | Kiểu dữ liệu và luật kiểm tra |
| `templates/` | Prompt (Jinja2) |

Các ranh giới giữa module được kiểm tự động bằng `uv run lint-imports`.

## 6. Một run để lại gì

```
runs/speculative-decoding/
  script.yaml        kịch bản, sửa tay được
  script.md          cùng nội dung, dễ đọc
  scene.py           code Manim đã sinh
  beats.json         lời đọc và thời lượng từng beat
  art/  audio/       sơ đồ SVG và giọng đọc
  drawings/          sơ đồ đã vẽ, để build lại không phải trả tiền
  video.mp4          kết quả
  subtitles.srt
  manifest.json      số đo của bản render
  usage.jsonl        số token của từng lần gọi model
```

Vì `scene.py`, `beats.json`, `art/` và `audio/` được giữ lại, bạn render lại được **không tốn tiền model**:

```python
source = await container.source(Path("runs/speculative-decoding")).get()
await container.render_pipeline.render("speculative-decoding", source, settings.final_frame)
```

## 7. Muốn đổi thì sửa ở đâu

| Muốn đổi | Sửa |
|---|---|
| Cách kể chuyện, độ dài | [agents/script/templates/write.txt.j2](../animation/agents/script/templates/write.txt.j2) |
| Phong cách sơ đồ | [agents/illustration/templates/draw.txt.j2](../animation/agents/illustration/templates/draw.txt.j2) |
| Cách dàn cảnh, chuyển động | [agents/scene/templates/write.txt.j2](../animation/agents/scene/templates/write.txt.j2) |
| Màu, font, hình có sẵn | [kit/](../animation/kit/) |
| Luật kiểm hình | [scene/contract.py](../animation/scene/contract.py) |
| Model, giọng đọc, giới hạn, đường dẫn và cờ Chrome | `.env`, xem [settings.py](../animation/settings.py) |
| Thêm giọng đọc hay engine mới | Viết class theo interface, đăng ký ở [container.py](../animation/container.py) |

## 8. Giới hạn hiện tại

- **Chỉ chạy trên macOS**, vì dùng `sandbox-exec` và lệnh `say`.
- **Cần Chrome hoặc Chromium** để vẽ sơ đồ. Đặt `CHROME_PATH` nếu cài ở chỗ lạ.
- **Một cảnh không render được thì cả lệnh `build` thất bại.** Code đã sinh vẫn được lưu nhưng thiếu cảnh đó, và chạy lại sẽ trả tiền cho tất cả các cảnh.
- **Lỗi của máy** (thiếu sandbox, Chrome hỏng) làm dừng cả lệnh. Model chỉ nhận những lỗi nó tự sửa được.
- **`save_scene` chặn bản có nhiều lỗi đo được hơn bản trước**, nên một lần sửa thuần về thẩm mỹ có thể bị từ chối.
- **Không vẽ được sơ đồ** thì cảnh vẫn dựng nhưng thiếu hình; `build` in cảnh báo.
- **Sandbox chưa kín hẳn:** một tiến trình con tự tách nhóm có thể sống sót sau khi render bị dừng.
- **Chưa có pytest.** Việc kiểm hiện nay là `ruff`, `ty`, `lint-imports` và xem video.

Chi phí tham khảo cho phần vẽ và dựng cảnh, đo trên 5 video dài khoảng 100 giây: 14–25 lần gọi model, khoảng 100–145 nghìn token đầu vào và 13–19 nghìn token đầu ra mỗi video.
