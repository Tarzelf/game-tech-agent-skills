---
name: recast-navigation
description: Use when a custom C++ engine, tool or headless server needs navmesh baking from triangle soup (Recast), path queries (Detour dtNavMeshQuery), tile streaming and dynamic obstacles (DetourTileCache) or crowd steering (DetourCrowd), including empty navmeshes caused by wrong winding or up-axis. Not for Godot, Unity or Unreal (use the engine built-in navigation, which is built on Recast) or grid games where plain A* is simpler.
---

# Recast Navigation (Recast & Detour)

Navmesh generation and runtime navigation for games. Upstream says it powers AI navigation in Unity, Unreal, Godot and O3DE.

| | |
| --- | --- |
| Upstream | https://github.com/recastnavigation/recastnavigation |
| Docs | https://recastnav.com |
| License | zlib |
| Latest release | v1.6.0 (2023-05-21). `main` keeps receiving commits (last push 2026-02-27); the changelog has an Unreleased section |
| Language | C++98, no STL, no exceptions, no RTTI (library code) |
| Package | `vcpkg install recast` |
| Coordinates | Right-handed, **Y-up**, **clockwise** triangle winding |

## Modules

| Folder | Purpose | Ship in game? |
| --- | --- | --- |
| `Recast/` | Navmesh generation (voxelize → filter → regions → polys) | Only if you bake at runtime |
| `Detour/` | Load navmesh data, pathfinding, queries | Yes |
| `DetourTileCache/` | Streaming, dynamic obstacles, re-baking tiles | If dynamic |
| `DetourCrowd/` | Agent movement, local avoidance, crowds | If you have many agents |
| `DebugUtils/` | Debug draw | Tools/dev only |

## When to use

- Custom engine or tool that needs navmeshes from arbitrary triangle soup.
- You need Detour's queries or crowd sim in a headless server.

## When not to use

- Godot, Unity, Unreal: use the engine's built-in navigation (they're built on Recast already). In Godot use `NavigationRegion3D`/`NavigationAgent3D`; for Terrain3D use its own baker.
- Grid/tile games: plain A* on the grid is simpler.
- Language bindings: there is no official C API (upstream roadmap item). Unofficial bindings exist.

## Install and build

### Option A: source integration (the way upstream recommends)

Add the needed folders' `Include/` and `Source/` to your build. For example, a level tool might use `Recast` + `Detour` + `DebugUtils` and the game runtime only `Detour`.

### Option B: CMake (supported since 1.6.0)

```bash
git clone --depth 1 --branch v1.6.0 https://github.com/recastnavigation/recastnavigation
cmake -S recastnavigation -B build \
  -DRECASTNAVIGATION_DEMO=OFF -DRECASTNAVIGATION_TESTS=ON -DRECASTNAVIGATION_EXAMPLES=OFF
cmake --build build --config Release
cmake --install build --prefix ./install
```

```cmake
# as a subdirectory / FetchContent
add_subdirectory(third_party/recastnavigation)
target_link_libraries(my_game PRIVATE RecastNavigation::Detour RecastNavigation::Recast RecastNavigation::DetourCrowd)
```

Targets exported under the `RecastNavigation::` namespace: `Recast`, `Detour`, `DetourCrowd`, `DetourTileCache`, `DebugUtils`.

CMake options: `RECASTNAVIGATION_DEMO` (ON), `RECASTNAVIGATION_TESTS` (ON), `RECASTNAVIGATION_EXAMPLES` (ON), `RECASTNAVIGATION_DT_POLYREF64` (OFF), `RECASTNAVIGATION_DT_VIRTUAL_QUERYFILTER` (OFF), `RECASTNAVIGATION_ENABLE_FAST_MATH` (OFF).

Preprocessor defines: `RC_DISABLE_ASSERTS`, `DT_POLYREF64` (64-bit poly refs for huge worlds), `DT_VIRTUAL_QUERYFILTER` (needed to subclass `dtQueryFilter`).

RecastDemo needs SDL2 + OpenGL + GLU and is built with premake5 (`premake5 gmake` / `vs2022` / `xcode4` in `RecastDemo/`).

## Minimal integration: bake a solo navmesh (condensed from `RecastDemo/Source/Sample_SoloMesh.cpp`)

