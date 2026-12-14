---
name: gltf-transform-pipeline
description: Use when glTF/GLB needs scripted inspect, weld, prune, KTX2 or WebP textures, Meshopt or Draco, xatlas unwrap or glTF-Validator before import, via gltf-transform. Not for one-step native compression (use meshoptimizer) or FBX/OBJ input (convert first).
---

# glTF Transform + glTF-Validator: scriptable glTF asset pipeline

glTF Transform is a glTF 2.0 SDK and CLI for JavaScript/TypeScript (Node, Web, Deno). It reads, edits and writes models, managing indices and byte offsets for you. Pair it with the official Khronos **glTF-Validator** as a gate in CI.

| | glTF Transform | glTF-Validator |
| --- | --- | --- |
| Repo | https://github.com/donmccurdy/glTF-Transform | https://github.com/KhronosGroup/glTF-Validator |
| License | MIT | Apache-2.0 |
| Version | `@gltf-transform/cli` 4.5.1 (npm, 2026-09-28) | npm `gltf-validator` 2.0.0-dev.3.10 (2024-10-22; a prerelease tag) |
| Platforms | Node.js LTS, browsers, Deno | CLI binary, npm package (Dart compiled to JS), web drag-and-drop |
| Docs | https://gltf-transform.dev/ | https://github.khronos.org/glTF-Validator |

## When to use

- Batch-optimizing GLBs for web or mobile games (texture size caps, KTX2, Meshopt).
- Reproducible, scripted fixes: prune unused data, dedup, weld, generate tangents, re-center.
- Adding UVs to a mesh that has none (`unwrap`, which uses xatlas through the `watlas` package).
- A validation gate before import.

## When not to use

- Artistic edits (sculpting, rigging, retopology): use a DCC tool such as Blender.
- Maximum single-step compression with fewest dependencies: `gltfpack` (see the `meshoptimizer` skill) is a native binary and also does KTX2/Basis.
- Non-glTF formats (FBX/OBJ): convert first (FBX2glTF, Blender, assimp).

## Install

```bash
npm install --global @gltf-transform/cli          # CLI: gltf-transform
npm install --save @gltf-transform/core @gltf-transform/extensions @gltf-transform/functions
npm install --save gltf-validator                 # optional, for scripted validation
```

