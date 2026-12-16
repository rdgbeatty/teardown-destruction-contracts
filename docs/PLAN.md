# Teardown Demolition Career implementation plan

## First playable release

Ship a standalone content mod that opens at a small headquarters. The player operates a computer, reads a client email, accepts a West Point Marina demolition contract, clears the required targets, and returns to headquarters with a recorded result. An optional target adds score. The Marina painting retains its original placement, value, notification, and one-time pickup behavior.

Build the first contract on the shipped editable Marina map and use a mod-owned office. Qualify packaged mission and headquarters reuse separately so it cannot block the first release. Start with flat-height objectives and add other measurements once their engine behavior is verified. [Phase 0 findings](RESEARCH.md)

## 1. Qualify the engine behavior

1. Run the office-to-yard probe in Windows Teardown. Record the live version and patch, scene and mod IDs, screen focus and release, stock demolition notification, forklift behavior, and persisted counter after a full game restart. Verify the effects of replay and restart. [Phase 0 playtest instructions](../../Demolition%20Career%20Probe/README.md)
2. On a disposable profile, test the packaged sandbox, mission, and headquarters paths. Compare the resolved scene, mod context, active controllers, screen, valuable tags, quicksave slot, and base campaign keys across transitions. A packaged scene qualifies only if it supports a round trip in the mod context, has compatible controllers, and leaves base campaign keys unchanged. Apply the same checks to any official editable HQ geometry source with a mod-owned screen attached.
3. Make an editable local copy of West Point Marina. Audit script attachments, asset references, spawn points, and the `marina_painting1` body. Keep the original geometry, vehicles, and environmental assets where available. Remove stock sandbox, tool, and campaign attachments that conflict with career ownership. Verify the copied scene with its `MOD/` references resolved before adding mission logic.

**Exit criteria.** The mod-owned transition and terminal interaction pass in-game, the counter survives relaunch, and the editable Marina scene loads with the intended assets and compatible controllers. Record a reuse decision for each packaged path. Proceed with the editable Marina scene and custom office if packaged reuse remains unresolved.

## 2. Build the headquarters and first contract

1. Create a production content mod with `info.txt` and an HQ `main.xml`. Reference the shipped `terminal.lua` world interaction script and bind a mod-owned screen script. Provide an inbox, contract briefing, current career score, and a launch action. Test input and server communication through the v2 screen path. If that path fails, use the monitor as a display with a client interaction overlay backed by the same server interface.
2. Define `marinaclearance` as a data-driven contract. Give it two required targets and one optional target, each worth one point, matching the listed budget for Making Space. Author targets that starter tools and available vehicles can clear. Place explicit markers for target zones, ground height, and the finish interaction. The scene runs without heist alarms or mission countdowns.
3. Place each height target inside a tight trigger. Evaluate the stock `IsTriggerEmpty(trigger, true)` query on the server. Attach `demolish.lua` directly where its one-time latch fits the objective. For a condition that must remain true at handoff, use the same engine query in a live evaluator and show clearance against the authored limit.
4. Capture baselines before player activity and publish objective progress about every five seconds. Take a fresh sample on finish, require every primary objective to pass, and count optional objectives that pass in that evaluation. Show the result and return to the mod hub through `StartLevel`. Use distinct career scene IDs. Restart and abort leave contract bests unchanged.
5. Store the best completed result under a stable contract ID in the server-owned career record. Derive score from contract bests and show the result on return. Guard the finish action and return transition so repeated requests and retries cannot add duplicate score.

**Exit criteria.** A fresh profile completes the office → Marina → office loop. The job awards two points for the primary targets and three with the optional target. Equal and worse replays leave the best unchanged. An improved result survives a full game restart.

## 3. Add career tools, upgrades, and valuables

Follow the [economy design](ECONOMY.md) and [implementation queue](ECONOMY_HANDOFF.md) for this milestone. Automatic rank cash replaces the physical pickup proposed below.

1. Read the installed `gRanks` and `gTools` tables in the mod's script context. Preserve the starting kit, unlock order, upgrade limits, steps, and prices. Apply the career kit through the per-player tool API at level entry and respawn. Validate stock ammo scaling and runtime upgrade properties on the target build.
2. Show rank, unlocked equipment, and available rewards in the hub. Track rank eligibility and claim state so a pickup becomes available at the original threshold and pays once. Add terminal purchases. The server validates funds, unlock state, and the requested upgrade step, then commits the debit and new upgrade together.
3. Adapt the original valuable interaction around mod persistence. Preserve original IDs, descriptions, values, and locations wherever the scene exposes the entities. Use the stock sound and localized notification. Encode the original IDs reversibly for persistent keys. Hide collected items at scene load and reconcile them after any supported quickload.
4. Keep contract bests, mail state, cash, claimed rewards, tools, and valuables under `savegame.mod.demolitioncareer` with a schema version. Use a single writer and idempotent commits for pickups and purchases. Test a compact versioned snapshot in one registry value before settling on its storage encoding. Keep in-flight job state separate from permanent progression.

