---
name: multiview-ai-texture-projection
description: Use when a mesh or character needs a unique painted texture from images, by painting clay views of an untextured AI mesh (GLB/OBJ) with an image model and projecting to UVs. Reconstructed, untested. Not for UV-less meshes (use xatlas-uv-unwrap first) or tileable PBR (use material-maker).
---

# Multi-view AI texture projection ("clay views → image model → photogrammetry-style projection")

The idea: an image model paints the **look** of a model from many angles. A projection step then puts that paint onto the **surface** of a mesh that already exists. The mesh itself is not regenerated. The image model can also produce consistent frame sequences for one region (for example an eye opening and closing), which become an animated texture.

Source of the idea: @JungleSilicon on X, Dec 8–9, 2026 (links at the bottom). The author published no code or prompts. The steps below combine the author's replies with standard multi-view texture projection, and have not been run end to end.

## When to use
- You have an untextured mesh (AI-generated or procedural) and want a styled texture or UV color map on it.
- You want the output as a textured mesh **or** as Gaussian splats.
- You want small animated surface details (blink, glow pulse) as a flipbook of texture frames.

Don't use it to create or fix geometry. The author: "the nano banana part doesn't make the mesh itself".

## Prerequisites
- An untextured mesh (GLB/OBJ). It needs a UV layout for a mesh texture output. If it has none, unwrap it first. Ink Studio has `mesh-uv prepare`, and Blender has Smart UV Project.
- A renderer that can output:
  - a flat grey/"clay" shading of the mesh, and
  - per-view camera parameters (position, orientation, FOV or ortho scale), plus depth and normal buffers if possible.
  Any renderer works: Blender, three.js, or Ink Studio (`npx ink-studio turn model.js --n 8` renders a turntable).
- An image model with strong multi-image consistency and multi-reference input. The source used Google **Nano Banana 3** (`gemini-nano-banana-3`) through the Gemini API or app. It's paid only: $0.0336 per 1K output image, $0.0504 per 2K, and Batch is half price.
- An optional style reference image.
- A projection/baking tool: Blender projection painting, a custom script, or a research pipeline.

## Procedure

### A. Base texture
1. **Get the mesh.** Generate it (Tripo, Meshy or Hunyuan3D) or build it procedurally. Keep it untextured.
2. **Plan camera views.** Cover the whole surface, including top, bottom and occluded areas (under arms, inside coats). The author used "like 50 perspectives" and said "you could do less". Start with about 12–24 views on a sphere around the object and add views where coverage is missing.
3. **Render clay views.** For each camera, save:
   - `clay_<id>.png`: flat grey render, no color texture
   - `cam_<id>.json`: camera extrinsics/intrinsics, image size
   - optionally `depth_<id>` and `normal_<id>` for occlusion checks and blending weights
