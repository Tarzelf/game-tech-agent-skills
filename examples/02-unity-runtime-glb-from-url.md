# Unity: load a GLB from a URL at runtime

Type: positive

## Task

The user says:

> Our Unity 6 game lets players load models from a URL at runtime. Set up glTF loading, and make sure the models don't render pink in the player build.

## Decision

[game-tech-router](../skills/game-tech-router/SKILL.md):
- **Step 0 (built-in?)** No Step 0 row matches runtime glTF loading in Unity, so load a skill.
- **Goal** remote `glb.validated` → `scene.engine` at runtime. **Engine** Unity 6. **Constraint** compressed files need glTFast's optional decoder packages, and builds need shader variants.

## First action

The agent loads `game-tech-router`, finds no built-in, then loads [gltf-transform-pipeline](../skills/gltf-transform-pipeline/SKILL.md) and runs `gltf-transform validate in.glb` on a sample model, so later loader errors can't be blamed on the asset.

## Chain

1. [gltf-transform-pipeline](../skills/gltf-transform-pipeline/SKILL.md): validate the sample assets you serve, so loader errors aren't asset errors.
2. [unity-gltfast-import](../skills/unity-gltfast-import/SKILL.md): install glTFast, load from the URL, and set up shader variants for builds.

## Commands

```bash
gltf-transform validate in.glb
```

```csharp
gameObject.AddComponent<GltfAsset>().Url = "https://example.com/model.glb";
```

Install `com.unity.cloud.gltfast` through Package Manager → *Install package by name…*. Add `com.unity.cloud.draco`, `com.unity.cloud.ktx` and `com.unity.meshopt.decompress` only if your files use those compressions. For full control, use the `GltfImport` sample in the skill (`Load`, then `InstantiateMainSceneAsync`).

## Expected output

- The model appears under the GameObject at runtime, in Play mode and in a player build.
- A `ShaderVariantCollection` listed under *Preloaded Shaders*.

## Verify

- Build a player (not just Play mode) and confirm materials render, not pink.
- The logger shows no errors. `Load` returning `true` alone isn't proof, because partial loads also return `true`.
