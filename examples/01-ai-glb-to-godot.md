# AI-generated GLB into Godot with colliders and a navmesh

Type: positive

## Task

The user says:

> I generated a rock-arch prop with an AI mesh tool. It's an untextured GLB with no UVs. Get it into my Godot 4.7 level, textured, with a convex collider and a navmesh the player can walk on.

## Decision

[game-tech-router](../skills/game-tech-router/SKILL.md):
- **Step 0 (built-in?)** Godot 4.4+ ships Jolt and its own navigation server, so physics and pathfinding stay in the engine. No `jolt-physics` or `recast-navigation`.
- **Goal** `mesh.raw` → `scene.engine` with colliders. **Engine** Godot 4. **Constraint** Godot 4.7 can't read Meshopt, Draco or quantized glTF.

## First action

The agent loads `game-tech-router`, sees Step 0 keeps physics and navigation in Godot, then loads [gltf-transform-pipeline](../skills/gltf-transform-pipeline/SKILL.md) and runs `gltf-transform inspect in.glb` to see what the mesh has before changing it.

## Chain

1. [gltf-transform-pipeline](../skills/gltf-transform-pipeline/SKILL.md): inspect and weld the raw mesh, and add UVs with `unwrap` (it uses xatlas).
2. [multiview-ai-texture-projection](../skills/multiview-ai-texture-projection/SKILL.md): paint clay views with an image model and project them into the new UVs. Use [xatlas-uv-unwrap](../skills/xatlas-uv-unwrap/SKILL.md) directly instead of step 1's `unwrap` if you need xatlas options.
3. [gltf-transform-pipeline](../skills/gltf-transform-pipeline/SKILL.md): optimize without geometry compression so Godot can read it, then validate.
4. [godot-asset-import](../skills/godot-asset-import/SKILL.md): import with node-name suffixes for the collider and navmesh.

## Commands

```bash
gltf-transform inspect in.glb
gltf-transform unwrap in.glb out.glb --texcoord 0 --group-by mesh
gltf-transform optimize in.glb out.glb --compress false --texture-compress ktx2
gltf-transform validate in.glb
godot --headless --path path/to/project --import
```

Each line is quoted from its skill, with that skill's placeholder file names. Chain them yourself: `unwrap` writes `out.glb`, so give that file to `optimize`, then validate the optimized file, not the original. Before export, name the collision proxy node with `-convcolonly` and the walkable floor with `-navmesh`.

## Expected output

- A textured GLB with UV0 that lists no `EXT_meshopt_compression`, `KHR_draco_mesh_compression` or `KHR_mesh_quantization` in `extensionsRequired`.
- In Godot, a scene with the mesh, a convex collider child (from `-convcolonly`) and a navigation mesh (from `-navmesh`).

## Verify

- `gltf-transform validate` shows no errors.
- `godot --headless --path . --import` exits 0 with no import errors in the log.
- In the editor, the collider and navmesh nodes appear where the suffixes were used.
