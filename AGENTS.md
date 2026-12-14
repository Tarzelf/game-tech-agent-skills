<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

# AGENTS.md: using game-tech-agent-skills robustly

This repo is 19 [Agent Skills](https://agentskills.io/specification) for game development, plus a router. This file is the protocol for an agent that uses them. Machine-readable copy: [`dist-data/routing.json`](dist-data/routing.json). Index: [`llms.txt`](llms.txt). Long form with failure recovery, stop rules and self-checks: [docs/agent-guide.md](docs/agent-guide.md). Routing decisions: [docs/routing.md](docs/routing.md).

## Protocol

1. **Load the router first:** [`game-tech-router`](skills/game-tech-router/SKILL.md). Don't pick a skill from memory.
2. **Built-in check (Step 0).** If the engine already does the job (table below), use the engine feature and load no skill.
3. **Match on trigger, then engine.** Pick the skill whose trigger matches the goal and whose engines include yours (`any` matches every engine). A skill whose `takes` is empty starts from nothing.
4. **Check preconditions.** If an input artifact is missing, run the skill that produces it first (its `requires` edge or the artifact table). Load the full `SKILL.md` and follow its install and version notes.
5. **Follow the chain.** After a skill, follow its `next` edge whose `when` matches. Hand off exactly the artifact named in the contract, in the format the next skill reads (for example, no Meshopt or Draco into Godot).
6. **Not-for hit.** If the request matches a skill's `Not for` line, switch to the skill in its `(use …)`. If that says engine built-in, stop and use the engine.
7. **No match.** Say no skill applies and answer from the engine's own docs. Don't force a skill.
8. **Verify outputs** with the skill's verify step at every boundary (for glTF, `gltf-transform validate` after each tool that writes it).
9. **On failure,** use the skill's pitfalls section first, then its `alternative` edge. Report what failed and what you tried.
10. **Don't invent** flags, versions, APIs or URLs. Copy commands from the skill. Anything a skill marks unverified or reconstructed stays marked in your answer.
11. **Cite the skill** by name and path for each step you take.

12. **Don't loop on the same artifact.** Every skill-to-skill `next` edge names the artifact it hands over (`artifact:` in `graph.yaml`; `router.statechart.next_handoffs` in the export). Follow `next` edges only while the artifact moves forward: raw mesh → clean mesh → unwrapped mesh → textured mesh → packed or optimized GLB → validated GLB. `gltf-transform-pipeline` is split by operation: clean (mesh.raw → mesh.clean), pack (mesh.textured or splat → glb.packed) and validate (glb.optimized or glb.packed → glb.validated, terminal: validation inspects the file and never sends it back to cleanup). If the next skill would hand back an artifact from a stage you already passed, stop and report instead of chaining again. The router's own `next` edges to skills are exempt: they carry the request, not an artifact.
## Router steps

- **Step 0, built-in check.** Does the engine already do this job? If a Step 0 row in the router matches, use the engine feature and load no skill.
- **Step 1, goal.** Which artifact do you have, and which one do you need? Look up the artifact pair in the router's I have X, I need Y table.
- **Step 2, engine.** Godot 4, Unity 6, Unreal, web/three.js or a custom C/C++ engine? Drop skills whose engines list has neither your engine nor any.
- **Step 3, constraint.** What can the next step read, must it be editable at runtime, and what about licence and platform? Pick between alternatives with their when line, then follow next edges.

## Built-in check (Step 0)

| Engine | Skip this skill | Use instead |
| --- | --- | --- |
| Godot | `effekseer` | simple dust or sparks; Godot's GPUParticles3D is enough |
| Godot | `fastnoise2` | a few samples per frame; Godot's built-in FastNoiseLite is enough |
| Godot | `gaussian-splat-rendering` | native engine; use an engine splat plugin or check KHR_gaussian_splatting support |
| Godot | `jolt-physics` | Godot 4.4+ ships Jolt; pick it in Project Settings > Physics > 3D > Physics Engine |
| Godot | `ozz-animation` | Godot has AnimationTree; use the engine's animation system |
| Godot | `recast-navigation` | Godot navigation is built on Recast; use NavigationRegion3D and NavigationAgent3D |
| Godot | `walzer-adaptive-music` | you have licensed, mastered tracks; stream them with Godot's own audio system |
| Godot | `xatlas-uv-unwrap` | only lightmap UVs needed; Godot generates UV2 at import (it uses xatlas) |
| Unity | `effekseer` | simple effects; Unity's VFX Graph or Shuriken is enough |
| Unity | `gaussian-splat-rendering` | native engine; use an engine splat plugin or check KHR_gaussian_splatting support |
| Unity | `jolt-physics` | Unity's built-in PhysX is fine unless you need a custom server or deterministic sim |
| Unity | `ozz-animation` | Unity has Mecanim; use the engine's animation system |
| Unity | `recast-navigation` | use Unity's AI Navigation package |
| Unity | `walzer-adaptive-music` | you have licensed, mastered tracks or an FMOD/Wwise pipeline; keep using it |
| Unity | `xatlas-uv-unwrap` | only lightmap UVs needed; use Unity's "Generate Lightmap UVs" |
| Unreal | `effekseer` | simple effects; Niagara is enough |
| Unreal | `jolt-physics` | Unreal's built-in Chaos is fine; Unreal Jolt plugins are third-party |
| Unreal | `meshoptimizer` | Unreal Nanite already handles LOD and compression for imported meshes, so gains are smaller |
| Unreal | `ozz-animation` | Unreal has Animation Blueprints; use the engine's animation system |
| Unreal | `recast-navigation` | use Unreal's built-in navigation (it is built on Recast) |
| Unreal | `walzer-adaptive-music` | you have licensed, mastered tracks or a Wwise pipeline; keep using it |

## Skills

| Skill | Trigger | Takes → gives | Not for → use |
| --- | --- | --- | --- |
| [`multiview-ai-texture-projection`](skills/multiview-ai-texture-projection/SKILL.md) | Texture an untextured mesh by painting clay views with an image model | `mesh.uv` → `mesh.textured`, `splat` | xatlas-uv-unwrap first; material-maker |
| [`xatlas-uv-unwrap`](skills/xatlas-uv-unwrap/SKILL.md) | Mesh has no usable UVs; need automatic atlases for baking, painting or projection | `mesh.raw`, `mesh.clean` → `mesh.uv` | the engine built-in import option |
| [`material-maker`](skills/material-maker/SKILL.md) | Procedural PBR materials from node graphs, 3D painting, batch .ptex export | `mesh.uv` → `material.pbr` | multiview-ai-texture-projection; fastnoise2 |
| [`meshoptimizer`](skills/meshoptimizer/SKILL.md) | GPU-friendly mesh optimization, LODs, meshlets, gltfpack compression | `mesh.raw`, `mesh.textured`, `splat` → `glb.optimized` | gltf-transform-pipeline |
| [`gltf-transform-pipeline`](skills/gltf-transform-pipeline/SKILL.md) | Inspect, clean, compress (Meshopt/Draco, KTX2/WebP) or validate glTF from CLI or Node | `mesh.raw`, `mesh.textured`, `glb.optimized` → `mesh.clean`, `glb.validated` | meshoptimizer |
| [`godot-asset-import`](skills/godot-asset-import/SKILL.md) | glTF/GLB into Godot 4 (editor suffixes, headless CI import, runtime GLTFDocument) | `glb.optimized`, `glb.validated` → `scene.engine`, `mesh.collision` | unity-gltfast-import; terrain3d |
| [`unity-gltfast-import`](skills/unity-gltfast-import/SKILL.md) | glTF/GLB into Unity 6 with glTFast (editor import, runtime load from URL/file/bytes) | `glb.optimized`, `glb.validated` → `scene.engine` | godot-asset-import |
| [`jolt-physics`](skills/jolt-physics/SKILL.md) | Rigid bodies, characters, vehicles, queries via Jolt in a C++ engine or tool | `mesh.collision` → `physics.shapes` | the engine built-in physics; Godot 4.4+ ships Jolt |
| [`recast-navigation`](skills/recast-navigation/SKILL.md) | Navmesh baking, Detour path queries, tile streaming, crowds in C++ | `mesh.collision`, `physics.shapes` → `navmesh` | the engine built-in navigation; plain A* |
| [`fastnoise2`](skills/fastnoise2/SKILL.md) | Fast SIMD noise graphs in bulk (heightmaps, SDF volumes, biome masks) | – → `noise.field` | the engine built-in FastNoiseLite |
| [`terrain3d`](skills/terrain3d/SKILL.md) | Large sculptable, paintable heightmap terrain in Godot 4 (Terrain3D GDExtension) | `noise.field` → `terrain.heightmap`, `navmesh` | godot-voxel-tools; godot-asset-import |
| [`godot-voxel-tools`](skills/godot-voxel-tools/SKILL.md) | Editable voxel terrain in Godot 4 (dig, build, caves, blocky or smooth LOD worlds) | `noise.field` → `terrain.voxel` | terrain3d; godot-asset-import |
| [`ozz-animation`](skills/ozz-animation/SKILL.md) | Skeletal animation runtime in a custom C++ engine (sample, blend, IK) via gltf2ozz | `glb.validated` → `anim.runtime` | the engine built-in animation |
| [`effekseer`](skills/effekseer/SKILL.md) | Designer-authored particle VFX (.efkefc) played in Godot, Unity, Unreal, WebGL or C++ | `scene.engine`, `renderer.app` → `vfx.effect` | the engine built-in particles |
| [`walzer-adaptive-music`](skills/walzer-adaptive-music/SKILL.md) | Code-defined looping music with intensity layers (walzerjs WASM or native Rust/C) | – → `music.adaptive` | the engine built-in audio or that middleware |
| [`the-forge`](skills/the-forge/SKILL.md) | Cross-platform low-level renderer (DX12, Vulkan, Metal) for a custom C/C++ engine | `glb.optimized` → `renderer.app` | Godot or Unity with godot-asset-import or unity-gltfast-import |
| [`gaussian-splat-rendering`](skills/gaussian-splat-rendering/SKILL.md) | Gaussian splats (PLY, SPZ, SPLAT, KSPLAT, SOG) in three.js with Spark, plus gltfpack conversion | `splat`, `glb.validated` → `web.scene` | jolt-physics on a proxy mesh; their splat plugins |
| [`splat-real-human`](skills/splat-real-human/SKILL.md) | One full-body photo or generated person image to a realistic Gaussian splat .ply, on Modal or Colab | `image.person` → `splat` | gaussian-splat-rendering |

## Edges (when to go where)

- `multiview-ai-texture-projection`: requires → `xatlas-uv-unwrap` (the mesh has no UV layout; a mesh texture output needs UVs first); alternative → `material-maker` (you want tileable procedural PBR instead of a unique painted texture); alternative → `splat-real-human` (you want a photoreal person splat from one photo instead of a splat painted from mesh views); next → `meshoptimizer` (the textured GLB is ready and needs simplification, LODs or gltfpack); next → `gltf-transform-pipeline` (the textured GLB needs texture resizing, KTX2/WebP or validation); next → `gaussian-splat-rendering` (you chose splat output and show it on the web with three.js)
- `xatlas-uv-unwrap`: next → `multiview-ai-texture-projection` (you want a unique painted texture projected into the new UVs); next → `material-maker` (you want to paint PBR channels onto the unwrapped mesh)
- `material-maker`: alternative → `multiview-ai-texture-projection` (each asset needs a unique painted texture from AI views); alternative → `fastnoise2` (textures must be generated at runtime in the game, not authored offline)
- `meshoptimizer`: alternative → `gltf-transform-pipeline` (you need Draco, scripted repeatable steps, or a validation gate); next → `gltf-transform-pipeline` (validate the gltfpack output before any engine import); next → `godot-asset-import` (target is Godot; pack with -noq and no -c (Godot can't read Meshopt or quantized glTF)); next → `unity-gltfast-import` (target is Unity; install glTFast's Meshopt and KTX packages for compressed files); next → `the-forge` (a custom C++ engine on The Forge renders the optimized meshes)
- `gltf-transform-pipeline`: alternative → `meshoptimizer` (you want maximum compression in one native step with the fewest dependencies (gltfpack)); next → `xatlas-uv-unwrap` (after welding the mesh still lacks usable UVs (or run gltf-transform unwrap)); next → `godot-asset-import` (the GLB validates; for Godot use optimize --compress false); next → `unity-gltfast-import` (the GLB validates and goes into Unity); next → `gaussian-splat-rendering` (validated meshes share a three.js scene with splats); next → `ozz-animation` (a validated skinned glTF feeds a custom C++ engine via gltf2ozz)
- `godot-asset-import`: alternative → `unity-gltfast-import` (the project is Unity, not Godot); alternative → `terrain3d` (the ground is a large heightmap terrain, not a modelled mesh); alternative → `godot-voxel-tools` (players must edit the volume (dig, build, destroy)); next → `effekseer` (the imported scene needs authored VFX (EffekseerForGodot4; not Godot 4.0))
- `unity-gltfast-import`: alternative → `godot-asset-import` (the project is Godot, not Unity); next → `effekseer` (the imported scene needs authored VFX through the Effekseer Unity plugin)
- `jolt-physics`: next → `recast-navigation` (bodies exist and a custom engine needs a navmesh from walkable collision geometry)
- `fastnoise2`: next → `terrain3d` (the noise becomes a heightmap you import into Terrain3D); next → `godot-voxel-tools` (the noise drives voxel SDF volumes (the module edition includes FastNoise2)); alternative → `material-maker` (you want authored, tileable PBR materials rather than runtime noise)
- `terrain3d`: alternative → `godot-voxel-tools` (you need caves, overhangs, or ground players can dig or destroy); alternative → `godot-asset-import` (the level is small and hand-modelled; a mesh with a trimesh collider is simpler)
- `godot-voxel-tools`: alternative → `terrain3d` (terrain is a heightmap with no overhangs or player edits; faster and simpler); alternative → `godot-asset-import` (caves players can't edit; model them and ship meshes with static colliders)
- `the-forge`: next → `effekseer` (the custom renderer needs authored VFX via the Effekseer C++ runtime)
- `splat-real-human`: next → `gaussian-splat-rendering` (the person splat is cleaned up and shown in a three.js scene); alternative → `multiview-ai-texture-projection` (you need a stylised or cartoon character splat from a mesh instead of a photoreal person)

## Artifact contracts

| Artifact | Meaning | Produced by | Consumed by |
| --- | --- | --- | --- |
| `mesh.raw` | Untextured or uncleaned GLB/OBJ mesh, often AI-generated | – | xatlas-uv-unwrap, meshoptimizer, gltf-transform-pipeline |
| `mesh.clean` | Welded mesh with degenerates removed | gltf-transform-pipeline | xatlas-uv-unwrap |
| `mesh.uv` | Mesh with a clean, non-overlapping UV0 | xatlas-uv-unwrap | multiview-ai-texture-projection, material-maker |
| `mesh.textured` | Textured GLB with a baked UV texture | multiview-ai-texture-projection | meshoptimizer, gltf-transform-pipeline |
| `material.pbr` | PBR texture maps plus an engine material file such as .tres or .mat | material-maker | – |
| `splat` | Gaussian splat file in PLY, SPZ, SPLAT, KSPLAT or SOG | multiview-ai-texture-projection, splat-real-human | meshoptimizer, gltf-transform-pipeline, gaussian-splat-rendering |
| `glb.optimized` | Simplified or compressed glTF/GLB | meshoptimizer | gltf-transform-pipeline, godot-asset-import, unity-gltfast-import, the-forge |
| `glb.packed` | glTF/GLB written by a pack or export step (texture resizing, KTX2/WebP, Draco) before optimization | gltf-transform-pipeline | gltf-transform-pipeline |
| `glb.validated` | glTF/GLB that passes the Khronos validator | gltf-transform-pipeline | godot-asset-import, unity-gltfast-import, ozz-animation, gaussian-splat-rendering |
| `scene.engine` | Model imported into a Godot or Unity scene | godot-asset-import, unity-gltfast-import | effekseer |
| `mesh.collision` | Collision geometry such as convex proxies or static trimesh | godot-asset-import | jolt-physics, recast-navigation |
| `physics.shapes` | Physics bodies and shapes in a running simulation | jolt-physics | recast-navigation |
| `navmesh` | Navigation mesh plus path queries | recast-navigation, terrain3d | – |
| `noise.field` | Noise output such as a heightmap, SDF volume or mask | fastnoise2 | terrain3d, godot-voxel-tools |
| `terrain.heightmap` | Heightmap terrain with collision and navmesh | terrain3d | – |
| `terrain.voxel` | Editable voxel terrain | godot-voxel-tools | – |
| `anim.runtime` | Runtime skeleton and clip data in .ozz files | ozz-animation | – |
| `renderer.app` | Custom-engine renderer app | the-forge | effekseer |
| `vfx.effect` | Authored .efkefc effect played at runtime | effekseer | – |
| `music.adaptive` | Adaptive music score with intensity layers | walzer-adaptive-music | – |
| `web.scene` | three.js scene with splats and meshes | gaussian-splat-rendering | – |
| `image.person` | One full-body photo or generated image of a person on a plain backdrop | – | splat-real-human |

## Worked examples

Each goes from the user's sentence to the first action to the finished output.

- [AI-generated GLB into Godot with colliders and a navmesh](examples/01-ai-glb-to-godot.md): skills `gltf-transform-pipeline`, `multiview-ai-texture-projection`, `xatlas-uv-unwrap`, `gltf-transform-pipeline`, `godot-asset-import` (order and alternatives in the file)
- [Unity: load a GLB from a URL at runtime](examples/02-unity-runtime-glb-from-url.md): skills `gltf-transform-pipeline`, `unity-gltfast-import` (order and alternatives in the file)
- [three.js: a captured Gaussian splat next to regular meshes](examples/03-threejs-web-splat.md): skills `gltf-transform-pipeline`, `gaussian-splat-rendering` (order and alternatives in the file)
- [Custom C++ engine: renderer, meshes, physics, navigation and animation](examples/04-custom-cpp-engine-stack.md): skills `the-forge`, `meshoptimizer`, `jolt-physics`, `recast-navigation`, `gltf-transform-pipeline`, `ozz-animation` (order and alternatives in the file)
- [Godot: destructible voxel terrain players can dig](examples/05-godot-voxel-destructible.md): skills `godot-voxel-tools`, `fastnoise2` (order and alternatives in the file)
- [Web game: music that builds up with the action](examples/06-web-adaptive-music.md): skills `walzer-adaptive-music` (order and alternatives in the file)
- [Unity: authored spell VFX with Effekseer](examples/07-unity-effekseer-vfx.md): skills `effekseer` (order and alternatives in the file)
- [Godot 4.4+ physics: no skill needed](examples/08-godot-physics-no-skill.md): no skill: engine built-in (negative example)
- [Godot open world: noise heightmap into Terrain3D](examples/09-godot-noise-heightmap-terrain.md): skills `fastnoise2`, `terrain3d` (order and alternatives in the file)
- [Tileable PBR material library for Godot and Unity, exported in CI](examples/10-material-library-ci.md): skills `material-maker` (order and alternatives in the file)
- [One photo of a person to a Gaussian splat, viewed on the web](examples/11-photo-to-person-splat.md): skills `splat-real-human`, `gaussian-splat-rendering` (order and alternatives in the file)

## Edge types

- `requires`: run the target before this skill; its output is an input here (before)
- `next`: run the target after this skill; an output here is an input there (after)
- `alternative`: use the target instead of this skill in the stated case (symmetric)
- `conflicts`: don't combine with the target in the stated case (symmetric)
- `engine-builtin`: the named engine already covers this; target is engine:<name>
