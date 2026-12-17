# Architecture of `animation`

This document is for a reader who wants to understand the repository as a whole. You do not need to read the code first. It takes about 10 minutes.

`animation` takes a **topic** and makes a **vertical video of 3 minutes or less** that explains the topic. The video has a voice and subtitles. It follows the style of [KodeKloud Shorts](style/kodekloud-shorts.md).

The main idea in one sentence: **the model writes the script, draws the diagrams, and writes the Manim code. The program runs that code, measures the result, and makes the model fix it.**

## 1. The path of one video

You call two pipelines from your own script. There is no CLI. See the example in the [README](../README.md). Between the two steps, you can read and edit the script.

```mermaid
flowchart TD
    topic(["Topic: Speculative decoding"])

    subgraph c1["Step 1: script_pipeline.write"]
        write["Write the script"]
    end

    review{{"You read script.md and edit script.yaml if necessary"}}

    subgraph c2["Step 2: build_pipeline.build"]
        direction TB
        voice["Speak each sentence"]
        draw["Draw an SVG diagram for each scene that needs one"]
        scene["Build each scene"]
        join["Join the scenes and render the full video"]
        voice --> draw --> scene --> join
    end

    out(["video.mp4, subtitles.srt, manifest.json"])

    topic --> write --> review --> voice
    join --> out
```

To skip the review, call the two pipelines one after the other.

This document uses three terms:

| Term | Meaning |
|---|---|
| **Scene** | One complete idea, for example "check the draft". The system writes and rewrites one scene at a time |
| **Beat** | One spoken sentence and the events on the screen during that sentence. A scene has some beats |
| **Run** | A folder in `runs/` that contains all the files of one video |

A part of a real script. The videos are in Vietnamese:

```yaml
- id: kiem_tra_ban_nhap            # scene
  beats:
  - id: gui_ca_day                 # beat
    say: Thay vào đó, bạn gửi cả dãy A, B, X cho mô hình lớn kiểm tra trong một lượt.
    on_screen: Từ màn trống, khối xanh dương hiện lên; cả dãy ô kem A, B, X trượt vào khối cùng lúc.
```

The system makes the voice **before** it writes the scenes. The real length of each sentence sets the length of its beat. Thus the pictures agree with the sound.

## 2. Who does which work

There are three agents. They use the OpenAI Agents SDK and call Azure OpenAI. The agents do not talk to each other. `pipeline` calls the run service of each agent and gives the result to the next step.

```mermaid
flowchart LR
    pipeline["pipeline: control"]

    script["Script agent"]
    illustration["Illustration agent"]
    scene["Scene agent"]

    pipeline -- "topic" --> script
    script -- "script" --> pipeline
    pipeline -- "picture idea" --> illustration
    illustration -- "SVG" --> pipeline
    pipeline -- "scene, voice, SVG" --> scene
    scene -- "scene code" --> pipeline
```

| Agent | Its tools | When it stops |
|---|---|---|
| `script` | `save_script`: checks and saves the script, and returns the problems to fix | It saves a script with no problems, or it uses all 4 turns |
| `illustration` | `write_drawing`: writes the SVG to a file. `check_drawing`: checks the file with Chrome, and returns problems and an image. `save_drawing`: accepts a file that passed the check | It saves a drawing, or it uses all 9 turns |
| `scene` | `render_scene`: makes a test render. `view_frames`: shows one image for each beat. `save_scene`: accepts a version that the model saw | It saves a scene, or it uses all 10 turns |

One command has one limit for the number of model calls (default 150). At most 2 agents and 2 renders run at the same time (`ANIMATION_CONCURRENCY`). These limits keep the cost under control.

## 3. The core of the system: how a scene is built

This is the most important part. The model writes one Python method for a scene. Then the model **sees the result** and fixes it.

```mermaid
sequenceDiagram
    participant M as Model
    participant T as Tool
    participant E as SceneEngine

    M->>T: render_scene(code)
    T->>T: static check of the code
    alt the code is wrong from the start
        T-->>M: list of problems
    else the code is valid
        T->>E: render only this scene
        E-->>T: video, manifest, last image of each beat
        T-->>M: list of measured problems
    end
    M->>T: view_frames()
    T-->>M: image of each beat
    Note over M,E: If a problem remains or the images are not good, edit the code and render again
    M->>T: save_scene()
    T-->>M: saved, or the reason why it is not saved
```

Two types of check work together:

- **The program measures** (from `manifest.json`): text on top of text, text that is too faint, content outside the safe area, an empty screen, a picture that does not move for more than 5 seconds, an animation that is longer than its sentence.
- **The model looks at the images**: the things that the program cannot measure, for example whether the picture agrees with the sentence.

`save_scene` accepts only a version that was rendered, that the model saw, and that has no more problems than an earlier version. If the model uses all turns and saves nothing, the system takes the version with **the fewest problems**. The system builds the scenes in parallel (at most 2 at the same time). Then it joins them into one code file and renders the full video again.

### How a diagram is drawn

The `illustration` agent draws and checks its own work. It does not ask a different agent for help:

1. `write_drawing(svg)` writes the SVG to a temporary file and returns the path.
2. `check_drawing(path)` checks the necessary tags, attributes, and `id` values. If the file passes, the tool opens it in headless Chrome. It measures the `viewBox` ratio and finds parts that are too small or outside the frame. Then it takes an image for the model.
3. `save_drawing(path)` accepts only a file that passed step 2 with no problems.

If the agent uses all turns or the API fails, the system takes the last drawing that passed the check. If there is no such drawing, the system builds the scene without a picture. The system keeps each drawing in `runs/<name>/drawings/` and uses it again in the next build. To draw it again, delete that file.

