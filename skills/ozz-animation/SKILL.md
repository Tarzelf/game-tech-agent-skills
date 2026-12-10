---
name: ozz-animation
description: Use when a custom C++ engine or server needs runtime skeletal animation (sample, blend, additive, IK, root motion, skinning) plus an offline gltf2ozz or fbx2ozz step that turns glTF/FBX skeletons and clips into .ozz files, including skeleton.num_joints() != animation.num_tracks() mismatches. Not for Godot, Unity or Unreal (use the engine built-in animation system) or for an animation state-machine editor.
---

# ozz-animation

Open-source C++ 3D skeletal animation library and toolset. It's a low-level, renderer- and engine-agnostic runtime (data-oriented, SIMD, SoA) plus a toolchain that converts DCC formats (glTF, FBX, Collada, OBJ, 3DS, DXF) into ozz runtime structures.

| | |
| --- | --- |
| Upstream | https://github.com/guillaumeblanc/ozz-animation |
| Docs | https://guillaumeblanc.github.io/ozz-animation/ |
| License | MIT |
| Latest release | 0.17.0 (2026-08-01) |
| Runtime deps | C++17 and the C/C++ standard libraries only (`ozz_base`, `ozz_animation`, `ozz_geometry`) |
| Tested on | WebAssembly, Linux, macOS, Windows; x86, x86-64, ARM |
| Tool deps | glfw, tinygltf, FBX SDK (FBX only), jsoncpp, gtest. Not needed at runtime |

## When to use

- Your own engine (or a server) needs fast skeletal playback and blending without adopting a full engine.
- You want a deterministic offline import step (`gltf2ozz` / `fbx2ozz`) in your asset build.

## When not to use

- Godot / Unity / Unreal: use the engine's animation system (AnimationTree, Mecanim, AnimBP).
- You need a state machine or animation graph: ozz gives you jobs (sample, blend, IK), not a graph editor. Build the graph yourself.
- Morph-target or facial animation: not covered by the feature list here; check upstream before relying on it.

## Install and build

```bash
git clone --depth 1 --branch 0.17.0 https://github.com/guillaumeblanc/ozz-animation.git
cmake -S ozz-animation -B build -Dozz_build_fbx=OFF -Dozz_build_samples=OFF -Dozz_build_tests=OFF
cmake --build build --config Release
```

Options in root `CMakeLists.txt`: `ozz_build_tools` (ON), `ozz_build_fbx` (ON, needs Autodesk FBX SDK, auto-detected), `ozz_build_gltf` (ON), `ozz_build_samples` (ON), `ozz_build_howtos` (ON), `ozz_build_tests` (ON in CMakeLists; the website says tests are off by default, so set it explicitly), `ozz_build_simd_ref` (OFF), `ozz_build_postfix` (ON), `ozz_build_msvc_rt_dll` (OFF), `BUILD_SHARED_LIBS` (OFF).

Libraries: `ozz_base` (required), `ozz_animation`, `ozz_geometry` (skinning), `ozz_animation_offline`, `ozz_animation_tools`, `ozz_animation_fbx`, `ozz_options`. Tools: `gltf2ozz`, `fbx2ozz`.

The recommended integration is as a CMake sub-project:

```cmake
set(ozz_build_samples OFF CACHE BOOL "" FORCE)
set(ozz_build_tests OFF CACHE BOOL "" FORCE)
set(ozz_build_fbx OFF CACHE BOOL "" FORCE)
add_subdirectory(third_party/ozz-animation)
target_link_libraries(my_game PRIVATE ozz_animation ozz_base)
```

Prebuilt binaries: the docs say release packages exist, but the 0.17.0 GitHub release had no attached assets when checked. Plan to build from source.

## Offline: convert glTF to ozz (from the Toolset doc)

```bash
gltf2ozz --file="character.glb"
# default: writes skeleton.ozz and one <clip_name>.ozz per animation

gltf2ozz --file="character.glb" --config_file="ozz_config.json"
```

```json
{
  "skeleton":   { "filename": "skeleton.ozz", "enable": true },
  "animations": [ { "clip": "*", "filename": "*.ozz" } ]
}
```

Set `skeleton.enable` to false to reuse an existing `skeleton.ozz` while importing animations from another file. Other flags: `--endian=native|little|big`, `--log_level=silent|standard|verbose`. 0.16.0 brought breaking changes to the `*2ozz` JSON config format.

## Runtime: load, sample, convert to model space

Adapted from `howtos/load_from_file.cc` and `samples/playback/sample_playback.cc`:

```cpp
#include "ozz/animation/runtime/skeleton.h"
#include "ozz/animation/runtime/animation.h"
#include "ozz/animation/runtime/sampling_job.h"
#include "ozz/animation/runtime/local_to_model_job.h"
#include "ozz/base/io/archive.h"
#include "ozz/base/io/stream.h"
#include "ozz/base/maths/soa_transform.h"

template <class T> bool Load(const char* path, T* out) {
  ozz::io::File file(path, "rb");
  if (!file.opened()) return false;
  ozz::io::IArchive archive(&file);
  if (!archive.TestTag<T>()) return false;   // wrong object type in file
  archive >> *out;
  return true;
}

ozz::animation::Skeleton skeleton;
ozz::animation::Animation animation;
ozz::animation::SamplingJob::Context context;
ozz::vector<ozz::math::SoaTransform> locals;
ozz::vector<ozz::math::Float4x4> models;

bool Init() {
  if (!Load("skeleton.ozz", &skeleton) || !Load("walk.ozz", &animation)) return false;
  if (skeleton.num_joints() != animation.num_tracks()) return false;
  locals.resize(skeleton.num_soa_joints());  // SoA: 4 joints per element
  models.resize(skeleton.num_joints());
  context.Resize(skeleton.num_joints());
  return true;
}

bool Update(float time_ratio /* 0..1 over animation.duration() */) {
  ozz::animation::SamplingJob sampling;
  sampling.animation = &animation;
  sampling.context = &context;
  sampling.ratio = time_ratio;
  sampling.output = ozz::make_span(locals);
  if (!sampling.Run()) return false;

  ozz::animation::LocalToModelJob ltm;
  ltm.skeleton = &skeleton;
  ltm.input = ozz::make_span(locals);
  ltm.output = ozz::make_span(models);
  return ltm.Run();   // models[i] = joint i model-space matrix
}
```

