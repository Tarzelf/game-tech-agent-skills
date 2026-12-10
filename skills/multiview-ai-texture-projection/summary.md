# Research summary: @JungleSilicon, "nano banana 3" for texturing and animated textures on 3D models

Researched Wed Dec 9, 2026 (ET). Sources are linked inline. **Unverified** marks anything inferred rather than stated by a source.

## 1. The post

- **Post:** https://x.com/JungleSilicon/status/2130555948204998889
- **Author:** Silicon Jungle (@JungleSilicon). The bio reads "staff ai engineer at @latitudegamesai, ex @githubnext, @replit, @tldraw". Followers: 13,124. (X API, get_posts_by_id)
- **Posted:** Dec 9, 2026, 1:51 AM ET (API `created_at` 2026-12-09T06:51:36Z)
- **Text:** "you can use nano banana 3 to create animated textures for your models. here it's generating the frames for the eye animation." It has a 63-second video and quotes an earlier post.
- **Metrics (X API, first read):** impressions 64,608 · likes 1,236 · bookmarks 1,284 · reposts 57 · replies 28 · quotes 3. A later read showed impressions 64,658.

**Quoted post:** https://x.com/JungleSilicon/status/2130513074264387584
- **Posted:** Dec 8, 2026, 11:01 PM ET (API 2026-12-09T04:01:14Z)
- **Text:** "if you generate a model, then feed the clay version of it into nano banana from different perspectives, you can uv map it! (or render with splats) for low detail parts you can isolate or zoom in and generate higher detail textures."
- **Metrics:** impressions 108,810 · likes 737 · bookmarks 841 · reposts 37 · replies 35 · quotes 3.

**Author follow-up in the thread:** "here's the eye animation." It attaches a 2×3 grid image. Both rows show the same eye going open → half-closed → closed. https://x.com/JungleSilicon/status/2130556119030596059

## 2. What the technique is, in plain words

It's a way to **texture an existing 3D mesh with an image model**. The mesh does not change.

1. **Start with an untextured ("clay" or "grey") mesh.** It can be AI-generated or procedural. The author says "the mesh was made in huang" for the character. I believe "huang" means Tencent Hunyuan3D, but that's **unverified**. The rocks and mushrooms were "proc gen using codex". The author also suggests "tripo or meshy to make the base mesh".
   - https://x.com/JungleSilicon/status/2130737052669096255
   - https://x.com/JungleSilicon/status/2130805234884833783
   - https://x.com/JungleSilicon/status/2130786536438604172
2. **Render the clay mesh from many camera angles.** In two replies the author says "like 50 perspectives" / "from like 50 perspectives". Elsewhere: "with this i made like 50 images. i think you could do less though."
   - https://x.com/JungleSilicon/status/2130734756480622895
   - https://x.com/JungleSilicon/status/2130733593504964665
   - https://x.com/JungleSilicon/status/2130552210463531511
3. **Give Nano Banana 3 the clay views plus a style reference image.** It paints each view in the target style while keeping the shape, pose and camera of the clay render. The author says "it's just got crazy image consistency so you can do all sorts of animation and modelling tricks (photogrammetry) with it."
   - https://x.com/JungleSilicon/status/2130733593504964665
   - https://x.com/JungleSilicon/status/2130589597281538545
   - https://x.com/JungleSilicon/status/2130563964102951418
4. **Project the painted views back onto the mesh "using photogrammetry techniques".** The author: "it paints each view and then uses photogrammetry techniques to paint the mesh." Also: "the pixel colors were projected onto them (creating the uv map)".
   - https://x.com/JungleSilicon/status/2130559333796889015
   - https://x.com/JungleSilicon/status/2130736822032728471
5. **Optional output: Gaussian splats instead of a mesh texture.** For the rocks: "the pixel colors were projected onto them". For mushrooms: "proc gen -> uv mapped with nano banana 3 -> rendered with splats".
   - https://x.com/JungleSilicon/status/2130736822032728471
   - https://x.com/JungleSilicon/status/2130780915857305742
6. **Detail pass:** "for low detail parts you can isolate or zoom in and generate higher detail textures."
   - Quoted post above.