4. **Paint each view with the image model.** Send the clay view, plus the style reference if you have one. A prompt template (**reconstructed, not the author's**):
   > Texture this exact clay 3D model in the style of the reference image. Keep the identical pose, camera angle, silhouette and proportions. Do not add or remove parts. Use flat, even lighting with no cast shadows or background.
   Gemini API shape (Interactions API, from Google's docs):
   ```python
   from google import genai
   import base64
   client = genai.Client()  # uses GEMINI_API_KEY from env; never print it
   def b64(p): return base64.b64encode(open(p, "rb").read()).decode()
   r = client.interactions.create(
       model="gemini-nano-banana-3",
       input=[
           {"type": "text", "text": PROMPT},
           {"type": "image", "data": b64("clay_07.png"), "mime_type": "image/png"},
           {"type": "image", "data": b64("style_ref.png"), "mime_type": "image/png"},
       ],
       response_format={"type": "image", "image_size": "2K"},
   )
   open("painted_07.png", "wb").write(base64.b64decode(r.output_image.data))
   ```
   `generateContent` with `inlineData` parts works too.
5. **Check alignment before projecting.** Overlay each painted view on its clay view (for example a 50% blend or edge diff). Reject or redo any view where the silhouette, pose or framing drifted. The model card lists "rare instances of persistent subject pose" issues and imperfect consistency.
6. **Project painted views onto the mesh (UV space).** For each texel:
   - Find the 3D surface point and its normal.
   - For each view, project the point into that view's camera. Skip it if the view can't see it (depth test against `depth_<id>`) or if it faces away (normal · view direction ≤ 0).
   - Weight each contributing view by cos(normal, view direction)^α. Higher α favors the most head-on view.
   - Write the weighted average color into the UV texture.
   This is the standard back-projection formula used by WonderTex and synchronized multi-view diffusion texturing.
7. **Fill gaps.** Find texels no view covered, render new clay views aimed at them, paint those, and project again. Or inpaint in UV space.
8. **Detail pass for soft areas.** Crop or isolate the part (a zoomed clay render, or Nano Banana 3's object isolation / mask editing, which keeps unmasked pixels unchanged). Paint it at higher resolution and project it back over that region only.
9. **Fix seams.** Look for mismatches at UV island borders and where views overlap. The author: point the issues out "to the agent / nano banana 3 and iterate".
10. **Choose the output.**
    - **Textured mesh:** bake to the UV atlas and export GLB.
    - **Gaussian splats:** color the splats from the projected paint ("or render with splats").

### B. Animated texture (for example a blink)
1. Pick the region (eye area). Get a close-up crop of the finished painted surface there.
2. Ask the image model for a **sequence of consistent frames** that change only the animated part. Example (**reconstructed**): "Using this eye crop, make 3 frames: eye open, half-closed, fully closed. Keep everything else identical: same crop, framing, fur, lighting and colors."
3. Align the frames to each other and to the base texture. Use the same crop box, and check with a difference image that only the eyelid changes.
4. Put the frames on the model as a small patch: a surface decal, a UV sub-region swap, or a splat patch. The source's viewer has a "DETAIL DECALS" mode, but the exact mechanism is unconfirmed.
5. Drive playback from a control or timer (the source viewer has BLINK and AUTO BLINK). Use a short half-closed frame for a natural blink.
6. Expect lip-sync and mouth motion to be harder. The author said "moving lips is harder".

## Checks / verification
- **Silhouette match:** painted view vs clay view. The outlines should overlap.
- **Coverage:** the share of UV texels hit by at least one view. Aim for ~100% on visible surfaces and list the gaps.
- **Seams:** orbit the model and look for color jumps at view boundaries and UV island edges.
- **Style:** compare with the style reference.
- **Geometry unchanged:** triangle count and positions match the input mesh.
- **Animation:** play the frames. Only the intended part should move, with no jitter in the surrounding texture.
- **Cost:** count image-model calls, including retries. At 1K, 50 views ≈ $1.68 in output cost, plus input tokens.

## Pitfalls
- Views that drift in pose or camera cause ghosting and double edges when projected. Always run the alignment check.
- Too few views leave gaps, especially in concave or occluded areas.
- Baked lighting or shadows in the painted views get projected as texture. Ask for flat lighting.
- A bad mesh stays bad. This only changes the surface color.
- UV island borders can show seams. Iterate on the flagged spots.
- Don't confuse this with UV unwrapping. Projection fills a texture. The UV layout has to exist already, or be made with a separate unwrap.
- Costs add up with many views and retries. Get the owner's OK before large paid batches.

## Sources
- Main post (animated eye texture): https://x.com/JungleSilicon/status/2130555948204998889
- Quoted post (clay views → UV map / splats, detail zoom): https://x.com/JungleSilicon/status/2130513074264387584
- Eye-frame grid: https://x.com/JungleSilicon/status/2130556119030596059
- Author on ~50 perspectives + style ref + photogrammetry: https://x.com/JungleSilicon/status/2130734756480622895 · https://x.com/JungleSilicon/status/2130733593504964665 · https://x.com/JungleSilicon/status/2130552210463531511
- Author: "paints each view and then uses photogrammetry techniques": https://x.com/JungleSilicon/status/2130559333796889015
- Author: iterating to fix issues: https://x.com/JungleSilicon/status/2130794953790120392
- Author: lips harder: https://x.com/JungleSilicon/status/2130587640953192769
- Nano Banana 3 model page and pricing: https://aistudio.google.com/docs/models/gemini-nano-banana-3
- Nano Banana image generation docs (API examples, 14 references): https://aistudio.google.com/docs/image-generation
- Nano Banana 3 model card (limitations): https://deepmind.google/models/model-cards/nano-banana-3/
- Multi-view back-projection math: https://arxiv.org/html/2311.12891 · https://doi.org/10.1109/tvcg.2026.3673926
- Ink Studio (author's renderer, MIT): https://github.com/siliconjungle/shapeshift-labs-ink-studio
- Blender projection painting: https://www.versluis.com/2021/10/blender-projection-painting/

## Example calls

<!-- BEGIN GENERATED: calls -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

- "Texture this AI-generated creature GLB in the style of my concept art" → render clay views, paint each with the image model, check alignment, project into UV space.
- "Make a 3-frame blink for the character's eyes" → Procedure B (animated texture) on a crop of the finished texture.

Worked examples: [AI-generated GLB into Godot with colliders and a navmesh](https://github.com/Tarzelf/game-tech-agent-skills/blob/v1.1.0/examples/01-ai-glb-to-godot.md)
<!-- END GENERATED: calls -->

## Related skills

<!-- BEGIN GENERATED: related -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

**Takes:**

- `mesh.uv`: Mesh with a clean, non-overlapping UV0

**Produces:**

- `mesh.textured`: Textured GLB with a baked UV texture
- `splat`: Gaussian splat file in PLY, SPZ, SPLAT, KSPLAT or SOG

**Where to go next, and when:**

- **Requires** [xatlas-uv-unwrap](../xatlas-uv-unwrap/SKILL.md): the mesh has no UV layout; a mesh texture output needs UVs first.
- **Next** [meshoptimizer](../meshoptimizer/SKILL.md): the textured GLB is ready and needs simplification, LODs or gltfpack.
- **Next** [gltf-transform-pipeline](../gltf-transform-pipeline/SKILL.md): the textured GLB needs texture resizing, KTX2/WebP or validation.
- **Next** [gaussian-splat-rendering](../gaussian-splat-rendering/SKILL.md): you chose splat output and show it on the web with three.js.
- **Instead** [material-maker](../material-maker/SKILL.md): you want tileable procedural PBR instead of a unique painted texture.
- **Instead** [splat-real-human](../splat-real-human/SKILL.md): you want a photoreal person splat from one photo instead of a splat painted from mesh views.
- **Routed from** [game-tech-router](../game-tech-router/SKILL.md): load it first when you are unsure which skill applies.
<!-- END GENERATED: related -->
