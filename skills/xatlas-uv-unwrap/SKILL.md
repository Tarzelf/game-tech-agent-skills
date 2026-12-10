---
name: xatlas-uv-unwrap
description: Use when a mesh (GLB/OBJ, often AI-generated or procedural) has no UVs or overlapping, garbage UVs and you need automatic unique UV atlases for texture baking, painting or projection, or want to repack several meshes into one atlas. Covers xatlas in C++, the Python xatlas package and gltf-transform unwrap. Not for lightmap UV2 in Godot or Unity (use the engine built-in import option) or hand-placed seams on hero assets.
---

# xatlas: automatic UV atlas generation

xatlas is a small C++11 library with no external dependencies that generates unique texture coordinates for baking lightmaps or texture painting. It is an independent fork of thekla_atlas (used by The Witness), and Godot, Filament, ArmorPaint and others use it.

| | |
| --- | --- |
| Repo | https://github.com/jpcy/xatlas |
| License | MIT |
| Version | No tagged releases. Last commit on `master`: 2022-07-26 |
| Maintenance | **Lightly maintained / stable.** Downstream bindings are more recent: `xatlas` (PyPI) 0.0.11 (2025-07-04, MIT), `watlas` (npm, WASM) 1.0.1 (2025-07, MIT) |
| Platforms | Any C++11 compiler. Build via Premake 5; the viewer example needs OpenGL/GTK on Linux |

## When to use

- Generated meshes with no UVs or overlapping/garbage UVs before baking or texture projection (see `multiview-ai-texture-projection`).
- Lightmap UVs (second UV channel) for static level geometry.
- Repacking several already-UV'd meshes into one atlas (`AddUvMesh` + `PackCharts`).

## When not to use

- Hand-authored hero assets where an artist controls seams: unwrap in a DCC tool.
- Engines that already do it at import: Godot generates lightmap UV2 itself (it uses xatlas internally); Unity has "Generate Lightmap UVs".
- Tileable/trim-sheet texturing, where you want overlapping UVs.

## Install / build

Drop-in: add `source/xatlas/xatlas.cpp` and `source/xatlas/xatlas.h` to your build. Otherwise:

```bash
git clone https://github.com/jpcy/xatlas && cd xatlas
premake5 gmake && cd build/gmake && make        # Linux; needs libgl1-mesa-dev libgtk-3-dev xorg-dev for the viewer
# Windows: bin\premake.bat, open build\vs2019\xatlas.sln, build Release
```

The README says Debug builds "severely degrade performance": use Release. For CMake, the README points to the community fork https://github.com/cpp-pm/xatlas.

