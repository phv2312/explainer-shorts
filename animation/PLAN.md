# Kế hoạch: core Python `animation`

Mục tiêu: từ một chủ đề ra một short dọc giải thích kỹ thuật (MP4 + SRT), dài 75–100 giây, theo phong cách trong `docs/style/`. (Mốc 2–3 phút trong `kodekloud-shorts.md` là số đo của KodeKloud, không phải đích của dự án.)

Phạm vi: core và CLI. Chưa có web, HTTP API, Temporal, database. **Giai đoạn này chưa viết pytest**, dù `docs/rules` yêu cầu; bổ sung sau.

## 0. M0: thử trước khi dựng repo

Câu chưa biết lớn nhất: **model có viết được cảnh Manim đẹp, với số lần sửa và chi phí chấp nhận được không?** M0 trả lời bằng script thô, dùng `prototype/kodekloud-style/kit.py`, chưa cần kiến trúc.

- 3 chủ đề mới, khác dạng hình: LoRA (ma trận), load balancer (mạng), ResNet (sơ đồ kiến trúc).
- Mỗi chủ đề đi đủ: kịch bản → SVG nếu cần → code Manim → render nháp → sửa tối đa 3 lượt, không sửa tay.
- So 2 model. Cần gọi model nên **tốn phí**; chốt trần chi phí trước khi chạy.
- Thử luôn việc chạy Manim trong `sandbox-exec`.

Ghi cho mỗi lần: lỗi chạy, lỗi bố cục, số lượt sửa, token, thời gian, điểm chấm tay theo checklist.

Tiêu chí đề xuất: ít nhất 2 trên 3 chủ đề đạt sau không quá 3 lượt → đi tiếp với **model viết code Manim**. Không đạt → chuyển sang **storyboard JSON** cho một engine cố định, và viết lại mục 2–4.

Các mục dưới giả định M0 đạt.

### Kết quả M0 (2026-12-17)

Code và video ở `prototype/m0/` (bản nháp 540×960). Mỗi ô là một lần chạy; điểm "đạt" do Claude chấm trên khung hình, chưa có người xem liên tục.

| Chủ đề | `gpt-6.2-sol` | `gpt-6-luna` |
|---|---|---|
| LoRA | đạt, 0 lượt sửa, 94s | **hỏng**: chữ tràn thẻ, 138s |
| Load balancer | đạt, 0 lượt sửa, 90s | đạt sát nút, 2 lượt sửa, 95s |
| ResNet | đạt, 0 lượt sửa, 97s | **hỏng**: 30% thời lượng màn trống, 123s |
| Tổng | 3/3, 9 lần gọi, 61 nghìn token, khoảng 2 phút mỗi video | 1/3, 11 lần gọi, 147 nghìn token, khoảng 5 phút mỗi video |

**Quyết định đề xuất:** đi tiếp với model viết code Manim, mặc định `gpt-6.2-sol`. Mỗi ô mới chạy một lần nên chưa biết độ ổn định.

`sandbox-exec` chạy được với Manim và chặn đúng việc đọc `.env`, ra mạng, ghi vào thư mục home.

Phép đo trong lúc render báo sạch cả 6 video nhưng **bỏ sót**, nên `Manifest.problems()` phải thêm:

- màn hình trống khi lời còn đang đọc;
- chữ tràn khỏi thẻ, chữ đè lên hình (M0 chỉ đo chữ với chữ);
- chuyển động giả: model tự viết hàm lắc nhẹ hình để qua mặt luật đứng yên;
- kiểm đứng yên cả ở đoạn chờ cuối (một video vẫn đứng 6,2 giây);
- kịch bản quá dài: kiểm số tiếng ngay ở bước `script` (hai bản 336 và 356 tiếng, giới hạn 300).

## 1. Luồng chính

