# three.js: a captured Gaussian splat next to regular meshes

Type: positive

## Task

The user says:

> Show a captured `.spz` scan of a courtyard in our three.js web game, with our GLB props placed inside it, and keep it smooth on mobile.

## Decision

[game-tech-router](../skills/game-tech-router/SKILL.md):
- **Step 0 (built-in?)** three.js doesn't render Gaussian splats on its own, so load a skill.
- **Goal** `splat` + `glb.validated` → `web.scene`. **Engine** web/three.js. **Constraint** mobile budget, and splats have no collision surface.

## First action

The agent loads `game-tech-router`, then loads [gltf-transform-pipeline](../skills/gltf-transform-pipeline/SKILL.md) and compresses the GLB props with the `gltf-transform optimize` line in Commands, before it touches the splat.

## Chain

1. [gltf-transform-pipeline](../skills/gltf-transform-pipeline/SKILL.md): validate and compress the GLB props for the web.
2. [gaussian-splat-rendering](../skills/gaussian-splat-rendering/SKILL.md): render the splat with Spark beside the meshes.

## Commands

```bash
gltf-transform optimize in.glb out.glb --compress meshopt --texture-compress ktx2 --texture-size 1024
gltf-transform validate in.glb
npm install three @sparkjsdev/spark
```

```js
import { SparkRenderer, SplatMesh } from "@sparkjsdev/spark";
const spark = new SparkRenderer({ renderer });
const splat = new SplatMesh({ url: "./scene.spz" });
splat.quaternion.set(1, 0, 0, 0);                     // many captures are upside down vs three.js Y-up
```

Meshopt and KTX2 props need `MeshoptDecoder` and `KTX2Loader` on the three.js side.

## Expected output

- One three.js scene where the splat and the GLB props render together.
- A separate proxy mesh for anything the player collides with.

## Verify

- Orbit the camera: no sorting pops, no striping far from the origin.
- Meshes and splats occlude each other correctly.
- The scene holds your target FPS on the lowest target device.
