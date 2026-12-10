# Godot 4.4+ physics: no skill needed

Type: negative

## Task

The user says:

> My Godot 4.5 boxes jitter when stacked. Should I add the Jolt physics library to the project?

## Decision

[game-tech-router](../skills/game-tech-router/SKILL.md):
- **Step 0 (built-in?)** Yes. Godot 4.4+ has Jolt built in: Project Settings → Physics → 3D → Physics Engine → `Jolt Physics`. Current Godot docs say new projects use it by default.
- Stop here. Don't link Jolt yourself and don't load [jolt-physics](../skills/jolt-physics/SKILL.md), which is for custom C++ engines and tools.

## First action

The agent loads `game-tech-router`, reads the Step 0 row for Godot physics and stops. It runs no command and loads no other skill.

## Chain

None. Use the engine built-in.

## Commands

No commands. Change the project setting and tune your bodies in Godot.

## Expected output

- The project setting shows `Jolt Physics`, and no extra library or GDExtension was added.

## Verify

- Project Settings → Physics → 3D → Physics Engine reads `Jolt Physics`.
- The answer cites the Godot Jolt docs: https://docs.godotengine.org/en/stable/tutorials/physics/using_jolt_physics.html
