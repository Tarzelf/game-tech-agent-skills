---
name: meshoptimizer
description: Use when meshes (glTF/GLB, OBJ, or splat PLY) need GPU-friendly optimization (indexing, vertex cache, overdraw, quantization), LOD simplification, meshlets or compressed geometry, via the meshoptimizer C/C++ library or the gltfpack CLI (-si, -cc, -tc, -noq). Best for maximum compression in one native step. Not for Draco or scripted multi-step pipelines with validation (use gltf-transform-pipeline) or quad retopology (use a DCC tool).
---

# meshoptimizer (+ gltfpack)

Library of mesh optimization algorithms for GPU pipeline efficiency, LOD simplification and compact storage. C and C++ interface; Rust via the `meshopt` crate; JS via the `meshoptimizer` npm package. Ships with **gltfpack**, a CLI that optimizes glTF end to end.

| | |
| --- | --- |
| Upstream | https://github.com/zeux/meshoptimizer |
| gltfpack docs | https://github.com/zeux/meshoptimizer/blob/master/gltf/README.md |
| License | MIT |
| Latest release | v1.3 (2026-09-25). npm `meshoptimizer` 1.3.0, npm `gltfpack` 1.3.0 |
| Release assets | `gltfpack-ubuntu.zip`, `gltfpack-macos.zip`, `gltfpack-windows.zip`, `meshoptimizer-1.3.tar.gz` |
| Packages | Arch (AUR), Debian/Ubuntu `libmeshoptimizer`, Fedora, FreeBSD, Nix, vcpkg `meshoptimizer` |

## When to use

- After generating, scanning or AI-creating a mesh: weld duplicates, reorder for the GPU, build LODs.
- Shrinking glTF downloads for web/mobile (`gltfpack -cc -tc`).
- Building meshlets for mesh shaders or clustered LOD (`clusterlod.h`).

## When not to use

- Retopology or quad remeshing for animation: meshoptimizer keeps triangles and simplifies; it doesn't build clean quad flow. Use a DCC tool.
- You need Draco specifically: gltfpack doesn't support Draco (use `gltf-transform-pipeline`'s `draco` command).
- Engines that already auto-LOD/compress imported meshes (e.g. Unreal Nanite) gain less.

## Install

```bash
# CLI (recommended native binary; supports texture compression)
curl -LO https://github.com/zeux/meshoptimizer/releases/download/v1.3/gltfpack-ubuntu.zip && unzip gltfpack-ubuntu.zip
# or: npm install -g gltfpack   (slower, no texture compression)

# Library
git clone -b v1.3 https://github.com/zeux/meshoptimizer.git
cmake -S meshoptimizer -B build -DMESHOPT_BUILD_GLTFPACK=ON
cmake --build build --config Release
```

CMake options: `MESHOPT_BUILD_DEMO` (OFF), `MESHOPT_BUILD_GLTFPACK` (OFF), `MESHOPT_BUILD_SHARED_LIBS` (OFF), `MESHOPT_STABLE_EXPORTS` (OFF), `MESHOPT_WERROR` (OFF), `MESHOPT_INSTALL` (ON). Installed package exports `meshoptimizer::meshoptimizer`:

```cmake
find_package(meshoptimizer CONFIG REQUIRED)
target_link_libraries(my_tool PRIVATE meshoptimizer::meshoptimizer)
# or add_subdirectory(meshoptimizer) and link `meshoptimizer`
```

Alternatively, drop `src/meshoptimizer.h` + `src/*.cpp` into your build (no special flags needed). The header is C-compatible.

Building gltfpack with texture compression needs `MESHOPT_GLTFPACK_BASISU_PATH` (zeux/basis_universal fork, `gltfpack` branch) and `MESHOPT_GLTFPACK_LIBWEBP_PATH`.

## Minimal integration A: gltfpack

```bash
gltfpack -i scene.gltf -o scene.glb                 # optimize + quantize (KHR_mesh_quantization)
gltfpack -i scene.glb -o scene.min.glb -cc -tc      # + meshopt compression + KTX2/BasisU textures
gltfpack -i hero.glb -o hero_lod.glb -si 0.25       # simplify to ~25% triangles
gltfpack -i input.ply -o splats.glb -c              # experimental: Gaussian splat PLY → KHR_gaussian_splatting
```

