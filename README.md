# Game Tech Agent Skills

**The hub for game-dev agent skills: 18 source-checked skills for assets, meshes, engines, physics, worlds, animation, VFX, audio and rendering, in one repo.**

![License: MIT](https://img.shields.io/badge/license-MIT-blue)
![Skills: 18](https://img.shields.io/badge/skills-18-brightgreen)
![Last updated: December 2026](https://img.shields.io/badge/last%20updated-December%202026-informational)

Point your coding agent (Claude Code, Codex, Cursor or any [Agent Skills](https://agentskills.io/specification)-compatible tool) at this repo and it gets a router plus one documented skill per library: when to use it, how to install and build it, a minimal working sample, key APIs, performance tips, pitfalls and how to verify the result.

**Jump to:** [Quick start](#quick-start) · [Catalog](#catalog) · [Asset pipeline](#the-asset-pipeline) · [Pick by project type](#pick-a-skill-set-by-project-type) · [Quality bar](#quality-bar) · [Licenses](#licenses) · [Contributing](#contributing) · [Roadmap](#roadmap)

## What is an agent skill?

An agent skill is a folder with a `SKILL.md` file: YAML frontmatter (`name`, `description`) followed by instructions. The agent reads only the name and description up front, then loads the full instructions when a task matches the description.

## Quick start

The single-skill install commands below were tested against this public repo in December 2026.

### Install everything

```bash
git clone --depth 1 https://github.com/Tarzelf/game-tech-agent-skills.git /tmp/game-tech-agent-skills
```

Then copy the folders under `skills/` into the directory your agent reads. Keep each folder name equal to its `name:` field.

#### Claude Code

```bash
# this project only
mkdir -p .claude/skills && cp -r /tmp/game-tech-agent-skills/skills/* .claude/skills/
# all projects
mkdir -p ~/.claude/skills && cp -r /tmp/game-tech-agent-skills/skills/* ~/.claude/skills/
```

Claude Code lists each skill's `name` and `description`, and loads the full `SKILL.md` when a task matches. You can also ask for one by name ("use the jolt-physics skill").

#### Codex

```bash
# repository scope: Codex scans .agents/skills from the working directory up to the repo root
mkdir -p .agents/skills && cp -r /tmp/game-tech-agent-skills/skills/* .agents/skills/
# user scope
mkdir -p ~/.agents/skills && cp -r /tmp/game-tech-agent-skills/skills/* ~/.agents/skills/
```

See the [Codex skills docs](https://learn.chatgpt.com/docs/build-skills.md). The older `~/.codex/skills` location is still read, but same-named skills in both places show up twice.

#### Cursor

```bash
mkdir -p .cursor/skills && cp -r /tmp/game-tech-agent-skills/skills/* .cursor/skills/   # or .agents/skills/
# user scope: ~/.cursor/skills/ or ~/.agents/skills/
```

Cursor also reads `.claude/skills/` and `.codex/skills/` for compatibility. Type `/` in Agent chat and search a skill name to invoke one manually. See the [Cursor skills docs](https://cursor.com/docs/context/skills).

#### Other agents

Any tool that follows the [Agent Skills specification](https://agentskills.io/specification) can load these folders as they are. For tools without skill support, paste the relevant `SKILL.md` into the context or reference it from `AGENTS.md`.

### Install a single skill

Pick one. Swap `jolt-physics` for any skill name in the [catalog](#catalog), and `.claude/skills` for the directory your agent reads (`.agents/skills`, `.cursor/skills`).

```bash
# 1. git sparse checkout (needs git 2.25+; fetches only the folders you name)
git clone --depth 1 --filter=blob:none --sparse https://github.com/Tarzelf/game-tech-agent-skills.git /tmp/gtas
git -C /tmp/gtas sparse-checkout set skills/jolt-physics skills/game-tech-router
mkdir -p .claude/skills && cp -r /tmp/gtas/skills/jolt-physics /tmp/gtas/skills/game-tech-router .claude/skills/

# 2. degit (needs Node.js; no git history)
npx degit Tarzelf/game-tech-agent-skills/skills/jolt-physics .claude/skills/jolt-physics

# 3. skills CLI (needs Node.js; writes to the agent's skills folder and a skills-lock.json)
npx skills add Tarzelf/game-tech-agent-skills --skill jolt-physics -a claude-code -y
npx skills add Tarzelf/game-tech-agent-skills --skill '*' -a codex -a cursor -a claude-code -y   # all 18
```

Always install [`game-tech-router`](skills/game-tech-router/SKILL.md) alongside any skill. It tells the agent when each skill applies and how they hand off.

## Catalog

18 skills in 9 skill sets. Every row links to the skill. "Checked against" is the version the skill was verified against in December 2026. Full set overviews and handoff rules are in [docs/skill-sets.md](docs/skill-sets.md).

### Start here

| Skill | What it does | Engine / language | Upstream license | Checked against |
| --- | --- | --- | --- | --- |
| [game-tech-router](skills/game-tech-router/SKILL.md) | Picks the right skill for a game-dev task and chains skills into an asset pipeline | Any | (this pack, MIT) | n/a (pack-level) |

### Assets & textures

| Skill | What it does | Engine / language | Upstream license | Checked against |
| --- | --- | --- | --- | --- |
| [multiview-ai-texture-projection](skills/multiview-ai-texture-projection/SKILL.md) ([standalone repo](https://github.com/Tarzelf/multiview-ai-texture-projection), [research notes](skills/multiview-ai-texture-projection/summary.md)) | Texture a mesh by painting clay views with an image model and projecting them back. **Reconstructed, untested.** | Any (Python + image model) | Technique; tools vary | n/a (technique; Nano Banana 3 is a paid API) |
| [xatlas-uv-unwrap](skills/xatlas-uv-unwrap/SKILL.md) | Automatic UV atlases for baking, painting and projection | C++, Python, CLI | MIT | no tags; `master` as of 2022-07-26 (PyPI `xatlas` 0.0.11) |
| [material-maker](skills/material-maker/SKILL.md) | Procedural PBR materials, 3D texture painting, CLI export | Godot-based app | MIT | 1.8 |

### Mesh & glTF pipeline

| Skill | What it does | Engine / language | Upstream license | Checked against |
| --- | --- | --- | --- | --- |
| [meshoptimizer](skills/meshoptimizer/SKILL.md) | Mesh optimization, simplification, LOD, gltfpack compression | C/C++, JS/WASM, CLI | MIT | v1.3 |
| [gltf-transform-pipeline](skills/gltf-transform-pipeline/SKILL.md) | Scripted glTF cleanup, KTX2/WebP, Meshopt/Draco, validation | Node/JS, CLI | MIT (validator: Apache-2.0) | glTF Transform 4.5.1 |

### Engine import

| Skill | What it does | Engine / language | Upstream license | Checked against |
| --- | --- | --- | --- | --- |
| [godot-asset-import](skills/godot-asset-import/SKILL.md) | glTF import in Godot: node suffixes, headless CI, runtime loading, readable compression | Godot 4 | MIT | Godot 4.7.2-stable |
| [unity-gltfast-import](skills/unity-gltfast-import/SKILL.md) | glTF import and runtime loading in Unity | Unity 6 (C#) | Apache-2.0 | `main` at 6.20.1-pre.1 (install the version Package Manager offers) |

### Physics & navigation

| Skill | What it does | Engine / language | Upstream license | Checked against |
| --- | --- | --- | --- | --- |
| [jolt-physics](skills/jolt-physics/SKILL.md) | Rigid bodies, character controllers, vehicles, CMake integration | C++; built into Godot 4.4+ | MIT | v5.7.0 |
| [recast-navigation](skills/recast-navigation/SKILL.md) | Navmesh bake, Detour path queries, crowds | C++ | zlib | v1.6.0 + `main` |

### Worlds & terrain

| Skill | What it does | Engine / language | Upstream license | Checked against |
| --- | --- | --- | --- | --- |
| [fastnoise2](skills/fastnoise2/SKILL.md) | SIMD noise node graphs for terrain, biomes and textures | C++ (+ bindings) | MIT | v1.1.1 |
| [terrain3d](skills/terrain3d/SKILL.md) | Large editable heightmap terrain | Godot 4 GDExtension | MIT | v1.1.0 |
| [godot-voxel-tools](skills/godot-voxel-tools/SKILL.md) | Voxel, destructible and infinite streamed terrain | Godot 4 module or GDExtension | MIT | v1.7 |

### Animation

| Skill | What it does | Engine / language | Upstream license | Checked against |
| --- | --- | --- | --- | --- |
| [ozz-animation](skills/ozz-animation/SKILL.md) | Skeletal animation runtime: sampling, blending, IK, glTF-to-ozz conversion | C++ | MIT | 0.17.0 |

### VFX & audio

| Skill | What it does | Engine / language | Upstream license | Checked against |
| --- | --- | --- | --- | --- |
| [effekseer](skills/effekseer/SKILL.md) | Particle/VFX authoring and runtime playback | Editor + Godot/Unity/Unreal/WebGL/C++ | MIT | 1.80.8 |
| [walzer-adaptive-music](skills/walzer-adaptive-music/SKILL.md) | Code-defined looping music with gameplay intensity layers | JS/WASM, Rust, C | MIT (sound packs vary) | walzerjs 0.2.0 |

### Rendering

| Skill | What it does | Engine / language | Upstream license | Checked against |
| --- | --- | --- | --- | --- |
| [the-forge](skills/the-forge/SKILL.md) | Cross-platform rendering framework for custom engines | C/C++ | Apache-2.0. GitHub v1.63 covers PC, macOS/iOS, Android, Steam Deck and Quest; Codeberg 1.64 is PC/DX12 only; consoles need a commercial license | GitHub v1.63; Codeberg 1.64 |
| [gaussian-splat-rendering](skills/gaussian-splat-rendering/SKILL.md) | Gaussian splats in three.js with LoD, plus gltfpack conversion to `KHR_gaussian_splatting` | JS / three.js | MIT | Spark 2.4.0 |

## The asset pipeline

This is the chain [`game-tech-router`](skills/game-tech-router/SKILL.md) walks an agent through, from an untextured AI or procedural mesh to a playable level. Solid arrows are the main chain; dashed arrows are side branches.

```mermaid
flowchart TD
    A["AI or procedural mesh<br/>(GLB/OBJ, untextured)"] -->|"clean: weld, remove degenerates"| B["gltf-transform-pipeline<br/>meshoptimizer"]
    B --> C["xatlas-uv-unwrap<br/>(skip if UV0 is clean)"]
    C --> D["multiview-ai-texture-projection<br/>or material-maker"]
    D --> E["meshoptimizer<br/>gltf-transform-pipeline<br/>(simplify, LOD, KTX2, validate)"]
    E --> F{"Engine"}
    F -->|Godot| G["godot-asset-import"]
    F -->|Unity| H["unity-gltfast-import"]
    F -->|Custom engine| I["the-forge + meshoptimizer"]
    G --> J["jolt-physics<br/>(convex hulls for dynamic bodies)"]
    H --> J
    I --> J
    J --> K["recast-navigation<br/>(bake from walkable collision geometry)"]

    D -.->|splat output| S["gaussian-splat-rendering"]
    I -.->|skinned characters| N["ozz-animation<br/>(custom C++ engines)"]
    W1["fastnoise2"] -.-> W2["terrain3d / godot-voxel-tools"]
    W2 -.-> K
    G -.-> X["effekseer (VFX)<br/>walzer-adaptive-music (music)"]
```

Validate glTF at every boundary, match compression to what the importer can read, and keep units and axes consistent. The full handoff rules are in [docs/skill-sets.md](docs/skill-sets.md#handoff-rules).

## Pick a skill set by project type

Always load [`game-tech-router`](skills/game-tech-router/SKILL.md) first. Then, in order:

**Web / three.js game**
1. [gltf-transform-pipeline](skills/gltf-transform-pipeline/SKILL.md): clean up, KTX2 and Meshopt, validate
2. [meshoptimizer](skills/meshoptimizer/SKILL.md): simplify, LOD, gltfpack
3. [gaussian-splat-rendering](skills/gaussian-splat-rendering/SKILL.md): splat scenes beside meshes
4. [jolt-physics](skills/jolt-physics/SKILL.md): physics (WebAssembly via JoltPhysics.js)
5. [effekseer](skills/effekseer/SKILL.md): VFX (WebGL runtime)
6. [walzer-adaptive-music](skills/walzer-adaptive-music/SKILL.md): intensity-driven music

**Godot game**
1. [godot-asset-import](skills/godot-asset-import/SKILL.md): glTF into Godot, with colliders and navmeshes from node suffixes
2. [terrain3d](skills/terrain3d/SKILL.md) or [godot-voxel-tools](skills/godot-voxel-tools/SKILL.md): terrain
3. [fastnoise2](skills/fastnoise2/SKILL.md): noise for heightmaps and voxels
4. [material-maker](skills/material-maker/SKILL.md): procedural materials
5. [effekseer](skills/effekseer/SKILL.md): VFX (Godot 4 plugin)
6. [jolt-physics](skills/jolt-physics/SKILL.md): only for tuning, since Godot 4.4+ bundles it

**Unity game**
1. [gltf-transform-pipeline](skills/gltf-transform-pipeline/SKILL.md): prepare and validate assets
2. [meshoptimizer](skills/meshoptimizer/SKILL.md): simplify and compress
3. [unity-gltfast-import](skills/unity-gltfast-import/SKILL.md): import and runtime loading
4. [material-maker](skills/material-maker/SKILL.md): PBR materials exported for Unity
5. [effekseer](skills/effekseer/SKILL.md): VFX (Unity plugin)

**Custom C++ engine**
1. [the-forge](skills/the-forge/SKILL.md): rendering framework
2. [meshoptimizer](skills/meshoptimizer/SKILL.md): mesh optimization and compression
3. [jolt-physics](skills/jolt-physics/SKILL.md): physics
4. [recast-navigation](skills/recast-navigation/SKILL.md): navmesh and crowds
5. [ozz-animation](skills/ozz-animation/SKILL.md): skeletal animation (`gltf2ozz`)
6. [fastnoise2](skills/fastnoise2/SKILL.md): procedural noise
7. [effekseer](skills/effekseer/SKILL.md): VFX (C++ runtime)
8. [walzer-adaptive-music](skills/walzer-adaptive-music/SKILL.md): music (native Rust/C engine)

**AI-generated asset pipeline**
1. [gltf-transform-pipeline](skills/gltf-transform-pipeline/SKILL.md): weld and clean the raw mesh
2. [xatlas-uv-unwrap](skills/xatlas-uv-unwrap/SKILL.md): UVs
3. [multiview-ai-texture-projection](skills/multiview-ai-texture-projection/SKILL.md) or [material-maker](skills/material-maker/SKILL.md): texture
4. [meshoptimizer](skills/meshoptimizer/SKILL.md) and [gltf-transform-pipeline](skills/gltf-transform-pipeline/SKILL.md): optimize and validate
5. [godot-asset-import](skills/godot-asset-import/SKILL.md) or [unity-gltfast-import](skills/unity-gltfast-import/SKILL.md): engine import
6. [jolt-physics](skills/jolt-physics/SKILL.md): convex-hull colliders
7. [recast-navigation](skills/recast-navigation/SKILL.md): navmesh

## Quality bar

How skills in this pack are written and checked:

- **Checked against upstream.** Versions, flags, API names and numbers were checked against upstream source, release tags and docs in **December 2026**. Each skill states the version it was checked against and links its sources.
- **Unverified claims are marked.** Anything we could not confirm is marked **unverified** in the skill.
- **Reconstructed steps are labelled.** Steps that were reconstructed rather than run (for example [multiview-ai-texture-projection](skills/multiview-ai-texture-projection/SKILL.md)) say so at the top.
- **Same layout everywhere.** Every skill follows the [skill template](docs/SKILL_TEMPLATE.md): when to use and when not to, install, a minimal sample with its source, key APIs, performance tips, pitfalls, verification, sources and related skills.
- **Upstream wins.** Projects move fast. When a skill and the upstream docs disagree, trust upstream, and please open an issue or PR.
- **No secrets or personal details** in any skill.

## Licenses

- The skill text and documentation in this repository are released under the [MIT License](LICENSE), © 2026 Tarzelf.
- **Every upstream library, engine, tool and asset keeps its own license.** This MIT license covers only the skill text and documentation in this repository, and code samples quoted from upstream projects remain under their upstream licenses. The catalog above lists the license of each project as checked in December 2026. Check the upstream repository before you ship, because licenses can change and some projects mix licenses (e.g. The Forge's console support, Walzer's opt-in sound packs, Firewheel's MPL-2.0 dependency).
- Code samples in the skills are short excerpts or condensations of upstream examples, credited in each skill's Sources section, and remain under their upstream licenses.
- This pack does not redistribute any upstream code, binaries or media.

## Contributing

Contributions are welcome: new skills, fixes against newer upstream versions, and corrections. The short version:

- One skill per folder: `skills/<kebab-case-name>/SKILL.md`, with `name` equal to the folder name and a `description` that starts with "Use when".
- Follow the [skill template](docs/SKILL_TEMPLATE.md) and cite upstream sources. Mark anything you could not confirm as **unverified**.
- Check your PR against the checklist in [CONTRIBUTING.md](CONTRIBUTING.md).

## Roadmap

These are **candidates**, not commitments. Open an issue to vote or to claim one.

- Blender asset prep (GPL: would document the workflow without bundling anything)
- Unreal Engine glTF and Effekseer import
- Bevy / Rust game stack
- Texture compression (KTX2 / Basis Universal toolchain)
- Audio middleware alternatives (e.g. miniaudio, SoLoud)
- three.js scene optimization and loaders
- Behavior trees and AI decision-making libraries

## Credits

- Maintained by **Tarzelf**.
- The multi-view AI texture projection idea comes from **[@JungleSilicon](https://x.com/JungleSilicon)** on X. The skill is our reconstruction of the technique from the author's public posts. The author's renderer, [Ink Studio](https://github.com/siliconjungle/shapeshift-labs-ink-studio), and demo media are linked upstream, not copied here.
- Thanks to the authors and maintainers of every project these skills describe: Jolt Physics, Recast & Detour, Terrain3D, Voxel Tools, FastNoise2, Material Maker, meshoptimizer, ozz-animation, Effekseer, The Forge, Walzer, xatlas, glTF Transform, glTF-Validator, Godot, Unity glTFast and Spark.
