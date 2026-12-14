# Skill sets

The 19 skills in this pack are grouped into nine skill sets. A set is a stage of a game-dev workflow. This page gives each set a short overview, the order to use its skills in, and the handoff rules from [`game-tech-router`](../skills/game-tech-router/SKILL.md) that apply when moving to the next set. The skill-level relations (inputs, outputs and every "next" or "instead" link with its reason) live in [`graph.yaml`](../graph.yaml) and are drawn in the [README skill graph](../README.md#skill-graph). Versions and licenses are in each skill.

**Sets:** [Start here](#start-here) · [Assets & textures](#assets--textures) · [Mesh & glTF pipeline](#mesh--gltf-pipeline) · [Engine import](#engine-import) · [Physics & navigation](#physics--navigation) · [Worlds & terrain](#worlds--terrain) · [Animation](#animation) · [VFX & audio](#vfx--audio) · [Rendering](#rendering) · [Handoff rules](#handoff-rules)

## How the sets chain

```mermaid
flowchart LR
    R["Start here<br/>router"] --> A["Assets & textures"]
    A --> M["Mesh & glTF pipeline"]
    M --> E["Engine import"]
    E --> P["Physics & navigation"]
    W["Worlds & terrain"] -.-> P
    E -.-> N["Animation"]
    E -.-> V["VFX & audio"]
    M -.-> G["Rendering"]
```

Solid arrows are the main asset chain. Dashed arrows are branches you take only if the project needs them.

## Start here

**Overview.** The router maps a problem to a skill and walks the asset chain. Load it first for any game-dev task that touches assets, physics, navigation, terrain, VFX, animation, audio or rendering.

**Order.** [game-tech-router](../skills/game-tech-router/SKILL.md), then whichever set it points to.

**Handoff.** The router decides the first skill. Its engine shortcuts say when not to reach for a library at all: Godot 4.4+ has Jolt built in plus its own navigation server, and Unity has PhysX and its AI Navigation package, so use Jolt or Recast there only for custom servers, deterministic sims or tools.

## Assets & textures

**Overview.** Turn a raw mesh (often AI-generated and untextured) into a textured, UV-mapped asset, or author procedural PBR materials.

**Order.**
1. [xatlas-uv-unwrap](../skills/xatlas-uv-unwrap/SKILL.md): UVs, if the mesh has no clean UV0.
2. [multiview-ai-texture-projection](../skills/multiview-ai-texture-projection/SKILL.md) (reconstructed, untested) or [material-maker](../skills/material-maker/SKILL.md) (procedural PBR): the texture.

**Handoff.**
- In: a cleaned mesh. Weld vertices and remove degenerate triangles first (`gltf-transform weld`, meshoptimizer).
- Out: a mesh with UVs and textures, ready for the mesh and glTF pipeline.
- Texture projection needs UVs for a mesh texture output. If the mesh has none, unwrap it first.
- Licenses travel with assets. Check the terms of any image model and any texture source before you ship.

## Mesh & glTF pipeline

**Overview.** Make assets small, GPU-friendly and valid before an engine sees them.

**Order.**
1. [meshoptimizer](../skills/meshoptimizer/SKILL.md): simplify, LOD, vertex cache order, gltfpack compression.
2. [gltf-transform-pipeline](../skills/gltf-transform-pipeline/SKILL.md): scripted cleanup, resize, KTX2/WebP, Meshopt/Draco, and validation.

The two overlap on purpose. Use `gltfpack` for maximum compression with the fewest dependencies, and glTF Transform for scripted, repeatable pipelines and validation.

**Handoff.**
- Validate at every boundary: run `gltf-transform validate` (or `gltf_validator`) after each tool that writes glTF.
- Match compression to the importer. Godot 4.7 does not read Meshopt, Draco or quantized glTF: use `gltfpack -noq` without `-c`, or `gltf-transform optimize --compress false`. Unity glTFast needs its optional Draco, KTX and Meshopt packages. three.js needs `MeshoptDecoder`, `DRACOLoader` and `KTX2Loader`.
- Units and axes: glTF is meters and +Y up.
- Re-bake navmeshes after simplification.

## Engine import

**Overview.** Get validated glTF into the engine, in the editor, in CI and at runtime.

**Order.** Pick the one that matches your engine:
- [godot-asset-import](../skills/godot-asset-import/SKILL.md) for Godot 4: node-name suffixes for colliders, navmesh and occluders, headless import, runtime loading, readable compression settings.
- [unity-gltfast-import](../skills/unity-gltfast-import/SKILL.md) for Unity 6: Editor import, runtime loading from URL, file or bytes, decompression packages and shader variants.
- Custom engine: no import skill; use [the-forge](../skills/the-forge/SKILL.md) for resource loading and meshoptimizer for decoding.

**Handoff.**
- In: validated glTF with compression the importer can read (see the rule above).
- Out: scene assets ready for colliders and navigation. Don't feed AI meshes straight into dynamic colliders.

## Physics & navigation

**Overview.** Collision, rigid-body simulation, characters and pathfinding.

**Order.**
1. [jolt-physics](../skills/jolt-physics/SKILL.md): colliders, rigid bodies, characters.
2. [recast-navigation](../skills/recast-navigation/SKILL.md): bake a navmesh, query paths, steer crowds.

**Handoff.**
- Physics proxies: build convex hulls (or `-convcolonly` proxies) for dynamic bodies, and keep triangle-mesh shapes for static level geometry.
- Navmesh from the right geometry: bake Recast from walkable collision geometry, not from decorative render meshes.
- Units: Jolt and Recast assume consistent units. Set Recast `cs`/`ch` and agent sizes in the same units as the level.
- In Godot and Unity, prefer the engine's built-in physics and navigation unless you need a custom server, determinism or offline tooling.

## Worlds & terrain

**Overview.** Procedural noise and terrain for large or editable worlds.

**Order.**
1. [fastnoise2](../skills/fastnoise2/SKILL.md): design the noise graph.
2. [terrain3d](../skills/terrain3d/SKILL.md) (heightmap terrain) or [godot-voxel-tools](../skills/godot-voxel-tools/SKILL.md) (diggable, cave-capable voxels). Both are Godot 4.

**Handoff.**
- Noise feeds heightmaps (Terrain3D) or voxel generators (Voxel Tools).
- Navigation: use Godot's navigation, or bake with [recast-navigation](../skills/recast-navigation/SKILL.md) from the terrain's collision geometry.
- Choose heightmap terrain for large open landscapes, and voxels only when players must dig or build.

## Animation

**Overview.** Runtime skeletal animation for engines that don't provide it.

**Order.** [ozz-animation](../skills/ozz-animation/SKILL.md), after the glTF is cleaned, validated and converted offline (`gltf2ozz`).

**Handoff.**
- In: skinned glTF characters from the mesh and glTF pipeline.
- Godot and Unity drive skeletons with their own animation systems. Use ozz-animation in custom C++ engines.

## VFX & audio

**Overview.** Game feel: particle effects and music that follows gameplay.

**Order.** These are independent. Use either or both:
- [effekseer](../skills/effekseer/SKILL.md): author effects in the editor, play them in Godot, Unity, Unreal, WebGL or a C++ renderer.
- [walzer-adaptive-music](../skills/walzer-adaptive-music/SKILL.md): code-defined looping music whose layers follow a gameplay intensity value.

**Handoff.**
- Effekseer needs a renderer or engine plugin to play effects, so import and rendering come first.
- Walzer's code is MIT, but its opt-in sound packs vary. Check licenses before shipping sounds.

## Rendering

**Overview.** Low-level rendering for custom engines, and splat rendering for the web.

**Order.**
- Custom engine: [the-forge](../skills/the-forge/SKILL.md). Read its platform and licensing notes first, because console support is commercial.
- Web: [gaussian-splat-rendering](../skills/gaussian-splat-rendering/SKILL.md) for splat scenes in three.js.
- Realistic person splats from one photo: [splat-real-human](../skills/splat-real-human/SKILL.md), for experiments only because of its model licenses.

**Handoff.**
- Splat output: texture projection or captures lead to `gaussian-splat-rendering` on the web, or to `gltfpack` PLY conversion for `KHR_gaussian_splatting`. Check that your importer supports the extension.
- In a custom engine, The Forge sits under the whole chain: meshoptimizer for assets, then Jolt, Recast, ozz-animation and Effekseer's runtime on top.

## Handoff rules

These six rules come from the router and apply across every set.

1. **Validate at every boundary.** Run `gltf-transform validate` (or `gltf_validator`) after each tool that writes glTF.
2. **Match compression to the importer.** See [Mesh & glTF pipeline](#mesh--gltf-pipeline).
3. **Units and axes.** glTF is meters and +Y up. Keep Jolt and Recast in the same units as the level.
4. **Physics proxies.** Convex hulls for dynamic bodies, triangle meshes only for static geometry.
5. **Navmesh from the right geometry.** Walkable collision geometry, re-baked after simplification.
6. **Licenses travel with assets.** Each library keeps its own license (MIT, zlib, Apache-2.0 and so on). Sound and sample packs may have none. Check before shipping.
