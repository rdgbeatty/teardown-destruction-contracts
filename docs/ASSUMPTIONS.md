# Engine assumptions

Everything the mod believes about Teardown's engine, with its evidence and the
test that checks it. The offline tools (`tools/tdlua.py`, `test_career.py`,
`check_globals.py`) model only the behaviour listed here. Three bugs came from
engine beliefs that the mock engine shared and the real engine did not:
`MOD/` includes, text-pasted includes, and version 2 screen scripts.

## Workflow

1. Before building on a new engine behaviour, add it here as **Unverified**.
2. Write a probe that prints `PASS <id>` or `FAIL <id>`. Engine probes are
   scenes of the autorun mod, whose source is `tools/autorun/` (the runner
   deploys it to `../Demolition Career Autorun/`). One scene per probe:
   `tools/autorun/probes/<name>.xml` with an `expect: <ids>` comment, scripts
   under `tools/autorun/scripts/assume/`, and `ProbeLog.result(source, id,
   passed, detail)` for each result. New probes are found automatically.
   Mod smoke tests are plan steps in `tools/run_ingame.py`.
3. Run it with `python3 tools/run_ingame.py assumptions --probes <name>` and
   press Play on the mod the runner names. Record the result, date and run ID.
   Only the lead session runs the game; sub-agents add the row and the probe
   and leave the status Unverified.
4. Only then model the behaviour in the offline tools (`tools/harness.py`
   `ENGINE`). Until then a test may stub the call locally with
   `Engine(..., extra_lua=...)`, naming the assumption ID in a comment.

Status values: **Verified** (seen in game), **False** (seen in game not to
hold), **Supported** (stock code or documentation agrees, not yet seen in
game), **Unverified**.

## Script loading

| ID | Assumption | Status | Evidence | Test | Relied on by |
| --- | --- | --- | --- | --- | --- |
| A1 | `#include` resolves relative to the **script's own (entry) folder first**, then the including file's folder, then the game's `data/` folder. So a mod file next to the script shadows a same-named stock include, even one inside a stock file. `MOD/` is not expanded in includes. | Verified 2026-11-30 (revised) | log.txt: `Script not found: data/MOD/scripts/contracts.lua`. Run 20261130-140447: stock `data/game.lua`'s `#include "missions.lua"` loaded the mod's `scripts/missions.lua` (log: `Error loading include: .../scripts/missions.lua from: data/game.lua`), which ran before `contracts.lua` and failed. Renamed to `mission-files.lua`; run 20261130-140915 passed. A14 shows the including file's folder is searched too. | `tdlua.resolve_include` models the order; `check_globals.py` fails a mod file that shadows a stock include | every script |
| A2 | Each included file runs as its own chunk. Chunks share globals only, so an included file's top-level `local`s are invisible to the includer. | Verified 2026-11-30 | run 20261130-132754, probe `A2` | probe `A2`; `test_career.py` loads chunks separately | module tables (`Contracts`, `CareerRecord`, `OfficeUi`, `DebugLog`) |
| A3 | Included chunks run before the includer's top-level code. | Verified 2026-11-30 | run 20261130-132754, probe `A3` | probe `A3` | top-level imports in `career.lua` and `terminal.lua` |
| A6 | Scripts can use the Lua 5.1 base library, string, table, math and coroutine. They cannot use io, os, debug, package, require or loadstring. | Unverified | none | `check_globals.py` (`KNOWN_LUA`) | everything |
| A7 | A scene `<script file="x.lua">` without `MOD/` loads the stock `data/script/x.lua`. | Verified 2026-11-29 | Probe `main.xml` used `terminal.lua` and `demolish.lua`. | `check_globals.py` resolves it | Probe |
| A8 | `MOD/` in scene XML attributes (`<script file>`, `<screen script>`) resolves to the mod folder. | Verified 2026-11-30 | log.txt shows `career.lua` loading from `MOD/scripts/career.lua`. | `check_globals.py` reports missing paths | every scene |
| A14 | An included file's own `#include` lines resolve relative to that file and run before its body (nested includes). | Supported | Stock `game.lua` includes `activities.lua`; menu avatarui files include `../avatarui_common.lua`. | probe `A14` (`probes/include_nested.xml`) | `missions.lua` and `conditions.lua` manifests |
| A16 | Nested includes run in source order: a nested include runs after its includer's earlier sibling includes, also after a stock nested include such as `game.lua`. | Verified 2026-11-30 | run 20261130-140915, probes `A16`/`A16b`: order `a,m1,manifest,entry` | probe `A16`/`A16b` (`probes/include_order.xml`) | include order in `career.lua` and `terminal.lua` |
| A15 | Whether a file included twice in one script runs once or twice. | Unknown, avoided | none | `check_globals.py` rejects a second include of a mod file in one script | nothing |
| A17 | An `<instance>` prefab loads only its first top-level element: content in a second root group of a job layer is not in the scene. | Observed 2026-12-02 | run 20261202-081131: the footprint grids, written as second root groups, were not found (`Missing the footprint grid`); every working layer has one root group. Grids now go inside the root group. | `test_career.py` requires one root element per job layer | every job layer |
| A13 | A `#version 2` level script runs its top-level code twice, once for the server and once for the client context, in separate global environments. | Observed 2026-11-30 | `career: loaded` and the include probes each log twice. Run 20261130-140915: the A16 probe's global order list was not doubled by the second run. | none | top-level code must be side-effect free (logging is fine) |

