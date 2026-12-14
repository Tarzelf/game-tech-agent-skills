---
name: walzer-adaptive-music
description: Use when a web or native game needs small code-defined looping music whose layers fade with gameplay (setIntensity), written as Walzer songs and played by walzerjs WASM or Rust/C. Not for mastered tracks or FMOD/Wwise setups (use the engine built-in audio or that middleware).
---

# Walzer: adaptive game music as code

Walzer ("the three.js of audio") has two parts: a browser editor where you or an agent write a song and hear each edit live, and a small Rust engine that plays the finished song in your app (as WASM in an AudioWorklet, or natively as a Rust crate/C library). A song is a short JavaScript module that compiles to a JSON **score**.

| | |
| --- | --- |
| Upstream | https://github.com/DominikScholz/walzer |
| Editor | https://dominikscholz.github.io/walzer/ |
| Language reference | https://github.com/DominikScholz/walzer/blob/main/docs/API.md |
| License | MIT for Walzer's code, examples and self-made sounds. Third-party sounds/code keep their own licenses (see LICENSING.md) |
| npm | `walzerjs` 0.2.0 (published 2026-12-08) |
| Engine size | About 350 KB gzipped WASM, plus the samples a song uses (README) |
| Requirements | Node.js 22.12+ for the repo/editor; Rust only to change or build the native engine |

> **Upstream warning:** Walzer is at an early stage. The language, its function names and the notation inside strings may change between versions. Agents must read `docs/API.md` and `CHANGELOG.md` **of the version in use** before writing a song, and must not write from memory or from similar languages (Tidal Cycles/Strudel code does not run in Walzer). The repo's `main` branch already has unreleased score-format renames (e.g. `orbits`→`buses`, `cutoff`→`lpf` in `.set()`), so don't mix main-branch docs with npm 0.2.0.

## When to use

- Web/HTML5 or WASM games that want music without shipping large audio files.
- Adaptive music: layers enter as `setIntensity(0..1)` rises (combat, chase, boss).
- An agent should compose, check and iterate on music headlessly (compile to JSON, render to WAV).

## When not to use

- You already have licensed, mastered tracks: stream them with the engine's audio system.
- You need a DAW-grade production or vocals.
- A FMOD/Wwise pipeline is already in place.
- Your target can't run the WASM worklet or link the native lib (native C ABI is only built and tested on Linux so far, per NATIVE.md).

## Install

```bash
npm install walzerjs
```

From source (editor, CLI render, native engine):

```bash
git clone https://github.com/DominikScholz/walzer && cd walzer
npm ci
npm run dev                  # editor at http://127.0.0.1:4173
npm run native:build         # optional: Rust engine, libmusic_engine.so, music-render CLI
```

## Minimal integration

### 1. Write a song (`battle.music.js`, from the README/API intensity example)

```js
import { chord, degree, song, sound } from "walzerjs";

const pad   = chord("<Em7 Cmaj7>").voicing().sound("pad").gain(0.03);
const kick  = sound("bd ~ bd ~");
const snare = sound("~ sd ~ [sd sd]").gain(0.5);
const lead  = degree("7 [9 11] 12 ~").scale("E4:minor").sound("lead").gain(0.05);

export default song(
  { title: "Encounter", bpm: 132, bars: 4 },
  { pad, 0.35: { kick, snare }, 0.75: { lead } },   // numbers = intensity thresholds
);
```

Each constant is a named track. Tracks under a number join when intensity reaches it. Tracks written directly always play. `.during("2-4 6-8")` limits a track to those bars (from 0, end excluded).

### 2. Play it in a web game

```ts
import { play } from "walzerjs";
import battle from "./battle.music.js";

startButton.onclick = async () => {          // browsers need a user gesture first
  const player = await play(battle, { intensity: 0.3, base: "/walzer/" });
  onEnemySpotted(() => player.setIntensity(0.5));
  onBossPhase(()    => player.setIntensity(0.9));
};
```

`Player` class methods: `load`, `play(from)`, `pause`, `resume`, `seek`, `setIntensity`, `setTrackLevel(name, level)`, `update(song)` (swap at the next bar), `position`, `loops`, `ended`, `analyser`, `dispose`; plus `warnings` / `missing`. Options: `base`, `audio`, `cache`, `context`, `output`, `intensity` (default 0.7), `onProgress`.

Production: copy `public/engine/` (`worklet.js`, `music-engine.wasm`) into your static files and point `base` at it; ship `LICENSE` and `public/THIRD_PARTY_NOTICES.txt` with it. Samples are fetched from a commit-pinned URL (`AUDIO_URL`) unless you serve a copy of `public/audio/` and set `audio`.

### 3. Native game (Rust or C)

```rust
use music_engine::Engine;
let mut music = Engine::from_json(&score_json, 48_000.0)?;  // load thread; match mixer rate
music.set_intensity(0.3);
music.process(&mut output);   // audio thread: even-length interleaved stereo f32
```

C ABI: `native/music_engine.h`, example `native/examples/host.c`; functions include `music_load`, `music_render`, `music_intensity`, `music_track_trim`, `music_error_ptr`/`music_error_len`. Optional Firewheel 0.14 node behind the `firewheel` feature (pulls in `triple_buffer`, which is MPL-2.0; see Licensing below).

## Agent workflow (from API.md)

1. Read `docs/API.md` + `CHANGELOG.md` for the installed version.
2. Start from `examples/` or the song above; one constant per track; write chords once.
3. Compile and check:
   ```ts
   import { compileProgram, evaluate, validateScore } from "walzerjs";
   const program = evaluate(source);                 // throws EvaluationError with line/column
   const { score, warnings } = compileProgram(program);
   console.log(score.bars, score.events.length, program.warnings, warnings);
   console.log(validateScore(score));                // [] when valid
   ```
