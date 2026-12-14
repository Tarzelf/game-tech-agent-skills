<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

# Agent guide: using these skills robustly

The long form of the protocol in [`AGENTS.md`](../AGENTS.md). Both are generated from [`graph.yaml`](../graph.yaml), so they can't disagree. Routing decisions: [routing.md](routing.md).

## 1. Pre-flight

1. Name the engine and its version (Godot 4.x, Unity 6, Unreal, web/three.js, custom C/C++). Skills note version differences, for example Godot 4.7 and Meshopt.
2. Load [`game-tech-router`](../skills/game-tech-router/SKILL.md) first.
3. Check the built-in table. If the engine already does the job, use it and load no skill.
4. Before calling a skill, check that its input artifacts exist. If one is missing, run the skill that produces it first (`requires` edge or the artifact lookup).

## 2. Chaining

- Follow a skill's `next` edges only when their `when` matches the output you have.
- Keep a chain to 3 skills. If it needs more, split the request.
- Never call both skills joined by a `conflicts` edge. There are no `conflicts` edges in this pack today.
- Hand off exactly the artifact the next skill reads, in a format it can read.

## 3. Failure recovery

### General

| What happened | Do this |
| --- | --- |
| A tool returns an error | Find the error string in the table below. Apply its fix. Don't retry the same command unchanged. |
| A required input is missing | Go back one step: run the skill that produces it, then continue. |
| The output is the wrong artifact type | Stop the chain. Check the skill's outputs in the table and pick the skill whose output is what the next step needs. |
| A Not-for hit, before or mid-chain | Switch to the skill in the `(use …)` clause. If it says engine built-in, stop and use the engine. |
| Nothing matches | Say no skill applies and answer from the engine's own docs. |

### Per skill

