---
name: unity-gltfast-import
description: Use when a Unity 6 project imports glTF/GLB in the Editor or loads it at runtime from a URL, file or bytes with glTFast (com.unity.cloud.gltfast), including the Draco, KTX2/Basis and Meshopt packages, pink materials in player builds (missing shader variants) and "Multiple scripted importers" errors. Not for Godot (use godot-asset-import) or FBX pipelines already working with Unity's native importer.
---

# Unity glTFast: glTF import and runtime loading for Unity

glTFast imports glTF 2.0 into Unity both in the Editor (as prefabs, via a `ScriptedImporter` registered as the default for `.gltf`/`.glb`) and at runtime (`GltfImport`). It also exports glTF.

| | |
| --- | --- |
| Repo | https://github.com/Unity-Technologies/com.unity.cloud.gltfast |
| Docs | https://docs.unity3d.com/Packages/com.unity.cloud.gltfast@latest/ |
| License | Apache-2.0 |
| Version | Package `com.unity.cloud.gltfast`. Source `main` declares `6.20.1-pre.1` for Unity `6000.0`+ (commit 2026-08-25). The docs site lists 6.21 and a 7.0 line. GitHub tags stop at `v6.0.0-pre.2`, so install the version Package Manager offers and check its changelog |
| Platforms | All Unity player platforms, URP / HDRP / Built-in RP |

## When to use

- Bringing optimized GLBs (from `gltf-transform-pipeline` / `meshoptimizer`) into Unity.
- Runtime loading of user or remote content (UGC, live-ops assets, AI-generated models).

## When not to use

- FBX-centric pipelines with Unity's native importer already working.
- Godot projects: see `godot-asset-import`.
- If you need Unity's built-in glTF importer behavior from other packages: only one default importer per extension is allowed (see pitfalls).

## Install

Package Manager → ➕ → *Install package by name…* → `com.unity.cloud.gltfast`.

Optional packages (from `installation.md`):
- `com.unity.cloud.draco` for `KHR_draco_mesh_compression`
- `com.unity.cloud.ktx` for `KHR_texture_basisu`
- `com.unity.meshopt.decompress` for `EXT_meshopt_compression`
- Built-in modules: Image Conversion, Unity Web Request Texture, Animation, Physics

## Editor import

Copy `.glb` (or `.gltf` plus its `.bin` and images, with relative paths unchanged) into `Assets/`. Select the asset to see import settings and warnings in the Inspector.

## Runtime loading (from `Runtime/DocExamples/LoadGltfFromMemory.cs`)

```csharp
using System;
using System.IO;
using System.Threading.Tasks;
using GLTFast;
using GLTFast.Logging;
using UnityEngine;

public class LoadModel : MonoBehaviour
{
    public async Task LoadGltfFile(string filePath)
    {
        var bytes = await File.ReadAllBytesAsync(filePath);
        var gltf = new GltfImport(logger: new ConsoleLogger());
        var settings = new ImportSettings { GenerateMipMaps = true, AnisotropicFilterLevel = 3,
                                            NodeNameMethod = NameImportMethod.OriginalUnique };
        if (await gltf.Load(bytes, new Uri(filePath), settings))   // URI resolves relative resources
            await gltf.InstantiateMainSceneAsync(transform);
        else
            Debug.LogError("Loading glTF failed!");
    }
}
```

Shortcut component: `gameObject.AddComponent<GltfAsset>().Url = "https://example.com/model.glb";`

Lifecycle: create `GltfImport` → `Load(...)` / `LoadFile` / `LoadStream` / `LoadGltfJson` → `InstantiateMainSceneAsync` or `InstantiateSceneAsync(parent, index)` as many times as needed → destroy instances → `Dispose()`.

## Performance tips

- Load once and instantiate many times, instead of re-loading per instance.
- Prefer KTX2/Basis textures with the KTX package for GPU-compressed upload.
- Customize through `IDownloadProvider`, `IMaterialGenerator` and `IInstantiator` instead of post-processing GameObjects.

## Common pitfalls

- **Shader variants in builds:** runtime import uses glTFast's shader graphs/shaders. Variants not included in the build render wrong or pink. Track the variants in the Editor, save a `ShaderVariantCollection` and add it to *Preloaded Shaders* (`ProjectSetup.md`).
- `Load` returning `true` only means no critical error. Partial loads (e.g. a failed texture) also return `true`, so check the logger.
- In the Editor and on iOS, file paths need a `file://` prefix when loaded via URL (UnityWebRequest).
- Compressed extensions fail unless the matching optional package is installed.
- Two packages claiming the default `.glb` importer cause "Multiple scripted importers…" errors. Demote one, or define `GLTFAST_FORCE_DEFAULT_IMPORTER_OFF`.
- Known issue: shared vertex accessors across meshes are duplicated (more memory).

## Verification

1. Import a validated GLB (`gltf-transform validate`). No Inspector errors.
2. Build a player (not just Play mode) and confirm materials render (shader variants).
3. Logger shows no errors for compressed assets.

## Sources

- Repo: https://github.com/Unity-Technologies/com.unity.cloud.gltfast
- Docs: https://docs.unity3d.com/Packages/com.unity.cloud.gltfast@latest/
- Runtime loading source doc: https://github.com/Unity-Technologies/com.unity.cloud.gltfast/blob/main/Packages/com.unity.cloud.gltfast/Documentation~/ImportRuntime.md
- Project setup (shader variants): https://github.com/Unity-Technologies/com.unity.cloud.gltfast/blob/main/Packages/com.unity.cloud.gltfast/Documentation~/ProjectSetup.md

## Example calls

<!-- BEGIN GENERATED: calls -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

- "Load user GLBs from a URL at runtime in Unity 6" → GltfImport.Load, then InstantiateMainSceneAsync; check the logger, not just the bool.
- "Runtime-loaded models render pink in the player build" → save a ShaderVariantCollection and add it to Preloaded Shaders.

Worked examples: [Unity: load a GLB from a URL at runtime](../../examples/02-unity-runtime-glb-from-url.md)
<!-- END GENERATED: calls -->

## Related skills

<!-- BEGIN GENERATED: related -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

**Takes:**

- `glb.optimized`: Simplified or compressed glTF/GLB
- `glb.validated`: glTF/GLB that passes the Khronos validator

**Produces:**

- `scene.engine`: Model imported into a Godot or Unity scene

**Where to go next, and when:**

- **Comes from** [meshoptimizer](../meshoptimizer/SKILL.md): target is Unity; install glTFast's Meshopt and KTX packages for compressed files.
- **Comes from** [gltf-transform-pipeline](../gltf-transform-pipeline/SKILL.md): the GLB validates and goes into Unity.
- **Next** [effekseer](../effekseer/SKILL.md): the imported scene needs authored VFX through the Effekseer Unity plugin.
- **Instead** [godot-asset-import](../godot-asset-import/SKILL.md): the project is Godot, not Unity.
- **Routed from** [game-tech-router](../game-tech-router/SKILL.md): load it first when you are unsure which skill applies.
<!-- END GENERATED: related -->