```mermaid
flowchart TD
    T([Chủ đề]) --> S["script: viết kịch bản"]
    S --> A{Bạn duyệt?}
    A -- "sửa script.yaml" --> A
    A -- ok --> I["illustration: vẽ SVG"]
    I --> C["scene: viết code, mỗi cảnh một method"]
    C --> K{"kiểm tĩnh"}
    K -- lỗi --> C
    K -- đạt --> R["render nháp"]
    R -- "crash, timeout, lỗi hình" --> C
    R -- đạt --> F([video.mp4 + subtitles.srt + manifest.json])
    C -. "hết 3 lượt hoặc hết số lần gọi model" .-> X([dừng, giữ bản nháp và danh sách lỗi])
```

Hai lệnh: `animation script "KV cache"` viết kịch bản; `animation build kv-cache` làm phần còn lại. Cờ `--yes` chạy một mạch.

Mọi loại lỗi dùng chung một bộ đếm, tối đa 3 lượt cho mỗi cảnh.

## 2. Hợp đồng giữa các bước

### Kịch bản

`script.yaml` là **file duy nhất** bạn sửa. `script.md` chỉ để đọc và được sinh lại từ nó.

```
Script   { topic, computations, sources, scenes[] }
SceneSpec{ id, beats[], art?: ArtSpec }
Beat     { id, say, on_screen }
```

### Cảnh là đơn vị viết lại

Một **cảnh** là vài beat liền nhau dùng chung một hình. Mỗi cảnh là một method, bắt đầu từ màn trống, chỉ dùng vật do chính nó tạo, và tự dọn khi xong. Nhờ vậy viết lại cảnh 3 không làm hỏng cảnh 4. Sửa xong thì render lại cả bản nháp.

### `render/models.py`: hợp đồng duy nhất với code sinh ra

```
RenderInput { beats: {id: scene, say, seconds, audio}, art_paths, scene_path, out_dir, frame, safe_area }
Manifest    { beats: [id, scene, say, start, planned, actual, snapshots], safe_area }
Snapshot    { start, end, changed, visible, extent, elements }   # màn hình sau mỗi animation
Problem     { scene, beat, message }
```

- `kit` import đúng module này, nên hợp đồng chỉ định nghĩa một nơi. `render/__init__.py` để trống và module chỉ cần pydantic, để code trong sandbox không nạp phần còn lại.
- Code sinh ra chỉ gọi `self.say("beat_id")`. Lời và thời lượng nằm trong `input.json`, nên đổi nhịp hay gắn TTS không phải sinh code lại.
- Thời lượng do app quyết định, `kit` không tự ước lượng.
- **Kích thước khung và vùng an toàn chỉ khai báo ở `settings.py`**, đi vào mọi nơi qua `RenderInput` và prompt.
- Mọi file xuất nằm trong `out_dir`, không ghi cạnh mã nguồn.
- `start` cho biết mỗi beat bắt đầu ở giây nào, cần cho "hỏi AI tại timestamp" sau này.

### Kiểm hình: `Manifest.problems()`

Đo trên số liệu `kit` ghi **trong lúc render**, không đoán từ pixel:

- chữ đè chữ;
- chữ tràn khỏi thẻ chứa nó;
- vật ra ngoài vùng an toàn;
- đứng yên quá 5 giây (animation trả hình về như cũ, ví dụ `Indicate` cùng màu, không tính là chuyển động);
- màn trống quá 1,5 giây;
- chữ quá mờ so với nền (tương phản dưới 2,5);
- beat dài hơn lời.

Lỗi báo theo cảnh: `cảnh 3, beat 7: "Canberra" đè "thành phố"`. Lỗi crash cũng quy về cảnh qua traceback.

Kiểm tĩnh trước khi render chỉ gồm: biên dịch được, đủ method cho các cảnh, `beat_id` hợp lệ.

### Minh họa

```
ArtSpec  { name, idea, ids: [{id, description}], aspect, height }   # do bước kịch bản đề ra, tối đa 6 phần
Svg      { svg }                                           # mã SVG được đưa thẳng vào prompt của scene
```

Kiểm: đủ `id`, mỗi `id` có ít nhất một hình, cả hình lọt trong vùng an toàn sau khi phóng. Model không được vẽ logo; logo cần dùng thì thêm file chính thức vào `kit/assets` bằng tay.

