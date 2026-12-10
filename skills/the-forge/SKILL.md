---
name: the-forge
description: Use when building or porting a custom C/C++ engine that needs a cross-platform low-level rendering framework (DirectX 12, Vulkan, Metal) with resource loading, FSL shader translation, UI, input and filesystem, via The Forge. Read its platform and licensing notes first (GitHub v1.63 vs Codeberg 1.64). Not for most indie games (use an off-the-shelf engine with godot-asset-import or unity-gltfast-import) or CMake-only builds.
---

# The Forge

A cross-platform programming framework from The Forge Interactive. It provides the graphics/OS/utility layer, a resource loader and animation for engines written from scratch or ports of existing engines (upstream lists Supergiant's Hades and Starfield among users).

## Read first: where the code lives and what's open source

| | GitHub `ConfettiFX/The-Forge` | Codeberg `The-Forge/The-Forge` |
| --- | --- | --- |
| URL | https://github.com/ConfettiFX/The-Forge | https://codeberg.org/The-Forge/The-Forge |
| Latest | Release **v1.63** (GitHub release dated 2025-03-21; last push 2026-08-27) | **Release 1.64** (README dated August 12th, 2026) |
| README note | "Release 1.64: Continued on https://codeberg.org/The-Forge" | "This repository only holds the PC / DirectX 12 runtime" |
| Open platforms | Windows DX12, Steam Deck (Vulkan), Android (Vulkan), iOS/iPadOS/macOS (Metal), Quest | PC Windows / DirectX 12 under Apache-2.0 |
| License | Apache-2.0 | Apache-2.0 (`LICENSE.txt`) |

**What is open source today (checked Dec 9, 2026):**
- **GitHub `ConfettiFX/The-Forge` (up to v1.63):** Apache-2.0 for Windows (DX12), Steam Deck, Android, Apple (macOS, iOS, iPadOS) and Quest. Its README says these platforms are offered "under the Apache License Version 2.0 here on Github". The repo still has the Android, Quest, SteamOS and macOS/Xcode unit-test projects.
- **Codeberg `The-Forge/The-Forge` (1.64):** Apache-2.0, but for PC only. Its README says "We offer a PC licence under the Apache License Version 2.0 through this repository", "This repository only holds the PC / DirectX 12 runtime", and "We also offer commercial licenses for all other platforms like game consoles". Its `Common_3/OS` folder contains only Windows, and the only unit-test project is `PC_VS2019`.
- **Not open source:** the console platforms (Xbox, PlayStation, Switch) need a commercial license from The Forge and accredited-developer access, in both repos. As of 1.64, the other non-PC platforms (macOS, iOS, Android, Steam Deck, Quest) aren't in the public 1.64 repo either, and the README groups them with the commercial licenses.

Plan around this: if you need open-source macOS, iOS, Android, Steam Deck or Quest support, use the v1.63 GitHub snapshot. 1.64 from Codeberg gives you open-source Windows/DX12 only.

## What's in it (README)

- Graphics/OS/utilities, renderer interface over DX12/Vulkan/Metal.
- Async resource loader (textures, buffers, geometry).
- The Forge Shading Language (FSL), an HLSL superset translated per platform ([FSL guide](https://github.com/ConfettiFX/The-Forge/wiki/FSL-Programming-Guide)).
- Animation system based on ozz-animation; math library based on an extended Vectormath (NEON, double precision).
- GPU memory allocation following VMA / D3D12MA; ECS based on flecs; C filesystem API (disk, memory, zip).
- Input with touch gestures; UI (Dear ImGui up to 1.63, **replaced by Nuklear in 1.64**); Lua scripting; GPU config system (`gpu.data`, `GPUPresetLevel`); profilers.
- **Not included:** physics, networking, sound, scene management and resource streaming. Pair it with `jolt-physics`, `recast-navigation`, etc.

## When to use

- You're writing your own engine or porting an old one and want a battle-tested, multi-API rendering foundation.
- You target PC DX12 and may later license console back-ends.

## When not to use

- Most indie games: an off-the-shelf engine (Godot/Unity/Unreal) is far less work.
- You want a small, permissive single-API layer: consider bgfx, sokol, The Forge's open 1.63 snapshot, or a raw Vulkan/WebGPU wrapper.
- You need CMake: the repo ships Visual Studio, Xcode and CodeLite projects, not CMake.

## Install and build

### Windows (both repos)

Requirements: Windows 10 1809+ or 11, current GPU drivers, **Visual Studio 2019 with Windows SDK 10.0.17763.0**. The Vulkan SDK is bundled (1.63 README).

```bat
git clone https://codeberg.org/The-Forge/The-Forge.git
cd The-Forge
PRE_BUILD.bat      REM downloads/unzips art assets and installs the VS2019 shader builder extension
REM open Examples_3\Unit_Tests\PC_VS2019\ solution, build 01_Transformations, run
```

For the 1.63 multi-platform snapshot use `git clone --branch v1.63 https://github.com/ConfettiFX/The-Forge.git`.

### macOS / iOS (GitHub 1.63)

macOS 11.0 + Xcode 14.3.1 or macOS 14.0 + Xcode 15.0.1. Run `PRE_BUILD.command`, then open `Examples_3/Unit_Tests/macOS_Xcode`.

### Steam Deck / Linux (GitHub 1.63)

Native Linux app via Vulkan, built with CodeLite on SteamOS; the README walks through the pacman/yay setup. Project folder: `Examples_3/Unit_Tests/SteamOS_CodeLite` (the README still says "UbuntuCodelite"). Stand-alone Linux was removed as a target in an earlier release.

### Android / Quest (GitHub 1.63)

Visual Studio 2019 + Android Game Development Extension, JDK 17, NDK r21e. Projects in `Android_VS2019` / `Quest_VS2019`.

## Minimal integration: the app skeleton

Every unit test is an `IApp` subclass registered with `DEFINE_APPLICATION_MAIN`. From `Examples_3/Unit_Tests/src/01_Transformations/01_Transformations.cpp`:

```cpp
class Transformations : public IApp
{
public:
    bool Init()                          // once: renderer, queues, cmd ring, resource loader, static resources
    {
        RendererDesc settings = {};
        initRenderer(GetName(), &settings, &pRenderer);
        // initQueue(pRenderer, &queueDesc, &pGraphicsQueue);
        // initGpuCmdRing(pRenderer, &cmdRingDesc, &gGraphicsCmdRing);
        // initResourceLoaderInterface(pRenderer);
        // addResource(&textureDesc, NULL); addResource(&bufferDesc, NULL); ...
        return true;
    }
    bool Load(ReloadDesc* pReloadDesc)   // (re)create shaders, root signatures, pipelines, swapchain on resize/reload
    {
        // addShader(pRenderer, &shaderDesc, &pShader); addPipeline(pRenderer, &desc, &pPipeline);
        return true;
    }
    void Update(float deltaTime) { /* game logic, camera, uniform data */ }
    void Draw()
    {
        // acquireNextImage(pRenderer, pSwapChain, pImageAcquiredSemaphore, NULL, &swapchainImageIndex);
        // GpuCmdRingElement elem = getNextGpuCmdRingElement(&gGraphicsCmdRing, true, 1);
        // beginCmd(cmd); cmdBindPipeline(cmd, pPipeline); cmdDraw(cmd, 36, 0); endCmd(cmd);
        // queueSubmit(pGraphicsQueue, &submitDesc); queuePresent(pGraphicsQueue, &presentDesc);
    }
    void Unload(ReloadDesc* pReloadDesc) { /* remove pipelines/shaders/swapchain */ }
    void Exit() { /* remove resources */ exitRenderer(pRenderer); }
    const char* GetName() { return "01_Transformations"; }
};
DEFINE_APPLICATION_MAIN(Transformations)
```

The real file fills in the descriptor structs; copy it as your template instead of writing descriptors from scratch. Exact descriptor fields change between releases, so diff against the release you pin.

## Key concepts

- Lifecycle: `Init` / `Load(ReloadDesc*)` / `Update` / `Draw` / `Unload(ReloadDesc*)` / `Exit`. Reloads (resize, shader hot-reload) go through Load/Unload.
- Renderer objects: `Renderer`, `Queue`, `SwapChain`, `GpuCmdRing`, `Cmd`, `Shader`, `RootSignature`, `Pipeline`, `DescriptorSet`, resource loader (`addResource`, `waitForAllResourceLoads`).
- FSL shaders compiled by the bundled shader builder (installed into VS by `PRE_BUILD.bat`).
- GPU config: `gpu.data` in the `RD_GPU_CONFIG` resource dir sets a `GPUPresetLevel`; `GPUSettings` exposes caps such as `mRaytracingSupported`.
- Unit tests double as feature docs: 01_Transformations, 03_MultiThread, 06_MaterialPlayground, 09_LightShadowPlayground, 16_Raytracing, 19_CodeHotReload, 21_Animations, 28_Skinning, 34_Input, 39_ParticleSystem, Visibility_Buffer / Visibility_Buffer2.

## Performance tips

- Study the Visibility Buffer examples (Triangle Visibility Buffer 2.0); upstream's main high-performance rendering path.
- Use the resource loader's async path and the GPU command ring instead of ad-hoc command buffers.
- Use the built-in CPU/GPU profilers (`cmdDrawCpuProfile`, `cmdDrawGpuProfile`, microprofiler) before optimizing.
- Use `GPUPresetLevel` to scale effects per device instead of hard-coding quality.

## Common pitfalls

- Cloning GitHub `master` and expecting 1.64: 1.64+ lives on Codeberg.
- Expecting open-source non-PC back-ends in 1.64: Codeberg holds only PC/DX12.
- Skipping `PRE_BUILD`: examples fail to find art assets and shaders don't compile.
- Using a newer Visual Studio without the 2019 toolset/SDK pinned in the README can break the shader builder extension (README only documents VS2019).
- Mixing in your own Dear ImGui when targeting 1.64 (it switched to Nuklear).

## Verification

1. After `PRE_BUILD`, build and run `01_Transformations`; a skybox and instanced planets render with the profiler overlay.
2. Resize the window; `Unload`/`Load` run without validation errors (enable the API debug layer).
3. Port one shader to FSL and confirm the shader builder outputs per-API binaries.

## Sources

- GitHub (≤1.63): https://github.com/ConfettiFX/The-Forge
- Codeberg (1.64+): https://codeberg.org/The-Forge/The-Forge
- FSL guide: https://github.com/ConfettiFX/The-Forge/wiki/FSL-Programming-Guide
- 01_Transformations: https://github.com/ConfettiFX/The-Forge/blob/master/Examples_3/Unit_Tests/src/01_Transformations/01_Transformations.cpp
- Releases: https://github.com/ConfettiFX/The-Forge/releases

## Example calls

<!-- BEGIN GENERATED: calls -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

- "Start a DX12 renderer for my own engine" → clone Codeberg 1.64, run PRE_BUILD.bat, build the 01_Transformations unit test.
- "I need open-source macOS, Android or Steam Deck back-ends" → use the GitHub v1.63 snapshot (Codeberg 1.64 is PC/DX12 only).

Worked examples: [Custom C++ engine: renderer, meshes, physics, navigation and animation](../../examples/04-custom-cpp-engine-stack.md)
<!-- END GENERATED: calls -->

## Related skills

<!-- BEGIN GENERATED: related -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

**Takes:**

- `glb.optimized`: Simplified or compressed glTF/GLB

**Produces:**

- `renderer.app`: Custom-engine renderer app

**Where to go next, and when:**

- **Comes from** [meshoptimizer](../meshoptimizer/SKILL.md): a custom C++ engine on The Forge renders the optimized meshes.
- **Next** [effekseer](../effekseer/SKILL.md): the custom renderer needs authored VFX via the Effekseer C++ runtime.
- **Routed from** [game-tech-router](../game-tech-router/SKILL.md): load it first when you are unsure which skill applies.
<!-- END GENERATED: related -->
