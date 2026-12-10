# Tileable PBR material library for Godot and Unity, exported in CI

Type: positive

## Task

The user says:

> We keep our stone, wood and metal materials as Material Maker `.ptex` graphs. Re-export all of them for Godot 4 and Unity URP in CI.

## Decision

[game-tech-router](../skills/game-tech-router/SKILL.md):
- **Step 0 (built-in?)** Neither engine authors node-graph PBR materials from `.ptex` files.
- **Goal** `.ptex` → `material.pbr` for two engines. **Engine** Godot 4 and Unity. **Constraint** tileable materials, not per-asset painted textures, so this isn't `multiview-ai-texture-projection`.

## First action

The agent loads `game-tech-router`, then loads [material-maker](../skills/material-maker/SKILL.md) and runs the `material_maker --export-material` line in Commands against one `.ptex` file, to check the output before it loops over all of them.

## Chain

1. [material-maker](../skills/material-maker/SKILL.md): batch export from the command line, once per target profile.

## Commands

```bash
material_maker --export-material --target "Godot/Godot 4 Standard" \
  -o ./exported_materials --size 2048 ./materials/*.ptex
```

For Unity, run the same command with `--target "Unity/URP"`. The target needs its engine prefix (`Unity/URP`, not `URP`).

## Expected output

- For Godot: PNGs plus a `.tres` material per input. For Unity: PNGs plus a `.mat`.

## Verify

- The console prints `Exporting Material <file> to <prefix>...` and `Done`, and the printed "Using target" line matches the profile you asked for.
- Export runs on the GPU through Godot. Headless runners without a GPU are unverified, so test the CI runner first.
- Load a material on a sphere in each engine and check the normal map isn't inverted.
