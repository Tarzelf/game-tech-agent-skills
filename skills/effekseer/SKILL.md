---
name: effekseer
description: Use when a game needs designer-authored particle VFX (explosions, spells, hits, ambient) made in the Effekseer editor (.efkefc) and played at runtime in Godot 4, Unity, Unreal, WebGL or a custom C++ renderer, or baked to sprite sheets or GIF for 2D. Not for simple dust or sparks (use the engine built-in particles such as GPUParticles3D, VFX Graph or Niagara) or Godot 4.0.
---

# Effekseer

A particle-effect editing tool plus runtimes/plugins that play the effects in your application, so designers rather than programmers own VFX.

| | |
| --- | --- |
| Upstream | https://github.com/effekseer/Effekseer |
| Website | https://effekseer.github.io/en/ |
| License | MIT (tool, runtime, DirectX and Vulkan runtime license files are all MIT) |
| Latest release | 1.80.8 (2026-10-30; GitHub tag `1808`) |
| Release assets | `Effekseer1.80.8Win.zip`, `...Linux.zip`, `...Mac-arm64.zip`, `...Mac-x64.zip` (editor); `EffekseerForCpp1.80.8.zip`, `EffekseerForUnity1.80.8.zip`, `EffekseerForUE_1.80.8.zip`, `EffekseerForWebGL1.80.8.zip`, `EffekseerForDXLib_...zip` (runtimes); `SHA256SUMS` |
| Runtime backends | DirectX 9/11/12, Metal, Vulkan, OpenGL, WebGL (WebGPU module in source) |
| Engine plugins | [Unity](https://github.com/effekseer/EffekseerForUnity), [Unreal](https://github.com/effekseer/EffekseerForUE), [Godot 4](https://github.com/effekseer/EffekseerForGodot4), [Godot 3](https://github.com/effekseer/EffekseerForGodot3), [WebGL](https://github.com/effekseer/EffekseerForWebGL), Cocos2d-x, DX Library |

**Upstream warning:** the `master` branch is the development branch; don't use it for production. Use a release or a version branch (`17x`, ...).

## When to use

- You want designer-authored VFX with a dedicated timeline/node editor, reused across several engines.
- Custom C++ engine with no particle system of its own.
- 2D/pixel games: render effects to sprite sheets/GIF/PNG sequences in the editor and play them as flipbooks.

## When not to use

- Simple effects (dust, sparks) that the engine's built-in particles (Godot `GPUParticles3D`, Unity VFX Graph/Shuriken, Niagara) already handle well. Adding a plugin adds a native dependency per platform.
- Godot 4.0 (not supported by EffekseerForGodot4 per its docs).

## Install

### Editor (authoring)

Download the editor zip for your OS from the [Releases page](https://github.com/effekseer/Effekseer/releases). Effects save as `.efkefc` (the examples load `Laser01.efkefc`).

### Godot 4 plugin (from the EffekseerForGodot4 help)

1. Download the latest prebuilt plugin from https://github.com/effekseer/EffekseerForGodot4/releases.
2. Copy the zip's `addons` directory into your project.
3. `Project Settings → Plugins` → enable **Effekseer for Godot**.
4. Copy `.efkefc` files **plus their textures, sounds, models and materials** into `res://`. The `.efkefc` imports as a Godot resource with linked subresources. Re-import if a subresource isn't linked.

Supported targets (GDExtension): Windows x86_32/x86_64, macOS x86_64/arm64, Linux x86_32/x86_64, Android armv7/arm64/x86_32/x86_64, iOS arm64 (+simulator), Web wasm32 (threads and nothreads).

### Unity / Unreal / WebGL

Use the matching `EffekseerFor*` zip from the main release, or the per-engine repositories listed above, and follow their help pages.

### C++ runtime from source

```bash
git clone https://github.com/effekseer/Effekseer
cd Effekseer
git submodule update --init
git lfs install && git lfs pull
mkdir build && cd build
cmake -DBUILD_EXAMPLES=ON ..        # BUILD_GL=ON by default; BUILD_VULKAN, BUILD_DX11/12, BUILD_METAL available
cmake --build . --config Release
```

Requirements (HowToBuild.md): git, cmake ≥ 3.23, python3 ≥ 3.12, .NET 9 SDK (editor only), git-lfs. Linux needs X11/GL/GTK/OpenAL dev packages (the list is in HowToBuild.md). `python3 release_cpp.py` builds the C++ runtime package. To build the editor: `python3 build.py`, then run from `Dev/release`.

Link targets used by the OpenGL example: `Effekseer`, `EffekseerRendererGL`.

## Minimal integration

### Godot 4 (GDScript)

```gdscript
# Scene: Node3D → EffekseerEmitter (Effect = res://fx/Laser01.efkefc, Autoplay off)
@onready var fx: EffekseerEmitter = $EffekseerEmitter

func fire():
    fx.play()

func _ready():
    fx.finished.connect(func(): print("effect done"))
```

API (from the Godot 4 API reference): `EffekseerEmitter` / `EffekseerEmitter2D` properties `effect`, `autoplay`, `autofree`, `paused`, `speed` (0–10), `color`, `target_position` (2D also has `orientation`); methods `play()`, `stop()`, `stop_root()`, `is_playing()`, `set_dynamic_input(index 0–3, value)`, `send_trigger(index 0–3)`; signal `finished`.

### C++ / OpenGL (adapted from `Examples/OpenGL/main.cpp` and `DeviceGLFW.cpp`)

```cpp
#include <Effekseer.h>
#include <EffekseerRendererGL.h>

auto efkManager = ::Effekseer::Manager::Create(8000);              // max instances
auto gd = ::EffekseerRendererGL::CreateGraphicsDevice(::EffekseerRendererGL::OpenGLDeviceType::OpenGL3);
auto efkRenderer = ::EffekseerRendererGL::Renderer::Create(gd, 8000); // max squares

efkManager->SetSpriteRenderer(efkRenderer->CreateSpriteRenderer());
efkManager->SetRibbonRenderer(efkRenderer->CreateRibbonRenderer());
efkManager->SetRingRenderer(efkRenderer->CreateRingRenderer());
efkManager->SetTrackRenderer(efkRenderer->CreateTrackRenderer());
efkManager->SetModelRenderer(efkRenderer->CreateModelRenderer());
efkManager->SetTextureLoader(efkRenderer->CreateTextureLoader());
efkManager->SetModelLoader(efkRenderer->CreateModelLoader());
efkManager->SetMaterialLoader(efkRenderer->CreateMaterialLoader());
efkManager->SetCurveLoader(Effekseer::MakeRefPtr<Effekseer::CurveLoader>());

auto effect = Effekseer::Effect::Create(efkManager, u"Laser01.efkefc"); // UTF-16 path
Effekseer::Handle h = efkManager->Play(effect, 0, 0, 0);

// per frame
Effekseer::Manager::LayerParameter lp; lp.ViewerPosition = viewerPos;
efkManager->SetLayerParameter(0, lp);
Effekseer::Manager::UpdateParameter up; efkManager->Update(up);
efkRenderer->SetTime(t);
efkRenderer->SetProjectionMatrix(proj);   // Effekseer::Matrix44 (PerspectiveFovRH)
efkRenderer->SetCameraMatrix(view);       // Effekseer::Matrix44 (LookAtRH)
efkRenderer->BeginRendering();
Effekseer::Manager::DrawParameter dp;
dp.ZNear = 0.0f; dp.ZFar = 1.0f;
dp.ViewProjectionMatrix = efkRenderer->GetCameraProjectionMatrix();
efkManager->Draw(dp);
efkRenderer->EndRendering();
```

Objects are ref-counted smart pointers. Call `Reset()` on the renderer and manager before shutdown. Other examples in `Examples/`: DirectX9/11/12, Metal, Vulkan, CustomLoader, CustomAsyncLoader, Multithread, NetworkClient/Server (live editing), Distortion, GpuParticles, Trigger, SortHandle.

### 2D export (sprites, sprite sheet, GIF, AVI)

The editor's **Recorder** panel exports an effect as `Sprite` (PNG sequence), `SpriteSheet`, `Gif` or `Avi` (`RecordingExporterType` in `Dev/Editor/EffekseerCore/Data/Define.cs`). Transparency options: `None`, `Original`, `GenerateAlpha`. Use this for engines with no Effekseer runtime.

### Editor command line (from `Dev/Editor/Effekseer/Program.cs`)

```bash
Effekseer -cui -in effect.efkefc -e out.efk            # export runtime binary
Effekseer -cui -in effect.efkefc -e out.glb -f glb     # glTF/glb export (-f gltf also)
# -m <magnification> sets scale; --materialcache generates material caches
```

Flags are read from source; this CLI isn't documented in the README, so treat it as unverified until run.

## Key concepts

- `Manager` (instances, update, draw), `Renderer` (backend-specific), `Effect` (loaded asset), `Handle` (playing instance).
- Layers / viewer position, dynamic inputs (4 floats) and triggers (4) to drive effects from gameplay.
- Network module: the editor can push live edits to a running game (`NetworkServer`/`NetworkClient` examples; CMake `NETWORK_ENABLED` ON by default). Turn it off for shipping builds.

## Performance tips

- Size `Manager::Create(maxInstances)` and `Renderer::Create(maxSquares)` to your real peak. The example uses 8000.
- Use `autofree` on fire-and-forget emitters in Godot so finished effects don't pile up.
- Prefer sprite-sheet export for very small 2D effects on low-end/web targets (no runtime cost beyond a flipbook).
- See `docs/Development/Profiling.md` upstream for profiling with easy_profiler (`BUILD_WITH_EASY_PROFILER`).

## Common pitfalls

- Using `master` in production (upstream says not to).
- Missing textures/models in Godot: copy the whole effect folder, not just `.efkefc`, then re-import.
- Effect too small in Godot: change **Scale** on the `.efkefc` Import tab and Reimport. Node scale may not magnify every effect.
- 2D emitters: Depth Set/Depth Test/Soft particle and VertexNormal/PixelNormal/VertexTangent/PixelTangent material nodes don't work in 2D (known issues).
- 2D coordinates are pixels. Set the Transform2D scale and the `orientation` to view the effect correctly.
- Effect file paths in the C++ API are UTF-16 (`u"..."`).

## Verification

1. Godot: run a scene with an `EffekseerEmitter` set to autoplay; the effect renders and `finished` fires.
2. C++: build `Example_OpenGL` (`-DBUILD_EXAMPLES=ON`); a laser effect plays every 2 s and moves along +X.
3. Check exported sprite sheets by playing them in the engine's flipbook/AnimatedSprite.

## Sources

- README: https://github.com/effekseer/Effekseer
- How to build: https://github.com/effekseer/Effekseer/blob/master/docs/Development/HowToBuild.md
- OpenGL example: https://github.com/effekseer/Effekseer/blob/master/Examples/OpenGL/main.cpp
- Godot 4 plugin: https://github.com/effekseer/EffekseerForGodot4
- Godot 4 help: https://effekseer.github.io/Help_Godot/v4/en/how-to-use.html and https://effekseer.github.io/Help_Godot/v4/en/api-reference.html
- Releases: https://github.com/effekseer/Effekseer/releases

## Example calls

<!-- BEGIN GENERATED: calls -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

- "Play the same spell effect in Unity and our C++ renderer" → author once in the Effekseer editor; use the Unity plugin and the C++ runtime.
- "The effect imports into Godot with missing textures" → copy the whole effect folder, not just the .efkefc, then reimport.

Worked examples: [Unity: authored spell VFX with Effekseer](../../examples/07-unity-effekseer-vfx.md)
<!-- END GENERATED: calls -->

## Related skills

<!-- BEGIN GENERATED: related -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

**Takes:**

- `scene.engine`: Model imported into a Godot or Unity scene
- `renderer.app`: Custom-engine renderer app

**Produces:**

- `vfx.effect`: Authored .efkefc effect played at runtime

**Where to go next, and when:**

- **Comes from** [godot-asset-import](../godot-asset-import/SKILL.md): the imported scene needs authored VFX (EffekseerForGodot4; not Godot 4.0).
- **Comes from** [unity-gltfast-import](../unity-gltfast-import/SKILL.md): the imported scene needs authored VFX through the Effekseer Unity plugin.
- **Comes from** [the-forge](../the-forge/SKILL.md): the custom renderer needs authored VFX via the Effekseer C++ runtime.
- **Built into Godot:** simple dust or sparks; Godot's GPUParticles3D is enough.
- **Built into Unity:** simple effects; Unity's VFX Graph or Shuriken is enough.
- **Built into Unreal:** simple effects; Niagara is enough.
- **Routed from** [game-tech-router](../game-tech-router/SKILL.md): load it first when you are unsure which skill applies.
<!-- END GENERATED: related -->