### `kit`

Model càng ít đặt tọa độ tay thì càng ít lỗi đè chữ. Cần bổ sung so với prototype:

| Nhóm | Thành phần |
|---|---|
| Bố cục | vùng tiêu đề, giữa, đáy; hàng tự co theo bề ngang; hai cột |
| Trạng thái | `set_state(ok, bad, dim)`, bộ đếm |
| Dữ liệu | lưới ô, thanh, gói tin chạy trên đường |
| Có sẵn | `title`, `pill`, `Card`, `chip`, `model`, `stack`, `art()` |

**Thêm một thành phần vào `kit`:**

1. Viết hàm trong `kit/shapes.py`. Chữ tạo bằng `text()`, khung chứa nội dung dùng `Card`, thì tự vào manifest.
2. Viết docstring. Tài liệu API trong prompt của `scene` được sinh từ chữ ký và docstring, không viết tay.

## 3. Module

`script`, `illustration`, `scene` **không gọi nhau**. `pipeline` gọi từng service và chuyển kết quả.

**Dữ liệu đi đâu:**

```mermaid
flowchart LR
    S[script] -- ArtSpec --> I[illustration]
    S -- Script --> C[scene]
    I -- ArtAsset --> C
    C -- SceneCode --> R[render]
    R -- Problem --> C
```

| Module | Làm gì | Vào → Ra | Được import `models` của |
|---|---|---|---|
| `script` | Viết và kiểm kịch bản, ước lượng thời lượng | chủ đề → `Script` | không ai |
| `illustration` | Vẽ và kiểm SVG | `ArtSpec` → `ArtAsset` | `script` |
| `scene` | Viết và viết lại cảnh, kiểm tĩnh | `Script`, `ArtAsset`, `Problem` → `SceneCode` | `script`, `illustration`, `render` |
| `render` | Chạy Manim trong sandbox, kiểm hình | code cảnh, `RenderInput` → MP4, SRT, `Manifest` | không ai |
| `pipeline` | CLI, gọi service theo thứ tự, đếm lượt sửa, đọc ghi file của một lần chạy | — | tất cả |
| `llm` | Gọi model, trả theo schema, giới hạn số lần gọi, ghi `usage` | prompt → pydantic | — |
| `kit` | Thư viện hình cho code sinh ra | `input.json` → video, manifest | `render` |

Feature không import `services` của nhau. `kit` chỉ import `animation.scene.contract`. Các quy tắc này kiểm bằng import-linter.

**Ví dụ một cảnh** (video speculative decoding):

1. `script` viết cảnh, kèm yêu cầu hình:

   ```yaml
   id: why_slow
   beats:
     - id: b1
       say: "Vì sao chậm? Mỗi token, GPU phải chở toàn bộ trọng số..."
       on_screen: "trọng số chảy qua đường hẹp, 3/4 GPU không làm gì"
   art:
     name: gpu_memory
     idea: "bộ nhớ to, đường hẹp, GPU ngồi chờ"
     ids:
       - {id: bus, description: "đường hẹp"}
       - {id: lane0, description: "phần GPU đang làm"}
       - {id: lane1, description: "phần ngồi chơi"}
     aspect: "1:1"
     height: 7.0
   ```

2. `illustration` chỉ nhận phần `art`, vẽ SVG, trả `ArtAsset`: đường dẫn file và khung bao của `bus`, `lane0`, `lane1`.
3. `scene` nhận cả cảnh và `ArtAsset`, rồi viết `def why_slow(self)`.
4. `render` chạy code trong sandbox; `kit` ghi manifest.
5. `Manifest.problems()` trả lỗi; `pipeline` đưa `Problem` cho `scene` viết lại đúng cảnh `why_slow`.

Thay `illustration` (vẽ tay một SVG, đổi model vẽ) không phải sửa `scene`, miễn là giữ đúng các `id`.

## 4. Cấu trúc và quy ước