### Blending two clips (from `samples/blend/sample_blend.cc`)

```cpp
ozz::animation::BlendingJob::Layer layers[2];
layers[0].transform = ozz::make_span(locals_walk); layers[0].weight = 1.f - w;
layers[1].transform = ozz::make_span(locals_run);  layers[1].weight = w;
ozz::animation::BlendingJob blend;
blend.threshold = ozz::animation::BlendingJob().threshold;  // default
blend.layers = layers;
blend.rest_pose = skeleton.joint_rest_poses();
blend.output = ozz::make_span(locals);
blend.Run();
```

Use one `SamplingJob::Context` per sampled animation.

## Key concepts and API names

- Runtime data: `Skeleton`, `Animation`, user-channel tracks.
- Jobs (stateless, check `Run()`'s return): `SamplingJob`, `BlendingJob` (normal + additive layers, per-joint weights for partial blending), `LocalToModelJob`, `IKTwoBoneJob`, `IKAimJob`, `MotionBlendingJob` (0.16+), `SkinningJob` (`ozz_geometry`).
- Offline: `RawSkeleton`, `RawAnimation`, `SkeletonBuilder`, `AnimationBuilder`, `AnimationOptimizer` (keyframe reduction), `MotionExtractor` (root motion, 0.16+; the changelog calls it MotionExtraction).
- Math: SoA (`SoaTransform`), `Float4x4`; spans via `ozz::make_span`.

## Performance tips

- Keep data SoA and sample into `num_soa_joints()` buffers; avoid converting to AoS per joint.
- Use `AnimationOptimizer` offline to reduce keyframes; tune tolerances on the importer config.
- Jobs are independent and re-entrant: run characters in parallel (see the `multithread` sample).
- Use partial blending (per-joint weights) instead of sampling full-body clips you only need for upper body.
- Skip `LocalToModelJob` for characters that are off-screen (LOD).

## Common pitfalls

- `skeleton.num_joints() != animation.num_tracks()`: the animation was imported against a different skeleton. Re-import with that skeleton (`skeleton.enable=false` + its filename).
- `SamplingJob.ratio` is normalized [0,1], not seconds. Divide by `animation.duration()`.
- Locals are sized by `num_soa_joints()`; models by `num_joints()`.
- Forgetting `context.Resize(num_joints)`. Contexts are per-animation.
- FBX tools silently not built: FBX SDK not found. glTF tools don't need it.
- Binary `.ozz` files are versioned. Re-run the importer after upgrading ozz.

## Verification

1. Build with `-Dozz_build_tests=ON` and run `ctest --build-config Release`.
2. `gltf2ozz --file=model.glb --log_level=verbose` lists the skeleton joints and clips, then writes the `.ozz` files.
3. Run `Init()`; each `Load` returns true and joint/track counts match.
4. Sample at ratio 0 and 0.5; at least some `models[]` matrices differ.
5. Draw joints as lines (as the samples' `DrawPosture` does) and compare against the DCC tool.

## Sources

- README: https://github.com/guillaumeblanc/ozz-animation
- Build doc: https://guillaumeblanc.github.io/ozz-animation/documentation/build/
- Toolset doc: https://guillaumeblanc.github.io/ozz-animation/documentation/toolset/
- Playback sample: https://github.com/guillaumeblanc/ozz-animation/blob/master/samples/playback/sample_playback.cc
- Blend sample: https://github.com/guillaumeblanc/ozz-animation/blob/master/samples/blend/sample_blend.cc
- Load howto: https://github.com/guillaumeblanc/ozz-animation/blob/master/howtos/load_from_file.cc
- Changelog: https://github.com/guillaumeblanc/ozz-animation/blob/master/CHANGES.md

## Example calls

<!-- BEGIN GENERATED: calls -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

- "Convert character.glb clips for my C++ engine" → gltf2ozz --file="character.glb" writes skeleton.ozz plus one .ozz per clip.
- "Clips fail to sample: skeleton.num_joints() != animation.num_tracks()" → re-import the clip against the same skeleton.

Worked examples: [Custom C++ engine: renderer, meshes, physics, navigation and animation](../../examples/04-custom-cpp-engine-stack.md)
<!-- END GENERATED: calls -->

## Related skills

<!-- BEGIN GENERATED: related -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

**Takes:**

- `glb.validated`: glTF/GLB that passes the Khronos validator

**Produces:**

- `anim.runtime`: Runtime skeleton and clip data in .ozz files

**Where to go next, and when:**

- **Comes from** [gltf-transform-pipeline](../gltf-transform-pipeline/SKILL.md): a validated skinned glTF feeds a custom C++ engine via gltf2ozz.
- **Built into Godot:** Godot has AnimationTree; use the engine's animation system.
- **Built into Unity:** Unity has Mecanim; use the engine's animation system.
- **Built into Unreal:** Unreal has Animation Blueprints; use the engine's animation system.
- **Routed from** [game-tech-router](../game-tech-router/SKILL.md): load it first when you are unsure which skill applies.
<!-- END GENERATED: related -->