7. **Animated textures:** Nano Banana 3 generates a sequence of consistent frames for one region, here the eye going from open to closed. The viewer swaps those frames to make a blink. The author, on what Nano Banana generated: "the blinking. also nano banana is doing 'all of the uv' texturing from many different angles like photogrammetry."
   - https://x.com/JungleSilicon/status/2130607566053163106
   - https://x.com/JungleSilicon/status/2130556119030596059

**Clarifications from the author in replies:**
- It does **not** create the mesh: "the nano banana part doesn't make the mesh itself, uv maps & it textures it, likely depends on what the mesh looks like to begin with." It also doesn't fix a bad mesh: "the mesh was genned in huang (so it's not good). despite the bad mesh the texturing of nano banana is *good*."
  - https://x.com/JungleSilicon/status/2130737508724113614
  - https://x.com/JungleSilicon/status/2130735397110153607
- **Seams/UV islands:** a replier noted image models "have problems to understand the connections between the limits of each UV islands" but said this was "far better than the previous image generation models". The author: "it's pretty easy to fix the issues though. you usually just need to point them out to the agent / nano banana 3 and iterate."
  - https://x.com/Evandro_miguel_/status/2130794328926925288
  - https://x.com/JungleSilicon/status/2130794953790120392
- **Any image model?** Asked "can't you use any image model for this?", the author: "to generate uvs for an untextured mesh? try it. none will turn out like this."
  - https://x.com/JungleSilicon/status/2130609618430869840
- **Lips:** "mm moving lips is harder".
  - https://x.com/JungleSilicon/status/2130587640953192769
- **Viewer / renderer:** "i'm using ink studio for the rendering … but this nano banana technique is just a standalone experiment." The rigging answer was "codex :)".
  - https://x.com/JungleSilicon/status/2130733826662117487
  - https://x.com/JungleSilicon/status/2130737797564866731

## 3. What the videos show (my frame-by-frame check)

- **Quoted-post video (hooded character, 42 s):** The viewer has buttons **COVERED SPLATS · GRAY SURFACE · TEXTURED MESH · FRONT · ABOVE · BELOW**. The clip switches between the painted result from many angles and a plain grey/clay version of the same mesh. That fits "render the clay mesh from many views". It never shows the Nano Banana prompt or the projection step.
- **Main-post video (goat, 63 s):** The viewer has **GAUSSIAN SPLATS · CLAY MESH · PAINTED MESH · FUR · DETAIL DECALS · FRONT · ABOVE · BELOW**. The control panel has **BLINK**, **AUTO BLINK**, "Eyes left / right", "Eyes up / down", head tilt, foot IK and an Animation dropdown (Idle / Sit). Frames sampled at 4 fps show the goat's eye closing and reopening, so the blink is visible in the video. Despite the post text "here it's generating the frames", neither video shows a Nano Banana generation UI. The frames themselves are in the follow-up image.

## 4. Nano Banana 3: what it is, access, cost

- Google's image generation and editing model, model id `gemini-nano-banana-3`. Announced Dec 8, 2026. It adds transparent backgrounds, layer splitting, object isolation, multi-turn and subject consistency, and native 1K/2K with upscale to 4K/8K.
  - https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/
  - https://aistudio.google.com/docs/models/gemini-nano-banana-3
- **Inputs:** text, image and video. Up to 14 reference images per request.
  - https://docs.cloud.google.com/gemini/platform/models/guides/gemini-nano-banana-3
  - https://aistudio.google.com/docs/image-generation
- **Useful features for this workflow:** hard mask editing that keeps unmasked pixels unchanged, and object segmentation / cutouts on transparent backgrounds. These map to the author's "isolate or zoom in" detail pass.
  - https://aistudio.google.com/docs/models/gemini-nano-banana-3
- **API price (no free tier):** input $1.50 per 1M tokens. Image output $30 per 1M tokens, which works out to $0.0336 per 1K image, $0.0504 per 2K, $0.113 per 4K and $0.3402 per 8K. Batch is half price.
  - https://aistudio.google.com/docs/models/gemini-nano-banana-3
  - Rough estimate (**my math, not a quote**): 50 painted views at 1K ≈ 50 × $0.0336 ≈ $1.68 in output cost, plus input tokens for the clay and style images. Retries add to this.
