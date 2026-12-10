# Godot open world: noise heightmap into Terrain3D

Type: positive

## Task

The user says:

> Generate a large heightmap from a noise graph my designer tweaks, then use it as sculptable, paintable terrain in Godot 4 with collision and a navmesh.

## Decision

[game-tech-router](../skills/game-tech-router/SKILL.md):
- **Step 0 (built-in?)** Godot's `FastNoiseLite` covers a few samples per frame, but this is bulk heightmap generation from a designed graph.
- **Goal** `noise.field` → `terrain.heightmap`. **Engine** Godot 4. **Constraint** no caves or player digging, so a heightmap is the simpler choice.

## First action

The agent loads `game-tech-router`, then loads [fastnoise2](../skills/fastnoise2/SKILL.md) and clones the pinned release with the first `git clone` line in Commands.

## Chain

1. [fastnoise2](../skills/fastnoise2/SKILL.md): design the graph in the Node Editor, load the encoded node tree in C++, and generate the heightmap with `GenUniformGrid2D`.
2. [terrain3d](../skills/terrain3d/SKILL.md): import the heightmap, paint textures, then set up collision and bake the navmesh.

## Commands

```bash
git clone --depth 1 --branch v1.1.1 https://github.com/Auburn/FastNoise2
cmake -S FastNoise2 -B build -D FASTNOISE2_TOOLS=OFF -D FASTNOISE2_TESTS=OFF
cmake --build build --config Release
curl -LO https://github.com/TokisanGames/Terrain3D/releases/download/v1.1.0-stable/Terrain3D_v1.1.0-stable.zip
unzip Terrain3D_v1.1.0-stable.zip -d /tmp/t3d
cp -r /tmp/t3d/addons/terrain_3d  my_project/addons/terrain_3d
```

Then enable the plugin in Project Settings → Plugins. For navigation, paint navigable areas, then use **Terrain3D menu → Set up Navigation** and **Bake NavMesh**. Godot's standard `NavigationRegion3D` bake button won't include Terrain3D.

## Expected output

- A heightmap normalized from the noise output (noise isn't guaranteed to stay in [-1, 1]), imported as a Terrain3D region with collision and a baked navmesh.

## Verify

- The terrain renders with textures, not white, black or checkered.
- A character walks on it and a `NavigationAgent3D` finds a path across it.