## Players, screens and the registry

| ID | Assumption | Status | Evidence | Test | Relied on by |
| --- | --- | --- | --- | --- | --- |
| A4 | In server code, player ID 0 (or no ID) means the host, for example `GetPlayerScreen()`, `InputPressed("interact")` and `SetPlayerScreen(s)`. In single player the host's ID is 1. | Verified 2026-11-30 | run 20261130-132754, probes `A4a`/`A4b` | probes `A4a`, `A4b` | `career.lua` solo inbox |
| A5 | A `#version 2` screen script gets `server`/`client` callbacks and can `ServerCall`. | **False** 2026-11-30 | log.txt: `Error compiling` for `terminal.lua` and the probe. `server` is nil in screen scripts, as in every stock screen script. This was why the dispatch computer did nothing. | `test_career.py` screen mode (no `server`, `client` or `shared`) | `terminal.lua` now uses `draw()` and the registry |
| A5a | A screen script's version 1 `draw()` runs. | Verified 2026-11-30 | run 20261130-133051 | probe `A5a`; `hq` plan (`terminal: draw`) | `terminal.lua` |
| A5b | A screen script reads `level.*` keys written by level scripts. | Verified 2026-11-30 | run 20261130-133051 | probe `A5b` | `terminal.lua` reads the published inbox |
| A5c | Level scripts read `level.*` keys a screen script writes. | Verified 2026-11-30 | run 20261130-133051 | probe `A5c` | terminal requests reach `career.lua` |
| A9 | `savegame.mod.<key>` persists to `savegame.xml`, filed under the mod's ID (`savegame/mod/<mod id>/<key>`). | Verified 2026-11-29 | Probe counter in `savegame.xml` under `local-demolition-career-probe` | `run_ingame.py` reads it | career record. The local copy (`local-demolition-career`) and the Workshop copy have separate career saves. |
| A10 | `DebugPrint` output does not reach `log.txt`. | Observed 2026-11-30 | the probe's `Phase 0` lines are missing from log.txt | none | the reason for `debuglog.lua`'s registry channel |
| A11 | `log.txt` restarts on each launch, is written to disk only when the game quits, and records load and compile errors without the Lua error text. | Observed 2026-11-30 | `Error compiling: .../career.lua` with no message. The log was empty on disk while the game ran. | `run_ingame.py` archives each run's log under `tools/runs/` | runner error report |
| A12 | `level.*` registry keys are shared by every script in a level, including client code, screens and global mods. | Verified 2026-11-30 | the autorun mod collects lines from career, terminal and probe scripts | `hq` and `assumptions` plans | `debuglog.lua`, autorun collector |