```cpp
#include "Recast.h"
#include "DetourNavMesh.h"
#include "DetourNavMeshBuilder.h"
#include "DetourNavMeshQuery.h"

rcContext ctx;
rcConfig cfg{};                       // memset 0 like the sample
cfg.cs = 0.3f;  cfg.ch = 0.2f;        // cell size / height (world units)
cfg.walkableSlopeAngle = 45.0f;
cfg.walkableHeight = (int)ceilf(2.0f / cfg.ch);   // agent height 2.0
cfg.walkableClimb  = (int)floorf(0.9f / cfg.ch);  // max step 0.9
cfg.walkableRadius = (int)ceilf(0.6f / cfg.cs);   // agent radius 0.6
cfg.maxEdgeLen = (int)(12.0f / cfg.cs);
cfg.maxSimplificationError = 1.3f;
cfg.minRegionArea = (int)rcSqr(8);  cfg.mergeRegionArea = (int)rcSqr(20);
cfg.maxVertsPerPoly = 6;
cfg.detailSampleDist = cfg.cs * 6.0f;  cfg.detailSampleMaxError = cfg.ch * 1.0f;
rcVcopy(cfg.bmin, bmin); rcVcopy(cfg.bmax, bmax);
rcCalcGridSize(cfg.bmin, cfg.bmax, cfg.cs, &cfg.width, &cfg.height);

rcHeightfield* hf = rcAllocHeightfield();
rcCreateHeightfield(&ctx, *hf, cfg.width, cfg.height, cfg.bmin, cfg.bmax, cfg.cs, cfg.ch);
std::vector<unsigned char> areas(ntris, 0);
rcMarkWalkableTriangles(&ctx, cfg.walkableSlopeAngle, verts, nverts, tris, ntris, areas.data());
rcRasterizeTriangles(&ctx, verts, nverts, tris, areas.data(), ntris, *hf, cfg.walkableClimb);
rcFilterLowHangingWalkableObstacles(&ctx, cfg.walkableClimb, *hf);
rcFilterLedgeSpans(&ctx, cfg.walkableHeight, cfg.walkableClimb, *hf);
rcFilterWalkableLowHeightSpans(&ctx, cfg.walkableHeight, *hf);

rcCompactHeightfield* chf = rcAllocCompactHeightfield();
rcBuildCompactHeightfield(&ctx, cfg.walkableHeight, cfg.walkableClimb, *hf, *chf);
rcErodeWalkableArea(&ctx, cfg.walkableRadius, *chf);
rcBuildDistanceField(&ctx, *chf);                                   // watershed partition
rcBuildRegions(&ctx, *chf, 0, cfg.minRegionArea, cfg.mergeRegionArea);

rcContourSet* cset = rcAllocContourSet();
rcBuildContours(&ctx, *chf, cfg.maxSimplificationError, cfg.maxEdgeLen, *cset);
rcPolyMesh* pmesh = rcAllocPolyMesh();
rcBuildPolyMesh(&ctx, *cset, cfg.maxVertsPerPoly, *pmesh);
rcPolyMeshDetail* dmesh = rcAllocPolyMeshDetail();
rcBuildPolyMeshDetail(&ctx, *pmesh, *chf, cfg.detailSampleDist, cfg.detailSampleMaxError, *dmesh);

for (int i = 0; i < pmesh->npolys; ++i)                 // Detour needs non-zero flags
    if (pmesh->areas[i] == RC_WALKABLE_AREA) pmesh->flags[i] = 1;

dtNavMeshCreateParams p{};
p.verts = pmesh->verts; p.vertCount = pmesh->nverts;
p.polys = pmesh->polys; p.polyAreas = pmesh->areas; p.polyFlags = pmesh->flags;
p.polyCount = pmesh->npolys; p.nvp = pmesh->nvp;
p.detailMeshes = dmesh->meshes; p.detailVerts = dmesh->verts; p.detailVertsCount = dmesh->nverts;
p.detailTris = dmesh->tris; p.detailTriCount = dmesh->ntris;
p.walkableHeight = 2.0f; p.walkableRadius = 0.6f; p.walkableClimb = 0.9f;
rcVcopy(p.bmin, pmesh->bmin); rcVcopy(p.bmax, pmesh->bmax);
p.cs = cfg.cs; p.ch = cfg.ch; p.buildBvTree = true;

unsigned char* navData = nullptr; int navDataSize = 0;
dtCreateNavMeshData(&p, &navData, &navDataSize);
dtNavMesh* nav = dtAllocNavMesh();
nav->init(navData, navDataSize, DT_TILE_FREE_DATA);  // nav owns navData now
dtNavMeshQuery* q = dtAllocNavMeshQuery();
q->init(nav, 2048);
// free intermediates: rcFreeHeightField, rcFreeCompactHeightfield, rcFreeContourSet, rcFreePolyMesh, rcFreePolyMeshDetail
```

The parameter values above are typical demo-style defaults. Tune them to your agent and level scale.

### Query a path (Detour API from `DetourNavMeshQuery.h`)

```cpp
dtQueryFilter filter; filter.setIncludeFlags(0xffff); filter.setExcludeFlags(0);
const float ext[3] = {2, 4, 2};
dtPolyRef startRef, endRef; float sNear[3], eNear[3];
q->findNearestPoly(startPos, ext, &filter, &startRef, sNear);
q->findNearestPoly(endPos,   ext, &filter, &endRef,   eNear);
dtPolyRef polys[256]; int npolys = 0;
q->findPath(startRef, endRef, sNear, eNear, &filter, polys, &npolys, 256);
float straight[256*3]; unsigned char flags[256]; dtPolyRef refs[256]; int nstraight = 0;
q->findStraightPath(sNear, eNear, polys, npolys, straight, flags, refs, &nstraight, 256);
```

