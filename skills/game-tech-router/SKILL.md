---
name: game-tech-router
description: Use first when a game-dev task touches assets, physics, navigation, terrain, VFX, animation, audio or rendering and you need to pick which skill in this pack applies and how to chain them (AI mesh → texture projection → meshoptimizer/glTF → engine import → Jolt colliders → Recast navmesh).
---

# Game tech router

Pick the skill by the problem, then follow the chain. Each linked skill has install steps, a sample, pitfalls and verification. Load it before acting.

## Pick a skill

| You need… | Engine / language | Skill |
| --- | --- | --- |
| Texture an untextured (AI/procedural) mesh from multi-view paintings | Any (Python + image model) | `multiview-ai-texture-projection` (reconstructed, untested) |
| UVs for a mesh that has none | C++, Python, CLI | `xatlas-uv-unwrap` |
| Procedural PBR materials/textures | Material Maker app/CLI | `material-maker` |
| Mesh optimization, LOD, gltfpack compression | C/C++, JS/WASM, CLI | `meshoptimizer` |
| Scriptable glTF cleanup, KTX2/WebP, validation | Node/JS, CLI | `gltf-transform-pipeline` |
| Import glTF into Godot (editor, CI, runtime) | Godot 4 | `godot-asset-import` |
| Import glTF into Unity (editor, runtime) | Unity 6 | `unity-gltfast-import` |
| Rigid-body physics, character controllers | C++ (Godot built-in) | `jolt-physics` |
| Navmesh generation, pathfinding, crowds | C++ | `recast-navigation` |
| Large heightmap terrain | Godot 4 (GDExtension) | `terrain3d` |
| Voxel / destructible / infinite terrain | Godot 4 (module or GDExtension) | `godot-voxel-tools` |
| Noise for terrain, biomes, textures | C++ (+ bindings) | `fastnoise2` |
| Skeletal animation runtime (sample, blend, IK) | C++ | `ozz-animation` |
| Particle/VFX authoring and runtime | Effekseer editor + Godot/Unity/Unreal/C++ | `effekseer` |
| Cross-platform low-level renderer framework | C/C++ | `the-forge` |
| Gaussian splats in the browser | three.js | `gaussian-splat-rendering` |
| Adaptive, code-defined game music | JS (WASM), Rust, C | `walzer-adaptive-music` |

Not covered as skills: Blender (GPL-licensed; still a fine DCC for retopology, unwrap and baking), and commercial middleware.

## The asset chain

```
AI or procedural mesh (GLB/OBJ, untextured)
  │  clean: weld / remove degenerates (gltf-transform weld, meshoptimizer)
  ▼
UVs ── xatlas-uv-unwrap  (skip if the mesh already has a clean UV0)
  ▼
Texture ── multiview-ai-texture-projection  (or material-maker for procedural PBR)
  ▼
Optimize ── meshoptimizer (simplify / LOD / gltfpack)  +  gltf-transform-pipeline (resize, KTX2, validate)
  ▼
Engine import ── godot-asset-import  |  unity-gltfast-import  |  custom engine (the-forge + meshoptimizer)
  ▼
Colliders ── jolt-physics  (convex hulls for dynamic bodies, mesh shapes only for static)
  ▼
Navmesh ── recast-navigation  (bake from collision/render geometry, then Detour queries)
```

Side branches:
- **Skinned characters:** after import, drive skeletons with the engine's animation system, or `ozz-animation` in custom C++ engines (`gltf2ozz`).
- **Splat output:** texture projection or captures → `gaussian-splat-rendering` (web), or `gltfpack` PLY → `KHR_gaussian_splatting`.
- **Worlds:** `fastnoise2` → `terrain3d` (heightmap) or `godot-voxel-tools` (voxels) → navmesh via Godot navigation or `recast-navigation`.
- **Feel:** `effekseer` for VFX and `walzer-adaptive-music` for music tied to a gameplay intensity value.

## Handoff rules between steps

1. **Validate at every boundary.** Run `gltf-transform validate` (or `gltf_validator`) after each tool that writes glTF.
2. **Match compression to the importer.** Godot 4.7 does not read Meshopt/Draco/quantized glTF: use `gltfpack -noq` without `-c`, or `gltf-transform optimize --compress false`. Unity glTFast needs its optional Draco/KTX/Meshopt packages. three.js needs `MeshoptDecoder`/`DRACOLoader`/`KTX2Loader`.
3. **Units and axes.** glTF is meters and +Y up. Jolt and Recast assume consistent units: set Recast `cs`/`ch` and agent sizes in the same units as the level.
4. **Physics proxies.** Don't feed AI meshes straight into dynamic colliders. Build convex hulls or `-convcolonly` proxies. Keep triangle mesh shapes for static level geometry.
5. **Navmesh from the right geometry.** Bake Recast from walkable collision geometry, not from decorative render meshes, and re-bake after simplification.
6. **Licenses travel with assets.** Each library keeps its own license (MIT, zlib, Apache-2.0…). Sound and sample packs (e.g. Walzer's opt-in packs) may have none. Check before shipping.

## Engine shortcuts

- **Godot 4.4+** has Jolt built in (Project Settings → Physics → 3D → Physics Engine → `Jolt Physics`; current docs say new projects use it by default) and its own navigation server. Use `jolt-physics` / `recast-navigation` directly only in custom engines or for offline tooling.
- **Unity** has PhysX and its AI Navigation package. Reach for Jolt/Recast only for custom servers, deterministic sims or tools.
- **Custom C++ engine:** `the-forge` (rendering) + `meshoptimizer` + `jolt-physics` + `recast-navigation` + `ozz-animation` + `fastnoise2` + Effekseer's runtime + Walzer's C ABI.

## Sources

- Godot Jolt: https://docs.godotengine.org/en/stable/tutorials/physics/using_jolt_physics.html
- glTF 2.0 spec (units, axes): https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html

## Related skills

Every skill in this pack is reachable from here; see the [skill sets index](../../docs/skill-sets.md). Typical first steps: [xatlas-uv-unwrap](../xatlas-uv-unwrap/SKILL.md), [multiview-ai-texture-projection](../multiview-ai-texture-projection/SKILL.md), [meshoptimizer](../meshoptimizer/SKILL.md), [gltf-transform-pipeline](../gltf-transform-pipeline/SKILL.md), [godot-asset-import](../godot-asset-import/SKILL.md), [unity-gltfast-import](../unity-gltfast-import/SKILL.md).