## Objective measurement

| ID | Assumption | Status | Evidence | Test | Relied on by |
| --- | --- | --- | --- | --- | --- |
| A18 | `IsTriggerEmpty(t, true)` (the demolition filter) counts standing structure and ignores loose bodies of every size probed: 1 to 6-voxel cubes, a 1 m plank, a 0.6 m crate, a 2 m steel strap, a fallen table top. The plain test (`false`) sees them all, and vehicles too. | Verified 2026-12-02 | run 20261202-081131, probes A42, A45, A34a, A34b (all read empty with the filter, occupied without) | those probes | `height`, `lane`, `footprint`: loose rubble does not block a gauge or count against a clearance |

## Unattended test runner

| ID | Assumption | Status | Evidence |
| --- | --- | --- | --- |
| M1 | A global mod's script runs in the main menu. | **False** 2026-11-30 | The game sat in `MENU` for 67 s with the autorun mod active and recorded nothing. The script first ran when a level loaded. |
| M2 | `Command("mods.play", ...)` from a level script starts another mod's level. | **False** 2026-11-30 | run 20261130-131616: no level change in 20 s |
| M3 | Save keys set just before `Command("game.quit")` reach `savegame.xml`, and the quit is immediate. | Verified 2026-11-30 | every run. A runner-killed game loses that run's save data. |
| M4 | `steam://rungameid/1167630` starts Teardown with no Steam prompt. | Verified 2026-11-30 | every run |
| M5 | A local global mod is enabled once in the mod manager, and the setting persists. | Verified 2026-11-30 | log.txt: `Active mod: Demolition Career Autorun` |
| M7 | `options.intent` in `options.xml` makes the menu start a stock sandbox at launch. | **False** 2026-11-30 | the menu stayed idle; the engine does not load `options.intent` from `options.xml`. The file was restored byte for byte. |
| M8 | The flashing-lights warning can be skipped without input. | **False** | `data/ui/splash.lua` waits for `InputPressed("any")` after about 5 s. Game files are not modified. |
| M8b | A Left Shift sent with `keybd_event`, only while `teardown.exe` owns the foreground window, passes the warning. | Verified 2026-11-30 | `SPLASH -> MENU_LOADING` at 8.3 s instead of 18 to 20 s by hand. The guard skipped Explorer, Bambu Studio and the terminal. |
| M9 | `MOD/` in `StartLevel` called from a global mod's script is the level's mod. | **False**, useful | It is the calling script's mod: the autorun mod's own `assumptions.xml` loads, and the new level belongs to the autorun mod. Engine probes therefore live in the autorun mod and run from any mod's level. |

The runner therefore needs one manual input per run: Play on the mod it names.
Everything else is automatic: the warning keystroke, scene loads, checks, quit and report.

## Mission jobs 3 to 6

New engine behaviour that a job relies on goes in its own section, with IDs
from its reserved range, so parallel work does not collide. Status starts as
**Unverified**; the lead session runs the probes.

### Job 3 · leeboatslot (A30 to A39)

