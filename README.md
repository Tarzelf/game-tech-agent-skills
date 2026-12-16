<!-- BANNER: assets/banner.* pending design -->
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/banner-light.svg">
    <img src="assets/banner-light.svg" alt="Masterful Game Studio: connected skills that help agents build games" width="100%">
  </picture>
</p>

<p align="center">
  <!-- Stars badge (assets/badges/stars.svg) is hidden while it is stuck at 0; it comes back once a weekly refresh PR lands. -->
  <a href="https://github.com/autoGameFactory-by-Gameselo-com/masterful-game-studio/releases"><img src="assets/badges/release.svg" alt="Latest release"></a>
  <a href="#skills"><img src="assets/badges/skills.svg" alt="Number of skills"></a>
</p>

# Masterful Game Studio

by autoGameFactory · gamesELO

**19 connected skills that help coding agents ship games, from a raw AI mesh to textures, engine import, physics and navigation.**

```bash
npx skills add autoGameFactory-by-Gameselo-com/masterful-game-studio@v1.1.0
```

Or clone a release and run the installer from the clone (it detects Claude Code, Codex and Cursor, and says where it installed):

```bash
git clone --depth 1 --branch v1.1.0 https://github.com/autoGameFactory-by-Gameselo-com/masterful-game-studio && ./masterful-game-studio/install.sh
```

**Then load `game-tech-router` first.** It checks whether your engine already does the job, then sends the agent to the right skill.

