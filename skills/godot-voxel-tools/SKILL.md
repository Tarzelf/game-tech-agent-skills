---
name: godot-voxel-tools
description: Use when a Godot 4 game needs editable volumetric terrain that players dig, build or destroy, caves and overhangs, Minecraft-style blocky worlds, smooth Transvoxel LOD terrain or infinite streamed worlds, via Zylann's Voxel Tools (module build or GDExtension, VoxelTerrain, VoxelLodTerrain, VoxelTool). Not for heightmap terrain without overhangs (use terrain3d) or caves players can't edit (use godot-asset-import with modelled meshes).
---

# Voxel Tools for Godot

A C++ module/extension for volumetric terrains in Godot Engine 4. Voxels are meshed into chunks; terrain is editable in-game and can stream infinitely.

| | |
| --- | --- |
| Upstream | https://github.com/Zylann/godot_voxel |
| Docs | https://voxel-tools.readthedocs.io/en/latest/ |
| License | MIT |
| Latest releases | `v1.7` (2026-08-20): "Godot 4.7.2.stable.custom_build + Voxel Tools 1.7" (module, custom editor + templates) and "Voxel Tools GDExtension 1.7 for Godot 4.5+" (`GodotVoxelExtension.zip`, release tag `v1.7x`) |
| GDExtension platforms | Windows x86_64, Linux x86_64, macOS x86_64/arm64 (universal), iOS arm64, Android x86_64/arm64 (from `addons/zylann.voxel/voxel.gdextension`) |
| Module platforms | All Godot platforms with threads (web threads may not work in every browser) |

Upstream calls releases "snapshots of development versions" (continuous development).

## Features (README)

Realtime editable 3D terrain with overhangs, tunnels and player creation/destruction; chunked polygon meshes; Godot physics integration plus fast Minecraft-like box collisions; infinite paging; custom generators and streams; blocky voxels with multiple materials and baked AO; smooth terrain with LOD via Transvoxel; 8/16-bit channels; an instancer for foliage and rocks.

## When to use / when not (from the docs' "Is Voxel tools for you?")

Use it when players must **edit** the volume (dig, build, destroy) or when you need Minecraft-style blocky worlds.

Don't use it when:
- You only need procedural terrain without overhangs: a heightmap is faster and simpler. Use `terrain3d`.
- You need precise destructible models: voxels are blobby or blocky. Use CSG or pre-fractured meshes.
- You need caves/overhangs that players can't edit: model them in a DCC tool and ship meshes + static colliders.
- You need a planet: six spherified heightmaps are more efficient.

## Choose an edition

