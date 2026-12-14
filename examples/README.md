# Worked examples

Each example is one task an agent might get, solved from the user's sentence to the agent's first action to the finished output. It shows the router's decision, the skills in order with the reason for each, the commands, the expected output and how to verify it. Commands are copied from the skills, and CI checks that every code line here appears as a whole line, or a whole inline code span, in a `SKILL.md` (trailing comments are ignored).

| # | Task | Chain |
| --- | --- | --- |
| 1 | [AI-generated GLB into Godot with colliders and a navmesh](01-ai-glb-to-godot.md) | gltf-transform-pipeline → multiview-ai-texture-projection → gltf-transform-pipeline → godot-asset-import |
| 2 | [Unity: load a GLB from a URL at runtime](02-unity-runtime-glb-from-url.md) | gltf-transform-pipeline → unity-gltfast-import |
| 3 | [three.js: a captured Gaussian splat next to regular meshes](03-threejs-web-splat.md) | gltf-transform-pipeline → gaussian-splat-rendering |
| 4 | [Custom C++ engine: renderer, meshes, physics, navigation and animation](04-custom-cpp-engine-stack.md) | the-forge → meshoptimizer → jolt-physics → recast-navigation → ozz-animation |
| 5 | [Godot: destructible voxel terrain players can dig](05-godot-voxel-destructible.md) | godot-voxel-tools (+ fastnoise2) |
| 6 | [Web game: music that builds up with the action](06-web-adaptive-music.md) | walzer-adaptive-music |
| 7 | [Unity: authored spell VFX with Effekseer](07-unity-effekseer-vfx.md) | effekseer |
| 8 | [Godot 4.4+ physics: no skill needed](08-godot-physics-no-skill.md) (negative) | none, engine built-in |
| 9 | [Godot open world: noise heightmap into Terrain3D](09-godot-noise-heightmap-terrain.md) | fastnoise2 → terrain3d |
| 10 | [Tileable PBR material library for Godot and Unity, exported in CI](10-material-library-ci.md) | material-maker |
| 11 | [One photo of a person to a Gaussian splat, viewed on the web](11-photo-to-person-splat.md) | splat-real-human → gaussian-splat-rendering |

Each file has the same sections: **Task** (the user's own sentence), **Decision**, **First action** (what the agent does first), **Chain**, **Commands**, **Expected output** (the finished result) and **Verify**. To add one, copy an existing file, keep the sections, and run `python3 tools/validate.py`.