Check every `dtStatus` with `dtStatusFailed()` / `dtStatusSucceed()`.

### Crowds (`DetourCrowd.h`)

`dtCrowd* crowd = dtAllocCrowd(); crowd->init(maxAgents, maxAgentRadius, nav);` then `addAgent(pos, &dtCrowdAgentParams)`, `requestMoveTarget(idx, polyRef, pos)` and, every frame, `crowd->update(dt, nullptr)`. See `RecastDemo/Source/Tool_Crowd.cpp`.

## Key concepts

- `rcConfig` units: `cs`/`ch` are world units; `walkable*`, `maxEdgeLen` and region areas are in **voxels/cells**, so convert as above.
- Partitioning: watershed (best quality, slower), monotone (fast, long thin polys), layers (good for tiles).
- Solo mesh (`Sample_SoloMesh.cpp`) vs tiled mesh (`Sample_TileMesh.cpp`); temp obstacles via TileCache (`Sample_TempObstacles.cpp`).
- Areas (cost types) vs flags (include/exclude filtering); off-mesh connections for jumps/ladders.

## Performance tips

- Bake offline and ship only Detour plus serialized nav data.
- Use tiled navmeshes for large or dynamic worlds; rebuild only touched tiles.
- Larger `cs` builds faster but loses narrow passages; pick about agent radius / 2–3 as a starting point (heuristic, not from upstream).
- Reuse one `dtNavMeshQuery` per thread (queries aren't thread-safe to share).
- `RC_DISABLE_ASSERTS` in release.

## Common pitfalls

- Wrong winding/up-axis (Z-up engines, CCW meshes) gives an empty navmesh or one on ceilings. Convert to Y-up and clockwise first.
- Poly flags left at 0: `dtQueryFilter` only passes polys where `(flags & includeFlags) != 0`, so unflagged polys are never walkable. Set flags after `rcBuildPolyMesh`, as the sample does.
- `maxVertsPerPoly` must be ≤ `DT_VERTS_PER_POLYGON` (6).
- Ownership: with `DT_TILE_FREE_DATA` the navmesh frees `navData`; don't free it again.
- The README links `NavMeshTesterTool.cpp`, but on `main` the file is `RecastDemo/Source/Tool_NavMeshTester.cpp`.
- No STL inside the lib; mixing allocators: override `rcAllocFunc`/`rcFreeFunc` (RecastAlloc) and the Detour equivalents consistently.

## Verification

1. Build with `-DRECASTNAVIGATION_TESTS=ON` and run the `Tests` binary (Catch2).
2. Log `pmesh->npolys` after a bake; zero means a config/winding problem.
3. Call `findPath` between two known reachable points; expect `npolys > 0` and the last poly == `endRef`.
4. Load your level OBJ in RecastDemo with the same parameters and compare visually.

## Sources

- README: https://github.com/recastnavigation/recastnavigation
- Building & Integrating: https://github.com/recastnavigation/recastnavigation/blob/main/Docs/_2_BuildingAndIntegrating.md
- FAQ: https://github.com/recastnavigation/recastnavigation/blob/main/Docs/_3_FAQ.md
- Solo mesh sample: https://github.com/recastnavigation/recastnavigation/blob/main/RecastDemo/Source/Sample_SoloMesh.cpp
- Detour query header: https://github.com/recastnavigation/recastnavigation/blob/main/Detour/Include/DetourNavMeshQuery.h
- Docs site: https://recastnav.com

## Example calls

<!-- BEGIN GENERATED: calls -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

- "Headless C++ server needs paths and crowd steering for many agents" → bake with Recast, query with dtNavMeshQuery, steer with dtCrowd.
- "My navmesh bakes empty" → check winding and up-axis (convert to Y-up, clockwise) and log pmesh->npolys.

Worked examples: [Custom C++ engine: renderer, meshes, physics, navigation and animation](../../examples/04-custom-cpp-engine-stack.md)
<!-- END GENERATED: calls -->

## Related skills

<!-- BEGIN GENERATED: related -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

**Takes:**

- `mesh.collision`: Collision geometry such as convex proxies or static trimesh
- `physics.shapes`: Physics bodies and shapes in a running simulation

**Produces:**

- `navmesh`: Navigation mesh plus path queries

**Where to go next, and when:**

- **Comes from** [jolt-physics](../jolt-physics/SKILL.md): bodies exist and a custom engine needs a navmesh from walkable collision geometry.
- **Built into Godot:** Godot navigation is built on Recast; use NavigationRegion3D and NavigationAgent3D.
- **Built into Unity:** use Unity's AI Navigation package.
- **Built into Unreal:** use Unreal's built-in navigation (it is built on Recast).
- **Routed from** [game-tech-router](../game-tech-router/SKILL.md): load it first when you are unsure which skill applies.
<!-- END GENERATED: related -->
