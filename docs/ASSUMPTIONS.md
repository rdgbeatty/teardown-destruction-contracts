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

### Job 4 · villaglass and the footprint kind (A40 to A49)

| ID | Assumption | Status | Evidence | Test | Relied on by |
| --- | --- | --- | --- | --- | --- |

### Job 5 · mallaisle and the deliver kind (A50 to A59)

| ID | Assumption | Status | Evidence | Test | Relied on by |
| --- | --- | --- | --- | --- | --- |

### Job 6 · cullbus (A60 to A69)

| ID | Assumption | Status | Evidence | Test | Relied on by |
| --- | --- | --- | --- | --- | --- |
| A60 | Voxbox `material="wood"` and `material="glass"` are soft materials (a soft-only `MakeHole` removes them); `material="metal"` is not soft but is medium ("weak metal"): a medium-radius hole cuts it. With the stock tools (sledge: soft only; blowtorch: cuts weak metal) the steel posts and timetable legs need the torch and the timber and glass need only the sledge. | Unverified | script_defs.lua `MakeHole` lists weak metal as medium; tool behaviour from play, not measured | probe `A60` (`probes/cullbus_physics.xml`) for the tiers; the tool half in the first playthrough | cullbus route: torch for steel, sledge for timber and glass |
| A61 | A tagged voxbox inside a static `<compound>` is found by `FindShapes(tag, true)`, its `GetShapeWorldTransform` pos is the voxbox's authored corner, and when the compound is cut below it the shape keeps its handle and voxels while its pose moves past the seal tolerance (0.25 m or 10°). | Unverified | beach rails are tagged voxboxes outside a compound; nothing tested inside one | probe `A61` (`probes/cullbus_physics.xml`) | cullbus stop-flag seal (`dc_cullbus_flag`): loss when the timber pole is cut or knocked |
| A62 | A static `<compound>` stays up while any of its shapes still stands on the floor, and drops once every ground contact is cut (the cut-free part becomes dynamic). So the bus shelter roof only falls when the steel posts are cut and the timber wall panels are broken. | Unverified | job 2 sunshade compound fell when its posts broke (user playtest, 2026-11-30), not measured | probe `A62` (`probes/cullbus_physics.xml`) | cullbus shelter: work order and the instructions text |
| A63 | At stock capacity the blowtorch's 20 fuel cuts at least eight 0.2 m steel members (six shelter posts, two timetable legs), so 20 + the 10-fuel cabinet covers the required route with more than 25% margin. | Unverified | none; tools cannot be driven from a script | no script probe possible: the lead records fuel left after the first required-only playthrough | cullbus supply balance |
