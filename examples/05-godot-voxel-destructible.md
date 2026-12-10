# Godot: destructible voxel terrain players can dig

Type: positive

## Task

The user says:

> In my Godot 4.5 game, players carry a mining tool. They should dig tunnels and caves into smooth terrain, and place earth back.

## Decision

[game-tech-router](../skills/game-tech-router/SKILL.md):
- **Step 0 (built-in?)** Godot has no editable volumetric terrain built in.
- **Goal** `noise.field` → `terrain.voxel`, editable at runtime. **Engine** Godot 4. **Constraint** players edit the volume, so a heightmap (`terrain3d`) can't do it.

## First action

The agent loads `game-tech-router`, then loads [godot-voxel-tools](../skills/godot-voxel-tools/SKILL.md) and downloads the GDExtension release with the first line in Commands, because the task is Godot 4.5 and not a custom build.

## Chain

1. [godot-voxel-tools](../skills/godot-voxel-tools/SKILL.md): `VoxelLodTerrain` with a Transvoxel mesher, and `VoxelTool` for digging and building.
2. Optional [fastnoise2](../skills/fastnoise2/SKILL.md): only with the module edition, which includes FastNoise2. The GDExtension doesn't, so use `FastNoiseLite` there.

## Commands

```bash
curl -LO https://github.com/Zylann/godot_voxel/releases/download/v1.7x/GodotVoxelExtension.zip
unzip GodotVoxelExtension.zip -d my_project/      # yields my_project/addons/zylann.voxel/
```

```gdscript
func dig(at: Vector3, radius := 3.0):
    vt.mode = VoxelTool.MODE_REMOVE
    vt.do_sphere(at, radius)
```

Set up `VoxelLodTerrain` + `VoxelGeneratorNoise` (`Channel` = `SDF`) + `VoxelMesherTransvoxel`, cache `terrain.get_voxel_tool()`, and set `vt.channel = VoxelBuffer.CHANNEL_SDF`.

## Expected output

- Smooth terrain that generates around the player, with spherical holes where the tool hits and new earth where it builds.

## Verify

- With a `VoxelViewer` under the camera, terrain generates in game.
- Check `VoxelTool.is_area_editable()` before an edit, because edits outside loaded areas fail.
- Dig, then raycast the hole with `vt.raycast`: the hit moves deeper.
