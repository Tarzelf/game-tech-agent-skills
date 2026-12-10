# Web game: music that builds up with the action

Type: positive

## Task

The user says:

> My HTML5 game has no budget for big audio files. I want a looping track that adds drums when enemies spot the player and a lead line in the boss phase.

## Decision

[game-tech-router](../skills/game-tech-router/SKILL.md):
- **Step 0 (built-in?)** The browser can play audio files, but there's no licensed track here, and layers must follow gameplay.
- **Goal** `music.adaptive` driven by an intensity value. **Engine** web. **Constraint** small download, and the browser needs a user gesture before audio starts.

## First action

The agent loads `game-tech-router`, then loads [walzer-adaptive-music](../skills/walzer-adaptive-music/SKILL.md) and runs `npm install walzerjs` in the game project.

## Chain

1. [walzer-adaptive-music](../skills/walzer-adaptive-music/SKILL.md): write the song as code with intensity thresholds, play it with the WASM player, and drive `setIntensity` from gameplay.

## Commands

```bash
npm install walzerjs
```

The two blocks below are key lines, not complete files. Copy the full song and player code from the [skill](../skills/walzer-adaptive-music/SKILL.md). `battle` is your song, and `onEnemySpotted` and `onBossPhase` stand for your own game events.

```js
import { chord, degree, song, sound } from "walzerjs";
  { pad, 0.35: { kick, snare }, 0.75: { lead } },   // numbers = intensity thresholds
```

```ts
import { play } from "walzerjs";
  const player = await play(battle, { intensity: 0.3, base: "/walzer/" });
  onEnemySpotted(() => player.setIntensity(0.5));
  onBossPhase(()    => player.setIntensity(0.9));
```

In the Walzer repo, render a WAV to listen with `npm run render -- song.music.js --wasm`, and add `--intensity=0.2` / `--intensity=0.95` to hear the layers.

## Expected output

- A `.music.js` song, the player started from a button click, and layers that enter at intensity 0.35 and 0.75.
- `public/engine/` (`worklet.js`, `music-engine.wasm`) copied into your static files, shipped with `LICENSE` and `public/THIRD_PARTY_NOTICES.txt`.

## Verify

- `validateScore(score)` returns `[]`.
- The rendered WAV doesn't clip, and the loop wraps with no gap or click.
- Check the Licensing section of the skill before you ship a song or a build.
