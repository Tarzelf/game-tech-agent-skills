---
name: fastnoise2
description: Use when a C++ (or C#, Rust, Java, Unreal) project needs fast SIMD procedural noise in bulk (Perlin, Simplex, cellular, fractals, domain warp) for heightmaps, voxel SDF volumes, textures or biome masks, designed in the FastNoise2 Node Editor and loaded from an encoded node tree. Not for a few samples per frame (use the engine built-in FastNoiseLite in Godot) or authored tileable materials (use material-maker).
---

# FastNoise2

Modular, node-based noise generation library using SIMD (via FastSIMD), C++17. Build node graphs in code or in the visual **Node Editor**, export them as compact encoded strings, and load them at runtime.

| | |
| --- | --- |
| Upstream | https://github.com/Auburn/FastNoise2 |
| Wiki | https://github.com/Auburn/FastNoise2/wiki |
| Web Node Editor | https://auburn.github.io/FastNoise2/ |
| License | MIT |
| Latest release | v1.1.1 (2026-02-24) |
| Release assets | `FastNoise2-v1.1.1-{Win64-ClangCL, Win64-MSVC, Win32-MSVC, Linux64-Clang, Linux64-GCC, MacOS64-Clang, MacOSARM64-Clang, Emscripten-WASM}.zip` (library + Node Editor) |
| SIMD | Scalar, SSE2, SSE4.1, AVX2, AVX512, NEON, WASM SIMD; fastest level picked at runtime |
| Platforms | Windows, Linux, Android, macOS x86/ARM, iOS, Emscripten; MSVC, Clang(CL), GCC |
| Bindings | [C#](https://github.com/Auburn/FastNoise2Bindings), [Rust](https://github.com/Lemonzyy/fastnoise2-rs), [Java](https://github.com/CoolLoong/FastNoise2Bindings-Java), Unreal ([CMake](https://github.com/caseymcc/UE4_FastNoise2), [Blueprint](https://github.com/DoubleDeez/UnrealFastNoise2)); C API in `FastNoise_C.h` |

## When to use

- Bulk noise generation where speed matters: heightmaps for `terrain3d`, SDF volumes for `godot-voxel-tools` (its module edition includes FastNoise2), procedural textures, biome masks.
- Designers iterate on noise visually; code loads the encoded string.

## When not to use

- A few samples per frame, or you need a single-file portable library in many languages: use [FastNoise Lite](https://github.com/Auburn/FastNoiseLite) (Godot's built-in `FastNoiseLite` is based on it).
- GPU-side noise in shaders: write it in the shader.

## Install

### CMake subdirectory (from the wiki)

```cmake
set(FASTNOISE2_TOOLS OFF CACHE BOOL "Build Node Editor" FORCE)
add_subdirectory(deps/FastNoise2)
add_executable(my_game src/main.cpp)
target_link_libraries(my_game PRIVATE FastNoise)    # PUBLIC if my_game is a static lib
```

### Installed or prebuilt binaries

```cmake
set(CMAKE_PREFIX_PATH path/to/FastNoise2 ${CMAKE_PREFIX_PATH})
find_package(FastNoise CONFIG REQUIRED)
target_link_libraries(my_game PRIVATE FastNoise)
```

### Build from source

```bash
git clone --depth 1 --branch v1.1.1 https://github.com/Auburn/FastNoise2
cmake -S FastNoise2 -B build -D FASTNOISE2_TOOLS=OFF -D FASTNOISE2_TESTS=OFF
cmake --build build --config Release
# Windows: prefer ClangCL →  cmake -S . -B build -T ClangCL
```

Options: `FASTNOISE2_TOOLS` (ON when standalone; Node Editor), `FASTNOISE2_TESTS` (OFF), `FASTNOISE2_UTILITY` (OFF), `FASTNOISE2_STRICT_FP` (OFF), `BUILD_SHARED_LIBS` (OFF). The wiki's "Including" page still shows an older `FASTNOISE2_NOISETOOL` option name; current `CMakeLists.txt` uses `FASTNOISE2_TOOLS`.

## Minimal integration (from "Getting started using FastNoise2")

```cpp
#include <FastNoise/FastNoise.h>
#include <vector>

// Build a tree in code: Simplex -> FBm -> gradient domain warp
auto simplex = FastNoise::New<FastNoise::Simplex>();
simplex->SetScale(100.0f);                 // feature size in world units (= 1/frequency)

auto fbm = FastNoise::New<FastNoise::FractalFBm>();
fbm->SetSource(simplex);
fbm->SetOctaveCount(5);

auto warp = FastNoise::New<FastNoise::DomainWarpGradient>();
warp->SetSource(fbm);
warp->SetWarpAmplitude(50.0f);

// Or load a tree designed in the Node Editor
// (right-click a node title → "Copy Encoded Node Tree")
FastNoise::SmartNode<> gen = FastNoise::NewFromEncodedNodeTree("DQkGDA==");
if (!gen) { /* invalid string */ }

// 2D heightmap, row-major: data[y * w + x]
const int w = 512, h = 512;
std::vector<float> data(w * h);
auto minMax = warp->GenUniformGrid2D(data.data(),
    0.0f, 0.0f,  // x/y offset (world)
    w, h,        // counts
    1.0f, 1.0f,  // step size
    1337);       // seed
// minMax.min / minMax.max give the output range for normalization

// 3D volume: data[(z * sizeY + y) * sizeX + x]
// warp->GenUniformGrid3D(out, x0, y0, z0, sx, sy, sz, 1, 1, 1, seed);
// Seamless tile: warp->GenTileable2D(out, w, h, 1.0f, 1.0f, seed);
```

Always generate from the **root** node (here `warp`), and set every source before generating; an unset source crashes with a null access.

## Key concepts and API

- `FastNoise::New<T>()` returns `SmartNode<T>` (ref-counted; nodes can't be copied/moved).
- Node families (wiki "Nodes" pages): Basic Generators, Coherent Noise (Perlin, Simplex, SuperSimplex, Value, Cellular Value/Distance/Lookup), Fractal (FBm, Ridged), Domain Warp (Gradient, Simplex, SuperSimplex, Fractal Progressive/Independent), Blends/Operators (Add, Subtract, Multiply, Divide, Min/Max, SmoothMin/Max, Fade...), Modifiers (Remap, Terrace, Domain Scale/Offset/Rotate...).
- Generation: `GenUniformGrid2D/3D/4D`, `GenTileable2D`, `GenPositionArray2D/3D/4D`, `GenSingle2D/3D/4D`.
- `ScalableGenerator::SetScale` (default 100), `Seeded::SetSeedOffset`.
- Node Editor IPC: connect the editor to your app for live node-tree updates (wiki "Node Editor IPC").

## Performance tips (wiki)

- `GenPositionArray*` with pre-generated, reused position arrays (shift via offsets) is faster than `GenUniformGrid*`.
- **Never call `GenSingle*` in a loop**: SIMD lanes go unused.
- For a 2D slice of 3D noise, make `yCount` or `zCount` 1, **not** `xCount`.
- Generation methods are `const` and thread-safe. Share one tree across threads, but don't mutate parameters while generating.
- On Windows build with ClangCL (MSVC has SIMD codegen bugs that give incorrect output, per README).
- Benchmarks: https://auburn.github.io/fastnoise2benchmarking/

## Common pitfalls

- `LNK2001 ... SmartNodeManager::DecReference` when linking the static lib manually: define `FASTNOISE_STATIC_LIB` (CMake does it for you).
- Output differs slightly across machines (different SIMD levels). For exact reproducibility (lockstep, server-authoritative worlds): `FASTNOISE2_STRICT_FP=ON` and/or lock the level with `FastNoise::New<FastNoise::Simplex>(FastSIMD::FeatureSet::SSE2)`.
- Output isn't guaranteed in [-1, 1] after operators and warps. Normalize with the returned `minMax` or a `Remap` node.
- Confusing step size (sampling density) with Feature Scale (pattern size).

## Verification

1. Generate a 256×256 grid and write it as a PGM/PNG; it looks like the Node Editor preview for the same string and seed.
2. Same seed + same inputs gives identical arrays across runs on one machine.
3. Time 1M samples with `GenUniformGrid2D` vs a `GenSingle2D` loop; the batch path should be much faster.
4. Feed the heightmap to `terrain3d` (`import_images`) or a `godot-voxel-tools` generator and check the terrain shape.

## Sources

- README: https://github.com/Auburn/FastNoise2
- Getting started: https://github.com/Auburn/FastNoise2/wiki/Getting-started-using-FastNoise2
- Including the library: https://github.com/Auburn/FastNoise2/wiki/Including-the-library-in-your-project
- Compiling: https://github.com/Auburn/FastNoise2/wiki/Compiling-FastNoise2
- FAQ: https://github.com/Auburn/FastNoise2/wiki/FAQ
- Releases: https://github.com/Auburn/FastNoise2/releases

## Example calls

<!-- BEGIN GENERATED: calls -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

- "Generate 4k x 4k heightmaps fast in C++ from a designer's noise graph" → design in the Node Editor, load the encoded node tree, call GenUniformGrid2D.
- "Linking fails with LNK2001 ... SmartNodeManager::DecReference" → define FASTNOISE_STATIC_LIB (CMake does this for you).

Worked examples: [Godot: destructible voxel terrain players can dig](../../examples/05-godot-voxel-destructible.md) · [Godot open world: noise heightmap into Terrain3D](../../examples/09-godot-noise-heightmap-terrain.md)
<!-- END GENERATED: calls -->

## Related skills

<!-- BEGIN GENERATED: related -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

**Takes:**

- nothing upstream; start here

**Produces:**

- `noise.field`: Noise output such as a heightmap, SDF volume or mask

**Where to go next, and when:**

- **Next** [terrain3d](../terrain3d/SKILL.md): the noise becomes a heightmap you import into Terrain3D.
- **Next** [godot-voxel-tools](../godot-voxel-tools/SKILL.md): the noise drives voxel SDF volumes (the module edition includes FastNoise2).
- **Instead** [material-maker](../material-maker/SKILL.md): you want authored, tileable PBR materials rather than runtime noise.
- **Built into Godot:** a few samples per frame; Godot's built-in FastNoiseLite is enough.
- **Routed from** [game-tech-router](../game-tech-router/SKILL.md): load it first when you are unsure which skill applies.
<!-- END GENERATED: related -->
