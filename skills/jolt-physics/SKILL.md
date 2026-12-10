---
name: jolt-physics
description: Use when a custom C++ (or bound-language) engine, server or tool needs rigid bodies, collision queries, character controllers, vehicles, ragdolls, soft bodies or deterministic lockstep physics via the Jolt Physics library (CMake, v5.7.0), including LTO link errors and layer setup. Not for Godot 4.4+, Unity or Unreal projects (use the engine built-in physics, and Godot 4.4+ already ships Jolt) or 2D games.
---

# Jolt Physics

Multi-core friendly rigid body physics and collision detection library for games and VR. Used by Horizon Forbidden West and Death Stranding 2 (per the upstream README).

| | |
| --- | --- |
| Upstream | https://github.com/jrouwe/JoltPhysics |
| License | MIT (HelloWorld example is CC0-1.0) |
| Latest release | v5.7.0 (2026-11-14) |
| Language | C++17, no RTTI, no exceptions, STL-only dependency |
| Compilers | Visual Studio 2022+, Clang 16+, GCC 12+ |
| Platforms | Windows x86/x64/ARM64, Linux (x86/x64/ARM32/ARM64/RISC-V64/LoongArch64/PowerPC64LE), FreeBSD, Android, macOS, iOS, MSYS2 MinGW64, WebAssembly via [JoltPhysics.js](https://github.com/jrouwe/JoltPhysics.js) |
| CPU | SSE2 minimum on x86/x64 (SSE4.1/4.2/AVX/AVX2/AVX512 optional); NEON on ARM64 |

## When to use

- Custom C++ engine or tool that needs a production-grade, multithreaded, deterministic physics engine.
- Background loading/unloading of physics content, or collision queries running in parallel with the simulation.
- Lockstep / rollback networking (the simulation is deterministic; read the upstream "Deterministic Simulation" section for limits).
- Godot: Godot ships a Jolt integration (listed under "Integrations in other engines" upstream). Prefer Godot's built-in option over linking Jolt yourself.
- Other languages: bindings exist for C, C#, Java/Kotlin, JavaScript, Rust, Python, Zig and more (see the README "Bindings" list).

## When not to use

- Unity / Unreal projects that are fine with the engine's built-in physics (PhysX / Chaos). Unreal Jolt plugins exist but are third-party.
- 2D games: use Box2D or the engine's 2D physics.
- Scientific or engineering accuracy: upstream says it approximates real-world behavior and is meant for games/VR.

## Install and build

### Option A: CMake FetchContent (recommended, from the official JoltPhysicsHelloWorld repo)

```cmake
cmake_minimum_required(VERSION 3.20 FATAL_ERROR)
project(MyGame CXX)
include(FetchContent)

# Options must be set before FetchContent_MakeAvailable
set(DOUBLE_PRECISION OFF)
set(CROSS_PLATFORM_DETERMINISTIC OFF)
set(INTERPROCEDURAL_OPTIMIZATION ON)
set(CPP_RTTI_ENABLED OFF)
set(CPP_EXCEPTIONS_ENABLED OFF)
set(OBJECT_LAYER_BITS 16)

FetchContent_Declare(
  JoltPhysics
  GIT_REPOSITORY "https://github.com/jrouwe/JoltPhysics"
  GIT_TAG "v5.7.0"
  SOURCE_SUBDIR "Build"
)
FetchContent_MakeAvailable(JoltPhysics)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

add_executable(MyGame src/main.cpp)
target_include_directories(MyGame PUBLIC ${JoltPhysics_SOURCE_DIR}/..)
target_link_libraries(MyGame Jolt)
```

Source: https://github.com/jrouwe/JoltPhysicsHelloWorld/blob/main/Build/CMakeLists.txt. That file also mirrors Jolt's compiler flags (e.g. `-fno-rtti`, `-fno-exceptions`, `-ffp-contract`) for your target; copy that block if you hit ABI or flag mismatches.

### Option B: build the repo directly (Linux)

```bash
git clone --depth 1 --branch v5.7.0 https://github.com/jrouwe/JoltPhysics
cd JoltPhysics/Build
./cmake_linux_clang_gcc.sh          # generates Linux_Debug by default
cd Linux_Debug && make -j$(nproc) && ./UnitTests
```

Samples / JoltViewer / ComputeSystem need the full Vulkan SDK (for `dxc`). Windows uses `cmake_vs2026_cl.bat` (or the vs2022 variants), macOS `cmake_xcode_macos.sh`, iOS `cmake_xcode_ios.sh`, MinGW `cmake_windows_mingw.sh`, Emscripten `cmake_linux_emscripten.sh` (all in `Build/`).

### Useful CMake options (from `Build/CMakeLists.txt`)

| Option | Default | Meaning |
| --- | --- | --- |
| `DOUBLE_PRECISION` | OFF | Positions as doubles for big worlds (`JPH_DOUBLE_PRECISION`) |
| `CROSS_PLATFORM_DETERMINISTIC` | OFF | Attempt cross-platform determinism (ignores FMADD) |
| `USE_ASSERTS` | OFF | Enable asserts |
| `JPH_BUILD_SHARED_LIBS` | `BUILD_SHARED_LIBS` | Build as shared library |
| `OBJECT_LAYER_BITS` | 16 | Size of `ObjectLayer` |
| `USE_AVX2`, `USE_AVX512`, `USE_SSE4_1`... | ON (AVX512 OFF) | CPU instruction sets |
| `DEBUG_RENDERER_IN_DEBUG_AND_RELEASE` | ON | Compile `JPH_DEBUG_RENDERER` |
| `PROFILER_IN_DEBUG_AND_RELEASE` | ON | Compile the internal profiler |
| `ENABLE_OBJECT_STREAM` | ON | ObjectStream serialization |
| `INTERPROCEDURAL_OPTIMIZATION` | ON | LTO; your target must enable it too |

Build types: Debug, Release (profiling + debug draw), Distribution (shippable, no debug support), plus ASAN/UBSAN/TSAN/Coverage variants on Clang.

## Minimal integration (adapted from `HelloWorld/HelloWorld.cpp`, CC0)

```cpp
#include <Jolt/Jolt.h>                    // ALWAYS first
#include <Jolt/RegisterTypes.h>
#include <Jolt/Core/Factory.h>
#include <Jolt/Core/TempAllocator.h>
#include <Jolt/Core/JobSystemThreadPool.h>
#include <Jolt/Physics/PhysicsSettings.h>
#include <Jolt/Physics/PhysicsSystem.h>
#include <Jolt/Physics/Collision/Shape/BoxShape.h>
#include <Jolt/Physics/Collision/Shape/SphereShape.h>
#include <Jolt/Physics/Body/BodyCreationSettings.h>
#include <thread>
using namespace JPH;
using namespace JPH::literals;

// You must also implement three filter classes exactly as in HelloWorld.cpp:
//   BPLayerInterfaceImpl (BroadPhaseLayerInterface)
//   ObjectVsBroadPhaseLayerFilterImpl (ObjectVsBroadPhaseLayerFilter)
//   ObjectLayerPairFilterImpl (ObjectLayerPairFilter)
// with object layers Layers::NON_MOVING = 0, Layers::MOVING = 1.

int main()
{
    RegisterDefaultAllocator();
    Factory::sInstance = new Factory();
    RegisterTypes();

    TempAllocatorImpl temp_allocator(10 * 1024 * 1024);
    JobSystemThreadPool job_system(cMaxPhysicsJobs, cMaxPhysicsBarriers,
                                   std::thread::hardware_concurrency() - 1);

    BPLayerInterfaceImpl bp_layers;
    ObjectVsBroadPhaseLayerFilterImpl obj_vs_bp;
    ObjectLayerPairFilterImpl obj_vs_obj;

    PhysicsSystem physics_system;
    physics_system.Init(/*maxBodies*/1024, /*numBodyMutexes*/0,
                        /*maxBodyPairs*/1024, /*maxContactConstraints*/1024,
                        bp_layers, obj_vs_bp, obj_vs_obj);
    BodyInterface &bi = physics_system.GetBodyInterface();

    // Static floor
    BoxShapeSettings floor_shape_settings(Vec3(100.0f, 1.0f, 100.0f));
    floor_shape_settings.SetEmbedded();
    ShapeRefC floor_shape = floor_shape_settings.Create().Get();
    BodyCreationSettings floor_settings(floor_shape, RVec3(0.0_r, -1.0_r, 0.0_r),
        Quat::sIdentity(), EMotionType::Static, Layers::NON_MOVING);
    Body *floor = bi.CreateBody(floor_settings);   // may return nullptr if out of bodies
    bi.AddBody(floor->GetID(), EActivation::DontActivate);

    // Dynamic sphere
    BodyCreationSettings sphere_settings(new SphereShape(0.5f), RVec3(0.0_r, 2.0_r, 0.0_r),
        Quat::sIdentity(), EMotionType::Dynamic, Layers::MOVING);
    BodyID sphere_id = bi.CreateAndAddBody(sphere_settings, EActivation::Activate);

    physics_system.OptimizeBroadPhase();
    const float dt = 1.0f / 60.0f;
    while (bi.IsActive(sphere_id))
        physics_system.Update(dt, /*collisionSteps*/1, &temp_allocator, &job_system);

    bi.RemoveBody(sphere_id); bi.DestroyBody(sphere_id);
    bi.RemoveBody(floor->GetID()); bi.DestroyBody(floor->GetID());
    UnregisterTypes();
    delete Factory::sInstance; Factory::sInstance = nullptr;
}
```

Copy the three layer filter classes and the optional `TraceImpl` / `AssertFailedImpl` callbacks verbatim from the official file; they are short and required.

## Key concepts and API names

- `PhysicsSystem`, `BodyInterface` (locking) vs `GetBodyInterfaceNoLock()`; `BodyID`, `Body`, `BodyCreationSettings`.
- Motion types: `EMotionType::Static`, `Kinematic`, `Dynamic`.
- Shapes are built from `*ShapeSettings` (`BoxShapeSettings`, `ConvexHullShapeSettings`, `MeshShapeSettings`, `HeightFieldShapeSettings`, compound shapes) then `.Create()` returns a `ShapeResult` (`HasError()` / `GetError()` / `Get()`).
- Layers: `ObjectLayer` + `BroadPhaseLayer` with the three filter interfaces above.
- Listeners: `ContactListener`, `BodyActivationListener`.
- Sensors (trigger volumes), constraints (`Fixed`, `Point`, `Distance`, `Hinge`, `Slider`, `Cone`, `SwingTwist`, `SixDOF`, ...), motors.
- Characters: `Character` (rigid body) and `CharacterVirtual` (collision-query based).
- Vehicles (wheeled, tracked, motorcycle), soft bodies, ragdolls, water buoyancy.
- Debug draw: subclass `DebugRenderer` (needs `JPH_DEBUG_RENDERER`), then `PhysicsSystem::DrawBodies`. `DebugRendererSimple` is the quick start.

## Performance tips (from Docs/Architecture.md)

- Add many bodies with `BodyInterface::AddBodiesPrepare` / `AddBodiesFinalize` (can prepare on a background thread). Adding many bodies one at a time gives an inefficient broadphase and can abort when internal nodes run out; otherwise call `PhysicsSystem::OptimizeBroadPhase()`.
- Do one collision step per 1/60 s of `deltaTime` (round up) when taking larger steps.
- Use convex hulls / primitives for dynamic objects; mesh shapes are mostly for static geometry.
- Bodies sleep per island; tune `PhysicsSettings::mTimeBeforeSleep` and `mPointVelocitySleepThreshold`.
- Static sensors are cheapest but only detect active bodies.
- Use the Distribution build type for shipping.

## Common pitfalls

- Include `Jolt/Jolt.h` before any other Jolt header.
- Call `RegisterDefaultAllocator()`, create `Factory::sInstance` and call `RegisterTypes()` before creating shapes.
- Stack-allocated ref-counted settings need `SetEmbedded()`.
- `Body::SetLinearVelocity` does not wake a body; use `BodyInterface::SetLinearVelocity`. Removing bodies does not wake neighbours; use `BodyInterface::ActivateBodiesInAABox`.
- New bodies don't auto-activate unless you pass `EActivation::Activate`.
- Mesh shapes cannot compute mass/inertia. Dynamic meshes need `EOverrideMassProperties::MassAndInertiaProvided`, and mesh-vs-mesh / mesh-vs-heightfield collisions are ignored.
- Units: SI. Dynamic objects work best at 0.1–10 m, speeds up to 500 m/s, gravity up to 10 m/s². Scale your assets if needed.
- Coordinate system is right-handed, Y-up. Change gravity with `PhysicsSystem::SetGravity` for Z-up; heightfields, vehicles and characters need extra up-axis setup.
- Floats are accurate within roughly 5 km of the origin; beyond that use `DOUBLE_PRECISION` (5–10% slower per upstream).
- Ghost collisions on triangle edges: tune `MeshShapeSettings::mActiveEdgeCosThresholdAngle` or enable `BodyCreationSettings::mEnhancedInternalEdgeRemoval`.
- LTO mismatch (`libJolt.a: error adding symbols: file format not recognized`): enable IPO on your own target too, or turn `INTERPROCEDURAL_OPTIMIZATION` off.
- Your compile flags/defines (e.g. `JPH_DOUBLE_PRECISION`, `JPH_OBJECT_LAYER_BITS`) must match the library's. Linking via the `Jolt` CMake target propagates them.

## Verification

1. Build and run upstream `UnitTests` (`./UnitTests` in `Build/Linux_Debug`); all should pass.
2. Run the minimal sample: the sphere should fall, hit the floor at y ≈ 0.5 and stop (the loop exits when it goes to sleep).
3. Enable `JPH_DEBUG_RENDERER` and draw bodies; colliders should line up with render meshes.
4. Check the Samples app or the [browser samples](https://jrouwe.nl/jolt/samples/Samples.html) for the feature you're using, and compare.

## Sources

- README: https://github.com/jrouwe/JoltPhysics
- Build docs: https://github.com/jrouwe/JoltPhysics/blob/master/Build/README.md
- Architecture & API docs: https://jrouwe.github.io/JoltPhysics/
- HelloWorld: https://github.com/jrouwe/JoltPhysics/blob/master/HelloWorld/HelloWorld.cpp
- CMake FetchContent example: https://github.com/jrouwe/JoltPhysicsHelloWorld
- Release notes: https://github.com/jrouwe/JoltPhysics/blob/master/Docs/ReleaseNotes.md
- Samples source: https://github.com/jrouwe/JoltPhysics/tree/master/Samples/Tests

## Example calls

<!-- BEGIN GENERATED: calls -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

- "Deterministic rollback physics for my C++ fighting game" → build Jolt via CMake FetchContent at v5.7.0 and follow the HelloWorld setup.
- "Link fails with: libJolt.a: error adding symbols: file format not recognized" → enable IPO on your target too, or set INTERPROCEDURAL_OPTIMIZATION OFF.

Worked examples: [Custom C++ engine: renderer, meshes, physics, navigation and animation](../../examples/04-custom-cpp-engine-stack.md)
<!-- END GENERATED: calls -->

## Related skills

<!-- BEGIN GENERATED: related -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

**Takes:**

- `mesh.collision`: Collision geometry such as convex proxies or static trimesh

**Produces:**

- `physics.shapes`: Physics bodies and shapes in a running simulation

**Where to go next, and when:**

- **Next** [recast-navigation](../recast-navigation/SKILL.md): bodies exist and a custom engine needs a navmesh from walkable collision geometry.
- **Built into Godot:** Godot 4.4+ ships Jolt; pick it in Project Settings > Physics > 3D > Physics Engine.
- **Built into Unity:** Unity's built-in PhysX is fine unless you need a custom server or deterministic sim.
- **Built into Unreal:** Unreal's built-in Chaos is fine; Unreal Jolt plugins are third-party.
- **Routed from** [game-tech-router](../game-tech-router/SKILL.md): load it first when you are unsure which skill applies.
<!-- END GENERATED: related -->
