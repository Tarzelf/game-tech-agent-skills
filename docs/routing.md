<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->

# Routing: how a request reaches a skill

For agents and people. The single source is [`graph.yaml`](../graph.yaml); the same data is in [`dist-data/routing.json`](../dist-data/routing.json) for the page. Protocol for using skills: [agent-guide.md](agent-guide.md).

## Decision statechart

Every request starts at `Start` and ends in exactly one outcome: a skill (`Skill`), the engine's own feature (`EngineFeature`), or no skill applies (`NoSkill`). `Next` continues a chain and is not a new decision. Decisions from start to the first outcome are limited to 4 (built-in check, goal, engine, constraint).

```mermaid
stateDiagram-v2
  [*] --> S_start
  state "Start" as S_start
  state "Built-in check" as S_builtin
  state "Goal" as S_goal
  state "Engine" as S_engine
  state "Constraint" as S_constraint
  state "Alternative" as S_alternative
  state "Skill" as S_skill
  state "EngineFeature" as S_engine_feature
  state "NoSkill" as S_no_skill
  state "Next" as S_next
  state "Done" as S_done
  S_start --> S_builtin: router.steps[0]
  S_builtin --> S_engine_feature: a Step 0 row matches
  S_builtin --> S_goal: no Step 0 row matches
  S_goal --> S_engine: an I have X / I need Y pair is found
  S_goal --> S_no_skill: no pair is found
  S_engine --> S_constraint: skills filtered by engines (any matches every engine)
  S_engine --> S_no_skill: the engine filter leaves zero skills
  S_constraint --> S_skill: one skill is left
  S_constraint --> S_no_skill: zero skills are left after the constraint
  S_constraint --> S_alternative: an alternative.when matches
  S_alternative --> S_skill: the alternative is chosen
  S_skill --> S_next: a next.when matches the output artifact
  S_skill --> S_done: no next edge
  S_next --> S_skill: follow the next edge (a chain, not a new decision)
  S_engine_feature --> S_done: use the engine feature and load no skill
  S_no_skill --> S_done: say no skill applies
```

## Order of checks

0. **Built-in check.** Does the engine already do this job? If a Step 0 row in the router matches, use the engine feature and load no skill.
1. **Goal.** Which artifact do you have, and which one do you need? Look up the artifact pair in the router's I have X, I need Y table.
2. **Engine.** Godot 4, Unity 6, Unreal, web/three.js or a custom C/C++ engine? Drop skills whose engines list has neither your engine nor any.
3. **Constraint.** What can the next step read, must it be editable at runtime, and what about licence and platform? Pick between alternatives with their when line, then follow next edges.

## Ties and alternatives

- If more than one skill is left after the engine step, use the `when` line of the `alternative` edges between them. Each `when` names the case that picks the other skill.
- If the cases overlap, load the skill whose trigger matches the request most closely and say why.
- A skill whose engines list has `any` fits every engine. A skill that lists only some engines fits only those.
- Stop when no edge's `when` matches.

## Hops

- Decisions: at most 4 to the first outcome.
- Chains: a chain of `next` edges is at most 3 skills long in the artifact lookup. Longer chains mean the request mixes goals; split it.

## Near-miss pairs

Pairs drawn from the eval set. The expected first skill is the eval's label.

| Eval case | Prompt | Expected first skill | Near miss | Why it routes this way |
| --- | --- | --- | --- | --- |
| r06 | Shrink a 40 MB GLB for a mobile web game with a single native binary, including KTX2 textures. | `meshoptimizer` | `gltf-transform-pipeline` | One native step with the gltfpack binary and maximum compression, versus a scripted multi-step pipeline with Draco or a validation gate. |
| r07 | Our Node build script must Draco-compress every glTF and fail the build if any file is invalid. | `gltf-transform-pipeline` | `meshoptimizer` | Draco compression and a validator gate in a Node script point to gltf-transform; meshoptimizer is the native one-step route. |
| r08 | Players should be able to dig tunnels and caves into the ground of my Godot 4 game. | `godot-voxel-tools` | `terrain3d` | Digging tunnels and caves needs volumetric voxels; Terrain3D is heightmap terrain without overhangs. |
| r09 | Open-world Godot 4 level: import a World Machine heightmap, paint grass and rock, then bake a navmesh. | `terrain3d` | `godot-voxel-tools` | A World Machine heightmap, painting and a navmesh on a heightmap point to Terrain3D; voxel tools are for diggable ground. |
| r03 | I have an OBJ from an AI mesh generator with no UVs and want to hand-paint PBR channels on it in a node-based tool. | `xatlas-uv-unwrap` | `material-maker` | The mesh has no UVs, so it must be unwrapped before any painting; material-maker needs a mesh with clean UVs. |