KTX2 commands (`uastc`, `etc1s`, `optimize --texture-compress ktx2`) call `toktx` from KTX-Software (https://github.com/KhronosGroup/KTX-Software), which must be on `PATH`. Scripted WebP/AVIF compression uses `sharp`.

## CLI recipes (commands from `packages/cli/src/cli.ts` at v4.5.1)

```bash
gltf-transform inspect in.glb                                  # tables of meshes, materials, textures, sizes
gltf-transform validate in.glb                                 # runs the Khronos validator
gltf-transform optimize in.glb out.glb --texture-compress webp # one-shot pipeline
gltf-transform optimize in.glb out.glb --compress meshopt --texture-compress ktx2 --texture-size 1024
gltf-transform meshopt in.glb out.glb --level medium
gltf-transform draco in.glb out.glb --method edgebreaker
gltf-transform resize in.glb out.glb --width 1024 --height 1024
gltf-transform uastc in.glb tmp.glb --slots "{normalTexture,occlusionTexture,metallicRoughnessTexture}" --level 4 --rdo --rdo-lambda 4 --zstd 18
gltf-transform etc1s tmp.glb out.glb --quality 255
gltf-transform unwrap in.glb out.glb --texcoord 0 --group-by mesh   # xatlas UVs
gltf-transform simplify in.glb out.glb                          # meshoptimizer simplifier
```

Key `optimize` options and defaults (from source): `--compress` (`draco|meshopt|quantize|false`, default `meshopt`), `--texture-compress` (`ktx2|webp|avif|auto|false`, default `auto`), `--texture-size` (default 2048), `--simplify` (default true), `--simplify-ratio`, `--simplify-error`, `--simplify-lock-border`, `--instance`, `--palette`, `--flatten`, `--join`, `--weld`, `--prune`, `--resample`, `--meshopt-level` (`medium|high`, default `high`).

Other commands present: `avif`, `center`, `copy`, `dedup`, `dequantize`, `flatten`, `gzip`, `instance`, `join`, `jpeg`, `ktxdecompress`, `ktxfix`, `merge`, `metalrough`, `palette`, `partition`, `png`, `prune`, `quantize`, `reorder`, `resample`, `sequence`, `sparse`, `tangents`, `unlit`, `unweld`, `weld`, `webp`, `xmp`. Run `gltf-transform <command> --help` for each.

## Scripting sample (from the upstream README)

```ts
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { resample, prune, dedup, textureCompress } from '@gltf-transform/functions';
import sharp from 'sharp';

const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const document = await io.read('in.glb');

await document.transform(
  resample(),
  prune(),
  dedup(),
  textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [1024, 1024] }),
);

await io.write('out.glb', document);
```

Custom transforms are plain functions `(document) => { ... }` that walk `document.getRoot().listMaterials()`, `listMeshes()`, etc. Draco needs `draco3dgltf` registered via `io.registerDependencies(...)`; Meshopt needs `meshoptimizer`'s encoder/decoder (see the docs).

## Validation in scripts (from glTF-Validator `node/README.md`)

```js
const fs = require('fs');
const validator = require('gltf-validator');

const report = await validator.validateBytes(new Uint8Array(fs.readFileSync('out.glb')), {
  maxIssues: 100,
  ignoredIssues: ['UNSUPPORTED_EXTENSION'],
});
if (report.issues.numErrors > 0) process.exit(1);
```

CLI form: `gltf_validator [-o] [-r] <input>` writes `<asset>.report.json` and exits non-zero if any error was found.

## Performance tips

- Prefer KTX2 (UASTC for normals/ORM, ETC1S for base color) for VRAM; WebP/AVIF only shrink download size and decode to full RGBA on the GPU.
- Meshopt decoding is fast and also compresses animation and morph targets. Draco only compresses geometry.
- `--texture-size 1024` (or lower) is often the biggest win for mobile.
- Run individual commands rather than `optimize` when you need control over order (e.g. weld → simplify → meshopt).

## Common pitfalls

- Compressed extensions (`EXT_meshopt_compression`, `KHR_draco_mesh_compression`, `KHR_texture_basisu`) need decoder support in the target engine. Check before shipping (e.g. Godot's importer support differs by version; three.js needs `MeshoptDecoder`/`DRACOLoader`/`KTX2Loader`).
- `--join` / `--flatten` merge nodes, so code that looks up nodes by name may break. Use `--join-named false` or skip them for gameplay-referenced nodes.
- Simplification needs welded vertices (`optimize` welds by default).
- `unwrap` won't replace existing UVs unless `--overwrite` is given.
- The validator npm package is still a `2.0.0-dev` prerelease. Pin its version in CI.

## Verification

1. `gltf-transform validate out.glb` shows no errors (warnings reviewed).
2. `gltf-transform inspect in.glb` vs `out.glb`: size and vertex counts drop as expected; texture formats are what you asked for.
3. Load `out.glb` in the target engine or viewer and compare visually with the input.

## Sources

- glTF Transform README and CLI source: https://github.com/donmccurdy/glTF-Transform
- CLI docs: https://gltf-transform.dev/cli
- Functions: https://gltf-transform.dev/functions
- glTF-Validator: https://github.com/KhronosGroup/glTF-Validator
- gltf-validator npm: https://www.npmjs.com/package/gltf-validator
- KTX-Software: https://github.com/KhronosGroup/KTX-Software

## Example calls

<!-- BEGIN GENERATED: calls -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

- "Gate every GLB in CI before import" → gltf-transform validate in.glb, and fail the job on errors.
- "KTX2 textures capped at 1024 with Meshopt geometry" → gltf-transform optimize in.glb out.glb --compress meshopt --texture-compress ktx2 --texture-size 1024.

Worked examples: [AI-generated GLB into Godot with colliders and a navmesh](https://github.com/Tarzelf/game-tech-agent-skills/blob/v1.1.0/examples/01-ai-glb-to-godot.md) · [Unity: load a GLB from a URL at runtime](https://github.com/Tarzelf/game-tech-agent-skills/blob/v1.1.0/examples/02-unity-runtime-glb-from-url.md) · [three.js: a captured Gaussian splat next to regular meshes](https://github.com/Tarzelf/game-tech-agent-skills/blob/v1.1.0/examples/03-threejs-web-splat.md) · [Custom C++ engine: renderer, meshes, physics, navigation and animation](https://github.com/Tarzelf/game-tech-agent-skills/blob/v1.1.0/examples/04-custom-cpp-engine-stack.md)
<!-- END GENERATED: calls -->

## Related skills

<!-- BEGIN GENERATED: related -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

**Takes:**

- `mesh.raw`: Untextured or uncleaned GLB/OBJ mesh, often AI-generated
- `mesh.textured`: Textured GLB with a baked UV texture
- `glb.optimized`: Simplified or compressed glTF/GLB

**Produces:**

- `mesh.clean`: Welded mesh with degenerates removed
- `glb.validated`: glTF/GLB that passes the Khronos validator

**Where to go next, and when:**

- **Comes from** [multiview-ai-texture-projection](../multiview-ai-texture-projection/SKILL.md): the textured GLB needs texture resizing, KTX2/WebP or validation.
- **Comes from** [meshoptimizer](../meshoptimizer/SKILL.md): validate the gltfpack output before any engine import.
- **Next** [xatlas-uv-unwrap](../xatlas-uv-unwrap/SKILL.md): after welding the mesh still lacks usable UVs (or run gltf-transform unwrap).
- **Next** [godot-asset-import](../godot-asset-import/SKILL.md): the GLB validates; for Godot use optimize --compress false.
- **Next** [unity-gltfast-import](../unity-gltfast-import/SKILL.md): the GLB validates and goes into Unity.
- **Next** [gaussian-splat-rendering](../gaussian-splat-rendering/SKILL.md): validated meshes share a three.js scene with splats.
- **Next** [ozz-animation](../ozz-animation/SKILL.md): a validated skinned glTF feeds a custom C++ engine via gltf2ozz.
- **Instead** [meshoptimizer](../meshoptimizer/SKILL.md): you want maximum compression in one native step with the fewest dependencies (gltfpack).
- **Routed from** [game-tech-router](../game-tech-router/SKILL.md): load it first when you are unsure which skill applies.
<!-- END GENERATED: related -->
