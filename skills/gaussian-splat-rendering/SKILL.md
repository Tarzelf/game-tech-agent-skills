---
name: gaussian-splat-rendering
description: Use when a web or three.js game shows Gaussian splats (PLY, SPZ, SPLAT, KSPLAT, SOG) beside meshes with Spark, or converts splat PLY to KHR_gaussian_splatting. Not for splat collision (use jolt-physics on a proxy mesh) or native engines (use their splat plugins).
---

# Gaussian splat rendering with Spark (three.js)

Spark is a 3D Gaussian Splatting renderer for three.js, built by World Labs. It fuses splats with mesh objects in the normal three.js pipeline, sorts multiple splat objects together, targets WebGL2, and supports LoD, streaming, editing and skeletal animation of splats.

| | |
| --- | --- |
| Repo | https://github.com/sparkjsdev/spark |
| Docs | https://sparkjs.dev/ |
| License | MIT |
| Version | `@sparkjsdev/spark` 2.4.0 (2026-10-20). Peer dependency `three >= 0.180.0` |
| Platforms | Browsers with WebGL2 (desktop, mobile, Quest). Building from source needs Rust (WASM) |
| Formats | .PLY (incl. compressed PLY), .SPZ, .SPLAT, .KSPLAT, .SOG, .RAD (Spark LoD) |

## When to use

- Web games or viewers that show captured scenes or objects as splats, alongside regular three.js meshes.
- Showing the splat output of `multiview-ai-texture-projection`.
- You need splat LoD/streaming for large scenes.

## When not to use

- You need collisions or physics against the splat: splats aren't a surface. Keep a proxy mesh for Jolt/Recast (`jolt-physics`, `recast-navigation`).
- Native engines (Godot/Unity/Unreal): use an engine-specific splat plugin, or convert to glTF `KHR_gaussian_splatting` and check your importer supports it (support is new and uneven; verify per engine/version).
- Older alternative: `mkkellogg/GaussianSplats3D` (MIT, v0.4.7). Its README says it is no longer in active development and recommends Spark.

## Install

```bash
npm install three @sparkjsdev/spark
```

Or use the CDN import map from the README (`https://sparkjs.dev/releases/spark/2.4.0/spark.module.js`).

## Minimal sample (from the Spark README)

```js
import * as THREE from "three";
import { SparkRenderer, SplatMesh } from "@sparkjsdev/spark";

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(60, innerWidth / innerHeight, 0.01, 1000);
const renderer = new THREE.WebGLRenderer();          // antialias defaults to false: keep it off
renderer.setSize(innerWidth, innerHeight);
document.body.appendChild(renderer.domElement);

const spark = new SparkRenderer({ renderer });
scene.add(spark);

const splat = new SplatMesh({ url: "./scene.spz" });
splat.quaternion.set(1, 0, 0, 0);                     // many captures are upside down vs three.js Y-up
splat.position.set(0, 0, -3);
scene.add(splat);

renderer.setAnimationLoop(() => renderer.render(scene, camera));
```

## LoD and streaming (from `docs/docs/lod-getting-started.md`)

```js
new SplatMesh({ url: "./big.spz", lod: true });              // builds LoD in a WebWorker (1–3 s per 1M splats)
new SplatMesh({ url: "./big-lod.rad", paged: true });        // pre-built LoD, streamed
new SplatMesh({ url: "./far.spz", extSplats: true });        // float32 centers for huge coordinates
```

Pre-build `.rad` files from a Spark checkout (needs Rust): `npm run build-lod -- my-splats.ply --quality`.

## Convert splats to glTF (gltfpack)

gltfpack (see `meshoptimizer`) has an **experimental** path that turns Gaussian-splat `.ply` input into glTF using `KHR_gaussian_splatting` with `KHR_meshopt_compression`. It does not accept `KHR_gaussian_splatting` glTF as input.

```bash
gltfpack -i splats.ply -o splats.glb -c         # -cc smaller but lossier; -gsd 3 keeps full SH (default drops degree 3)
```