## Outcome per eval prompt

| Eval case | Subset | Expected first | Outcome |
| --- | --- | --- | --- |
| r01 | routing | `none` | engine-feature |
| r02 | routing | `godot-asset-import` | skill |
| r03 | routing | `xatlas-uv-unwrap` | skill |
| r04 | routing | `material-maker` | skill |
| r05 | routing | `unity-gltfast-import` | skill |
| r06 | routing | `meshoptimizer` | skill |
| r07 | routing | `gltf-transform-pipeline` | skill |
| r08 | routing | `godot-voxel-tools` | skill |
| r09 | routing | `terrain3d` | skill |
| r10 | routing | `none` | engine-feature |
| r11 | routing | `recast-navigation` | skill |
| r12 | routing | `ozz-animation` | skill |
| r13 | routing | `gaussian-splat-rendering` | skill |
| r14 | routing | `fastnoise2` | skill |
| r15 | routing | `effekseer` | skill |
| r16 | routing | `none` | engine-feature |
| r17 | routing | `walzer-adaptive-music` | skill |
| r18 | routing | `the-forge` | skill |
| r19 | routing | `multiview-ai-texture-projection` | skill |
| r20 | routing | `jolt-physics` | skill |
| r21 | routing | `godot-asset-import` | skill |
| r22 | routing | `meshoptimizer` | skill |
| r23 | routing | `gltf-transform-pipeline` | skill |
| r24 | routing | `none` | no-skill |
| r25 | routing | `unity-gltfast-import` | skill |
| r26 | routing | `terrain3d` | skill |
| r27 | routing | `godot-voxel-tools` | skill |
| r28 | routing | `godot-asset-import` | skill |
| r29 | routing | `fastnoise2` | skill |
| r30 | routing | `none` | engine-feature |
| r31 | routing | `recast-navigation` | skill |
| r32 | routing | `none` | engine-feature |
| r33 | routing | `jolt-physics` | skill |
| r34 | routing | `none` | engine-feature |
| r35 | routing | `ozz-animation` | skill |
| r36 | routing | `none` | engine-feature |
| r37 | routing | `effekseer` | skill |
| r38 | routing | `none` | engine-feature |
| r39 | routing | `walzer-adaptive-music` | skill |
| r40 | routing | `gaussian-splat-rendering` | skill |
| r41 | routing | `none` | engine-feature |
| r42 | routing | `gaussian-splat-rendering` | skill |
| r43 | routing | `xatlas-uv-unwrap` | skill |
| r44 | routing | `none` | engine-feature |
| r45 | routing | `material-maker` | skill |
| r46 | routing | `multiview-ai-texture-projection` | skill |
| r47 | routing | `the-forge` | skill |
| r48 | routing | `none` | no-skill |
| r49 | error-start | `godot-asset-import` | skill |
| r50 | error-start | `terrain3d` | skill |
| r51 | error-start | `unity-gltfast-import` | skill |
| r52 | error-start | `ozz-animation` | skill |
| r53 | error-start | `jolt-physics` | skill |
| r54 | error-start | `recast-navigation` | skill |
| r55 | error-start | `unity-gltfast-import` | skill |
| r56 | error-start | `fastnoise2` | skill |
| r57 | routing | `none` | no-skill |
| r58 | routing | `splat-real-human` | skill |
| r59 | routing | `multiview-ai-texture-projection` | skill |