```
pyproject.toml   .gitignore   .env.example
animation/
  settings.py  container.py  exceptions.py  logging_setup.py  templating.py
  llm/            models.py  services.py
  script/         models.py  services.py  templates/
  illustration/   models.py  services.py  templates/
  scene/          models.py  services.py  templates/
  render/         models.py  services.py  templates/sandbox.sb.j2
  voice/          services.py
  pipeline/       commands.py  services.py  repositories.py
  kit/            theme.py  shapes.py  short.py  screen.py  art.py  runner.py
examples/kv-cache/  scene.py  beats.json  art/   (nguồn mẫu cho `animation render`)
runs/<tên>/       (kết quả, không commit)
```

`exceptions.py` của từng feature chỉ tạo khi có lỗi để đặt vào.

Theo `docs/rules/python`:

- Một `Container`; prompt là Jinja2 qua một lớp bọc `Environment` (`templating.py`); structlog, log dạng text.
- File của một lần chạy đi qua `RunRepository`.
- `llm` là class cụ thể. Khi có provider thứ hai hoặc TTS thật thì tách strategy (ABC + `StrEnum`).
- `llm` chạy async, các SVG vẽ song song có giới hạn. `render` dùng `asyncio.create_subprocess_exec` có timeout. `asyncio.run` chỉ ở `commands.py`.
- Không dùng `FileStorage`: `runs/` chỉ nằm ở máy local và Manim cần đường dẫn thật.
- `docs/rules/ai` viết cho OpenAI Agents SDK, không áp dụng vì ở đây không có agent.

## 5. An toàn, bí mật, chi phí

**Code do model viết chạy trên máy bạn.**

- Lớp bảo vệ: chạy Manim bằng `sandbox-exec`, chặn mạng, chặn đọc thư mục home (trừ môi trường Python, `kit`, `render/models.py` và thư mục run), chỉ cho ghi vào thư mục run và thư mục tạm; biến môi trường theo danh sách cho phép; timeout.
- Chặn import không phải bảo mật: `open()` vẫn dùng được.
- `sandbox-exec` đã bị Apple đánh dấu deprecated và chưa thử với Manim (thử ở M0). Trước khi cho người khác dùng phải chạy trong container.

**Bí mật và bản quyền.**

- `.gitignore` có `.env`, `runs/`, `videos/` **trước khi** `git init`.
- Key dùng `SecretStr`, không log header của request.
- Đóng gói font mở **có đủ dấu tiếng Việt** (ứng viên: Patrick Hand, JetBrains Mono; cần kiểm), kèm file license. `Marker Felt` và `Menlo` chỉ có trên macOS.

**Chi phí.** Mỗi lần chạy có trần số lần gọi model; `usage` ghi vào thư mục run.

## 6. Đánh giá chất lượng

- Bộ 5 chủ đề cố định, chạy lại mỗi khi đổi prompt.
- Bạn chấm tay theo checklist trong `docs/style/`, lưu điểm theo phiên bản prompt.
- Nguồn và phép tính do model đưa ra có thể sai: bạn kiểm ở bước duyệt.

## 7. Thứ tự làm

| Mốc | Nội dung | Xong khi |
|---|---|---|
| M0 | Thử thô (mục 0) | Có số liệu và quyết định: code Manim hay JSON |
| M1 | Khung repo (`uv`, `ruff`, `ty`, `lint-imports`), `.gitignore`, `kit`, `render` trong sandbox, `RunRepository` | Cảnh KV cache viết lại theo hợp đồng mới ra MP4, SRT, manifest bằng CLI |
| M2 | `llm`, `script` | `animation script "..."` ra kịch bản đạt checklist |
| M3 | `scene`, `illustration`, `pipeline` | Ít nhất 4 trên 5 chủ đề đánh giá ra video đạt, không sửa tay |
| M4 | `voice` với TTS | Video có tiếng, nhịp khớp lời |
| Sau | pytest, model nhìn khung hình, cache theo bước, trần chi phí bằng tiền, video 16:9, API, web player, hỏi AI tại timestamp, Temporal | |

### Kết quả M1 (2026-12-17)

