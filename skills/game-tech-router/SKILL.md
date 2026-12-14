---
name: game-tech-router
description: Use first for any game-dev task on 3D assets, glTF/GLB, UVs, textures, physics, navmesh, terrain, noise, animation, VFX, music, splats or rendering. Picks the skill and checks the engine built-in first. Not for engine-only questions (use the engine built-in docs).
---

# Game tech router

Route in three questions: **goal**, then **engine**, then **constraint**. Before loading any skill, check whether the engine already does the job. Each linked skill has install steps, a sample, pitfalls and verification. Load it before acting.

## Step 0: is it already built into your engine?

If a row matches, use the engine feature and stop. Load the skill only for custom engines, offline tools or the case the row names.

<!-- BEGIN GENERATED: builtin -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

| Engine | Before you load… | Use this instead |
| --- | --- | --- |
| Godot | [effekseer](../effekseer/SKILL.md) | simple dust or sparks; Godot's GPUParticles3D is enough |
| Godot | [fastnoise2](../fastnoise2/SKILL.md) | a few samples per frame; Godot's built-in FastNoiseLite is enough |
| Godot | [gaussian-splat-rendering](../gaussian-splat-rendering/SKILL.md) | native engine; use an engine splat plugin or check KHR_gaussian_splatting support |
| Godot | [jolt-physics](../jolt-physics/SKILL.md) | Godot 4.4+ ships Jolt; pick it in Project Settings > Physics > 3D > Physics Engine |
| Godot | [ozz-animation](../ozz-animation/SKILL.md) | Godot has AnimationTree; use the engine's animation system |
| Godot | [recast-navigation](../recast-navigation/SKILL.md) | Godot navigation is built on Recast; use NavigationRegion3D and NavigationAgent3D |
| Godot | [walzer-adaptive-music](../walzer-adaptive-music/SKILL.md) | you have licensed, mastered tracks; stream them with Godot's own audio system |
| Godot | [xatlas-uv-unwrap](../xatlas-uv-unwrap/SKILL.md) | only lightmap UVs needed; Godot generates UV2 at import (it uses xatlas) |
| Unity | [effekseer](../effekseer/SKILL.md) | simple effects; Unity's VFX Graph or Shuriken is enough |
| Unity | [gaussian-splat-rendering](../gaussian-splat-rendering/SKILL.md) | native engine; use an engine splat plugin or check KHR_gaussian_splatting support |
| Unity | [jolt-physics](../jolt-physics/SKILL.md) | Unity's built-in PhysX is fine unless you need a custom server or deterministic sim |
| Unity | [ozz-animation](../ozz-animation/SKILL.md) | Unity has Mecanim; use the engine's animation system |
| Unity | [recast-navigation](../recast-navigation/SKILL.md) | use Unity's AI Navigation package |
| Unity | [walzer-adaptive-music](../walzer-adaptive-music/SKILL.md) | you have licensed, mastered tracks or an FMOD/Wwise pipeline; keep using it |
| Unity | [xatlas-uv-unwrap](../xatlas-uv-unwrap/SKILL.md) | only lightmap UVs needed; use Unity's "Generate Lightmap UVs" |
| Unreal | [effekseer](../effekseer/SKILL.md) | simple effects; Niagara is enough |
| Unreal | [jolt-physics](../jolt-physics/SKILL.md) | Unreal's built-in Chaos is fine; Unreal Jolt plugins are third-party |
| Unreal | [meshoptimizer](../meshoptimizer/SKILL.md) | Unreal Nanite already handles LOD and compression for imported meshes, so gains are smaller |
| Unreal | [ozz-animation](../ozz-animation/SKILL.md) | Unreal has Animation Blueprints; use the engine's animation system |
| Unreal | [recast-navigation](../recast-navigation/SKILL.md) | use Unreal's built-in navigation (it is built on Recast) |
| Unreal | [walzer-adaptive-music](../walzer-adaptive-music/SKILL.md) | you have licensed, mastered tracks or a Wwise pipeline; keep using it |
<!-- END GENERATED: builtin -->

