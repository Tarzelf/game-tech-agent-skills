---
name: terrain3d
description: Use when a Godot 4 project needs large sculptable, paintable heightmap terrain (texture painting, heightmap import from World Machine, Gaea or a noise generator, foliage instancing, collision, navmesh baking) via the Terrain3D GDExtension, or Godot reports "Unable to load addon script from path". Not for caves, overhangs or diggable ground (use godot-voxel-tools) or small hand-modelled levels (use godot-asset-import).
---

# Terrain3D (Godot 4)

High-performance, editable terrain system for Godot 4, written in C++ as a GDExtension that works with official Godot builds.

| | |
| --- | --- |
| Upstream | https://github.com/TokisanGames/Terrain3D |
| Docs | https://terrain3d.readthedocs.io/en/stable/ |
| License | MIT |
| Latest release | v1.1.0-stable (2026-10-30) |
| Engine | Godot 4.5–4.8+ for v1.1.0 (per release notes; check notes for each version) |
| Platforms | Windows, Linux, macOS fully supported; mobile and web experimental (see the [Platforms doc](https://terrain3d.readthedocs.io/en/stable/docs/platforms.html)) |
| Languages | GDScript, C# (generated bindings since 1.1), any Godot language through ClassDB reflection |

## Features (from README)

- Terrains from 64×64 m up to 65.5×65.5 km in non-contiguous, variable-sized regions.
- Up to 32 textures, up to 10 mesh LODs (clipmap), foliage instancing with up to 10 LODs and a shadow impostor.
- Sculpting, holes, texture painting, detiling, color and wetness painting.
- Heightmap import from HTerrain, Gaea, World Creator, World Machine, Unity, Unreal, or any tool exporting a heightmap.

## When to use

- Godot 4 open-world or outdoor levels that need a sculptable, paintable heightmap terrain.
- Importing a heightmap generated elsewhere (e.g. by FastNoise2, a terrain generator, or real-world DEM data).

## When not to use

- Caves, overhangs, destructible or diggable ground: heightmaps can't do that. Use `godot-voxel-tools`.
- Small, hand-modelled levels: a regular mesh with a trimesh collider is simpler.
- Godot 3 or other engines: not supported. Alternatives in Godot: [HTerrain](https://github.com/Zylann/godot_heightmap_plugin) (GDScript, MIT).

## Install

### From the Godot Asset Library

1. Run Godot with the console executable so you see errors.
2. `AssetLib` tab → search `Terrain3D` → pick the `TokisanGames` entry for your Godot version → Download → Install (`addons` and, recommended, `demo`).
3. `Project → Project Settings → Plugins` → enable `Terrain3D`.
4. Open `demo/Demo.tscn` and press F6. You should see a terrain.

### From GitHub release (scriptable)

```bash
# Download the binary release zip (NOT the source code zip)
curl -LO https://github.com/TokisanGames/Terrain3D/releases/download/v1.1.0-stable/Terrain3D_v1.1.0-stable.zip
unzip Terrain3D_v1.1.0-stable.zip -d /tmp/t3d
cp -r /tmp/t3d/addons/terrain_3d  my_project/addons/terrain_3d
# then enable the plugin in Project Settings → Plugins
```

The asset name `Terrain3D_v1.1.0-stable.zip` comes from the v1.1.0 release notes. Confirm the exact asset list on the release page before scripting it.

### From source

Install Godot's build tools (`scons`, python, a compiler), clone with submodules (`godot-cpp`), then:

```bash
scons                                  # debug library (editor + debug exports)
scons && scons target=template_release # debug and release
# optional: add api_version=4.7 to target a specific Godot API (godot-cpp v10+)
```

See [Building from source](https://terrain3d.readthedocs.io/en/stable/docs/building_from_source.html).

### Upgrading

Close Godot, **delete** `addons/terrain_3d`, then copy the new one in; don't copy over the old folder. Follow the upgrade path table in the [installation doc](https://terrain3d.readthedocs.io/en/stable/docs/installation.html) (e.g. 1.0.x → 1.1.0 converts data).

## Minimal integration: create a terrain from code

Adapted from `project/demo/src/CodeGenerated.gd` in the upstream repo:

```gdscript
extends Node

var terrain: Terrain3D

func _ready() -> void:
    terrain = Terrain3D.new()
    terrain.name = "Terrain3D"
    add_child(terrain, true)
    terrain.owner = get_tree().get_current_scene()

    terrain.material.world_background = Terrain3DMaterial.NONE
    terrain.material.auto_shader_enabled = true

    # 32-bit float heightmap from noise, then import with a height scale
    var noise := FastNoiseLite.new()
    noise.frequency = 0.0005
    var img: Image = Image.create_empty(2048, 2048, false, Image.FORMAT_RF)
    for x in img.get_width():
        for y in img.get_height():
            img.set_pixel(x, y, Color(noise.get_noise_2d(x, y), 0., 0., 1.))
    terrain.region_size = Terrain3D.SIZE_1024
    # images = [height, control, color]; position; offset; scale
    terrain.data.import_images([img, null, null], Vector3(-1024, 0, -1024), 0.0, 150.0)

    # Query height without physics
    print("height at origin: ", terrain.data.get_height(Vector3.ZERO))
```

Texture and mesh assets go in `terrain.assets.set_texture_asset(i, Terrain3DTextureAsset)` and `terrain.assets.set_mesh_asset(i, Terrain3DMeshAsset)`. Foliage instances go in `terrain.instancer.add_transforms(mesh_id, xforms)`. The full demo file shows how to build both.

### In your own scene (editor)

Add a `Terrain3D` node. In the Inspector, set `Data Directory` to an empty folder (one per terrain map; scenes may share it). Optionally save `Material` and `Assets` as `.tres`.

### Importing a heightmap file

Open `addons/terrain_3d/tools/importer.tscn` and use the Inspector as the import UI, or call `Terrain3DData.import_images()` from code. Height formats: `exr` (real heights, 16/32-bit float, RGB) or `r16` (normalized 0–65535; keep min/max yourself). Godot only reads 8-bit PNG, so convert 16-bit PNGs to EXR. `import_images` does not normalize; use `get_min_max()` and set offset/scale.

## Key classes and API

`Terrain3D` (node; `region_size`, `vertex_spacing`, `set_camera()`, `get_raycast_result()`), `Terrain3DData` (`import_images`, `export_image`, `get_height`, `update_maps`), `Terrain3DMaterial`, `Terrain3DAssets`, `Terrain3DTextureAsset`, `Terrain3DMeshAsset`, `Terrain3DInstancer`, `Terrain3DCollision` (`mode`), `Terrain3DRegion`. API reference: https://terrain3d.readthedocs.io/en/stable/api/

## Collision and navigation

- `Terrain3DCollision.mode`: `Dynamic / Game` (default, around the camera, node-less, fastest), `Dynamic / Editor`, `Full / Game`, `Full / Editor`, `Disabled`. Collision exists only where regions exist.
- Ray hits return the `Terrain3D` node in Game modes and a child `StaticBody3D` in Editor modes. To get height at a known X/Z, `terrain.data.get_height()` is cheaper than a raycast.
- Navigation: paint navigable areas with the Navigable tool, then use **Terrain3D menu → Set up Navigation**, then **Bake NavMesh**. Godot's standard `NavigationRegion3D` bake button won't include Terrain3D. The demo has a `RuntimeNavigationBaker.gd` for runtime baking.

## Performance tips (from the Performance doc)

- Textures are the #1 issue: embed mipmaps and use VRAM-compressed formats (BPTC/DXT desktop, ETC/ASTC mobile).
- Remove unused regions, use the smallest region size that fits, and split the world across scenes.
- Compress the color map if you won't edit it at runtime.
- Foliage: fewer vertices, more LODs, billboards for far LODs, a lower `Last Shadow Lod`, and the shadow impostor.
- Clipmap: reduce `Mesh LODs` / `Mesh Size`, keep `Tessellation Level` 0 unless you need displacement, raise `Vertex Spacing` for low-poly coverage.
- Bake the terrain occluder (see the occlusion culling doc). On mobile, lower `Max Regions`.
- Keep `free_editor_textures` enabled unless you edit textures at runtime.

## Common pitfalls (from Troubleshooting)

- "Unable to load addon script from path": you installed the source code instead of a binary release, or the files aren't at `res://addons/terrain_3d/`.
- macOS Gatekeeper blocks the unsigned libraries; see the Platforms doc for the fix.
- Multiple cameras/viewports: call `Terrain3D.set_camera()`, otherwise collision and LODs follow the wrong camera.
- Exported game crashes on start: ship both `libterrain.<os>.debug.*` and `.release.*` libraries next to the executable. Test a debug export with the console first.
- White, black or checkered terrain usually means texture setup problems (mismatched sizes/formats); see the Textures section of Troubleshooting.
- Printing the node shows `[Wrapped:0]`. Use `is Terrain3D` to detect it.

## Verification

1. `ClassDB.class_exists("Terrain3D")` returns true at runtime (and `EditorInterface.is_plugin_enabled("terrain_3d")` in the editor).
2. `demo/Demo.tscn` runs with F6 and shows terrain.
3. After `import_images`, `terrain.data.get_height(pos)` returns values within your expected min/max.
4. Turn on `Debug → Visible Collision Shapes` with an Editor collision mode; shapes should match the mesh.
5. Run a debug export with the console open; no missing-library errors.

## Sources

- README: https://github.com/TokisanGames/Terrain3D
- Installation: https://terrain3d.readthedocs.io/en/stable/docs/installation.html
- Import/Export: https://terrain3d.readthedocs.io/en/stable/docs/import_export.html
- Heightmaps: https://terrain3d.readthedocs.io/en/stable/docs/heightmaps.html
- Collision: https://terrain3d.readthedocs.io/en/stable/docs/collision.html
- Navigation: https://terrain3d.readthedocs.io/en/stable/docs/navigation.html
- Performance: https://terrain3d.readthedocs.io/en/stable/docs/performance.html
- Troubleshooting: https://terrain3d.readthedocs.io/en/stable/docs/troubleshooting.html
- Demo code: https://github.com/TokisanGames/Terrain3D/blob/main/project/demo/src/CodeGenerated.gd
- Releases: https://github.com/TokisanGames/Terrain3D/releases

## Example calls

<!-- BEGIN GENERATED: calls -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

- "Import a World Machine heightmap into my Godot open world" → install the binary release, add a Terrain3D node, import the heightmap.
- "Godot says: Unable to load addon script from path" → you installed the source zip; install the binary release into res://addons/terrain_3d/.

Worked examples: [Godot open world: noise heightmap into Terrain3D](../../examples/09-godot-noise-heightmap-terrain.md)
<!-- END GENERATED: calls -->

## Related skills

<!-- BEGIN GENERATED: related -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

**Takes:**

- `noise.field`: Noise output such as a heightmap, SDF volume or mask

**Produces:**

- `terrain.heightmap`: Heightmap terrain with collision and navmesh
- `navmesh`: Navigation mesh plus path queries

**Where to go next, and when:**

- **Comes from** [fastnoise2](../fastnoise2/SKILL.md): the noise becomes a heightmap you import into Terrain3D.
- **Instead** [godot-voxel-tools](../godot-voxel-tools/SKILL.md): you need caves, overhangs, or ground players can dig or destroy.
- **Instead** [godot-asset-import](../godot-asset-import/SKILL.md): the level is small and hand-modelled; a mesh with a trimesh collider is simpler.
- **Routed from** [game-tech-router](../game-tech-router/SKILL.md): load it first when you are unsure which skill applies.
<!-- END GENERATED: related -->