| Edition | How | Notes |
| --- | --- | --- |
| **GDExtension** | Unzip `GodotVoxelExtension.zip` into your project (`addons/zylann.voxel/`); works with **official Godot 4.4.1+** (the 1.7 release targets 4.5+) | Newer and less tested; **FastNoise2 is not included**; some technical drawbacks ([issue #442](https://github.com/Zylann/godot_voxel/issues/442)) |
| **Module** | Use the custom Godot editor from Releases (e.g. `godot.linuxbsd.editor.x86_64.zip`) **and** the matching custom export template (`godot.*.template_release.*`) | Primary, most tested. Includes FastNoise2 (the `FastNoise2` class). Exporting with a vanilla template fails to open voxel scenes |

Don't mix them: with the GDExtension, use an official Godot build (not the module build), or classes will conflict. To switch back to the module, remove `addons/zylann.voxel/` or rename `voxel.gdextension`.

C#: module Mono builds no longer work out of the box with Godot 4's NuGet flow; see "C# support" in the install doc.

## Install (GDExtension)

```bash
curl -LO https://github.com/Zylann/godot_voxel/releases/download/v1.7x/GodotVoxelExtension.zip
unzip GodotVoxelExtension.zip -d my_project/      # yields my_project/addons/zylann.voxel/
```

Open the project in official Godot 4.5+. Exclude `addons/zylann.voxel/editor` from exports to drop editor icons. Confirm the zip layout after downloading.

## Minimal integration

### Blocky terrain (editor steps from Quick start)

1. Add `VoxelTerrain`. In `materials[0]` make a `StandardMaterial3D` with `vertex_color_as_albedo` on.
2. `Generator` → `VoxelGeneratorNoise2D`, `Channel` = `TYPE`, assign a noise resource.
3. `Mesher` → `VoxelMesherBlocky` with a `VoxelBlockyLibrary` whose `models` are `VoxelBlockyModelEmpty` (air) and `VoxelBlockyModelCube` (solid).
4. `Terrain → Re-generate` in the viewport menu.
5. Add a `Camera3D` with a **`VoxelViewer` child** (required for in-game generation), plus a light and environment.

### Smooth LOD terrain

`VoxelLodTerrain` + `VoxelGeneratorNoise` (`Channel` = `SDF`) + `VoxelMesherTransvoxel`, with a `VoxelViewer` under the camera.

### Digging / building (GDScript, from `scripting.md` and the `VoxelTool` API)

```gdscript
@onready var terrain: VoxelLodTerrain = $VoxelLodTerrain
var vt: VoxelTool

func _ready():
    vt = terrain.get_voxel_tool()          # cache it; each call creates a new instance
    vt.channel = VoxelBuffer.CHANNEL_SDF   # CHANNEL_TYPE for blocky, CHANNEL_COLOR for VoxelMesherCubes

func dig(at: Vector3, radius := 3.0):
    vt.mode = VoxelTool.MODE_REMOVE
    vt.do_sphere(at, radius)

func build(at: Vector3, radius := 2.0):
    vt.mode = VoxelTool.MODE_ADD
    vt.do_sphere(at, radius)

func aim(from: Vector3, dir: Vector3) -> VoxelRaycastResult:
    return vt.raycast(from, dir, 50.0)
```

### Custom generator (smooth, from `scripting.md`)

```gdscript
@tool
extends VoxelGeneratorScript
const channel: int = VoxelBuffer.CHANNEL_SDF

func _generate_block(out_buffer: VoxelBuffer, origin_in_voxels: Vector3i, lod: int) -> void:
    for rz in out_buffer.get_size().z:
        for rx in out_buffer.get_size().x:
            var pos_world := Vector3(origin_in_voxels) + Vector3(rx << lod, 0, rz << lod)
            var height := 10.0 * (sin(pos_world.x * 0.1) + cos(pos_world.z * 0.1))
            for ry in out_buffer.get_size().y:
                pos_world.y = origin_in_voxels.y + (ry << lod)
                out_buffer.set_voxel_f(pos_world.y - height, rx, ry, rz, channel)  # SDF: negative = inside
```

Assign it with `terrain.generator = preload("my_generator.gd").new()`. Node-based generators without code: `VoxelGeneratorGraph`.

## Key classes

`VoxelTerrain`, `VoxelLodTerrain`, `VoxelViewer`, `VoxelTool` (`do_sphere`, `do_point`, `raycast`, `is_area_editable`, `mode`, `channel`, `value`), `VoxelBuffer` (`CHANNEL_TYPE`, `CHANNEL_SDF`, `CHANNEL_COLOR`, `set_voxel`, `set_voxel_f`, `fill`, `fill_f`), meshers `VoxelMesherBlocky` / `VoxelMesherTransvoxel` / `VoxelMesherCubes`, generators `VoxelGeneratorNoise`, `VoxelGeneratorNoise2D`, `VoxelGeneratorGraph`, `VoxelGeneratorScript`, `VoxelBlockyLibrary`, `VoxelMeshSDF`, `VoxelEngine.get_stats()`. API: https://voxel-tools.readthedocs.io/en/latest/api/all_classes/

## Performance tips (from `performance.md` and `scripting.md`)

- Edit in bulk (`do_sphere`, buffer copy/paste) rather than voxel by voxel.
- Thread count via Project Settings `voxel/threads/count/minimum`, `.../margin_below_maximum`, `.../ratio_over_maximum`. Don't use all cores; changes need a restart.
- Generators run on many threads: keep them thread-safe; pre-bake lazily-initialized resources (e.g. call `Curve.bake()` in `_init`).
- In SDF generators, early-out empty or solid blocks with `fill_f(100.0)` / `fill_f(-100.0)`.
- Collider creation costs about 3–5× meshing and runs on the main thread spread across frames; disable collision where you don't need it. For fast-moving objects use raycasts/CCD/elongated shapes to avoid tunnelling through mesh colliders.
- See "Slow mesh updates issue with OpenGL" and "Slowdown when moving fast with Vulkan" in the performance doc for renderer-specific workarounds.

## Common pitfalls

- Nothing generates in game: there's no `VoxelViewer` under the camera.
- Grey, unlit terrain: there's no light/environment in the scene.
- Edits outside loaded areas fail silently or error; check `VoxelTool.is_area_editable()`.
- `VoxelLodTerrain` voxels beyond LOD 0 aren't editable or readable at full resolution.
- Wrong channel: blocky = `CHANNEL_TYPE`, smooth = `CHANNEL_SDF`.
- Module edition + vanilla export template = broken export. Use the custom template.
- GDExtension edition lacks FastNoise2. Use `FastNoiseLite` or the graph generator.
- GPU features need compute shaders (Forward+ renderer).

## Verification

1. `ClassDB.class_exists("VoxelTerrain")` is true.
2. Quick-start scene shows terrain in editor after `Re-generate` and in game with a `VoxelViewer`.
3. Call `dig()` at a raycast hit; a hole appears and the collider updates (a physics body falls in).
4. Print `VoxelEngine.get_stats()` to confirm thread allocation and task queues draining.
5. Export a debug build (with the custom template for the module edition) and load the scene.

## Sources

- README: https://github.com/Zylann/godot_voxel
- Install: https://voxel-tools.readthedocs.io/en/latest/getting_the_module/
- Quick start: https://voxel-tools.readthedocs.io/en/latest/quick_start/
- Scripting: https://voxel-tools.readthedocs.io/en/latest/scripting/
- Performance: https://voxel-tools.readthedocs.io/en/latest/performance/
- Demos: https://github.com/Zylann/voxelgame
- Releases: https://github.com/Zylann/godot_voxel/releases

## Example calls

<!-- BEGIN GENERATED: calls -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

- "Let players dig spherical holes in smooth terrain" → VoxelLodTerrain + VoxelTool in MODE_REMOVE with do_sphere on CHANNEL_SDF.
- "Nothing generates when I run the game" → add a VoxelViewer under the camera.

Worked examples: [Godot: destructible voxel terrain players can dig](../../examples/05-godot-voxel-destructible.md)
<!-- END GENERATED: calls -->

## Related skills

<!-- BEGIN GENERATED: related -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

**Takes:**

- `noise.field`: Noise output such as a heightmap, SDF volume or mask

**Produces:**

- `terrain.voxel`: Editable voxel terrain

**Where to go next, and when:**

- **Comes from** [fastnoise2](../fastnoise2/SKILL.md): the noise drives voxel SDF volumes (the module edition includes FastNoise2).
- **Instead** [terrain3d](../terrain3d/SKILL.md): terrain is a heightmap with no overhangs or player edits; faster and simpler.
- **Instead** [godot-asset-import](../godot-asset-import/SKILL.md): caves players can't edit; model them and ship meshes with static colliders.
- **Routed from** [game-tech-router](../game-tech-router/SKILL.md): load it first when you are unsure which skill applies.
<!-- END GENERATED: related -->
