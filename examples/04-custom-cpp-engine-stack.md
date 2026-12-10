# Custom C++ engine: renderer, meshes, physics, navigation and animation

Type: positive

## Task

The user says:

> I'm writing my own C++ engine for a PC action game. I need a DX12 renderer base, optimized meshes, rigid-body physics, NPC pathfinding and skinned characters from glTF.

## Decision

[game-tech-router](../skills/game-tech-router/SKILL.md):
- **Step 0 (built-in?)** No engine, so nothing is built in. Every library is a real dependency.
- **Goal** `glb.optimized` → `renderer.app`, `physics.shapes`, `navmesh`, `anim.runtime`. **Engine** custom C/C++. **Constraint** PC/DX12 first; consistent units (meters, +Y up) across Jolt and Recast.

## First action

The agent loads `game-tech-router`, confirms there is no engine to lean on, then loads [the-forge](../skills/the-forge/SKILL.md) and reads its licensing and platform notes before it adds any dependency.

## Chain

1. [the-forge](../skills/the-forge/SKILL.md): the rendering framework. Codeberg 1.64 is open source for PC/DX12 only.
2. [meshoptimizer](../skills/meshoptimizer/SKILL.md): optimize and quantize the level and prop meshes.
3. [jolt-physics](../skills/jolt-physics/SKILL.md): rigid bodies and characters from convex collision proxies.
4. [recast-navigation](../skills/recast-navigation/SKILL.md): bake the navmesh from walkable collision geometry, then query paths with Detour.
5. [gltf-transform-pipeline](../skills/gltf-transform-pipeline/SKILL.md), then [ozz-animation](../skills/ozz-animation/SKILL.md): validate the skinned glTF, then convert it to `.ozz` runtime data.

## Commands

```bash
gltfpack -i scene.gltf -o scene.glb
git clone --depth 1 --branch v5.7.0 https://github.com/jrouwe/JoltPhysics
git clone --depth 1 --branch v1.6.0 https://github.com/recastnavigation/recastnavigation
cmake -S recastnavigation -B build \
  -DRECASTNAVIGATION_DEMO=OFF -DRECASTNAVIGATION_TESTS=ON -DRECASTNAVIGATION_EXAMPLES=OFF
git clone --depth 1 --branch 0.17.0 https://github.com/guillaumeblanc/ozz-animation.git
gltf-transform validate in.glb
gltf2ozz --file="character.glb"
```

For The Forge on Windows, clone `https://codeberg.org/The-Forge/The-Forge.git`, run `PRE_BUILD.bat` and build the `01_Transformations` unit test first. For Jolt, the skill recommends CMake `FetchContent` at tag `v5.7.0`.

## Expected output

- A running The Forge app skeleton (`IApp` subclass) drawing your meshes.
- A Jolt `PhysicsSystem` stepping bodies, a Detour navmesh with non-zero polys, and `skeleton.ozz` plus one `.ozz` per clip.

## Verify

- Jolt `UnitTests` and Recast `Tests` pass.
- Log `pmesh->npolys` after the bake; zero means a config or winding problem.
- `findPath` between two reachable points returns `npolys > 0`.
- `skeleton.num_joints()` matches `animation.num_tracks()` for every clip.