| Skill | Error or symptom (from the skill) | What it means | Next step | Skill fallback |
| --- | --- | --- | --- | --- |
| `multiview-ai-texture-projection` | ghosting and double edges when projected | Views drifted in pose or camera; always run the alignment check | fix with this skill's own steps | `material-maker`: you want tileable procedural PBR instead of a unique painted texture |
| `multiview-ai-texture-projection` | Too few views leave gaps | Especially in concave or occluded areas | fix with this skill's own steps | `material-maker`: you want tileable procedural PBR instead of a unique painted texture |
| `xatlas-uv-unwrap` | Output UVs are in texel units, not 0–1 | Divide by atlas width and height | fix with this skill's own steps | engine built-in (godot): only lightmap UVs needed; Godot generates UV2 at import (it uses xatlas) |
| `xatlas-uv-unwrap` | Non-manifold or degenerate input | Common in AI meshes; clean or weld first | `gltf-transform-pipeline` | engine built-in (godot): only lightmap UVs needed; Godot generates UV2 at import (it uses xatlas) |
| `material-maker` | `--target` strings include the engine prefix | Use Unity/URP, not URP, and check the printed Using target line | fix with this skill's own steps | `multiview-ai-texture-projection`: each asset needs a unique painted texture from AI views |
| `material-maker` | Unreal 5 export fails until the Python additional path is configured | Configure the Python additional path | fix with this skill's own steps | `multiview-ai-texture-projection`: each asset needs a unique painted texture from AI views |
| `material-maker` | Painting requires a mesh with clean, non-overlapping UVs | Unwrap first | `xatlas-uv-unwrap` | `multiview-ai-texture-projection`: each asset needs a unique painted texture from AI views |
| `meshoptimizer` | `meshopt_simplify` may not reach the target count | Topology and the error limit stop it; use FLT_MAX error or simplifySloppy if you must hit a budget | fix with this skill's own steps | engine built-in (unreal): Unreal Nanite already handles LOD and compression for imported meshes, so gains are smaller |
| `meshoptimizer` | gltfpack output uses `KHR_mesh_quantization` by default | Loaders without it need -noq | `gltf-transform-pipeline` | engine built-in (unreal): Unreal Nanite already handles LOD and compression for imported meshes, so gains are smaller |
| `gltf-transform-pipeline` | The validator npm package is still a `2.0.0-dev` prerelease | Pin its version in CI | fix with this skill's own steps | `meshoptimizer`: you want maximum compression in one native step with the fewest dependencies (gltfpack) |
| `gltf-transform-pipeline` | `unwrap` won't replace existing UVs | Pass --overwrite if you want to replace them | `xatlas-uv-unwrap` | `meshoptimizer`: you want maximum compression in one native step with the fewest dependencies (gltfpack) |
| `godot-asset-import` | required extension '…' is not supported | The file requires Meshopt, Draco or quantization; re-export without it | `gltf-transform-pipeline` | `unity-gltfast-import`: the project is Unity, not Godot |
| `godot-asset-import` | CI without `--headless` on a GPU-less runner fails to start | Add --headless | fix with this skill's own steps | `unity-gltfast-import`: the project is Unity, not Godot |
| `unity-gltfast-import` | render wrong or pink | Shader variants missing from the build; save a ShaderVariantCollection and add it to Preloaded Shaders | fix with this skill's own steps | `godot-asset-import`: the project is Godot, not Unity |
| `unity-gltfast-import` | Multiple scripted importers | Two packages claim the default .glb importer; demote one or define GLTFAST_FORCE_DEFAULT_IMPORTER_OFF | fix with this skill's own steps | `godot-asset-import`: the project is Godot, not Unity |
| `jolt-physics` | libJolt.a: error adding symbols: file format not recognized | LTO mismatch; enable IPO on your own target too, or turn INTERPROCEDURAL_OPTIMIZATION off | fix with this skill's own steps | engine built-in (godot): Godot 4.4+ ships Jolt; pick it in Project Settings > Physics > 3D > Physics Engine |
| `jolt-physics` | Ghost collisions on triangle edges | Tune mActiveEdgeCosThresholdAngle or enable mEnhancedInternalEdgeRemoval | fix with this skill's own steps | engine built-in (godot): Godot 4.4+ ships Jolt; pick it in Project Settings > Physics > 3D > Physics Engine |
| `recast-navigation` | empty navmesh or one on ceilings | Wrong winding or up-axis; convert to Y-up and clockwise first | fix with this skill's own steps | engine built-in (godot): Godot navigation is built on Recast; use NavigationRegion3D and NavigationAgent3D |
| `recast-navigation` | unflagged polys are never walkable | Poly flags left at 0; set flags after rcBuildPolyMesh | fix with this skill's own steps | engine built-in (godot): Godot navigation is built on Recast; use NavigationRegion3D and NavigationAgent3D |
| `fastnoise2` | LNK2001 ... SmartNodeManager::DecReference | Linking the static lib manually without FASTNOISE_STATIC_LIB | fix with this skill's own steps | engine built-in (godot): a few samples per frame; Godot's built-in FastNoiseLite is enough |
| `fastnoise2` | an unset source crashes with a null access | Generate from the root node and set every source before generating | fix with this skill's own steps | engine built-in (godot): a few samples per frame; Godot's built-in FastNoiseLite is enough |
| `terrain3d` | Unable to load addon script from path | Source code instead of a binary release, or files not at res://addons/terrain_3d/ | fix with this skill's own steps | `godot-voxel-tools`: you need caves, overhangs, or ground players can dig or destroy |
| `terrain3d` | Exported game crashes on start | Ship both libterrain debug and release libraries next to the executable | fix with this skill's own steps | `godot-voxel-tools`: you need caves, overhangs, or ground players can dig or destroy |
| `godot-voxel-tools` | Nothing generates in game | There is no VoxelViewer under the camera | fix with this skill's own steps | `terrain3d`: terrain is a heightmap with no overhangs or player edits; faster and simpler |
| `godot-voxel-tools` | Edits outside loaded areas fail silently or error | Check VoxelTool.is_area_editable() | fix with this skill's own steps | `terrain3d`: terrain is a heightmap with no overhangs or player edits; faster and simpler |
| `ozz-animation` | skeleton.num_joints() != animation.num_tracks() | The animation was imported against a different skeleton; re-import with that skeleton | fix with this skill's own steps | engine built-in (godot): Godot has AnimationTree; use the engine's animation system |
| `ozz-animation` | FBX tools silently not built | FBX SDK not found; glTF tools don't need it | fix with this skill's own steps | engine built-in (godot): Godot has AnimationTree; use the engine's animation system |
| `effekseer` | Using `master` in production | Upstream says master is the development branch; use a release or a version branch | fix with this skill's own steps | engine built-in (godot): simple dust or sparks; Godot's GPUParticles3D is enough |
| `effekseer` | Missing textures/models in Godot | Only the .efkefc was copied; copy the whole effect folder, then re-import | fix with this skill's own steps | engine built-in (godot): simple dust or sparks; Godot's GPUParticles3D is enough |
| `effekseer` | Effect too small in Godot | Node scale may not magnify every effect; change Scale on the .efkefc Import tab and reimport | fix with this skill's own steps | engine built-in (godot): simple dust or sparks; Godot's GPUParticles3D is enough |
| `walzer-adaptive-music` | throws EvaluationError with line/column | Song code failed to evaluate; fix the reported line | fix with this skill's own steps | engine built-in (godot): you have licensed, mastered tracks; stream them with Godot's own audio system |
| `walzer-adaptive-music` | Audio won't start without a user gesture | Browser autoplay policy; start playback from a click | fix with this skill's own steps | engine built-in (godot): you have licensed, mastered tracks; stream them with Godot's own audio system |
| `the-forge` | examples fail to find art assets and shaders don't compile | PRE_BUILD was skipped | fix with this skill's own steps | `godot-asset-import` |
| `the-forge` | Cloning GitHub `master` and expecting 1.64 | 1.64+ lives on Codeberg | fix with this skill's own steps | `godot-asset-import` |
| `gaussian-splat-rendering` | striping far from the origin | Default 16-byte PackedSplats stores centers as float16; use extSplats or pagedExtSplats | fix with this skill's own steps | engine built-in (godot): native engine; use an engine splat plugin or check KHR_gaussian_splatting support |
| `gaussian-splat-rendering` | ordering artifacts | Splats are transparent and sorted; mixing many transparent meshes can give ordering artifacts | fix with this skill's own steps | engine built-in (godot): native engine; use an engine splat plugin or check KHR_gaussian_splatting support |
| `splat-real-human` | CUDA out of memory | The orbit stage needs more than 48 GB of VRAM; use an 80 GB A100 | fix with this skill's own steps | hand back to the human |
| `splat-real-human` | No image backend: set AI_GATEWAY_API_KEY or FAL_KEY | A prompt was given without an image key; pass --front my_photo.png instead | fix with this skill's own steps | hand back to the human |