| ID | Assumption | Status | Evidence | Test | Relied on by |
| --- | --- | --- | --- | --- | --- |
| A30 | A `voxbox` with `template="metal"` is material `metal`, a medium-strength material: a soft-only hole (`MakeHole(p, r, 0, 0)`, the sledge's class) removes no metal voxels but cuts wood, and a soft+medium hole (`MakeHole(p, r, r, 0)`, the torch's class) cuts metal. | Verified 2026-12-02 | run 20261202-081131: soft hole cut 0 of 10 metal, 39 wood voxels; soft+medium cut 3 metal. stock tool texts: sledge "medium damage on weak materials", blowtorch "cuts through metal, wood and plastic" | probe `A30` (`probes/leeboatslot_fittings.xml`) | leeboatslot straps and winch bars as torch fittings |
| A31 | A static voxbox whose only static contact (a timber post) is destroyed becomes a dynamic body and falls. | Verified 2026-12-02 | run 20261202-081131: post destroyed, bar dynamic, fell 1.5 m | probe `A31` (`probes/leeboatslot_fittings.xml`) | leeboatslot sledge route: breaking the heavy posts frees the straps and winch bar |
| A32 | The piece of a static metal voxbox cut free by two torch-class holes between its supports falls away (no static remnant floats in place). | Verified 2026-12-02 | run 20261202-081131: no static or dynamic remnant left between the cuts | probe `A32` (`probes/leeboatslot_fittings.xml`) | leeboatslot torch route: two cuts per strap or bar, about 8 cuts per bay within 20 fuel |
| A33 | In play, the sledge does not remove `template="metal"` voxels and the blowtorch cuts a 0.1 × 0.1 m strap in about 1 to 1.5 fuel. | Unverified | tool texts as for A30 | hand check by the lead (tools cannot be fired from a script): in leeboatslot, swing the sledge at a strap, then torch one strap end and read the fuel | leeboatslot balance (20 fuel, no refill); the job stays completable by sledge if this is wrong |
| A34a | `IsTriggerEmpty(cell, true)` counts a loose 0.6 × 0.4 × 0.4 m wood crate (`<body dynamic="true">`) as blocking, not as small debris. | **False** 2026-12-02 | run 20261202-081131: the loose crate's cell reads empty under the demolition filter (A18) | probe `A34a` (`probes/leeboatslot_fittings.xml`) | leeboatslot difficulty only: the fish crates must be carried out of the gauge |
| A34b | `IsTriggerEmpty(cell, true)` counts a loose 2 m × 0.1 × 0.1 m steel strap piece as blocking. | **False** 2026-12-02 | run 20261202-081131: the loose 2 m strap's cell reads empty under the demolition filter (A18) | probe `A34b` (`probes/leeboatslot_fittings.xml`) | leeboatslot difficulty only: freed straps and bars must be carried out |

### Job 4 · villaglass and the footprint kind (A40 to A49)

The footprint kind tiles its marked area with thin box triggers (one per
0.25 m cell, written into the job layer by `tools/footprint_grid.py`) and
tests each with `IsTriggerEmpty(column, true)`, the stock demolition filter
the height and lane kinds already use in play. These rows pin down what that
call does on such thin columns. All are probed by one scene,
`tools/autorun/probes/footprint_columns.xml` (script
`scripts/assume/footprint/columns.lua`); every result line prints the
measured values (`occ@<top y>` or `empty`, demolition filter / plain test).