**Works with:** Codex (an install was checked by having Codex list the skill), Claude Code (the plugin manifest passes `claude plugin validate`; a skills-folder install was not run inside Claude Code) and Cursor, which reads the same skill folders per its [docs](https://cursor.com/docs/context/skills) (not tested here). Both commands pin the `v1.1.0` release tag.

## What's inside

<!-- SKILL MAP IMAGE pending design -->

The skills below are grouped by stage. Each line says why the skill matters.
<!-- BEGIN GENERATED: whats-inside -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

### Start here

| Skill | Why it matters |
| --- | --- |
| [game-tech-router](skills/game-tech-router/SKILL.md) | Picks the right skill and checks engine built-ins first, so agents don't load the wrong tool |

### Assets & textures

| Skill | Why it matters |
| --- | --- |
| [multiview-ai-texture-projection](skills/multiview-ai-texture-projection/SKILL.md) | Gives raw AI meshes a unique painted texture without hand painting |
| [xatlas-uv-unwrap](skills/xatlas-uv-unwrap/SKILL.md) | Textures, baking and painting all need clean UVs, and AI meshes rarely have them |
| [material-maker](skills/material-maker/SKILL.md) | Makes tileable PBR materials offline, so levels get consistent surfaces fast |
| [splat-real-human](skills/splat-real-human/SKILL.md) | Turns one photo into a realistic person splat for experiments and reference |

### Mesh & glTF pipeline

| Skill | Why it matters |
| --- | --- |
| [meshoptimizer](skills/meshoptimizer/SKILL.md) | Smaller, GPU-friendly meshes and LODs keep frame rates and downloads in check |
| [gltf-transform-pipeline](skills/gltf-transform-pipeline/SKILL.md) | Scripted glTF cleanup, compression and validation catch broken assets before import |

### Engine import

| Skill | Why it matters |
| --- | --- |
| [godot-asset-import](skills/godot-asset-import/SKILL.md) | Gets GLB files into Godot 4 correctly, including headless CI and runtime loads |
| [unity-gltfast-import](skills/unity-gltfast-import/SKILL.md) | Gets GLB files into Unity 6 in the editor or at runtime from a URL or file |

### Physics & navigation

| Skill | Why it matters |
| --- | --- |
| [jolt-physics](skills/jolt-physics/SKILL.md) | Fast rigid bodies, characters and vehicles for custom engines and servers |
| [recast-navigation](skills/recast-navigation/SKILL.md) | Navmeshes, pathfinding and crowds so characters move through a level |

### Worlds & terrain

| Skill | Why it matters |
| --- | --- |
| [fastnoise2](skills/fastnoise2/SKILL.md) | Fast noise in bulk for heightmaps, volumes and masks that build worlds |
| [terrain3d](skills/terrain3d/SKILL.md) | Large sculptable, paintable terrain for Godot open worlds |
| [godot-voxel-tools](skills/godot-voxel-tools/SKILL.md) | Terrain players can dig, build and destroy |

### Animation

| Skill | Why it matters |
| --- | --- |
| [ozz-animation](skills/ozz-animation/SKILL.md) | Efficient skeletal animation sampling and blending for custom engines |

### VFX & audio

| Skill | Why it matters |
| --- | --- |
| [effekseer](skills/effekseer/SKILL.md) | Artists author particle effects once and play them across engines |
| [walzer-adaptive-music](skills/walzer-adaptive-music/SKILL.md) | Small code-defined music that follows gameplay intensity |

### Rendering

| Skill | Why it matters |
| --- | --- |
| [the-forge](skills/the-forge/SKILL.md) | A cross-platform renderer base for teams writing their own engine |
| [gaussian-splat-rendering](skills/gaussian-splat-rendering/SKILL.md) | Shows Gaussian splats next to regular meshes in three.js on the web |
<!-- END GENERATED: whats-inside -->

### General

Skills that help with any project, not only games. They live in their own repos.

| Skill | Why it matters |
| --- | --- |
| [domain-translator](https://github.com/Tarzelf/domain-translator) | Turns a rough, rambling prompt into the version an expert would write, or restates an idea in another field's terms, so a game idea starts from a clear brief |

## Recent changes

The last 5 merged pull requests. Full history: [CHANGELOG.md](CHANGELOG.md).

<!-- BEGIN GENERATED: recent-changes -->
<!-- Generated from CHANGELOG.md by tools/generate.py. Edit CHANGELOG.md, then run the script. -->

- Add splat-real-human skill ([#5](https://github.com/autoGameFactory-by-Gameselo-com/masterful-game-studio/pull/5))
- Fix dead links in installed skill files ([#4](https://github.com/autoGameFactory-by-Gameselo-com/masterful-game-studio/pull/4))
- Add the usage protocol to the router skill (AC-GT32) ([#3](https://github.com/autoGameFactory-by-Gameselo-com/masterful-game-studio/pull/3))
- Agent guide, llms.txt and routing data export ([#2](https://github.com/autoGameFactory-by-Gameselo-com/masterful-game-studio/pull/2))
- Skills v2: relational skill graph, worked examples, one-line install and new README ([#1](https://github.com/autoGameFactory-by-Gameselo-com/masterful-game-studio/pull/1))
<!-- END GENERATED: recent-changes -->

## Start here: I want to… → start with

<!-- BEGIN GENERATED: router -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

| I want to… | Start with |
| --- | --- |
| An untextured mesh needs a painted, per-asset texture from an image model | [multiview-ai-texture-projection](skills/multiview-ai-texture-projection/SKILL.md) |
| A mesh has no usable UVs | [xatlas-uv-unwrap](skills/xatlas-uv-unwrap/SKILL.md) |
| You need tileable procedural PBR materials or painting on a UV'd mesh | [material-maker](skills/material-maker/SKILL.md) |
| Meshes need simplification, LODs, meshlets or gltfpack compression | [meshoptimizer](skills/meshoptimizer/SKILL.md) |
| GlTF needs scripted cleanup, KTX2/WebP, Draco or a validation gate | [gltf-transform-pipeline](skills/gltf-transform-pipeline/SKILL.md) |
| GlTF/GLB goes into a Godot 4 project (editor, headless CI or runtime) | [godot-asset-import](skills/godot-asset-import/SKILL.md) |
| GlTF/GLB goes into a Unity 6 project (editor or runtime) | [unity-gltfast-import](skills/unity-gltfast-import/SKILL.md) |
| A custom C++ engine or tool needs rigid bodies, characters or deterministic physics | [jolt-physics](skills/jolt-physics/SKILL.md) |
| A custom C++ engine or server needs navmesh baking, pathfinding or crowds | [recast-navigation](skills/recast-navigation/SKILL.md) |
| You need fast SIMD noise in bulk for heightmaps, volumes or textures | [fastnoise2](skills/fastnoise2/SKILL.md) |
| A Godot 4 level needs large sculptable, paintable heightmap terrain | [terrain3d](skills/terrain3d/SKILL.md) |
| Godot 4 players dig, build or destroy terrain, or you need blocky worlds | [godot-voxel-tools](skills/godot-voxel-tools/SKILL.md) |
| A custom C++ engine needs skeletal animation sampling and blending | [ozz-animation](skills/ozz-animation/SKILL.md) |
| Designers author particle VFX once and play them in one or more engines | [effekseer](skills/effekseer/SKILL.md) |
| A game needs small code-defined music whose layers follow gameplay intensity | [walzer-adaptive-music](skills/walzer-adaptive-music/SKILL.md) |
| You are writing your own C/C++ engine and need a DX12/Vulkan/Metal renderer base | [the-forge](skills/the-forge/SKILL.md) |
| A web/three.js scene shows Gaussian splats next to regular meshes | [gaussian-splat-rendering](skills/gaussian-splat-rendering/SKILL.md) |
| One photo of a person should become a realistic 3D Gaussian splat (experiments only) | [splat-real-human](skills/splat-real-human/SKILL.md) |
<!-- END GENERATED: router -->

<details>
<summary><b>Other install options: per agent, project or user scope, a few skills, uninstall</b></summary>

| Agent | Project scope | User scope | Docs |
| --- | --- | --- | --- |
| Claude Code | `.claude/skills/` | `~/.claude/skills/` | [Claude Code skills](https://code.claude.com/docs/en/skills) |
| Codex | `.agents/skills/` | `~/.agents/skills/` | [Codex skills](https://developers.openai.com/codex/skills) |
| Cursor | `.cursor/skills/` or `.agents/skills/` | `~/.cursor/skills/` or `~/.agents/skills/` | [Cursor skills](https://cursor.com/docs/context/skills) |

Cursor also reads `.claude/skills/` and `.codex/skills/`, so if you already installed for Claude Code or Codex, Cursor sees the skills without a second copy.

**`skills` CLI.** The [`skills` CLI](https://github.com/vercel-labs/skills) needs Node.js. `owner/repo@ref` makes it clone that tag or branch ([source formats](https://github.com/vercel-labs/skills/blob/main/docs/commands.md#source-formats)). It asks which agents and scope you want. For a script, name them:

```bash
npx skills add autoGameFactory-by-Gameselo-com/masterful-game-studio@v1.1.0 --skill '*' -a claude-code -a codex -a cursor -y
```

That puts the skills in `.agents/skills/` in the current project (Codex and Cursor read it) and links them into `.claude/skills/`. Add `-g` to install for your user, `--copy` for copies instead of links, `--list` to see the skills first, and repeat `--skill <name>` for a subset. The CLI sends anonymous usage data unless you set `DISABLE_TELEMETRY=1`.

**`install.sh` options** (run from the clone, `./install.sh --help`):

```bash
./install.sh --target claude              # one host: claude, codex, cursor, agents, or a directory path
./install.sh --target codex --project     # into ./.agents/skills instead of ~/.agents/skills
./install.sh --skills godot-asset-import,jolt-physics   # a subset; the router is always added
./install.sh --dry-run                    # show what would change, change nothing
./install.sh --uninstall                  # remove only folders this installer added
```

It reads the clone it sits in and never uses the network, `sudo` or telemetry. Re-running it updates in place. It only replaces skill folders it installed itself, and skips a folder of yours with the same name. On Windows, use the `npx` command.

**Claude Code plugin.** From your shell, once this is merged to the default branch (a local clone path also works):

```bash
claude plugin marketplace add autoGameFactory-by-Gameselo-com/masterful-game-studio
claude plugin install game-tech-skills@game-tech-agent-skills
```

Plugin skills are namespaced, for example `/game-tech-skills:game-tech-router`.

**Any other agent:** copy the folders under `skills/` into the directory your tool reads, keeping each folder name equal to its `name:` field, or reference the relevant `SKILL.md` from `AGENTS.md`.

</details>

## How it works

**For agents:** [AGENTS.md](AGENTS.md) is the usage protocol: load the router, check built-ins, match trigger and artifact, follow the chain, verify, and stop when no skill fits. [llms.txt](llms.txt) indexes the repo, and [`dist-data/routing.json`](dist-data/routing.json) has the whole graph plus the eval results as JSON ([schema](dist-data/README.md)).

An agent reads only each skill's `name` and `description` up front, so every description here opens with the trigger, names the real file types, engines and error messages, and says **"Not for X (use Y)"** for the nearest sibling. When a task matches, the agent loads the full `SKILL.md`: install, a minimal sample, key APIs, pitfalls, verification, two or three example calls, and a generated **Related skills** block where every link says when to follow it.

All relations live in one file, [`graph.yaml`](graph.yaml): each skill's stage, engines, input and output artifacts, and typed edges (`next`, `requires`, `alternative`, `conflicts`, `engine-builtin`), each with a one-line "when". A script generates the router tables, the Related blocks and the graph below, and CI fails if they drift.

## Skill graph

Solid arrows hand an artifact to the next skill. Dotted lines join alternatives: use one or the other. The router (not drawn) reaches every skill in one hop.

<!-- BEGIN GENERATED: graph -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

```mermaid
flowchart LR
  subgraph assets_textures["Assets & textures"]
    n1["multiview-ai-texture-projection"]
    n2["xatlas-uv-unwrap"]
    n3["material-maker"]
    n18["splat-real-human"]
  end
  subgraph mesh_gltf["Mesh & glTF pipeline"]
    n4["meshoptimizer"]
    n5["gltf-transform-pipeline"]
  end
  subgraph engine_import["Engine import"]
    n6["godot-asset-import"]
    n7["unity-gltfast-import"]
  end
  subgraph physics_nav["Physics & navigation"]
    n8["jolt-physics"]
    n9["recast-navigation"]
  end
  subgraph worlds_terrain["Worlds & terrain"]
    n10["fastnoise2"]
    n11["terrain3d"]
    n12["godot-voxel-tools"]
  end
  subgraph animation["Animation"]
    n13["ozz-animation"]
  end
  subgraph vfx_audio["VFX & audio"]
    n14["effekseer"]
    n15["walzer-adaptive-music"]
  end
  subgraph rendering["Rendering"]
    n16["the-forge"]
    n17["gaussian-splat-rendering"]
  end
  n1 -. instead .- n3
  n1 -. instead .- n18
  n1 --> n4
  n1 --> n5
  n1 --> n17
  n2 --> n1
  n2 --> n3
  n3 -. instead .- n10
  n4 -. instead .- n5
  n4 --> n5
  n4 --> n6
  n4 --> n7
  n4 --> n16
  n5 --> n2
  n5 --> n6
  n5 --> n7
  n5 --> n17
  n5 --> n13
  n6 -. instead .- n7
  n6 -. instead .- n11
  n6 -. instead .- n12
  n6 --> n14
  n7 --> n14
  n8 --> n9
  n10 --> n11
  n10 --> n12
  n11 -. instead .- n12
  n16 --> n14
  n18 --> n17
```
<!-- END GENERATED: graph -->

## Skills

Artifact names (`mesh.raw`, `glb.validated`, `navmesh`…) are defined in [`graph.yaml`](graph.yaml). Versions, licenses and upstream links are in each skill and in [docs/skill-sets.md](docs/skill-sets.md).

<!-- BEGIN GENERATED: skill-table -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

| Skill | Load it when | Takes | Produces |
| --- | --- | --- | --- |
| [game-tech-router](skills/game-tech-router/SKILL.md) | Any game-dev task in this pack's area; load it first | – | – |
| [multiview-ai-texture-projection](skills/multiview-ai-texture-projection/SKILL.md) | Texture an untextured mesh by painting clay views with an image model | `mesh.uv` | `mesh.textured`, `splat` |
| [xatlas-uv-unwrap](skills/xatlas-uv-unwrap/SKILL.md) | Mesh has no usable UVs; need automatic atlases for baking, painting or projection | `mesh.raw`, `mesh.clean` | `mesh.uv` |
| [material-maker](skills/material-maker/SKILL.md) | Procedural PBR materials from node graphs, 3D painting, batch .ptex export | `mesh.uv` | `material.pbr` |
| [splat-real-human](skills/splat-real-human/SKILL.md) | One full-body photo or generated person image to a realistic Gaussian splat .ply, on Modal or Colab | `image.person` | `splat` |
| [meshoptimizer](skills/meshoptimizer/SKILL.md) | GPU-friendly mesh optimization, LODs, meshlets, gltfpack compression | `mesh.raw`, `mesh.textured`, `splat` | `glb.optimized` |
| [gltf-transform-pipeline](skills/gltf-transform-pipeline/SKILL.md) | Inspect, clean, compress (Meshopt/Draco, KTX2/WebP) or validate glTF from CLI or Node | `mesh.raw`, `mesh.textured`, `glb.optimized` | `mesh.clean`, `glb.validated` |
| [godot-asset-import](skills/godot-asset-import/SKILL.md) | glTF/GLB into Godot 4 (editor suffixes, headless CI import, runtime GLTFDocument) | `glb.optimized`, `glb.validated` | `scene.engine`, `mesh.collision` |
| [unity-gltfast-import](skills/unity-gltfast-import/SKILL.md) | glTF/GLB into Unity 6 with glTFast (editor import, runtime load from URL/file/bytes) | `glb.optimized`, `glb.validated` | `scene.engine` |
| [jolt-physics](skills/jolt-physics/SKILL.md) | Rigid bodies, characters, vehicles, queries via Jolt in a C++ engine or tool | `mesh.collision` | `physics.shapes` |
| [recast-navigation](skills/recast-navigation/SKILL.md) | Navmesh baking, Detour path queries, tile streaming, crowds in C++ | `mesh.collision`, `physics.shapes` | `navmesh` |
| [fastnoise2](skills/fastnoise2/SKILL.md) | Fast SIMD noise graphs in bulk (heightmaps, SDF volumes, biome masks) | – | `noise.field` |
| [terrain3d](skills/terrain3d/SKILL.md) | Large sculptable, paintable heightmap terrain in Godot 4 (Terrain3D GDExtension) | `noise.field` | `terrain.heightmap`, `navmesh` |
| [godot-voxel-tools](skills/godot-voxel-tools/SKILL.md) | Editable voxel terrain in Godot 4 (dig, build, caves, blocky or smooth LOD worlds) | `noise.field` | `terrain.voxel` |
| [ozz-animation](skills/ozz-animation/SKILL.md) | Skeletal animation runtime in a custom C++ engine (sample, blend, IK) via gltf2ozz | `glb.validated` | `anim.runtime` |
| [effekseer](skills/effekseer/SKILL.md) | Designer-authored particle VFX (.efkefc) played in Godot, Unity, Unreal, WebGL or C++ | `scene.engine`, `renderer.app` | `vfx.effect` |
| [walzer-adaptive-music](skills/walzer-adaptive-music/SKILL.md) | Code-defined looping music with intensity layers (walzerjs WASM or native Rust/C) | – | `music.adaptive` |
| [the-forge](skills/the-forge/SKILL.md) | Cross-platform low-level renderer (DX12, Vulkan, Metal) for a custom C/C++ engine | `glb.optimized` | `renderer.app` |
| [gaussian-splat-rendering](skills/gaussian-splat-rendering/SKILL.md) | Gaussian splats (PLY, SPZ, SPLAT, KSPLAT, SOG) in three.js with Spark, plus gltfpack conversion | `splat`, `glb.validated` | `web.scene` |
<!-- END GENERATED: skill-table -->

## Examples

Ten tasks, each from the user's sentence to the agent's first action to the finished output: the router's decision, the chain and why, commands copied from the skills, the expected output and a verification step. One is a negative example, where the right answer is "no skill, it's built in".

<!-- BEGIN GENERATED: examples -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

- [AI-generated GLB into Godot with colliders and a navmesh](examples/01-ai-glb-to-godot.md): `gltf-transform-pipeline` → `multiview-ai-texture-projection` → `xatlas-uv-unwrap` → `gltf-transform-pipeline` → `godot-asset-import`
- [Unity: load a GLB from a URL at runtime](examples/02-unity-runtime-glb-from-url.md): `gltf-transform-pipeline` → `unity-gltfast-import`
- [three.js: a captured Gaussian splat next to regular meshes](examples/03-threejs-web-splat.md): `gltf-transform-pipeline` → `gaussian-splat-rendering`
- [Custom C++ engine: renderer, meshes, physics, navigation and animation](examples/04-custom-cpp-engine-stack.md): `the-forge` → `meshoptimizer` → `jolt-physics` → `recast-navigation` → `gltf-transform-pipeline` → `ozz-animation`
- [Godot: destructible voxel terrain players can dig](examples/05-godot-voxel-destructible.md): `godot-voxel-tools` → `fastnoise2`
- [Web game: music that builds up with the action](examples/06-web-adaptive-music.md): `walzer-adaptive-music`
- [Unity: authored spell VFX with Effekseer](examples/07-unity-effekseer-vfx.md): `effekseer`
- [Godot 4.4+ physics: no skill needed](examples/08-godot-physics-no-skill.md): no skill (engine built-in)
- [Godot open world: noise heightmap into Terrain3D](examples/09-godot-noise-heightmap-terrain.md): `fastnoise2` → `terrain3d`
- [Tileable PBR material library for Godot and Unity, exported in CI](examples/10-material-library-ci.md): `material-maker`
- [One photo of a person to a Gaussian splat, viewed on the web](examples/11-photo-to-person-splat.md): `splat-real-human` → `gaussian-splat-rendering`
<!-- END GENERATED: examples -->

## Checks

```bash
python3 tools/generate.py           # rewrite generated blocks from graph.yaml
python3 tools/validate.py           # graph, descriptions, examples, links, eval set, hygiene
python3 tools/eval_routing.py --help   # routing eval: right first skill from descriptions alone
```

The validator and generator need only Python 3 (standard library). CI runs both on every pull request, plus `sh -n` and `shellcheck` on the installer, and an install, re-run and uninstall smoke test on Linux and macOS runners.

**Routing eval.** [`evals/routing.yaml`](evals/routing.yaml) holds 59 task prompts (51 routing prompts, most of them near misses between sibling skills, plus 8 that start from an error message), each labelled with the right first skill (or "none" when the engine has it built in). `tools/eval_routing.py` gives a model only the router and the descriptions and scores its first pick. It calls a model, so it runs by hand, not in CI.

## Quality bar

- **Checked against upstream.** Versions, flags, API names and numbers were checked against upstream source, release tags and docs in December 2026. Each skill states the version it was checked against and links its sources.
- **Unverified claims are marked.** Anything we could not confirm is marked **unverified** in the skill. Steps that were reconstructed rather than run (for example [multiview-ai-texture-projection](skills/multiview-ai-texture-projection/SKILL.md)) say so at the top.
- **No invented commands in examples.** CI checks that every code line in `examples/` appears in a `SKILL.md`.
- **Upstream wins.** When a skill and the upstream docs disagree, trust upstream, and please open an issue or PR.
- **No secrets or personal details** in any skill.

## Contributing

New skills, fixes for newer upstream versions and corrections are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md). The short version:

1. One skill per folder, `skills/<kebab-case-name>/SKILL.md`, from the [skill template](docs/SKILL_TEMPLATE.md). Cite upstream sources.
2. Write the description for routing: trigger first, real file types, engines and error messages, and a "Not for X (use Y)" clause.
3. Add the skill to [`graph.yaml`](graph.yaml) with its artifacts and edges, then run `python3 tools/generate.py` and `python3 tools/validate.py`.
4. Use it in at least one [example](examples/README.md), and add a routing case to `evals/routing.yaml` if it has a near-miss sibling.

## Licenses

- The skill text and documentation in this repository are released under the [MIT License](LICENSE), © 2026 Tarzelf.
- **Every upstream library, engine, tool and asset keeps its own license.** This MIT license covers only the skill text and documentation here. Code samples quoted from upstream projects stay under their upstream licenses and are credited in each skill's Sources section. Check the upstream repository before you ship, because licenses can change and some projects mix licenses (e.g. The Forge's console support, Walzer's opt-in sound packs, Firewheel's MPL-2.0 dependency).
- This pack does not redistribute any upstream code, binaries or media.

## Roadmap

Candidates, not commitments. Open an issue to vote or to claim one: Blender asset prep (GPL, workflow only), Unreal Engine glTF and Effekseer import, a Bevy/Rust stack, a KTX2/Basis Universal toolchain, miniaudio or SoLoud audio, three.js scene optimization and loaders, behavior trees.

## Credits

- Maintained by **Tarzelf**.
- The multi-view AI texture projection idea comes from **[@JungleSilicon](https://x.com/JungleSilicon)** on X. The skill is our reconstruction of the technique from the author's public posts. The author's renderer, [Ink Studio](https://github.com/siliconjungle/shapeshift-labs-ink-studio), and demo media are linked upstream, not copied here.
- Thanks to the authors and maintainers of every project these skills describe: Jolt Physics, Recast & Detour, Terrain3D, Voxel Tools, FastNoise2, Material Maker, meshoptimizer, ozz-animation, Effekseer, The Forge, Walzer, xatlas, glTF Transform, glTF-Validator, Godot, Unity glTFast and Spark.