## 4. Stop rules: hand back to the human

- **License:** a library, asset or sound pack has unclear or mixed licensing.
- **Paid asset:** the step needs a paid model, asset or service.
- **Destructive file ops:** overwriting or deleting project files, scenes or sources the user did not name.

## 5. Self-check after each call

- Confirm the output exists and is the artifact type the next skill expects (see artifact contracts in [`AGENTS.md`](../AGENTS.md)).
- Run the skill's own verification step. For glTF, `gltf-transform validate` after each tool that writes it.
- If the check fails, go to failure recovery. Don't pass a bad artifact on.

## 6. Don't invent, and cite

- Copy commands from the skill. Don't invent flags, versions, APIs or URLs.
- Keep any **unverified** or **reconstructed** label the skill has.
- Cite the skill by name and path for each step.

## 7. Worked examples

Each goes from the user's sentence to the first action to the finished output. Example 08 is negative.

- [AI-generated GLB into Godot with colliders and a navmesh](../examples/01-ai-glb-to-godot.md)
- [Unity: load a GLB from a URL at runtime](../examples/02-unity-runtime-glb-from-url.md)
- [three.js: a captured Gaussian splat next to regular meshes](../examples/03-threejs-web-splat.md)
- [Custom C++ engine: renderer, meshes, physics, navigation and animation](../examples/04-custom-cpp-engine-stack.md)
- [Godot: destructible voxel terrain players can dig](../examples/05-godot-voxel-destructible.md)
- [Web game: music that builds up with the action](../examples/06-web-adaptive-music.md)
- [Unity: authored spell VFX with Effekseer](../examples/07-unity-effekseer-vfx.md)
- [Godot 4.4+ physics: no skill needed](../examples/08-godot-physics-no-skill.md) (negative: no skill, engine built-in)
- [Godot open world: noise heightmap into Terrain3D](../examples/09-godot-noise-heightmap-terrain.md)
- [Tileable PBR material library for Godot and Unity, exported in CI](../examples/10-material-library-ci.md)
- [One photo of a person to a Gaussian splat, viewed on the web](../examples/11-photo-to-person-splat.md)