| Flag | Effect |
| --- | --- |
| `-c` / `-cc` | Meshopt compression (`EXT_meshopt_compression`); `-cc` compresses harder; serve with gzip/deflate |
| `-tc` / `-tw` | Textures → KTX2 BasisU (`KHR_texture_basisu`) / WebP (`EXT_texture_webp`) |
| `-si R` | Simplify to triangle ratio R (0–1) |
| `-mi` | GPU instancing (`EXT_mesh_gpu_instancing`) |
| `-kn` / `-km` / `-ke` | Keep named nodes / named materials / extras |
| `-vpf` | Float position quantization (no dequantization nodes) |
| `-noq` | Disable quantization |
| `-cf` | Fallback uncompressed buffers for non-WASM browsers |
| `-gsd N` | Gaussian splats: keep SH degree N (default drops degree 3) |

Run `gltfpack` with no arguments for the full list.

Three.js loading of compressed output:

```js
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
const loader = new GLTFLoader();
loader.setMeshoptDecoder(MeshoptDecoder);
```

## Minimal integration B: C++ core pipeline (from README; order matters)

```cpp
#include "meshoptimizer.h"
struct Vertex { float px, py, pz, nx, ny, nz, tx, ty; };   // zero padding if any

// 1. Indexing (weld identical vertices)
std::vector<unsigned int> remap(unindexed_count);
size_t vertex_count = meshopt_generateVertexRemap(remap.data(), nullptr, index_count,
                          unindexed.data(), unindexed_count, sizeof(Vertex));
std::vector<unsigned int> indices(index_count);
std::vector<Vertex> vertices(vertex_count);
meshopt_remapIndexBuffer(indices.data(), nullptr, index_count, remap.data());
meshopt_remapVertexBuffer(vertices.data(), unindexed.data(), unindexed_count, sizeof(Vertex), remap.data());

// 2. Vertex cache
meshopt_optimizeVertexCache(indices.data(), indices.data(), index_count, vertex_count);
// 3. (optional) Overdraw; 1.05 = allow 5% worse cache ratio
meshopt_optimizeOverdraw(indices.data(), indices.data(), index_count, &vertices[0].px, vertex_count, sizeof(Vertex), 1.05f);
// 4. Vertex fetch (must be last reorder)
meshopt_optimizeVertexFetch(vertices.data(), indices.data(), index_count, vertices.data(), vertex_count, sizeof(Vertex));

// LOD: 20% of triangles, max 1% error relative to mesh extents
size_t target = size_t(index_count * 0.2f);
std::vector<unsigned int> lod(index_count);
float lod_error = 0.f;
lod.resize(meshopt_simplify(lod.data(), indices.data(), index_count, &vertices[0].px, vertex_count,
                            sizeof(Vertex), target, 1e-2f, /*options*/0, &lod_error));
```

Other steps from the README: quantization (`meshopt_quantizeSnorm`, `meshopt_quantizeHalf`, `meshopt_quantizeFloat`), `meshopt_filterIndexBuffer`, shadow indexing, attribute-aware `meshopt_simplifyWithAttributes`, `meshopt_simplifySloppy`, `meshopt_simplifyScale`, encoding `meshopt_encodeVertexBuffer` / `meshopt_decodeVertexBuffer` / `meshopt_encodeIndexBuffer`, meshlets (`meshopt_buildMeshlets`).

## Performance tips

- Follow the pipeline order: index → vertex cache → (overdraw) → vertex fetch → quantize → filter.
- Overdraw optimization may not help tile-based deferred GPUs (PowerVR, Apple). Measure.
- `meshopt_optimizeVertexCacheFifo` (cache 16) runs ~2× faster, which helps fast content iteration.
- For several LODs sharing one vertex buffer: optimize each LOD for vertex cache, concatenate from coarsest to finest, then run `optimizeVertexFetch` on the combined buffer.
- Compression: quantize first, pick non-byte bit counts (e.g. 12-bit UVs), octahedral normals; decoding runs at roughly 3–6 GB/s on desktop CPUs (README). The output stays compressible by zstd/LZ4.