## 4. Do not trust code that the model writes

The scene code is unknown code. Thus it runs in a closed box.

```mermaid
flowchart LR
    subgraph app["Application (trusted)"]
        engine["LocalSceneEngine"]
    end

    subgraph box["macOS sandbox-exec: no network, no access to the home folder"]
        direction TB
        tmp["Temporary folder: scene.py, SVG, audio, a copy of kit"]
        manim["Manim"]
        tmp --> manim
    end

    engine -- "copies the inputs" --> tmp
    manim -- "video.mp4, manifest.json" --> engine
```

The code can still read the Python environment and the font folders. The environment variables contain only a few necessary values. Thus the API key does not go into the box. When the time limit ends, the system stops the full process group.

`kit` is a small picture library on top of Manim (boxes, text, colors, beat timing). The model writes code with `kit`. Thus all videos keep the same style, and `kit` records the measurements in the manifest.

## 5. Map of the code

An arrow means "uses".

```mermaid
flowchart TD
    caller["your script"] --> container["container.py: connects all parts"]
    container --> pipeline["pipeline/: order of the steps"]

    pipeline --> agents["agents/: script, illustration, scene"]
    pipeline --> iscene["SceneEngine"]
    pipeline --> ivoice["Voice"]
    pipeline --> istorage["FileStorage"]
    agents --> iscene

    iscene -. "implementation: LocalSceneEngine" .-> manim["Manim + kit"]
    ivoice -. "implementation: MacSayVoice" .-> say["say command"]
    istorage -. "implementation: LocalStorage" .-> disk["runs/ folder"]
```

You can replace each of the three interfaces (`SceneEngine`, `Voice`, `FileStorage`) later: render in a container, use a different TTS voice, or save to the cloud. Only `container.py` knows which implementation is in use.

| Folder in `animation/` | Responsibility |
|---|---|
| `pipeline/` | Three pipelines, one folder each (`script/`, `build/`, `render/`) with `models.py` and `services.py`. Only `build` can use `render`. `repositories.py` reads and writes the files of a run |
| `agents/` | Three agents. Each agent has one folder. The shared code is at the top level (`runner.py`, `tool_errors.py`) |
| `browser/` | Headless Chrome |
| `templating/` | Reads and fills Jinja2 templates |
| `scene/` | Render engine and the data contract with the generated code (`contract.py`) |
| `kit/` | Picture library that the generated code can use |
| `voice/` | Text to speech |
| `storages/` | Saves files by key |

In each agent folder, the file names are always the same:

| File | Contents |
|---|---|
| `factories.py` | Declares the agent: instructions, tools, settings |
| `tools.py` | The functions that the model can call, collected in one `*_TOOLS` list |
| `prompts.py` | Fills the prompts from `templates/` |
| `runner.py` | Run service that starts the agent. Its name tells what it does (`ScriptWriter`, `Illustrator`, `SceneWriter`) |
| `services.py` | Optional. Add it only when the logic of a tool is complex. No agent needs it now |
| `context.py` | State of one run |
| `models.py` | Data types and check rules |
| `templates/` | Prompts (Jinja2) |

`uv run lint-imports` checks the boundaries between modules.

## 6. What a run keeps

```
runs/speculative-decoding/
  script.yaml        the script, you can edit it
  script.md          the same content, easy to read
  scene.py           the generated Manim code
  beats.json         the spoken text and length of each beat
  art/  audio/       SVG diagrams and voice
  drawings/          saved drawings, so a new build does not pay for them again
  video.mp4          the result
  subtitles.srt
  manifest.json      measurements of the render
  usage.jsonl        token count of each model call
```

The system keeps `scene.py`, `beats.json`, `art/`, and `audio/`. Thus you can render again **with no model cost**:

```python
source = await container.source(Path("runs/speculative-decoding")).get()
await container.render_pipeline.render("speculative-decoding", source, settings.final_frame)
```

## 7. Where to make a change

| To change | Edit |
|---|---|
| Story and length | [agents/script/templates/write.txt.j2](../animation/agents/script/templates/write.txt.j2) |
| Diagram style | [agents/illustration/templates/draw.txt.j2](../animation/agents/illustration/templates/draw.txt.j2) |
| Scene layout and movement | [agents/scene/templates/write.txt.j2](../animation/agents/scene/templates/write.txt.j2) |
| Colors, fonts, ready-made shapes | [kit/](../animation/kit/) |
| Picture check rules | [scene/contract.py](../animation/scene/contract.py) |
| Model, voice, limits, Chrome path and flags | `.env`, see [settings.py](../animation/settings.py) |
| A new voice or engine | Write a class for the interface and register it in [container.py](../animation/container.py) |

## 8. Current limits

- **It runs only on macOS**, because it uses `sandbox-exec` and the `say` command.
- **It needs Chrome or Chromium** to draw the diagrams. If Chrome is in an unusual location, set `CHROME_PATH`.
- **If one scene cannot render, the full `build` command fails.** The system saves the generated code without that scene. A new run pays for all scenes again.
- **A machine error** (no sandbox, broken Chrome) stops the full command. The model gets only the errors that it can fix.
- **`save_scene` rejects a version with more measured problems than an earlier version.** Thus it can reject a change that only makes the scene look better.
- **If a diagram cannot be drawn**, the system builds the scene without the picture. `build` prints a warning.
- **The sandbox is not fully closed:** a child process that leaves its process group can continue after the render stops.
- **There is no pytest yet.** The current checks are `ruff`, `ty`, `lint-imports`, and a person who watches the video.

Reference cost for drawings and scenes, measured on 5 videos of about 100 seconds: 14–25 model calls, about 100–145 thousand input tokens, and 13–19 thousand output tokens for each video.
