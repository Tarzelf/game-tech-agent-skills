# Game Tech Agent Skills

A pack of open, source-checked **agent skills** for game development. Each skill is a folder with a `SKILL.md` that tells a coding agent (Claude Code, Codex, Cursor or any [Agent Skills](https://agentskills.io/specification)-compatible tool) when to use a library, how to install and build it, a minimal working sample, the key APIs, performance tips, pitfalls and how to verify the result.

The skills cover the open-source game tech stack end to end: AI-generated or procedural meshes → UVs → textures → mesh optimization → glTF → engine import → physics colliders → navmesh, plus terrain, voxels, noise, animation, VFX, rendering, Gaussian splats and adaptive music. Start with [`game-tech-router`](skills/game-tech-router/SKILL.md).

## How the skills were written

- Versions, flags, API names and numbers were checked against upstream source, release tags and docs in **December 2026**. Each skill states the version it was checked against and links its sources.
- Anything we could not confirm is marked **unverified** in the skill. Steps that were reconstructed rather than run are labelled as such.
- Upstream projects move fast. When a skill and the upstream docs disagree, trust upstream, and please open an issue or PR.

## Install

Clone this repo, then copy (or symlink) the folders under `skills/` into a skills directory your agent reads. Keep each folder name equal to its `name:` field.

```bash
git clone https://github.com/Tarzelf/game-tech-agent-skills.git
```

### Claude Code

```bash
# this project only
mkdir -p .claude/skills && cp -r path/to/this-repo/skills/* .claude/skills/
# all projects
mkdir -p ~/.claude/skills && cp -r path/to/this-repo/skills/* ~/.claude/skills/
```

Claude Code lists each skill's `name` and `description`, and loads the full `SKILL.md` when a task matches. You can also ask for one by name ("use the jolt-physics skill").

### Codex

```bash
# repository scope: Codex scans .agents/skills from the working directory up to the repo root
mkdir -p .agents/skills && cp -r path/to/this-repo/skills/* .agents/skills/
# user scope
mkdir -p ~/.agents/skills && cp -r path/to/this-repo/skills/* ~/.agents/skills/
```

See [Codex skills docs](https://learn.chatgpt.com/docs/build-skills.md). The older `~/.codex/skills` location is still read, but same-named skills in both places show up twice.

### Cursor

```bash
mkdir -p .cursor/skills && cp -r path/to/this-repo/skills/* .cursor/skills/   # or .agents/skills/
# user scope: ~/.cursor/skills/ or ~/.agents/skills/
```

Cursor also reads `.claude/skills/` and `.codex/skills/` for compatibility. Type `/` in Agent chat and search a skill name to invoke one manually. See [Cursor skills docs](https://cursor.com/docs/context/skills).

### Other agents

Any tool that follows the [Agent Skills specification](https://agentskills.io/specification) can load these folders as they are. For tools without skill support, paste the relevant `SKILL.md` into the context or reference it from `AGENTS.md`.

## Skills

| Skill | What it does | Engine / language | Upstream license |
| --- | --- | --- | --- |
| [game-tech-router](skills/game-tech-router/SKILL.md) | Picks the right skill and chains them into an asset pipeline | Any | (this pack, MIT) |
| [jolt-physics](skills/jolt-physics/SKILL.md) | Rigid bodies, character controllers, CMake integration (Jolt v5.7.0) | C++; built into Godot 4.4+ | MIT |
| [recast-navigation](skills/recast-navigation/SKILL.md) | Navmesh bake, Detour path queries, crowds (v1.6.0 + main) | C++ | zlib |
| [terrain3d](skills/terrain3d/SKILL.md) | Large editable heightmap terrain (v1.1.0) | Godot 4 GDExtension | MIT |
| [godot-voxel-tools](skills/godot-voxel-tools/SKILL.md) | Voxel / destructible / infinite terrain (v1.7) | Godot 4 module or GDExtension | MIT |
| [fastnoise2](skills/fastnoise2/SKILL.md) | SIMD noise node graphs for terrain and textures (v1.1.1) | C++ (+ bindings) | MIT |
| [material-maker](skills/material-maker/SKILL.md) | Procedural PBR materials and CLI export (1.8) | Godot-based app | MIT |
| [meshoptimizer](skills/meshoptimizer/SKILL.md) | Mesh optimization, simplification, gltfpack compression (v1.3) | C/C++, JS/WASM, CLI | MIT |
| [ozz-animation](skills/ozz-animation/SKILL.md) | Skeletal animation runtime: sampling, blending, IK (0.17.0) | C++ | MIT |
| [effekseer](skills/effekseer/SKILL.md) | Particle/VFX authoring and runtime playback (1.80.8) | Editor + Godot/Unity/Unreal/WebGL/C++ | MIT |
| [the-forge](skills/the-forge/SKILL.md) | Cross-platform rendering framework (GitHub 1.63 / Codeberg 1.64) | C/C++ | Apache-2.0. GitHub v1.63 covers PC, macOS/iOS, Android, Steam Deck and Quest; Codeberg 1.64 is PC/DX12 only; consoles need a commercial license |
| [walzer-adaptive-music](skills/walzer-adaptive-music/SKILL.md) | Code-defined looping music with gameplay intensity layers (walzerjs 0.2.0) | JS/WASM, Rust, C | MIT (sound packs vary) |
| [multiview-ai-texture-projection](skills/multiview-ai-texture-projection/SKILL.md) ([standalone repo](https://github.com/Tarzelf/multiview-ai-texture-projection), with [research notes](skills/multiview-ai-texture-projection/summary.md)) | Texture a mesh by painting clay views with an image model and projecting them back (reconstructed, untested) | Any (Python + image model) | Technique; tools vary |
| [xatlas-uv-unwrap](skills/xatlas-uv-unwrap/SKILL.md) | Automatic UV atlases for baking and projection | C++, Python, CLI | MIT |
| [gltf-transform-pipeline](skills/gltf-transform-pipeline/SKILL.md) | Scripted glTF cleanup, KTX2/WebP, Meshopt/Draco, validation (4.5.1) | Node/JS, CLI | MIT (validator: Apache-2.0) |
| [godot-asset-import](skills/godot-asset-import/SKILL.md) | glTF import in Godot: suffixes, headless CI, runtime loading (4.7.2) | Godot 4 | MIT |
| [unity-gltfast-import](skills/unity-gltfast-import/SKILL.md) | glTF import and runtime loading in Unity | Unity 6 (C#) | Apache-2.0 |
| [gaussian-splat-rendering](skills/gaussian-splat-rendering/SKILL.md) | Gaussian splats in three.js with LoD (Spark 2.4.0) | JS / three.js | MIT |

## Licenses

- The skill text and documentation in this repository are released under the [MIT License](LICENSE), © 2026 Tarzelf.
- **Every upstream library, engine, tool and asset keeps its own license.** This MIT license covers only the skill text and documentation in this repository, and code samples quoted from upstream projects remain under their upstream licenses. The table above lists the license of each project as checked in December 2026. Check the upstream repository before you ship, because licenses can change and some projects mix licenses (e.g. The Forge's console support, Walzer's opt-in sound packs, Firewheel's MPL-2.0 dependency).
- Code samples in the skills are short excerpts or condensations of upstream examples, credited in each skill's Sources section, and remain under their upstream licenses.
- This pack does not redistribute any upstream code, binaries or media.

## Contributing

- One skill per folder: `skills/<kebab-case-name>/SKILL.md`, with YAML frontmatter `name` (equal to the folder name) and a one-line `description` that says when to use it. Optional `references/` for longer material.
- Every skill covers: when and when not to use it (with alternatives); license, version and date, platforms; install/build; a minimal sample with its source; key APIs; performance tips; pitfalls; verification; sources.
- Don't invent API names, flags, versions or numbers. Cite the upstream file or page, or mark the claim **unverified**.
- No secrets, API keys or personal details in skills.
- Before a PR: every `SKILL.md` has frontmatter, every link resolves, and there are no placeholder TODOs.

## Credits

- Maintained by **Tarzelf**.
- The multi-view AI texture projection idea comes from **[@JungleSilicon](https://x.com/JungleSilicon)** on X. The skill is our reconstruction of the technique from the author's public posts. The author's renderer, [Ink Studio](https://github.com/siliconjungle/shapeshift-labs-ink-studio), and demo media are linked upstream, not copied here.
- Thanks to the authors and maintainers of every project these skills describe: Jolt Physics, Recast & Detour, Terrain3D, Voxel Tools, FastNoise2, Material Maker, meshoptimizer, ozz-animation, Effekseer, The Forge, Walzer, xatlas, glTF Transform, glTF-Validator, Godot, Unity glTFast and Spark.