`animation render examples/kv-cache` ra `runs/kv-cache/{video.mp4, subtitles.srt, manifest.json}`, dài 97 giây, `problems: 0`; `--final` ra 1080×1920. `ruff`, `ty`, `lint-imports` sạch.

- Một scene cố ý sai bị chặn đủ: đọc `.env`, liệt kê home, ra mạng, ghi ngoài thư mục `work/`; `problems()` bắt được chữ đè chữ, chữ tràn thẻ, ra ngoài vùng an toàn, đứng yên, màn trống, beat dài hơn lời.
- Code sinh ra chỉ thấy `runs/<tên>/work/`; file kết quả do app chép ra ngoài.
- `kit` tự dọn màn khi sang cảnh mới, nên method của cảnh không phải gọi `clear_all`.
- Manim ngắt dòng theo `pixel_width`, làm bản nháp khác bản final; `kit.text()` đã tắt việc ngắt dòng này.
- Chưa làm: đóng gói font mở (vẫn `Marker Felt`, `Menlo`); các thành phần mới của `kit` ở bảng mục 2.

### Kết quả M2 (2026-12-17)

`animation script "<chủ đề>"` ghi `runs/<tên>/{script.yaml, script.md, usage.jsonl}`. Cần `--force` để ghi đè kịch bản đã có. `render` chỉ xóa `work/` và file kết quả cũ của run, không đụng kịch bản.

- Đã đổi sau bản plan này (xem `docs/architecture.md`): video 60-170 giây, tối đa 3 hình, 10 phần mỗi hình.
- Model mặc định `gpt-6.2-sol` (`AZURE_OPENAI_DEPLOYMENT`), trần 20 lần gọi mỗi lần chạy. Trả về theo schema (structured output).
- Kiểm bằng máy: số tiếng, thời lượng ước lượng 75–100 giây, tên snake_case không trùng, tối đa một `art` với tối đa 6 phần, độ dài beat. Tối đa 3 lượt sửa.
- Chạy thử 3 chủ đề (KV cache, consistent hashing, speculative decoding): 7 lần gọi, mỗi kịch bản khoảng 1 phút, cả ba đạt kiểm máy sau 1 lượt sửa. Sau khi sửa prompt, speculative decoding đạt ngay lượt đầu (một lần chạy).
- Máy không kiểm được: phép tính, nguồn, ba phần nội dung. Người duyệt kiểm.
- Để M3: id cảnh có thể trùng tên method của `Short` (ví dụ `stack`), nên tên method phải thêm tiền tố.

### Kết quả M3 (2026-12-17)

`animation build <tên>` chạy từ `script.yaml` ra video; `--final` render thêm 1080×1920; `script --yes` chạy một mạch.

- 5 chủ đề (KV cache, consistent hashing, speculative decoding, LoRA, load balancer) đều ra video, `problems: 0`, không sửa tay; mỗi video 4–9 lần gọi model.
- Lần chạy đầu báo 5/5 đạt nhưng **sai**: cả 5 video có chữ gần như vô hình. Đã thêm phép đo tương phản và ghi vai trò từng màu vào prompt.
- Máy vẫn không bắt được: chữ đè lên hình SVG, nhãn quá nhỏ, khung trống. Vẫn cần người xem trước khi đăng.
- Sandbox đã siết sau review: chặn mở app, chạy tiến trình khác, gửi signal, đọc biến môi trường tiến trình khác.
- Khác với thiết kế: cảnh được đặt tên method `scene_<id>`; `scene` nhận thẳng mã SVG, không tính khung bao.

### Kết quả M4 (2026-12-17)

- `voice` dùng giọng có sẵn của macOS (`say`, mặc định `Linh`, đặt `ANIMATION_VOICE` rỗng để tắt). Miễn phí, chạy offline, chỉ trên macOS. Chưa tách strategy vì mới có một giọng.
- Thời lượng mỗi beat = độ dài âm thanh + 0,5 giây; `kit` phát tiếng đúng lúc beat bắt đầu.
- 5 video đều có tiếng, lệch nhiều nhất 22 ms, không câu nào dài hơn beat; dài 89–101 giây.
- Chưa có người nghe thử chất lượng giọng và cách đọc thuật ngữ tiếng Anh.

