# One photo of a person to a Gaussian splat, viewed on the web

Type: positive

## Task

The user says:

> Turn this full-body photo of a test subject into a 3D splat I can spin in our three.js page. I don't have FAL, but I have Colab.

## Decision

[game-tech-router](../skills/game-tech-router/SKILL.md):
- **Step 0 (built-in?)** No engine turns one photo into a splat, so load a skill.
- **Goal** `image.person` → `splat` → `web.scene`. **Constraint** experiment only: HumanOrbit has no license and the VGGT weights are non-commercial.

## First action

The agent loads `game-tech-router`, then loads [splat-real-human](../skills/splat-real-human/SKILL.md) and checks the photo: full body, feet in frame, plain backdrop.

## Chain

1. [splat-real-human](../skills/splat-real-human/SKILL.md): one photo to a person splat `.ply`, on Modal or a Colab A100 80 GB.
2. [gaussian-splat-rendering](../skills/gaussian-splat-rendering/SKILL.md): show the cleaned splat with Spark.

## Commands

```bash
uv run pipeline/make.py alex --front my_photo.png            # your own photo: full body, feet in frame, plain backdrop
```

```python
# Cell 1: check the GPU and disk. Need an 80 GB A100 and >110 GB free.
!nvidia-smi
!df -h /
```

```js
import { SparkRenderer, SplatMesh } from "@sparkjsdev/spark";
const splat = new SplatMesh({ url: "./scene.spz" });
```

## Expected output

- `alex.ply`, cleaned in SuperSplat and exported as `.spz`.
- A three.js page where the person splat can be orbited.

## Verify

- The orbit video shows a full 360° turn with the person still.
- One body from every angle, no ghost limbs, and the head checked from the side for halos.
- The result stays an experiment and is not shipped.