## Steps 1–3: goal, then engine, then constraint

1. **Goal.** Name the artifact you have and the one you need, then use [I have X, I need Y](#i-have-x-i-need-y).
2. **Engine.** Godot 4, Unity 6, Unreal, web/three.js or a custom C/C++ engine. Engine-specific skills say so in their description.
3. **Constraint.** What the next step can read (compression, units, axes), whether the result must be editable at runtime, determinism, licence and platform.

If nothing fits, say so and answer from the engine's own docs. Don't force a skill. See the [negative example](https://github.com/Tarzelf/game-tech-agent-skills/blob/v1.1.0/examples/08-godot-physics-no-skill.md).

The full protocol for agents (preconditions, handoffs, Not-for hits, verification and fallbacks) is in [AGENTS.md](https://github.com/Tarzelf/game-tech-agent-skills/blob/v1.1.0/AGENTS.md).

<!-- BEGIN GENERATED: protocol -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

## Usage protocol

Follow these steps in order. This is the protocol from `AGENTS.md`, compressed so it travels with the installed router.

1. **Load the router first.** You are in it: don't pick a skill from memory.
2. **Built-in check (Step 0).** If the engine already does the job (Step 0 table above), use the engine feature and load no skill.
3. **Match on trigger, then engine.** Pick the skill whose trigger matches the goal and whose engines include yours (`any` matches every engine). A skill whose `takes` is empty starts from nothing.
4. **Check preconditions.** If an input artifact is missing, run the skill that produces it first (its `requires` edge or the artifact table below). Load the full `SKILL.md` and follow its install and version notes.
5. **Follow the chain.** After a skill, follow its `next` edge whose `when` matches. Hand off exactly the artifact named in the contract, in the format the next skill reads (for example, no Meshopt or Draco into Godot).
6. **Not-for hit.** If the request matches a skill's `Not for` line, switch to the skill in its `(use …)`. If that says engine built-in, stop and use the engine.
7. **No match.** Say no skill applies and answer from the engine's own docs. Don't force a skill.
8. **Verify outputs** with the skill's verify step at every boundary (for glTF, `gltf-transform validate` after each tool that writes it).
9. **On failure,** use the skill's pitfalls section first, then its `alternative` edge. Report what failed and what you tried.
10. **Don't invent** flags, versions, APIs or URLs. Copy commands from the skill. Anything a skill marks unverified or reconstructed stays marked in your answer.
11. **Cite the skill** by name and path for each step you take.
12. **Don't loop on the same artifact.** Follow skill-to-skill `next` edges only while the artifact moves forward: raw mesh → clean mesh → unwrapped mesh → textured mesh → packed or optimized GLB → validated GLB. If the next skill would hand back an artifact from a stage you already passed, stop and report. The router's own `next` edges are exempt: they carry the request, not an artifact.
<!-- END GENERATED: protocol -->

## Pick a skill

<!-- BEGIN GENERATED: router-table -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

| You need… | Engines | Load | Takes → produces |
| --- | --- | --- | --- |
| An untextured mesh needs a painted, per-asset texture from an image model | Any | [multiview-ai-texture-projection](../multiview-ai-texture-projection/SKILL.md) | `mesh.uv` → `mesh.textured`, `splat` |
| A mesh has no usable UVs | Any | [xatlas-uv-unwrap](../xatlas-uv-unwrap/SKILL.md) | `mesh.raw`, `mesh.clean` → `mesh.uv` |
| You need tileable procedural PBR materials or painting on a UV'd mesh | Godot, Unity, Unreal, Any | [material-maker](../material-maker/SKILL.md) | `mesh.uv` → `material.pbr` |
| Meshes need simplification, LODs, meshlets or gltfpack compression | Any, Custom C++, Web | [meshoptimizer](../meshoptimizer/SKILL.md) | `mesh.raw`, `mesh.textured`, `splat` → `glb.optimized` |
| GlTF needs scripted cleanup, KTX2/WebP, Draco or a validation gate | Any, Web | [gltf-transform-pipeline](../gltf-transform-pipeline/SKILL.md) | `mesh.raw`, `mesh.textured`, `glb.optimized` → `mesh.clean`, `glb.validated` |
| GlTF/GLB goes into a Godot 4 project (editor, headless CI or runtime) | Godot | [godot-asset-import](../godot-asset-import/SKILL.md) | `glb.optimized`, `glb.validated` → `scene.engine`, `mesh.collision` |
| GlTF/GLB goes into a Unity 6 project (editor or runtime) | Unity | [unity-gltfast-import](../unity-gltfast-import/SKILL.md) | `glb.optimized`, `glb.validated` → `scene.engine` |
| A custom C++ engine or tool needs rigid bodies, characters or deterministic physics | Custom C++, Godot | [jolt-physics](../jolt-physics/SKILL.md) | `mesh.collision` → `physics.shapes` |
| A custom C++ engine or server needs navmesh baking, pathfinding or crowds | Custom C++ | [recast-navigation](../recast-navigation/SKILL.md) | `mesh.collision`, `physics.shapes` → `navmesh` |
| You need fast SIMD noise in bulk for heightmaps, volumes or textures | Custom C++, Godot, Unreal | [fastnoise2](../fastnoise2/SKILL.md) | – → `noise.field` |
| A Godot 4 level needs large sculptable, paintable heightmap terrain | Godot | [terrain3d](../terrain3d/SKILL.md) | `noise.field` → `terrain.heightmap`, `navmesh` |
| Godot 4 players dig, build or destroy terrain, or you need blocky worlds | Godot | [godot-voxel-tools](../godot-voxel-tools/SKILL.md) | `noise.field` → `terrain.voxel` |
| A custom C++ engine needs skeletal animation sampling and blending | Custom C++ | [ozz-animation](../ozz-animation/SKILL.md) | `glb.validated` → `anim.runtime` |
| Designers author particle VFX once and play them in one or more engines | Godot, Unity, Unreal, Web, Custom C++ | [effekseer](../effekseer/SKILL.md) | `scene.engine`, `renderer.app` → `vfx.effect` |
| A game needs small code-defined music whose layers follow gameplay intensity | Web, Custom C++ | [walzer-adaptive-music](../walzer-adaptive-music/SKILL.md) | – → `music.adaptive` |
| You are writing your own C/C++ engine and need a DX12/Vulkan/Metal renderer base | Custom C++ | [the-forge](../the-forge/SKILL.md) | `glb.optimized` → `renderer.app` |
| A web/three.js scene shows Gaussian splats next to regular meshes | Web | [gaussian-splat-rendering](../gaussian-splat-rendering/SKILL.md) | `splat`, `glb.validated` → `web.scene` |
| One photo of a person should become a realistic 3D Gaussian splat (experiments only) | Any | [splat-real-human](../splat-real-human/SKILL.md) | `image.person` → `splat` |
<!-- END GENERATED: router-table -->

Not covered as skills: Blender (GPL-licensed; still a fine DCC for retopology, unwrap and baking), and commercial middleware.

## I have X, I need Y

Find your artifact in the left column, then follow the skill's **Next** links (each says when to take it).

<!-- BEGIN GENERATED: artifacts -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

| I have… | Load | To get… |
| --- | --- | --- |
| `mesh.raw` (Untextured or uncleaned GLB/OBJ mesh, often AI-generated) | [xatlas-uv-unwrap](../xatlas-uv-unwrap/SKILL.md) | `mesh.uv` |
| `mesh.raw` (Untextured or uncleaned GLB/OBJ mesh, often AI-generated) | [meshoptimizer](../meshoptimizer/SKILL.md) | `glb.optimized` |
| `mesh.raw` (Untextured or uncleaned GLB/OBJ mesh, often AI-generated) | [gltf-transform-pipeline](../gltf-transform-pipeline/SKILL.md) (clean) | `mesh.clean` |
| `mesh.clean` (Welded mesh with degenerates removed) | [xatlas-uv-unwrap](../xatlas-uv-unwrap/SKILL.md) | `mesh.uv` |
| `mesh.uv` (Mesh with a clean, non-overlapping UV0) | [multiview-ai-texture-projection](../multiview-ai-texture-projection/SKILL.md) | `mesh.textured`, `splat` |
| `mesh.uv` (Mesh with a clean, non-overlapping UV0) | [material-maker](../material-maker/SKILL.md) | `material.pbr` |
| `mesh.textured` (Textured GLB with a baked UV texture) | [meshoptimizer](../meshoptimizer/SKILL.md) | `glb.optimized` |
| `mesh.textured` (Textured GLB with a baked UV texture) | [gltf-transform-pipeline](../gltf-transform-pipeline/SKILL.md) (pack) | `glb.packed` |
| `splat` (Gaussian splat file in PLY, SPZ, SPLAT, KSPLAT or SOG) | [meshoptimizer](../meshoptimizer/SKILL.md) | `glb.optimized` |
| `splat` (Gaussian splat file in PLY, SPZ, SPLAT, KSPLAT or SOG) | [gltf-transform-pipeline](../gltf-transform-pipeline/SKILL.md) (pack) | `glb.packed` |
| `splat` (Gaussian splat file in PLY, SPZ, SPLAT, KSPLAT or SOG) | [gaussian-splat-rendering](../gaussian-splat-rendering/SKILL.md) | `web.scene` |
| `glb.optimized` (Simplified or compressed glTF/GLB) | [gltf-transform-pipeline](../gltf-transform-pipeline/SKILL.md) (validate) | `glb.validated` |
| `glb.optimized` (Simplified or compressed glTF/GLB) | [godot-asset-import](../godot-asset-import/SKILL.md) | `scene.engine`, `mesh.collision` |
| `glb.optimized` (Simplified or compressed glTF/GLB) | [unity-gltfast-import](../unity-gltfast-import/SKILL.md) | `scene.engine` |
| `glb.optimized` (Simplified or compressed glTF/GLB) | [the-forge](../the-forge/SKILL.md) | `renderer.app` |
| `glb.packed` (glTF/GLB written by a pack or export step (texture resizing, KTX2/WebP, Draco) before optimization) | [gltf-transform-pipeline](../gltf-transform-pipeline/SKILL.md) (validate) | `glb.validated` |
| `glb.validated` (glTF/GLB that passes the Khronos validator) | [godot-asset-import](../godot-asset-import/SKILL.md) | `scene.engine`, `mesh.collision` |
| `glb.validated` (glTF/GLB that passes the Khronos validator) | [unity-gltfast-import](../unity-gltfast-import/SKILL.md) | `scene.engine` |
| `glb.validated` (glTF/GLB that passes the Khronos validator) | [ozz-animation](../ozz-animation/SKILL.md) | `anim.runtime` |
| `glb.validated` (glTF/GLB that passes the Khronos validator) | [gaussian-splat-rendering](../gaussian-splat-rendering/SKILL.md) | `web.scene` |
| `scene.engine` (Model imported into a Godot or Unity scene) | [effekseer](../effekseer/SKILL.md) | `vfx.effect` |
| `mesh.collision` (Collision geometry such as convex proxies or static trimesh) | [jolt-physics](../jolt-physics/SKILL.md) | `physics.shapes` |
| `mesh.collision` (Collision geometry such as convex proxies or static trimesh) | [recast-navigation](../recast-navigation/SKILL.md) | `navmesh` |
| `physics.shapes` (Physics bodies and shapes in a running simulation) | [recast-navigation](../recast-navigation/SKILL.md) | `navmesh` |
| `noise.field` (Noise output such as a heightmap, SDF volume or mask) | [terrain3d](../terrain3d/SKILL.md) | `terrain.heightmap`, `navmesh` |
| `noise.field` (Noise output such as a heightmap, SDF volume or mask) | [godot-voxel-tools](../godot-voxel-tools/SKILL.md) | `terrain.voxel` |
| `renderer.app` (Custom-engine renderer app) | [effekseer](../effekseer/SKILL.md) | `vfx.effect` |
| `image.person` (One full-body photo or generated image of a person on a plain backdrop) | [splat-real-human](../splat-real-human/SKILL.md) | `splat` |
<!-- END GENERATED: artifacts -->

## Handoff rules between steps

1. **Validate at every boundary.** Run `gltf-transform validate` (or `gltf_validator`) after each tool that writes glTF.
2. **Match compression to the importer.** Godot 4.7 does not read Meshopt/Draco/quantized glTF: use `gltfpack -noq` without `-c`, or `gltf-transform optimize --compress false`. Unity glTFast needs its optional Draco/KTX/Meshopt packages. three.js needs `MeshoptDecoder`/`DRACOLoader`/`KTX2Loader`.
3. **Units and axes.** glTF is meters and +Y up. Jolt and Recast assume consistent units: set Recast `cs`/`ch` and agent sizes in the same units as the level.
4. **Physics proxies.** Don't feed AI meshes straight into dynamic colliders. Build convex hulls or `-convcolonly` proxies. Keep triangle mesh shapes for static level geometry.
5. **Navmesh from the right geometry.** Bake Recast from walkable collision geometry, not from decorative render meshes, and re-bake after simplification.
6. **Licenses travel with assets.** Each library keeps its own license (MIT, zlib, Apache-2.0…). Sound and sample packs (e.g. Walzer's opt-in packs) may have none. Check before shipping.

## Sources

- Godot Jolt: https://docs.godotengine.org/en/stable/tutorials/physics/using_jolt_physics.html
- glTF 2.0 spec (units, axes): https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html

## Example calls

<!-- BEGIN GENERATED: calls -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->


Worked examples: [AI-generated GLB into Godot with colliders and a navmesh](https://github.com/Tarzelf/game-tech-agent-skills/blob/v1.1.0/examples/01-ai-glb-to-godot.md) · [Unity: load a GLB from a URL at runtime](https://github.com/Tarzelf/game-tech-agent-skills/blob/v1.1.0/examples/02-unity-runtime-glb-from-url.md) · [three.js: a captured Gaussian splat next to regular meshes](https://github.com/Tarzelf/game-tech-agent-skills/blob/v1.1.0/examples/03-threejs-web-splat.md) · [Custom C++ engine: renderer, meshes, physics, navigation and animation](https://github.com/Tarzelf/game-tech-agent-skills/blob/v1.1.0/examples/04-custom-cpp-engine-stack.md) · [Godot: destructible voxel terrain players can dig](https://github.com/Tarzelf/game-tech-agent-skills/blob/v1.1.0/examples/05-godot-voxel-destructible.md) · [Web game: music that builds up with the action](https://github.com/Tarzelf/game-tech-agent-skills/blob/v1.1.0/examples/06-web-adaptive-music.md) · [Unity: authored spell VFX with Effekseer](https://github.com/Tarzelf/game-tech-agent-skills/blob/v1.1.0/examples/07-unity-effekseer-vfx.md) · [Godot 4.4+ physics: no skill needed](https://github.com/Tarzelf/game-tech-agent-skills/blob/v1.1.0/examples/08-godot-physics-no-skill.md) · [Godot open world: noise heightmap into Terrain3D](https://github.com/Tarzelf/game-tech-agent-skills/blob/v1.1.0/examples/09-godot-noise-heightmap-terrain.md) · [Tileable PBR material library for Godot and Unity, exported in CI](https://github.com/Tarzelf/game-tech-agent-skills/blob/v1.1.0/examples/10-material-library-ci.md) · [One photo of a person to a Gaussian splat, viewed on the web](https://github.com/Tarzelf/game-tech-agent-skills/blob/v1.1.0/examples/11-photo-to-person-splat.md)
<!-- END GENERATED: calls -->

## Related skills

<!-- BEGIN GENERATED: related -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

Every skill in this pack is one hop from here: see [Pick a skill](#pick-a-skill) above, the [skill sets index](https://github.com/Tarzelf/game-tech-agent-skills/blob/v1.1.0/docs/skill-sets.md) and the [worked examples](https://github.com/Tarzelf/game-tech-agent-skills/blob/v1.1.0/examples/README.md).
<!-- END GENERATED: related -->