## Common pitfalls

- Unwelded or faceted input stops simplification early. Weld first (`generateVertexRemap`, or the `Custom` variant with tolerances for normals/UVs).
- `meshopt_simplify` may not reach the target count (topology + error limit). Use `FLT_MAX` error or `simplifySloppy` if you must hit a budget.
- Uninitialized padding bytes break binary welding and hurt compression.
- Vertex encoding stride must be a multiple of 4.
- gltfpack output uses `KHR_mesh_quantization` by default. Loaders without it (some engine importers) need `-noq`. Check your engine before shipping quantized files.
- gltfpack drops unknown/vendor extensions and most custom vertex attributes; Draco and interactivity extensions aren't supported.
- Encoded format stability: pin with `meshopt_encodeVertexVersion` / `meshopt_encodeIndexVersion` if old decoders must read your data.

## Verification

1. Before and after optimizing, call `meshopt_analyzeVertexCache(indices, n, vcount, 16, 0, 0)`. ACMR should drop toward 0.5–1.5 and ATVR toward 1.0 (README ranges).
2. `meshopt_analyzeVertexFetch` overfetch should approach 1.0.
3. For gltfpack, validate output with `gltf-validator` (see `gltf-transform-pipeline`) and diff sizes; load in the target engine.
4. Visually compare LODs at their intended distance using the `lod_error` screen-space test from the README.

## Sources

- README: https://github.com/zeux/meshoptimizer
- gltfpack: https://github.com/zeux/meshoptimizer/blob/master/gltf/README.md
- Header (API): https://github.com/zeux/meshoptimizer/blob/master/src/meshoptimizer.h
- Releases: https://github.com/zeux/meshoptimizer/releases
- EXT_meshopt_compression: https://github.com/KhronosGroup/glTF/blob/main/extensions/2.0/Vendor/EXT_meshopt_compression/README.md

## Example calls

<!-- BEGIN GENERATED: calls -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

- "Shrink this GLB for a mobile web game" → gltfpack -i scene.glb -o scene.min.glb -cc -tc.
- "Build a 25% LOD of the hero mesh" → gltfpack -i hero.glb -o hero_lod.glb -si 0.25.

Worked examples: [Custom C++ engine: renderer, meshes, physics, navigation and animation](../../examples/04-custom-cpp-engine-stack.md)
<!-- END GENERATED: calls -->

## Related skills

<!-- BEGIN GENERATED: related -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

**Takes:**

- `mesh.raw`: Untextured or uncleaned GLB/OBJ mesh, often AI-generated
- `mesh.textured`: Textured GLB with a baked UV texture
- `splat`: Gaussian splat file in PLY, SPZ, SPLAT, KSPLAT or SOG

**Produces:**

- `glb.optimized`: Simplified or compressed glTF/GLB

**Where to go next, and when:**

- **Comes from** [multiview-ai-texture-projection](../multiview-ai-texture-projection/SKILL.md): the textured GLB is ready and needs simplification, LODs or gltfpack.
- **Next** [gltf-transform-pipeline](../gltf-transform-pipeline/SKILL.md): validate the gltfpack output before any engine import.
- **Next** [godot-asset-import](../godot-asset-import/SKILL.md): target is Godot; pack with -noq and no -c (Godot can't read Meshopt or quantized glTF).
- **Next** [unity-gltfast-import](../unity-gltfast-import/SKILL.md): target is Unity; install glTFast's Meshopt and KTX packages for compressed files.
- **Next** [the-forge](../the-forge/SKILL.md): a custom C++ engine on The Forge renders the optimized meshes.
- **Instead** [gltf-transform-pipeline](../gltf-transform-pipeline/SKILL.md): you need Draco, scripted repeatable steps, or a validation gate.
- **Built into Unreal:** Unreal Nanite already handles LOD and compression for imported meshes, so gains are smaller.
- **Routed from** [game-tech-router](../game-tech-router/SKILL.md): load it first when you are unsure which skill applies.
<!-- END GENERATED: related -->