| ID | Assumption | Status | Evidence | Test | Relied on by |
| --- | --- | --- | --- | --- | --- |
| A40 | `IsTriggerEmpty(t, true)` on a 0.25 × h × 0.25 m column is voxel-exact: it reports voxels inside the column (a one-voxel glass pane too), not a shape's bounding box, so after `MakeHole` cuts a slot through one column of a wall that column reads empty while its neighbours stay occupied, and a column 0.1 m beside a pane reads empty. | Inconclusive | run 20261202-081131: every column occupied before; after a 70-voxel MakeHole slot column 4's top only dropped 1.45 to 1.35 m (the slot did not clear the whole column, so the probe needs a taller cut); the glass pane column read occupied and the one beside it empty. stock `demolish.lua` uses it for a demolition zone; the height kind's reading drops as material is removed (jobs 1 and 2 played by hand) | probe `A40` | footprint kind (columns clear as material goes) |
| A41 | A column whose bottom is 0.05 m above a static floor does not see the floor, and a column lying entirely inside solid voxels reads occupied. | Verified 2026-12-02 | run 20261202-081131 | probe `A41` | footprint columns start at ground + cutoff + 0.05 m, which keeps the permanent deck out; bench tops and planters fully enclosing a column count |
| A42 | `IsTriggerEmpty(t, true)` ignores small loose debris (a one-voxel cube) but counts substantial loose bodies (a 6-voxel cube, a 1 m plank). The probe prints which of 1, 2, 3, 4 and 6-voxel cubes count, so the threshold is recorded. | **False** 2026-12-02 | run 20261202-081131: 1, 2, 3, 4 and 6-voxel cubes and a 1 m plank all read empty under the demolition filter (plain test: occupied). See A18. `script_defs.lua`: "If true, small debris and vehicles are ignored" | probe `A42` | footprint kind: tiny debris excluded, deposited rubble included |
| A43 | `IsTriggerEmpty(t, true)` ignores a vehicle (the stock small forklift) that the plain test reports. | Verified 2026-12-02 | run 20261202-081131: forklift empty under the filter, occupied in the plain test. `script_defs.lua`, as for A42 | probe `A43` | footprint kind: vehicles excluded |
| A44 | A player standing in a column does not make it occupied for `IsTriggerEmpty(t, true)`. | Verified 2026-12-02 | run 20261202-081131 | probe `A44` | footprint kind (a crew member in the bay at sampling); also the height and lane kinds |
| A45 | Cutting the legs of a static compound with `MakeHole` frees the part above as a dynamic body that falls, and a column under the fallen 0.6 m slab still reads occupied (top below 1.0 m after the drop). | **False** 2026-12-02 | run 20261202-081131: the fallen table top reads empty under the demolition filter (plain test: top at 0.77 to 0.81 m). See A18. the beach sunshade compound falls when its posts are cut (job 2, by hand) | probe `A45` | villaglass: racks and screen sections fall as rubble that the footprint counts |
| A46 | A scene with 1100 box triggers on one tag loads, `FindTriggers(tag, true)` returns all of them, and one tick can test each with `IsTriggerEmpty(t, true)`; the count under a timber slab is 264 (up to 299 if columns touching its faces count). | Verified 2026-12-02 | run 20261202-081131: 1100 columns found, 264 occupied in one sweep | probe `A46` | villaglass grid (1100 columns, 585 tested per sample) |

### Job 5 · mallaisle and the deliver kind (A50 to A59)

| ID | Assumption | Status | Evidence | Test | Relied on by |
| --- | --- | --- | --- | --- | --- |
| A50 | A dynamic body's frame is its `<body>` element: (a) `GetBodyTransform` at init returns the authored pos; (b) a child voxbox's `GetShapeLocalTransform` pos is its authored pos; (c) after the body tumbles, `TransformToParentPoint(GetBodyTransform(b), p)` maps a body-local point onto the matching shape's world position, and `QuatRotateVec(rot, up)` agrees with it. | Verified 2026-12-02 | run 20261202-081131: probes A50a, A50b, A50c | probe `A50a`/`A50b`/`A50c` (`probes/deliver_cart.xml`) | `deliver` extremities and tilt; mallaisle cart points |
| A51 | `GetBodyVelocity` / `GetBodyAngularVelocity` read a falling body as moving (above 0.5 m/s) and a settled body as at rest (at most 0.1 m/s and 0.2 rad/s) within about 4 s of a 1.2 m drop. | Partly false | run 20261202-081131: A51b passed (settled 0.000 m/s); A51a failed: a falling body read 0.00 m/s at 0.31 s | probe `A51a`/`A51b` (`probes/deliver_cart.xml`) | `deliver` rest check and dwell timer |
| A52 | `FindBodies(tag)` finds a `<body dynamic="true">` by its tag, `FindShapes(tag)` finds a tagged voxbox in it, `GetShapeBody(shape)` returns that body, and `IsBodyDynamic` is true. | Verified 2026-12-02 | run 20261202-081131 | probe `A52` (`probes/deliver_cart.xml`) | `deliver` load (one named item, its core seal) |
| A53 | `MakeHole` in a dynamic body's tagged shape lowers `GetShapeVoxelCount`; the shape keeps a valid handle and its body. | Verified 2026-12-02 | run 20261202-081131: 44 of 60 voxels left, handle and body kept | probe `A53` (`probes/deliver_cart.xml`) | `deliver` intact check (95% of core voxels, still on the item) |
| A54 | One player on foot can carry or push the stock cart (wood deck, metal handle, about 90 voxels) through the 2 m dogleg into the end bay. | Unverified (hand check) | run 20261202-081131: stock cart mass 66.0 kg, deck 60 voxels | hand check in the mallaisle playthrough; the `deliver_cart` probe logs `A54 info: stock cart mass` | mallaisle bonus |
| A55 | A layer `<instance>` directly under a `<scene rot="0 180 0">` lands in the same frame as the scene's other direct children (The Evertides Mall's root has that rotation), and its box triggers stay axis-aligned. | Verified 2026-12-02 | run 20261202-081131: layer location and trigger size match the direct children | probe `A55` (`probes/mallaisle_rootrot.xml`); it also logs whether the root rotation applies at all | every coordinate in `mallaisle-site.xml` and the arrival spawn |