- **Known limitations (model card):** "Character consistency is not always perfect between input images and generated output image". Also partial instruction following in masked/doodle edits, occasional left/right confusion, and limits in "3D reasoning".
  - https://deepmind.google/models/model-cards/nano-banana-3/
- **Rollout:** one replier wrote "Still not rolled out here…", so availability may vary by account or region. Anecdotal.
  - https://x.com/neocronomicon/status/2130595909503238238

## 5. How the projection step works (standard technique, the author's exact code is not public)

The author never published code, prompts or a tutorial. Several repliers asked for a guide and got "just throw both the threads at the agent". So this section is the **standard** multi-view-to-texture method from the research literature. It is **not** confirmed to be the author's implementation.
- https://x.com/JungleSilicon/status/2130603057335676955

- **Back-projection with cosine-weighted blending.** Each painted view is mapped into the mesh's UV texture space. Where views overlap, texels are blended with weights based on the cosine between the viewing direction and the surface normal, so views that face the surface count more. WonderTex and "Text-Guided Texturing by Synchronized Multi-View Diffusion" both describe this formula.
  - https://doi.org/10.1109/tvcg.2026.3673926
  - https://arxiv.org/html/2311.12891
- **Filling gaps.** Texels no view covered are filled by picking new views and inpainting them, conditioned on the texture already there (WonderTex).
  - https://doi.org/10.1109/tvcg.2026.3673926
- **Manual equivalent in Blender:** projection painting / "Project from View" UV projection from camera views.
  - https://docs.blender.org/manual/en/latest/modeling/meshes/editing/uv.html
  - https://www.versluis.com/2021/10/blender-projection-painting/

## 6. Renderer: Ink Studio

- The author open-sourced Ink Studio (MIT): "a JavaScript toolkit for sculpting signed-distance solids, baking them into pixel-art Gaussian splats". It renders from Node/CLI or WebGL 2 and supports GLB export and mesh import. The repo is https://github.com/siliconjungle/shapeshift-labs-ink-studio
  - README: https://github.com/siliconjungle/shapeshift-labs-ink-studio
- I cloned it (commit 42e6c03, Dec 10, 2026 AEST) and searched for "photogram", "nano banana" and "clay". **I found no documented Nano Banana texturing pipeline.** There are related pieces: view-weighted "paint corrections" layers (`src/paint-corrections.js`), surface decals, and face "transition cels" for sprite blinks (`docs/impostor-atlases.md`). None of them is documented as this workflow. This matches the author's "standalone experiment".

## 7. Alternatives

| Option | What it does | Notes |
| --- | --- | --- |
| Dedicated 3D generators' built-in texturing (Hunyuan3D-Paint, Tripo, Meshy) | Texture a mesh in one tool | Hunyuan3D-Paint is "a mesh-conditioned multi-view diffusion model for PBR material generation". The author argues the Nano Banana route gives "a lot more control". https://arxiv.org/html/2506.15442 · https://x.com/JungleSilicon/status/2130786536438604172 |
| Research multi-view texturing (WonderTex, MVPaint, MD-ProjTex) | Synchronize diffusion across views in UV space | Open research code, heavier setup. Links in §5. |
| Manual projection painting (Blender) | Project painted images from cameras onto UVs | Full control, manual. https://www.versluis.com/2021/10/blender-projection-painting/ |

## 8. Gaps / unverified

- No public prompt, code, camera layout, projection parameters or repo for the technique. The step-by-step in SKILL.md is reconstructed from the author's replies plus standard multi-view projection. It has **not** been run.
- "huang" = Hunyuan3D is my guess.
- How the eye frames are placed on the model (decal, UV swap or splat patch) and how they're timed is not stated. The viewer's "DETAIL DECALS" button and BLINK control suggest a decal-style patch (**unverified**).
- Whether UV unwrapping happens at all is disputed in the replies. The author says "uv maps & it textures it". A replier argued it's photogrammetry-like projection. The two are compatible if the mesh already has UVs and colors are baked into them.
- Nano Banana 3 prompts for animation frames are not published.