4. Render and listen (in the repo): `npm run render -- song.music.js --wasm` → WAV in `artifacts/`; add `--intensity=0.2` / `--intensity=0.95` to hear layers. Native: `./target/release/music-render score.json out.wav 48000 0.7 public/audio --loops 2` to check the loop wrap.
5. Check levels (no clipping), that the loop wrap has no gap or click, and keep the `seed` fixed when comparing.

Compilation is deterministic for a given source and seed. Avoid `Math.random()` / `Date.now()` in songs.

## Key concepts

- Parts: `note()`, `sound()`, `degree()`, `chord()`, combined with `stack()`. One notation string = one bar.
- Methods: rhythm (`.fast()`, `.struct()`, `.every()`), pitch (`.scale()`, `.voicing()`, `.inversion()`, `.transpose()`), sound (`.sound()`, `.lpf()`, `.room()`, `.duck()`, `.gain()`).
- `song()` options: `title`, `bpm` (20–999), `bars` (≤1024), `seed`, `loop`, `polyphony`, `each`, `master` (`gain`, `dc`, `limiter`, `ceiling`, `compressor`).
- Limits: ≤32 tracks, 16 buses, 100,000 notes per score.

## Performance tips

- Only the samples a song uses are fetched (about 0.5–8 MB FLAC for the examples), then cached in Cache Storage (`cache: "walzer-samples"`).
- Native `Engine::process` allocates nothing after load. Never load, lock or drop an engine in the audio callback; send intensity changes through a command queue.
- Use `player.update(song)` for bar-aligned song changes instead of disposing and recreating.

## Common pitfalls

- Audio won't start without a user gesture (browser autoplay policy).
- **Licensing:** see the Licensing section below before you ship a song or a build.
- `evaluate()` in Node isn't a sandbox; run only trusted song code. `play()` with a code string uses `new Function`.
- Score format changes between versions: recompile scores after upgrading.
- Packed JSON (samples inline) is about 8× WAV size and capped at 64 MiB. Ship score + PCM separately for long samples.

## Licensing

From Walzer's [`docs/LICENSING.md`](https://github.com/DominikScholz/walzer/blob/main/docs/LICENSING.md) (checked Dec 9, 2026):

- **Walzer itself:** Walzer's own code, example songs and self-made samples are MIT. The bundled third-party sounds are CC0, Unlicense or MIT. For the MIT ones, keep `THIRD_PARTY_NOTICES.txt` with your build.
- **Opt-in sound packs with no verified license: do not ship them.** Songs can load Dirt-Samples (`samples('github:tidalcycles/dirt-samples')`) and the drum machines pack (`samples('github:geikha/tidal-drum-machines')`). Dirt-Samples has no collection-wide license, and the drum machines pack publishes none. Walzer never bundles them, and it fetches them from GitHub at runtime. Don't ship songs, or exported WAVs or score JSON, that use these packs. Replace those sounds with bundled ones first. `CompileResult.sources` lists each fetched sample's URL and license (`mixed/unverified: …` or `none published (fetched at runtime)`), so a build step can reject them.
- **Firewheel feature and MPL-2.0:** the Rust engine's optional `firewheel` feature pulls in `triple_buffer`, which is MPL-2.0. Firewheel itself is MIT OR Apache-2.0. The browser build and the default native build don't include it. MPL-2.0 is file-level copyleft: if you ship a build with this feature, the `triple_buffer` files stay under MPL-2.0. That means you must keep their license notices and make the source of those files, including any changes you make to them, available under MPL-2.0. The rest of your app doesn't have to be MPL-2.0. Leave the feature off if you don't want that obligation.

## Verification

1. `validateScore(score)` returns `[]` and `warnings` is empty.
2. Rendered WAV at intensity 0.2 vs 0.95 differ audibly (upper layers present only at high intensity).
3. A two-loop native render has no click at the wrap.
4. In the browser, `player.missing` is empty after `load`.

## Sources

- README: https://github.com/DominikScholz/walzer
- Language reference: https://github.com/DominikScholz/walzer/blob/main/docs/API.md
- Native integration: https://github.com/DominikScholz/walzer/blob/main/docs/NATIVE.md
- Licensing: https://github.com/DominikScholz/walzer/blob/main/docs/LICENSING.md
- Changelog: https://github.com/DominikScholz/walzer/blob/main/CHANGELOG.md
- npm: https://www.npmjs.com/package/walzerjs

## Example calls

<!-- BEGIN GENERATED: calls -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

- "Music in my web game should build up as enemies close in" → write a song with intensity thresholds, play() it, call setIntensity from gameplay.
- "Compose and check a loop headlessly" → evaluate, compileProgram and validateScore, then npm run render -- song.music.js --wasm.

Worked examples: [Web game: music that builds up with the action](https://github.com/Tarzelf/game-tech-agent-skills/blob/v1.1.0/examples/06-web-adaptive-music.md)
<!-- END GENERATED: calls -->

## Related skills

<!-- BEGIN GENERATED: related -->
<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

**Takes:**

- nothing upstream; start here

**Produces:**

- `music.adaptive`: Adaptive music score with intensity layers

**Where to go next, and when:**

- **Built into Godot:** you have licensed, mastered tracks; stream them with Godot's own audio system.
- **Built into Unity:** you have licensed, mastered tracks or an FMOD/Wwise pipeline; keep using it.
- **Built into Unreal:** you have licensed, mastered tracks or a Wwise pipeline; keep using it.
- **Routed from** [game-tech-router](../game-tech-router/SKILL.md): load it first when you are unsure which skill applies.
<!-- END GENERATED: related -->