### Job 6 · cullbus (A60 to A69)

| ID | Assumption | Status | Evidence | Test | Relied on by |
| --- | --- | --- | --- | --- | --- |
| A60 | Voxbox `material="wood"` and `material="glass"` are soft materials (a soft-only `MakeHole` removes them); `material="metal"` is not soft but is medium ("weak metal"): a medium-radius hole cuts it. With the stock tools (sledge: soft only; blowtorch: cuts weak metal) the steel posts and timetable legs need the torch and the timber and glass need only the sledge. | Verified 2026-12-02 | run 20261202-081131: soft hole wood 64 to 8, glass 64 to 8, metal unchanged; medium hole metal to 8. script_defs.lua `MakeHole` lists weak metal as medium; tool behaviour from play, not measured | probe `A60` (`probes/cullbus_physics.xml`) for the tiers; the tool half in the first playthrough | cullbus route: torch for steel, sledge for timber and glass |
| A61 | A tagged voxbox inside a static `<compound>` is found by `FindShapes(tag, true)`, its `GetShapeWorldTransform` pos is the voxbox's authored corner, and when the compound is cut below it the shape keeps its handle and voxels while its pose moves past the seal tolerance (0.25 m or 10°). | **False** for a compound; plain layout Verified 2026-12-02 | run 20261202-082204: with the plate and pole as plain sibling voxboxes the plate is found at its authored corner and, once the pole is cut, keeps 60/60 voxels, moves 1.91 m and turns 92 deg. run 20261202-081131: a voxbox tagged inside a `<compound>` is not found by its tag (0 shapes): a compound merges its children. cullbus moved its flag seal out of the compound. beach rails are tagged voxboxes outside a compound; nothing tested inside one | probe `A61` (`probes/cullbus_physics.xml`) | cullbus stop-flag seal (`dc_cullbus_flag`): loss when the timber pole is cut or knocked |
| A62 | A static `<compound>` stays up while any of its shapes still stands on the floor, and drops once every ground contact is cut (the cut-free part becomes dynamic). So the bus shelter roof only falls when the steel posts are cut and the timber wall panels are broken. | Verified 2026-12-02 | run 20261202-082204: roof top 2.05 m held with the posts cut and the wall standing, dropped 0.85 m once the wall was cut | probe `A62` (`probes/cullbus_physics.xml`) | cullbus shelter: work order and the instructions text |
| A63 | At stock capacity the blowtorch's 20 fuel cuts at least eight 0.2 m steel members (six shelter posts, two timetable legs), so 20 + the 10-fuel cabinet covers the required route with more than 25% margin. | Unverified | none; tools cannot be driven from a script | no script probe possible: the lead records fuel left after the first required-only playthrough | cullbus supply balance |
