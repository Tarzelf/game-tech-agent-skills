# Unity: authored spell VFX with Effekseer

Type: positive

## Task

The user says:

> Our designer wants to author spell and hit effects once in a dedicated editor and play them in our Unity game, and later in a C++ tool.

## Decision

[game-tech-router](../skills/game-tech-router/SKILL.md):
- **Step 0 (built-in?)** Unity's VFX Graph or Shuriken is enough for simple effects. Here the effects are authored once and reused across engines, so load a skill.
- **Goal** `vfx.effect` from an editor, played in `scene.engine`. **Engine** Unity, then custom C++. **Constraint** one authoring tool for several runtimes.

## First action

The agent loads `game-tech-router`, then loads [effekseer](../skills/effekseer/SKILL.md) and reads its Unity plugin steps before the designer exports anything.

## Chain

1. [effekseer](../skills/effekseer/SKILL.md): author `.efkefc` effects in the Effekseer editor, play them with the Unity plugin, and reuse them with the C++ runtime.

## Commands

```bash
Effekseer -cui -in effect.efkefc -e out.efk            # export runtime binary
```

Download the editor and the matching `EffekseerFor*` Unity package from the Effekseer releases page, and follow the Unity help pages. This pack doesn't document the Unity-side API, so check upstream before coding against it. For the C++ tool, build the runtime from source as in the skill.

## Expected output

- `.efkefc` effects checked into the project with their textures, models, sounds and materials.
- The effect playing in Unity through the Effekseer plugin.

## Verify

- Play the effect in Unity and in the Effekseer editor, and compare them.
- Don't use `master` in production (upstream says not to). Pin a release.