Python: `pip install xatlas` (https://github.com/mworchel/xatlas-python).
No-code: `gltf-transform unwrap in.glb out.glb` (see `gltf-transform-pipeline`).

## Minimal C++ sample (condensed from `source/examples/example.cpp`)

```cpp
#include "xatlas.h"

xatlas::Atlas* atlas = xatlas::Create();

xatlas::MeshDecl decl;
decl.vertexCount          = vertexCount;
decl.vertexPositionData   = positions;            // float[3] per vertex
decl.vertexPositionStride = sizeof(float) * 3;
decl.vertexNormalData     = normals;              // optional
decl.vertexNormalStride   = sizeof(float) * 3;
decl.indexCount           = indexCount;
decl.indexData            = indices;
decl.indexFormat          = xatlas::IndexFormat::UInt32;

if (xatlas::AddMesh(atlas, decl) != xatlas::AddMeshError::Success) { xatlas::Destroy(atlas); return; }

xatlas::PackOptions pack;
pack.resolution = 1024;   // target atlas size
pack.padding    = 2;      // texels between charts
xatlas::Generate(atlas, xatlas::ChartOptions(), pack);

for (uint32_t m = 0; m < atlas->meshCount; ++m) {
  const xatlas::Mesh& out = atlas->meshes[m];
  for (uint32_t v = 0; v < out.vertexCount; ++v) {
    const xatlas::Vertex& vert = out.vertexArray[v];
    float u = vert.uv[0] / atlas->width, w = vert.uv[1] / atlas->height; // uv is in texels: normalize
    uint32_t src = vert.xref;   // original vertex to copy position/normal from
  }
  // out.indexArray / out.indexCount: new triangle list (same index count, more vertices)
}
xatlas::Destroy(atlas);
```

## Python sample (from the xatlas-python README)

```python
import trimesh, xatlas
mesh = trimesh.load_mesh("input.obj")
vmapping, indices, uvs = xatlas.parametrize(mesh.vertices, mesh.faces)
xatlas.export("output.obj", mesh.vertices[vmapping], indices, uvs)
```

## Key APIs and options (from `xatlas.h`)

- `Create`, `AddMesh`, `AddUvMesh`, `Generate` (= `ComputeCharts` + `PackCharts`), `Destroy`, `SetProgressCallback`, `SetPrint`.
- `ChartOptions`: `maxChartArea`, `maxBoundaryLength`, `normalDeviationWeight` (2.0), `roundnessWeight`, `straightnessWeight`, `normalSeamWeight` (4.0; >1000 fully respects normal seams), `textureSeamWeight`, `maxCost` (2.0; lower = more charts), `maxIterations` (1), `useInputMeshUvs`, `fixWinding`.
- `PackOptions`: `maxChartSize`, `padding`, `texelsPerUnit`, `resolution`, `bilinear` (true), `blockAlign`, `bruteForce` (slower, best), `createImage`, `rotateChartsToAxis`, `rotateCharts`.
- Output `Atlas`: `width`, `height`, `atlasCount`, `chartCount`, `meshCount`, `utilization[]`, `texelsPerUnit`, `meshes[]`.

## Performance tips

- Build Release. Use `ComputeCharts` once, then call `PackCharts` repeatedly to tune resolution/padding without recharting.
- `bruteForce = true` packs better but is slower. Use it for final bakes only.
- Set `texelsPerUnit` for consistent texel density across many assets.

## Common pitfalls

- Output UVs are in texel units, not 0–1. Divide by `atlas->width/height`.
- Vertex count grows (seams split vertices). Remap all attributes (normals, skin weights, colors) through `xref` / `vmapping`.
- Too little `padding` causes bleeding at mip levels. Use a few texels and dilate the baked texture.
- Non-manifold or degenerate input (common in AI meshes) can make bad charts. Clean or weld it first (`meshoptimizer` / `gltf-transform weld`).
- `atlasCount` is 0 unless `resolution` is set. Multiple atlases appear when charts don't fit.

## Verification

1. Every output vertex has `chartIndex >= 0`.
2. `utilization[0]` is reasonable (e.g. >0.5); render the atlas (`createImage = true`) and check for overlaps.
3. Bake a checker texture and orbit the model for stretching and seams.

## Sources

- README and headers: https://github.com/jpcy/xatlas
- Example: https://github.com/jpcy/xatlas/blob/master/source/examples/example.cpp
- Python bindings: https://github.com/mworchel/xatlas-python
- WASM bindings: https://github.com/toji/watlas

## Example calls

<!-- BEGIN GENERATED: calls -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

- "This Meshy export has garbage UVs and I need to bake a texture" → weld first, then xatlas (C++, the xatlas pip package, or gltf-transform unwrap).
- "Pack these five UV'd props into one atlas" → AddUvMesh for each mesh, then PackCharts.

Worked examples: [AI-generated GLB into Godot with colliders and a navmesh](../../examples/01-ai-glb-to-godot.md)
<!-- END GENERATED: calls -->

## Related skills

<!-- BEGIN GENERATED: related -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

**Takes:**

- `mesh.raw`: Untextured or uncleaned GLB/OBJ mesh, often AI-generated
- `mesh.clean`: Welded mesh with degenerates removed

**Produces:**

- `mesh.uv`: Mesh with a clean, non-overlapping UV0

**Where to go next, and when:**

- **Comes from** [gltf-transform-pipeline](../gltf-transform-pipeline/SKILL.md): after welding the mesh still lacks usable UVs (or run gltf-transform unwrap).
- **Next** [multiview-ai-texture-projection](../multiview-ai-texture-projection/SKILL.md): you want a unique painted texture projected into the new UVs.
- **Next** [material-maker](../material-maker/SKILL.md): you want to paint PBR channels onto the unwrapped mesh.
- **Built into Godot:** only lightmap UVs needed; Godot generates UV2 at import (it uses xatlas).
- **Built into Unity:** only lightmap UVs needed; use Unity's "Generate Lightmap UVs".
- **Routed from** [game-tech-router](../game-tech-router/SKILL.md): load it first when you are unsure which skill applies.
<!-- END GENERATED: related -->