### Còn lại sau các vòng review (mức vừa, chưa sửa)

- `render` một nguồn viết tay: `audio` trong `beats.json` trỏ ra ngoài thư mục nguồn sẽ bị chép vào `work/`.
- `build`: timeout hoặc thiếu file kết quả trong lượt sửa làm dừng build; một lần gọi lỗi mất cả loạt đang chạy song song; 3 lượt sửa dùng chung, không phải mỗi cảnh.
- Sandbox: tiến trình cháu không bị kill; thư mục tạm của user vẫn đọc được; `work/out` có thể là symlink.
- Kiểm tĩnh từ chối nhầm `self.say` nằm trong `if`/`with`.
- Prompt còn viết cứng vài con số; SVG bị cắt ở 6000 ký tự khi đưa vào prompt.
- Scene viết tay bỏ sót một câu vẫn báo sạch; giới hạn thời lượng kịch bản còn dựa trên ước lượng.
- Dọn code: docstring lặp tên hàm, chưa có `README.md`.

Ở M1, `kit` viết lại với import tường minh (không `from manim import *`), không sửa `config` lúc import; `runs/` loại khỏi lint.

## 8. Cần chốt trước M0

1. Dùng Azure OpenAI theo cấu hình `.env`, và model thứ hai để so là gì?
2. Trần chi phí cho M0 là bao nhiêu?
3. Giữ bước bạn duyệt kịch bản (đề xuất), kèm cờ `--yes` để chạy một mạch?

## 9. Đợt 2: Agents SDK và interface

Theo feedback 2026-12-17, tham khảo `../fixed-deck-generator`. Đã duyệt. Mục này thay các mục 3, 4.

### Nguyên tắc

- Vòng lặp của model do `openai-agents` (0.25) lo: tool call, output theo schema, `max_turns`, `usage`. Theo `docs/rules/ai`.
- Phần phụ thuộc môi trường có interface và một bản `local`.
- Ưu tiên chép và dùng lại code của `fixed-deck-generator`.

### Cấu trúc

```mermaid
flowchart TD
    CLI[commands] --> P[pipeline: run service, gọi Runner]
    P --> A1[script agent]
    P --> A2[illustration agent]
    P --> A3[scene agent]
    A3 -->|tool| E{{scene.SceneEngine}}
    P -->|ghép và render cả video| E
    P --> V{{voice.Voice}}
    P --> R[repos] --> S{{storages.FileStorage}}
    E --- EL[scene/impl/local.py]
    V --- VL[voice/impl/local.py]
    S --- SL[storages/local.py]
```

| Interface | Việc | Bản `local` | Sau này |
|---|---|---|---|
| `SceneEngine` | code cảnh + thời lượng + asset → video, manifest, khung hình | Manim trong sandbox (code `render/` hiện tại) | container, worker |
| `Voice` | câu → WAV, thời lượng | `say` của macOS | Azure TTS |
| `FileStorage` | đọc ghi theo key | chép từ repo tham khảo | S3 |

`docs/rules/python/design-patterns/strategy.md` nói chưa nên tạo strategy khi mới có một bản. Ở đây làm khác theo yêu cầu.

### Agent và tool

| Agent | Tool | Kết thúc khi | Thay cho |
|---|---|---|---|
| script | `save_script(script)`: kiểm, trả lỗi | lưu thành công | vòng sửa trong `ScriptWriter` |
| illustration | `save_drawing(svg)`: kiểm SVG | lưu thành công | vòng thử trong `Illustrator` |
| scene (một agent cho mỗi cảnh) | `render_scene(code)`: kiểm tĩnh, render **riêng cảnh đó**, trả lỗi<br>`view_frames()`: trả **ảnh** khung cuối của mọi beat trong một lần (xem từng beat thì mỗi ảnh tốn một call) | model xem xong và không sửa nữa | vòng sửa trong `BuildPipeline`, `LlmService` |