Input must be `.ply` (ASCII or binary) in COLMAP (RDF) coordinates with sRGB spherical harmonics. Upstream strongly recommends `-c`/`-cc`; uncompressed output is large.

## Performance tips (from `docs/docs/performance.md`)

- Splat budgets: Quest 3 ≤ 1M; Android 1–2M; iPhone 1–3M; computer 1–5M (10–20M+ on some desktops).
- Lower `SparkRenderer.maxStdDev` from the default `Math.sqrt(8)`. `Math.sqrt(5)` is recommended for VR.
- Keep `antialias: false`. MSAA adds cost and no benefit for splats.
- Think twice about `setPixelRatio(devicePixelRatio)` on splat-heavy scenes.
- Many splats in a small screen area (e.g. a 500K-splat object far away) can bottleneck blending. Use LoD.

## Common pitfalls

- Orientation: captures often come in Y-down. Apply a rotation (README uses `quaternion.set(1,0,0,0)`).
- Default 16-byte `PackedSplats` stores centers as float16, which causes striping far from the origin. Use `extSplats` / `pagedExtSplats`.
- Splats are transparent and sorted. Mixing many transparent meshes can give ordering artifacts.
- No collision. Pair with a mesh proxy.
- Spark 2.x changed APIs from 0.1. Read `0.1-2.0-migration-guide.md` when porting older code.

## Verification

1. Scene renders at target FPS on the lowest target device with your splat count.
2. Orbit the camera: no sorting pops, no striping far from the origin.
3. Meshes and splats occlude each other correctly.

## Sources

- Spark README: https://github.com/sparkjsdev/spark
- Docs: https://sparkjs.dev/
- Performance: https://github.com/sparkjsdev/spark/blob/main/docs/docs/performance.md
- LoD: https://github.com/sparkjsdev/spark/blob/main/docs/docs/lod-getting-started.md
- gltfpack splat support: https://github.com/zeux/meshoptimizer/blob/master/gltf/README.md
- KHR_gaussian_splatting: https://github.com/KhronosGroup/glTF/blob/main/extensions/2.0/Khronos/KHR_gaussian_splatting/README.md
- GaussianSplats3D (older): https://github.com/mkkellogg/GaussianSplats3D

## Example calls

<!-- BEGIN GENERATED: calls -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

- "Show a captured .spz scan next to my three.js meshes" → npm install three @sparkjsdev/spark, add a SparkRenderer and a SplatMesh.
- "The splat looks striped far from the origin" → use extSplats / pagedExtSplats instead of the default 16-byte PackedSplats.

Worked examples: [three.js: a captured Gaussian splat next to regular meshes](https://github.com/Tarzelf/game-tech-agent-skills/blob/v1.1.0/examples/03-threejs-web-splat.md) · [One photo of a person to a Gaussian splat, viewed on the web](https://github.com/Tarzelf/game-tech-agent-skills/blob/v1.1.0/examples/11-photo-to-person-splat.md)
<!-- END GENERATED: calls -->

## Related skills

<!-- BEGIN GENERATED: related -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

**Takes:**

- `splat`: Gaussian splat file in PLY, SPZ, SPLAT, KSPLAT or SOG
- `glb.validated`: glTF/GLB that passes the Khronos validator

**Produces:**

- `web.scene`: three.js scene with splats and meshes

**Where to go next, and when:**

- **Comes from** [multiview-ai-texture-projection](../multiview-ai-texture-projection/SKILL.md): you chose splat output and show it on the web with three.js.
- **Comes from** [gltf-transform-pipeline](../gltf-transform-pipeline/SKILL.md): validated meshes share a three.js scene with splats.
- **Comes from** [splat-real-human](../splat-real-human/SKILL.md): the person splat is cleaned up and shown in a three.js scene.
- **Built into Godot:** native engine; use an engine splat plugin or check KHR_gaussian_splatting support.
- **Built into Unity:** native engine; use an engine splat plugin or check KHR_gaussian_splatting support.
- **Routed from** [game-tech-router](../game-tech-router/SKILL.md): load it first when you are unsure which skill applies.
<!-- END GENERATED: related -->