**Exit criteria.** The first earned rank grants the expected tool. A purchase charges the stock price and applies the expected upgrade after relaunch. The $35 Marina painting can be claimed once across re-entry and replay. Use disposable career fixtures to reach thresholds early. Verify base campaign keys before and after the full test.

## 4. Extend objective measurements

| Objective | Implementation and acceptance |
| --- | --- |
| **B · Remaining height** | Extend the flat-height evaluator with an explicit ground reference and per-zone debris policy. Test threshold equality, nearby geometry, slopes, and a target that briefly clears before rubble falls back into the zone. Use authored ground references or filtered columns where a single horizontal plane is insufficient. |
| **C · Footprint cleared** | Capture the originally occupied X/Z columns and each column's ground-relative cutoff. Resample the same columns and report the fraction cleared. Test thin walls, holes, overhangs, and occlusion at multiple resolutions. Distribute queries across frames, publish a complete sample at a time, and measure server frame cost. |
| **A · Original material destroyed** | Measure initial occupied volume and track surviving material, including intact pieces moved beyond the scoring zone. Verify tags, handles, and volume through fragmentation, merging, and debris culling in a controlled fixture. Enable this metric for geometry with reliable ownership and counting. Label any occupancy estimate as a distinct measurement. |
| **Fire containment** | Check bounded fire counts with an authored tolerance, typically zero at handoff. Make each condition primary or optional as specified by the contract. Use more frequent sampling for jobs that track short-lived spread outside a protected area, with the HUD still updating about every five seconds. |

Each objective includes an ID, metric, target zone and selectors, threshold and units, filter policy, required or optional status, and score award. Validate missing markers, invalid thresholds, and empty baselines at scene load. Use the same definitions for the briefing, HUD, and final evaluation. [Phase 0 measurement designs](RESEARCH.md#future-objective-measurements)

## 5. Expand the career

1. Add a second contract that takes the player past the first rank threshold. Validate the progress and shop loop through normal play and then expand in map batches. Keep mission IDs, prerequisites, emails, scene variants, and point budgets in a catalog independent of scene assets.
2. Use the original 40 missions as the pacing reference. Their listed primary and secondary targets total 204 possible points, and the highest rank requires 200. Give corresponding demolition jobs comparable required and optional point budgets. Verify that the intended route reaches each rank without farming replays.
3. Track the approved scene source, vehicles, original collectible IDs and values, and known differences for each map. Use original item entities wherever supported access provides them. Record collectible parity map by map.
4. Add headquarters stages as the career grows. Use original HQ geometry if a supported source passes qualification. Otherwise keep the custom HQ and use its computer for later mail, ranks, and upgrades.

## 6. Qualify cooperative play

Use `#version 2` scripts from the first production milestone. The host server owns objective measurements, scoring, purchases, pickups, saves, and transitions. Clients render shared progress and request actions. Validate authority from server-observed input or an authenticated caller context. The host profile holds the shared career.

Add multiplayer metadata and a content game mode entry after the core loop works. Test two players through a join in progress, respawn, disconnect at the computer, concurrent pickup and finish requests, replay, and return to HQ. Check that each player receives the right kit and HUD state, host-only actions are gated, and the guest's saves remain independent. Repeat the loop in single-player. [Phase 0 co-op findings](RESEARCH.md#10-architecture-and-cooperative-multiplayer)

## Project layout

All three mods live in Teardown's local mods directory (`Documents/Teardown/mods`).

| Path | Purpose |
| --- | --- |
| `Demolition Career/` | Production content mod with its own entry scene, contracts, scripts, and assets. |
| `Demolition Career/docs/` | Plan, research, mission catalog, and install notes. Excluded from Workshop uploads by `ignore.txt`. |
| `Demolition Career/tools/` | Map import, scene build, and mocked-engine test scripts. Excluded from Workshop uploads by `ignore.txt`. |
| [`Demolition Career Probe/`](../../Demolition%20Career%20Probe/README.md) | Diagnostic content mod and playtest procedure. |
| `Demolition Career Autorun/` | Development-only global mod: in-game test runner, debug-line collector and engine assumption probes. Driven by `tools/run_ingame.py`; see [`HANDOFF.md`](HANDOFF.md) and [`ASSUMPTIONS.md`](ASSUMPTIONS.md). |
| [`RESEARCH.md`](RESEARCH.md) | Installed-build findings and source references. |

Keep the diagnostic and production mods independently launchable with distinct save keys. Stage playable builds in Teardown's local mods directory. Document dependencies on installed maps and base assets so the future Git checkout can stay focused on the authored project files.