- Render riêng từng cảnh: lỗi quy đúng cảnh, mỗi cảnh có số lượt riêng, không cần đọc traceback để đoán dòng.
- `view_frames` nhắm vào chỗ máy đang bỏ sót (chữ đè hình, khung trống, nhãn bé).
- Context giữ code cảnh tốt nhất đã render được, nên hết lượt vẫn có video.

### Xóa đi

`llm/`, vòng lặp sửa viết tay, `render/` (chuyển vào `scene/`), đọc ghi file trực tiếp trong `RunRepository`.

### Thứ tự (mỗi bước xong đều review bằng sub-agent)

| Bước | Nội dung | Xong khi |
|---|---|---|
| R1 | `storages`, `SceneEngine`, `Voice` và bản `local` | ví dụ KV cache render như cũ |
| R2 | script và illustration agent; bỏ `llm/` | `animation script` chạy được |
| R3 | scene agent với `render_scene`, `view_frames` | 5 chủ đề ra video, so được với bản hiện tại |

Sửa luôn trong đợt này các lỗi mức vừa nằm trong phần code bị viết lại.

### Đã làm khác bản đề xuất

- Mọi thứ của agent nằm trong `agents/`: phần dùng chung (`services.py` có `ModelRuns`) ở gốc, mỗi agent một thư mục (`script/`, `illustration/`, `scene/`); `scene/` ngoài `agents/` chỉ còn engine. `ModelRuns` lo: giới hạn call của cả lệnh (`max_llm_calls`, mặc định 60), usage, đổi lỗi SDK thành lỗi của app.
- Mỗi feature có `context.py`, `tools.py`, `factories.py` theo `docs/rules/ai`.
- Gộp theo review: bỏ `llm/`, `__main__.py`; `logging_setup.py` vào `pipeline/commands.py`; `kit/art.py` vào `kit/short.py`. Giữ thư mục `impl/` theo yêu cầu.

### Còn lại sau review R1 và R2 (chưa sửa)

- Tiến trình con gọi `setsid` thoát được `killpg` (vẫn trong sandbox).
- `av` được import nhưng chưa khai báo trong `pyproject.toml`.
- Lỗi tham số tool chỉ báo "Invalid JSON input", không có chi tiết.
- Hai call `save_script` song song: bản đến sau thắng.

### Kết quả R3 (2026-12-17)

Build lại 5 chủ đề từ kịch bản cũ vào `runs/<tên>-r3`, để so với `runs/<tên>`.

| Chủ đề | Thời lượng | Lỗi còn lại | Call |
|---|---|---|---|
| kv-cache | 93 s | 1 (hoạt ảnh dài hơn lời 0,6 s) | 25 (tool xem từng beat) |
| lora | 89 s | 1 (0,4 s) | 19 |
| consistent-hashing | 94 s | 1 (0,4 s) | 14 |
| speculative-decoding | 101 s | 0 | 22 |
| load-balancer | 97 s | 0 | 16 |

- Nhìn khung hình: tương đương bản cũ, không chủ đề nào tệ đi rõ rệt.
- 4 chủ đề dùng `view_frames`: 7/15 cảnh được viết lại sau khi model xem ảnh.
- Khoảng 100-120 nghìn token vào, 17-19 nghìn token ra cho phần scene và hình của một video.

Review R3 (đã sửa, mức cao): đoạn mờ chuyển cảnh bị tính vào beat đầu của cảnh sau, nên render riêng một cảnh không thấy lỗi mà video ghép lại có. Sau khi sửa `Short.say` và render lại, cả 5 video không còn lỗi (bảng trên là số trước khi sửa).

Còn lại mức vừa, chưa sửa:

- Một cảnh không render được thì cả build thất bại; `scene.py` lưu lại thiếu method đó nên `animation render` không chạy được, build lại trả tiền cho mọi cảnh.
- Lỗi môi trường (thiếu sandbox, `OSError`) bị đưa cho model thay vì dừng build ngay.
- Chọn bản tốt nhất của một cảnh chỉ theo số lỗi tự động: bản sửa hình sau khi xem ảnh mà thêm một lỗi nhỏ sẽ bị bỏ.
