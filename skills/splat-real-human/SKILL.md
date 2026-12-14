---
name: splat-real-human
description: Use when one photo of a person or character, or a generated person image, should become a 3D Gaussian splat .ply with splat-people, on Modal or Colab without FAL. Experiment-only (licensing). Not for showing splats in three.js (use gaussian-splat-rendering).
---

# Realistic human Gaussian splats from one photo (splat-people)

[splat-people](https://github.com/Vochsel/splat-people) turns one image of a person into a 3D Gaussian splat. [HumanOrbit](https://github.com/otiek/HumanOrbit), a Wan 2.1 LoRA, makes an 81-frame 360° orbit video in which the person holds still. Its VGGT + bundle adjustment step solves the cameras, and a gsplat MCMC trainer builds the splat. The default route runs two orbits: the full body, plus a close-up of the top 40% of the photo for the face. It then merges them at the collar.

> **Colab route: reconstructed, not run.** The Colab steps below were worked out by reading the code at commit `692e5fe` (2026-12-09). Nobody has run them on a GPU yet.

| | |
| --- | --- |
| Upstream | https://github.com/Vochsel/splat-people (write-up: https://www.vochsel.com/blog/splatting-humans) |
| License | Code MIT. **HumanOrbit has no license file. VGGT-1B weights are CC-BY-NC-4.0 (non-commercial).** Wan 2.1 is Apache-2.0, BiRefNet MIT, gsplat Apache-2.0 ([README "Licences"](https://github.com/Vochsel/splat-people#licences)). See [Licensing](#licensing) |
| Version | No releases. Pin a commit, for example `692e5fe`. It pins HumanOrbit `7671e47` and gsplat `v1.5.3` |
| Platforms | Linux + NVIDIA GPU. Upstream runs on Modal (A100-80GB for orbits, L40S for splats). Colab needs a paid A100 80 GB runtime |
| Output | `viewer/public/splats/<name>.ply` (merged) and `<name>-body.ply` (full body only), plus a `.json` with viewer orientation |

## When to use

- You want a photoreal splat of a person (or a generated person) from a single front image, for experiments, previews or reference.
- You have no Modal account but do have Colab with paid compute units, and want to run the same stages as plain Python.

## When not to use

- Anything that ships in a product or is used commercially: the licensing doesn't allow it (see [Licensing](#licensing)).
- Cartoon or stylised game characters: this route is tuned for photoreal people on a plain backdrop.
- Rigged, posable or animatable characters: the output is a static splat.
- You need a textured mesh: use `multiview-ai-texture-projection`.
- The rigged, grab-and-nudge version from the author's demo: it isn't released upstream yet.
- Showing the result in a web scene: use `gaussian-splat-rendering`.

## Inputs

- **Your own photo** (`--front my_photo.png`): full body, feet in frame, plain backdrop, even light, neutral pose. HumanOrbit was trained on rendered scans, so this kind of shot works best.
- **No FAL or Vercel AI Gateway key is needed.** Those services only generate the front image (`pipeline/images.py`). With `--front`, `make_front` just copies your file (`pipeline/make.py:75-77`). If `out/<name>/front.png` already exists, it is reused (`make.py:156-160`).
- **From a prompt, without FAL:** make the front image with any image model you already have, for example a Gemini image model. Use the repo's default style (`pipeline/images.py:28-33`): full-body studio photo, relaxed A-pose, feet visible, facing the camera, plain seamless light-grey backdrop, soft even light. Aim for about 1088×1920 (`images.py:24`). Then pass the result with `--front`.
- `--ref` (drawing a full body from a headshot) calls fal or the gateway, so it needs one of those keys.
- Use test images or generated people. Don't use photos of real people without their consent.

## Route A: upstream on Modal (from the README)

```bash
git clone https://github.com/Vochsel/splat-people && cd splat-people
uv sync
cp .env.example .env            # AI_GATEWAY_API_KEY or FAL_KEY (or neither, if you bring your own photo)
uv run modal setup              # if Modal isn't logged in yet
uv run modal run pipeline/modal_orbit.py::fetch_models    # once: Wan 2.1 I2V 14B + LoRAs to a Modal volume (~70 GB)
cd viewer && pnpm install && cd ..
```

```bash
uv run pipeline/make.py alex --front my_photo.png            # your own photo: full body, feet in frame, plain backdrop
uv run pipeline/sync.py alex --watch        # the Modal job runs on its own; sync whenever
cd viewer && pnpm dev
uv run pipeline/make.py alex --single                         # one orbit, no head close-up: faster, softer face
```

Cost per the README: roughly 4 A100-minutes + 5 L40S-minutes of Modal GPU per orbit, so a dollar or two per person. Modal needs its own account and billing.

A local web page also works: `uv run pipeline/server.py` serves http://localhost:8765 and takes an upload, a webcam shot or a prompt (README "Make a person").

## Route B: Google Colab, no Modal (reconstructed, not run)

**Hardware.** HumanOrbit "requires a VRAM of >48GB and has only been tested on an A100 GPU (80GB)" ([HumanOrbit README](https://github.com/otiek/HumanOrbit)), and the repo asks Modal for `gpu="A100-80GB"` (`pipeline/modal_orbit.py:111`). Pick a Colab **A100 with 80 GB** (High-RAM), which needs paid compute units. A free T4 (16 GB) is far too small. An L4 (24 GB) or A100 40 GB is below the stated requirement and untested.

**Disk.** The README says "~70 GB", but the files `fetch_models` downloads from `Wan-AI/Wan2.1-I2V-14B-480P` add up to 82.2 GB. With VGGT-1B (5.0 GB), the LightX2V LoRA and SAM 2, expect about 89 GB. Check free space with `!df -h /`. Free Google Drive (15 GB) can't cache this.

**Environments.** The orbit stage uses Python 3.10 + torch 2.6 (`modal_orbit.py:25-46`). The splat stage uses Python 3.11 + torch 2.4.1 and builds gsplat v1.5.3 from source (`pipeline/modal_splat.py:32-45`). Keep them in separate `uv` venvs.

**Code change: a Modal shim, no edits to upstream files.** Put a small fake `modal` package first on `PYTHONPATH`:
- `@app.function(...)` returns the function unchanged.
- `.remote(...)` calls the function directly, `.spawn()`/`.get()` run it inline, and `.map()` loops.
- `vol.reload()` and `vol.commit()` do nothing.
- `modal.Function.from_name("splat-people-orbit", "orbit")` (`modal_splat.py:289`) looks the function up in a registry.

The code hard-codes `/vol`, `/models`, `/opt/HumanOrbit` and `/opt/gsplat`, so create those folders. The pipeline shells out to bare `python`, so put the stage's venv `bin` first on `PATH`.

```python
# /content/modal_shim/modal/__init__.py
class _Vol:
    def reload(self): pass
    def commit(self): pass

class _Image:
    from_registry = classmethod(lambda cls, *a, **k: cls())
    debian_slim = classmethod(lambda cls, *a, **k: cls())
    def __getattr__(self, _n):
        return lambda *a, **k: self

class _Call:
    def __init__(self, v): self.value, self.object_id = v, "local"
    def get(self): return self.value

class _App:
    def __init__(self, *a, **k): pass
    def function(self, *a, **k):
        def deco(fn):
            fn.remote = fn
            fn.spawn = lambda *a, **k: _Call(fn(*a, **k))
            fn.map = lambda seq, *a, **k: [fn(x) for x in seq]
            return fn
        return deco
    local_entrypoint = function

class _Function:
    registry = {}
    @staticmethod
    def from_name(app, name): return _Function.registry[name]

App, Image = _App, _Image
Volume = type("Volume", (), {"from_name": staticmethod(lambda *a, **k: _Vol())})
Function = _Function
```

The cells below run the orbits first and then call `person(..., skip_orbits=True)`, so the registry lookup is never reached.

### Notebook cells

```python
# Cell 1: check the GPU and disk. Need an 80 GB A100 and >110 GB free.
!nvidia-smi
!df -h /
```

```bash
# Cell 2: system packages and code
!apt-get -qq install -y git ffmpeg libgl1 libglib2.0-0 wget curl build-essential > /dev/null
!pip -q install uv
!pip -q install python-dotenv httpx   # make.py imports these at the top; Cell 7 imports make for tile_spec
%cd /content
!git clone https://github.com/Vochsel/splat-people
!mkdir -p /opt/HumanOrbit /models /vol/_humanorbit_in /vol/_humanorbit
!curl -sL https://github.com/otiek/HumanOrbit/archive/7671e47ae1156ca442d467d9068230fc7044e7a1.tar.gz | tar xz -C /opt/HumanOrbit --strip-components=1
```

```bash
# Cell 3: orbit environment (pipeline/modal_orbit.py:25-46). LightGlue is pinned to commit 2f23ca2 of the jytime fork:
# upstream installs it unpinned (git+https://github.com/jytime/LightGlue.git), and 2f23ca2 was that repo's HEAD on 2026-12-11.
!uv venv -p 3.10 /content/venv-orbit
!uv pip install -p /content/venv-orbit torch==2.6.0 torchvision==0.21.0 torchaudio==2.6.0 --index-url https://download.pytorch.org/whl/cu124
!uv pip install -p /content/venv-orbit cupy-cuda12x transformers==4.49.0 controlnet-aux==0.0.7 imageio "imageio[ffmpeg]" safetensors einops sentencepiece protobuf modelscope ftfy pynvml pandas accelerate "rembg[gpu]" sam2 tqdm scipy opencv-python-headless Pillow huggingface_hub hydra-core omegaconf requests trimesh matplotlib pycolmap==3.10.0 pyceres==2.3 "git+https://github.com/jytime/LightGlue.git@2f23ca2ea9638cecad7f7220795210fc6b8353c3" gdown
!uv pip install -p /content/venv-orbit cupy-cuda12x==13.3.0 numpy==1.26.4
```

```bash
# Cell 4: splat environment + gsplat v1.5.3 from source (pipeline/modal_splat.py:22-45)
!uv venv -p 3.11 /content/venv-splat
!uv pip install -p /content/venv-splat torch==2.4.1 torchvision==0.19.1 --index-url https://download.pytorch.org/whl/cu121
!uv pip install -p /content/venv-splat "numpy<2" ninja jaxtyping rich setuptools wheel pillow "rembg[cpu]==2.0.67"
!git clone --depth 1 --recurse-submodules --shallow-submodules --branch v1.5.3 https://github.com/nerfstudio-project/gsplat.git /opt/gsplat
!cd /opt/gsplat && VIRTUAL_ENV=/content/venv-splat PATH=/content/venv-splat/bin:$PATH TORCH_CUDA_ARCH_LIST="8.0;8.6;8.9;9.0" MAX_JOBS=8 uv pip install --no-build-isolation .
!cd /opt/gsplat/examples && VIRTUAL_ENV=/content/venv-splat PATH=/content/venv-splat/bin:$PATH uv pip install --no-build-isolation -r requirements.txt
```

```python
# Cell 5: shim on the path, and the cache folders the Modal image sets
import os
os.environ["PYTHONPATH"] = "/content/modal_shim:/content/splat-people/pipeline"
os.environ["TORCH_HOME"] = "/models/_cache/torch"; os.environ["HF_HOME"] = "/models/_cache/hf"; os.environ["U2NET_HOME"] = "/models/_cache/u2net"
```

```bash
# Cell 6: weights, once per session (same downloads as fetch_models, modal_orbit.py:51-69).
# modal_orbit.py hard-codes /models/...; link it to a Drive folder only if you have 100 GB+ of Drive space.
!mkdir -p /content/models && ln -sfn /content/models /models
!cd /content/splat-people && PATH=/content/venv-orbit/bin:$PATH python -c "import modal_orbit as m; m.fetch_models()"
```

```python
# Cell 7: front image + head crop + merge spec (what make.py does locally before Modal)
from PIL import Image
from pathlib import Path
import json, shutil, sys
name = "alex"
out = Path("/content/splat-people/out") / name; out.mkdir(parents=True, exist_ok=True)
Image.open("/content/my_photo.png").convert("RGB").save(out / "front.png")
sys.path.insert(0, "/content/modal_shim"); sys.path.insert(0, "/content/splat-people/pipeline")
import make
spec = make.tile_spec(name, out / "front.png", out)
(out / "tiles.json").write_text(json.dumps(spec, indent=1))
shutil.copy(out / "front.png", f"/vol/_humanorbit_in/{spec['base']}.png")
shutil.copy(out / "tile_head.png", f"/vol/_humanorbit_in/{spec['tiles'][0]['name']}.png")
```

```bash
# Cell 8: orbits + cameras, one run after another (modal_orbit.orbit, called as in modal_splat.py:290)
!cd /content/splat-people && PATH=/content/venv-orbit/bin:$PATH python -c "import json, modal_orbit as m; s=json.load(open('out/alex/tiles.json')); [m.orbit([r], True, 81, 50, 5.0, '', False, 921600) for r in (s['base'], s['tiles'][0]['name'])]"
```

```bash
# Cell 9: scenes, cut-outs, training, merge (modal_splat.person with the orbits already done)
!cd /content/splat-people && PATH=/content/venv-splat/bin:$PATH python -c "import json, modal_splat as m; m.person('alex', json.load(open('out/alex/tiles.json')), skip_orbits=True)"
```

```bash
# Cell 10: collect and shrink the result
!mkdir -p /content/result && cp /vol/alex/alex.ply /vol/alex/alex.json /vol/alex-body/alex-body.ply /content/result/
!/content/venv-splat/bin/python /content/splat-people/pipeline/slim_ply.py /content/result/alex.ply
```

```python
# Cell 11: download
from google.colab import files
files.download("/content/result/alex.ply")
```

For one orbit only (faster, softer face), copy `front.png` to `/vol/_humanorbit_in/alex.png` in Cell 7, run `m.orbit(['alex'], True, 81, 50, 5.0, '', False, 921600)` in Cell 8, and call `m.person('alex', None, skip_orbits=True)` in Cell 9. The result is then `/vol/alex/alex.ply`.

## Viewing and cleanup

- Drag the `.ply` into [SuperSplat](https://superspl.at/editor) to delete leftover floaters, then export a compressed `.spz` or `.sog` for the web.
- `pipeline/slim_ply.py` already drops unused colour coefficients (about 4x smaller).
- The repo's own viewer (three.js + Spark): `cd viewer && pnpm dev`, then open `/`. Files go in `viewer/public/splats/`.
- Watch the orbit video (`results_original.mp4`) before judging the splat. If the person moved, the splat will be soft.

## Key concepts

| Stage | Where | Notes |
| --- | --- | --- |
| Front image | `pipeline/images.py`, `make.py` | Optional. `--front` skips it |
| Orbit + cameras | `modal_orbit.orbit` | HumanOrbit 720p (`area` 921600), 81 frames, then VGGT + bundle adjustment |
| Scene + cut-outs | `scene_from_orbit`, `cutout_png` | BiRefNet masks, CPU |
| Train | `train2` → `train_splat.py` | gsplat MCMC, 10000 steps, cap 1M, `sh_degree` 0 |
| Merge | `merge_tiles` → `train_tiles.py` | Aligns the head close-up to the body and cross-fades at the collar. `--collar` moves the row |

## Performance tips

- README timings: about 2.5 min per orbit once the model is loaded, and about 6 min per splat. On one Colab GPU the two orbits and two splats run one after another, so expect roughly 20-30 min per person plus model loading and the one-time gsplat build (estimate).
- `--single` skips the head close-up: about half the GPU work, with a softer face.
- Larger frames than 720p scored worse (README `make.py --area` help).

## Recovery

| Symptom | Means | Fix |
| --- | --- | --- |
| Ghost limbs | A close-up crop that cuts through the arms lets them drift during the orbit | Use the full-body `<name>-body.ply`, or use a photo with the arms clear of the body |
| Head ghosting | The head close-up and full-body orbits disagree on the head | Expected, reduced but not gone. Clean up in SuperSplat |
| Grey rim in hair, teal fringe on arms | HumanOrbit's hard cut-out | Trim in SuperSplat |
| Soft clothing | The splat is only as sharp as the orbit frames agree | Expected limit. A better lit photo on a plain backdrop helps |

## Quality limits (from upstream)

- Clothing texture is softer than the photo, and the backs of people are invented and a bit mottled.
- Ghosting around the head: a halo of hair or a doubled jaw edge from some angles, because the two orbits don't fully agree.
- A thin grey rim in the hair and some teal fringing on arms, from HumanOrbit's hard cut-out.
- Lighting comes out flatter than the source photo. Fingers are weak.

## Licensing

| Part | License |
| --- | --- |
| splat-people code | MIT |
| HumanOrbit | No license file, so treat it as research-only |
| VGGT-1B weights (camera step) | Non-commercial (CC-BY-NC-4.0). `facebook/VGGT-1B-Commercial` exists but isn't wired in upstream |
| Wan 2.1 | Apache-2.0 |
| gsplat | Apache-2.0 |
| BiRefNet | MIT |

- **Experiment only. Nothing made with this pipeline ships in a product** until those licenses are sorted.

## Security and privacy

- Keep tokens (Modal, FAL, gateway, Hugging Face) in Colab Secrets or environment variables. Never paste them into notebook cells or commit a `.env`.
- Every photo you pass in is uploaded to Modal on Route A (and to fal or the AI Gateway if an image key is used). Use test images only, never photos of real people or family without consent.
- Don't mount your whole Google Drive. If you cache weights, mount or link only a dedicated folder.
- This is third-party code. Run it in its own folder or runtime, not inside a project repo, and read it before running.

## Common pitfalls

- **CUDA out of memory** in the orbit stage: the GPU has less than the 48 GB HumanOrbit needs. Use an 80 GB A100.
- **No image backend: set AI_GATEWAY_API_KEY or FAL_KEY**: you gave a prompt without a key. Pass `--front my_photo.png` instead, or save the image as `out/<name>/front.png`.
- **Disk full** during `fetch_models`: about 89 GB of weights. Check `df -h /` first.
- **`ModuleNotFoundError: modal`** on Colab: the shim folder isn't first on `PYTHONPATH`.
- **Ghost arms**: close-up crops that cut through arms drift. Upstream already limits close-ups to the head, so don't add middle or bottom crops.

## Verification

1. `out/<name>/orbit.mp4` (Route A) or `/vol/_humanorbit/<name>-body/orbit/results_original.mp4` (Route B) shows a full 360° orbit with the person still.
2. `/vol/alex/alex.ply` (Colab) or `viewer/public/splats/alex.ply` (Modal) exists and opens in SuperSplat.
3. Orbit the camera all the way around: one body, no ghost limbs, and check the head from the side for halos.
4. Held-out scores are in `metrics.json` (PSNR, LPIPS, sharpness). Upstream's HumanOrbit results scored about 26 PSNR.

## Sources

- splat-people README: https://github.com/Vochsel/splat-people
- Pipeline files: [`pipeline/make.py`](https://github.com/Vochsel/splat-people/blob/main/pipeline/make.py), [`pipeline/images.py`](https://github.com/Vochsel/splat-people/blob/main/pipeline/images.py), [`pipeline/modal_orbit.py`](https://github.com/Vochsel/splat-people/blob/main/pipeline/modal_orbit.py), [`pipeline/modal_splat.py`](https://github.com/Vochsel/splat-people/blob/main/pipeline/modal_splat.py)
- Write-up: https://www.vochsel.com/blog/splatting-humans
- HumanOrbit: https://github.com/otiek/HumanOrbit
- VGGT: https://github.com/facebookresearch/vggt
- SuperSplat editor: https://superspl.at/editor

## Example calls

<!-- BEGIN GENERATED: calls -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

- "Turn this full-body photo into a 3D splat I can spin around, without FAL" → pass the photo with --front my_photo.png, run the orbits and splats on Modal or on a Colab A100 80 GB, then clean the .ply in SuperSplat.
- "Can I run splat-people on free Colab?" → no, HumanOrbit needs more than 48 GB of VRAM; use a paid Colab A100 80 GB or Modal.

Worked examples: [One photo of a person to a Gaussian splat, viewed on the web](https://github.com/Tarzelf/game-tech-agent-skills/blob/v1.1.0/examples/11-photo-to-person-splat.md)
<!-- END GENERATED: calls -->

## Related skills

<!-- BEGIN GENERATED: related -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

**Takes:**

- `image.person`: One full-body photo or generated image of a person on a plain backdrop

**Produces:**

- `splat`: Gaussian splat file in PLY, SPZ, SPLAT, KSPLAT or SOG

**Where to go next, and when:**

- **Next** [gaussian-splat-rendering](../gaussian-splat-rendering/SKILL.md): the person splat is cleaned up and shown in a three.js scene.
- **Instead** [multiview-ai-texture-projection](../multiview-ai-texture-projection/SKILL.md): you need a stylised or cartoon character splat from a mesh instead of a photoreal person.
- **Routed from** [game-tech-router](../game-tech-router/SKILL.md): load it first when you are unsure which skill applies.
<!-- END GENERATED: related -->
