---
name: material-maker
description: Use when you need tileable procedural PBR materials (albedo, normal, roughness, metallic, AO, height) from node graphs, 3D texture painting on a UV-unwrapped mesh, or batch export of .ptex files from the command line (material_maker --export-material) to Godot .tres, Unity .mat, Unreal or Blender. Not for unique per-asset painted textures (use multiview-ai-texture-projection) or noise generated at runtime (use fastnoise2).
---

# Material Maker

A Godot-based tool for creating textures procedurally and painting 3D models. Textures and brushes are graphs of interconnected nodes (a Godot `GraphEdit` UI).

| | |
| --- | --- |
| Upstream | https://github.com/RodZill4/material-maker |
| User manual | https://rodzill4.github.io/material-maker/doc/ |
| License | MIT (unless otherwise specified per file) |
| Latest release | 1.8 (2026-10-25) |
| Binaries | Windows zip, Linux tar.gz, macOS dmg on GitHub Releases; also itch.io and Steam |
| Built on | Godot 4 (the repo's `project.godot` declares the `4.7` feature) |
| Project format | `.ptex` (material graph), `.mmpp` (paint project) |

## When to use

- You need tileable PBR materials (stone, wood, metal, sci-fi panels) and want them reproducible from a graph, not hand-painted bitmaps.
- Batch-regenerating a material library for an engine from `.ptex` sources in CI or a build script.
- Painting PBR channels directly onto a UV-unwrapped mesh with node-defined brushes.

## When not to use

- Photoreal scanned materials: use a scan library instead.
- Per-asset unique textures from AI views: use `multiview-ai-texture-projection`.
- Runtime procedural textures inside the game: generate them in-engine (shaders, FastNoise2), since Material Maker is an authoring tool.
- Alternatives: Substance Designer/Painter (commercial), Blender shader nodes + bake, ArmorPaint (painting).

## Install

```bash
# Windows
scoop bucket add extras && scoop install material-maker
choco install material-maker            # or material-maker.portable
# macOS
brew install material-maker
# Linux: download the release tarball
curl -LO https://github.com/RodZill4/material-maker/releases/download/1.8/material_maker_1_8_linux.tar.gz
tar xzf material_maker_1_8_linux.tar.gz
```

Release asset names for 1.8: `material_maker_1_8_linux.tar.gz`, `material_maker_1_8_windows.zip`, `material_maker_1_8.dmg`. Dev builds from master are available as GitHub Actions artifacts (use at your own risk).

From source: it's a Godot project (`project.godot` at repo root). Open it with a matching Godot 4 editor.

## Minimal integration: batch export from the command line

From `material_maker/doc/command_line.rst` and `parse_args.gd`:

```bash
material_maker --export-material --target "Godot/Godot 4 Standard" \
  -o ./exported_materials --size 2048 ./materials/*.ptex
```

| Flag | Meaning (from `parse_args.gd`) |
| --- | --- |
| `--export-material` (or `--export`) | Run in export mode, then quit |
| `-t`, `--target` | Export profile. Default `Godot/Godot 4 Standard` |
| `-o`, `--output-dir` | Output directory (created if missing) |
| `--output-file` | File name pattern. Default `%f` (input basename); also `%N`/`%n` material name, `%A`/`%a` author |
| `--size` | Texture size in pixels. Default 2048 |
| remaining args | `.ptex` files; `*` wildcards are accepted |

Export profiles on the standard Material node (from `addons/material_maker/nodes/material.mmg`): `Blender`, `GLTF/Plane`, `Godot/Godot 3 Spatial`, `Godot/Godot 4 ORM`, `Godot/Godot 4 Standard`, `Unity/3D`, `Unity/HDRP`, `Unity/URP`, `Unreal/Unreal Engine 4`, `Unreal/Unreal Engine 5`. If the target doesn't match exactly, the closest profile name is picked and the choice is printed.

What each target produces (from `export.rst`):

- **Godot**: PNGs plus a `.tres` material ready to assign.
- **Unity**: PNGs plus a `.mat`; exporting straight into an `Assets/` folder lets Unity pick it up.
- **Unreal 4**: PNGs plus a `.mm2ue` file with manual setup instructions.
- **Unreal 5**: a Python script that builds the material (add Material Maker's `export` directory to UE's Python **Additional paths** first).
- **Blender**: PNG/EXR images only; wire them with Node Wrangler's "Add Principled Texture Setup".

### Use in Godot

```gdscript
var mat: Material = load("res://materials/rusty_metal.tres")
$MeshInstance3D.material_override = mat
```

## Key concepts

- **Graph nodes**: generators (noise, patterns, shapes, SDF), filters, transforms, workflow nodes, and a Material output node with Albedo, Metallic, Roughness, Emission, Normal, Depth/AO channels. See the node reference in the manual.
- **Subgraphs** for reusable node groups; **remote** node for exposing parameters.
- **Painting** mode: brushes are node graphs too; you paint on a 3D model (needs UVs).
- Normal maps are written in the correct convention for each target (per `export.rst`).

## Performance tips

- Export at the size you ship (`--size 1024` for most props). Bigger isn't free in VRAM.
- Prefer the `Godot 4 ORM` profile in Godot to pack occlusion/roughness/metallic into one texture.
- Make tileable materials (the `Make Tileable` filter) and tile them instead of exporting huge unique maps.
- After export, compress textures in-engine (Godot "VRAM Compressed", KTX2/Basis via `gltf-transform-pipeline` for glTF).

## Common pitfalls

- Export renders on the GPU through Godot. Headless/no-GPU CI runners are unverified. Test on a machine with a GPU or virtual display first.
- `--target` strings include the engine prefix (`Unity/URP`, not `URP`). Fuzzy matching may silently pick a different profile, so check the printed "Using target" line.
- Unreal 5 export fails until the Python additional path is configured.
- Painting requires a mesh with clean, non-overlapping UVs (see `xatlas-uv-unwrap`).
- The default output dir is the current working directory. Always pass `-o`.

## Verification

1. Run the export command; the console prints `Exporting Material <file> to <prefix>...` and `Done`.
2. Check that the output dir holds the PNGs plus the engine file (`.tres` / `.mat` / script).
3. Load the material in-engine on a sphere; check the normal map isn't inverted (lighting from the expected side).

## Sources

- README: https://github.com/RodZill4/material-maker
- Manual: https://rodzill4.github.io/material-maker/doc/
- Command line doc: https://github.com/RodZill4/material-maker/blob/master/material_maker/doc/command_line.rst
- Export doc: https://github.com/RodZill4/material-maker/blob/master/material_maker/doc/export.rst
- Argument parser: https://github.com/RodZill4/material-maker/blob/master/parse_args.gd
- Releases: https://github.com/RodZill4/material-maker/releases

## Example calls

<!-- BEGIN GENERATED: calls -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

- "Batch-export my .ptex library as Godot 4 materials in CI" → material_maker --export-material --target "Godot/Godot 4 Standard" -o ... --size 2048.
- "Export the same materials for Unity URP" → use --target "Unity/URP" (engine prefix required) and check the printed "Using target" line.

Worked examples: [Tileable PBR material library for Godot and Unity, exported in CI](../../examples/10-material-library-ci.md)
<!-- END GENERATED: calls -->

## Related skills

<!-- BEGIN GENERATED: related -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

**Takes:**

- `mesh.uv`: Mesh with a clean, non-overlapping UV0

**Produces:**

- `material.pbr`: PBR texture maps plus an engine material file such as .tres or .mat

**Where to go next, and when:**

- **Comes from** [xatlas-uv-unwrap](../xatlas-uv-unwrap/SKILL.md): you want to paint PBR channels onto the unwrapped mesh.
- **Instead** [multiview-ai-texture-projection](../multiview-ai-texture-projection/SKILL.md): each asset needs a unique painted texture from AI views.
- **Instead** [fastnoise2](../fastnoise2/SKILL.md): textures must be generated at runtime in the game, not authored offline.
- **Routed from** [game-tech-router](../game-tech-router/SKILL.md): load it first when you are unsure which skill applies.
<!-- END GENERATED: related -->
