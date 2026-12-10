---
name: godot-asset-import
description: Use when bringing glTF/GLB models into a Godot 4 project, either through the editor importer (node-name suffixes for colliders, navmesh, occluders), headless batch import in CI, or runtime loading with GLTFDocument/GLTFState, and when choosing glTF compression settings Godot can actually read.
---

# Godot 4: glTF asset import (editor, headless CI, runtime)

Godot has first-class glTF 2.0 support in the editor and in exported projects. This skill covers the import step of the asset chain: optimize (`meshoptimizer` / `gltf-transform-pipeline`) → **import here** → physics and navigation (`jolt-physics`, `recast-navigation`, or Godot's built-ins).

| | |
| --- | --- |
| Engine | Godot, https://github.com/godotengine/godot |
| License | MIT |
| Version checked | 4.7.2-stable (2026-08-18) |
| Docs | https://docs.godotengine.org/en/stable/ |

## When to use

- Any Godot 4 project consuming GLB from DCC tools, AI generators or a scripted pipeline.
- CI that must import assets before export or tests.
- Loading user or remote models at runtime.

## When not to use

- Unity: see `unity-gltfast-import`.
- Terrain heightmaps: use `terrain3d`. Voxel worlds: use `godot-voxel-tools`.

## Editor import

Drop `.glb` into the project. Double-click it for the Advanced Import Settings dialog (materials, meshes, LODs, animation). Node-name suffixes from the "Node type customization" docs:

| Suffix | Result |
| --- | --- |
| `-col`, `-convcol` | Mesh plus a static trimesh / convex collider child |
| `-colonly`, `-convcolonly` | Collider only, mesh removed |
| `-navmesh` | Converted to a navigation mesh |
| `-occ`, `-occonly` | Occluder3D (with / without the mesh) |
| `-rigid` | RigidBody3D |
| `-vehicle`, `-wheel` | VehicleBody3D / VehicleWheel3D |
| `-noimp` | Node or animation not imported |
| `-loop`, `-cycle` | Looping animation |

## Headless import in CI (from the command-line docs)

```bash
godot --headless --path path/to/project --import                       # import all resources, then quit
godot --headless --path path/to/project --export-release "Linux" build/game.x86_64   # implies import
```

`--headless` is required on machines without a GPU or display.

## Runtime loading (from "Runtime file loading and saving")

```gdscript
var doc := GLTFDocument.new()
var state := GLTFState.new()
var err := doc.append_from_file("user://downloads/model.glb", state)
if err == OK:
    add_child(doc.generate_scene(state))
else:
    push_error("Couldn't load glTF scene (error code: %s)." % error_string(err))
```

Also available: `append_from_buffer`, `append_from_scene` + `write_to_filesystem` / `generate_buffer` for export, `GLTFDocument.get_supported_gltf_extensions()`, and `register_gltf_document_extension()` for custom extensions. Since 4.3, `FBXDocument`/`FBXState` load FBX at runtime the same way.

## Compression Godot can read (checked against 4.7.2-stable source)

`GLTFDocument` in 4.7.2 lists: `GODOT_single_root`, `KHR_animation_pointer`, `KHR_lights_punctual`, `KHR_materials_emissive_strength`, `KHR_materials_pbrSpecularGlossiness`, `KHR_materials_unlit`, `KHR_node_visibility`, `KHR_texture_transform`. Bundled document extensions add KTX2 (`KHR_texture_basisu`), WebP (`EXT_texture_webp`) and physics.

A grep of `modules/gltf` at that tag finds **no** `EXT_meshopt_compression`, `KHR_draco_mesh_compression` or `KHR_mesh_quantization` handling, and files that list an unsupported extension in `extensionsRequired` are rejected. So for Godot:

```bash
gltfpack -i in.glb -o out.glb -noq -tc          # no quantization, no -c; KTX2 textures are fine
gltf-transform optimize in.glb out.glb --compress false --texture-compress ktx2
```

Always confirm on your version with `print(GLTFDocument.get_supported_gltf_extensions())`.

## Performance tips

- Godot re-imports into its own formats (`.godot/imported`), so download size from glTF compression doesn't matter for shipped builds. Optimize vertex counts and texture sizes instead.
- Use import-time LOD generation and the "Generate Lightmap UV2" option for static meshes. Godot uses xatlas internally (see `xatlas-uv-unwrap`).
- Use `-colonly`/`-convcolonly` proxies, not trimesh colliders on render meshes, for dynamic bodies.

## Common pitfalls

- A file that *requires* an unsupported extension (e.g. meshopt) fails with `glTF: Can't import file '…', required extension '…' is not supported. Are you missing a GLTFDocumentExtension plugin?` (`ERR_UNAVAILABLE`). Re-export without it or add a plugin.
- Renaming nodes in the DCC breaks suffix conventions and scripts that reference node paths.
- `user://` vs `res://`: runtime loading of downloaded files should use `user://`. `res://` is read-only in exports.
- CI without `--headless` on a GPU-less runner fails to start.

## Verification

1. `godot --headless --path . --import` exits 0 with no import errors in the log.
2. `GLTFDocument.get_supported_gltf_extensions()` contains every `extensionsRequired` entry of your GLB (`gltf-transform inspect`).
3. In-editor: colliders and navmesh nodes appear where suffixes were used.

## Sources

- Command line: https://docs.godotengine.org/en/stable/tutorials/editor/command_line_tutorial.html
- Node type customization: https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/node_type_customization.html
- Runtime loading: https://docs.godotengine.org/en/stable/tutorials/io/runtime_file_loading_and_saving.html
- GLTFDocument (4.7.2 source): https://github.com/godotengine/godot/blob/4.7.2-stable/modules/gltf/gltf_document.cpp
- GLTFDocument class docs: https://docs.godotengine.org/en/stable/classes/class_gltfdocument.html

## Related skills

Before: [gltf-transform-pipeline](../gltf-transform-pipeline/SKILL.md), [meshoptimizer](../meshoptimizer/SKILL.md). Next: [jolt-physics](../jolt-physics/SKILL.md), [recast-navigation](../recast-navigation/SKILL.md). See also: [terrain3d](../terrain3d/SKILL.md), [effekseer](../effekseer/SKILL.md).
