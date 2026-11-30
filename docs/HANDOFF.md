# Handoff: state as of 2026-11-30

Read this first, then `docs/ASSUMPTIONS.md`. The mission specs are in
`docs/MISSION_CATALOG.md` and the milestone plan is in `docs/PLAN.md`.

## Where things stand

- **Playable contracts:** `marinaclearance` (job 1, `marina.xml` +
  `marina-yard.xml`) and `beachshade` (job 2, `beach.xml` + `beach-shade.xml`).
  Jobs 3 to 20 are catalog stubs in `scripts/contracts.lua` (mail only, no scene).
- **Condition kinds implemented** (`career.lua` `loaders`/`evaluators`): `height`,
  `lane`, `seal`, `fire`. Supplies cabinets, the crew locker and the rank kit
  exist and are covered by the harness.
- **HQ computer:** fixed 2026-11-30. `terminal.lua` failed to load because screen
  scripts have no `server`/`client` tables (A5). It is now a version 1 screen
  script (`draw()`) that writes requests to `level.democareer.office.request`,
  and `career.lua` validates and applies them. In game, the HQ loads, the
  terminal draws, and focusing works (run 20261130-133120).
- **Not yet confirmed in game:** a real E press on the computer, then clicking
  Accept and launching job 2, through the full UI. The autorun focused the
  screen with `SetPlayerScreen`. Ask the user to check it by hand, or automate
  it (see "Next test ideas").
- **Co-op:** only mocked. Never run in game.

## Module pattern (A2/A3, verified in game)

Teardown runs each `#include` as its own chunk; chunks share only globals. A
shared file keeps its internals `local` and exports **one** global table at the
bottom (`Contracts`, `CareerRecord`, `OfficeUi`, `DebugLog`). Consumers import
what they use into locals at the top. New exported tables must be added to
`MODULE_EXPORTS` in `tools/check_globals.py`. Includes are paths relative to
the including file (never `MOD/`).

## Tooling

All tools run from WSL in the mod folder and need `lupa`. The previous
session's venv was in a scratch folder and is gone; recreate it, for example
`python3 -m venv <scratch>/venv && <scratch>/venv/bin/pip install lupa`.

| Tool | What it does |
| --- | --- |
| `tools/tdlua.py` | Engine loading rules shared by all tools (install path, include resolution, chunk splitting) |
| `tools/test_career.py` | Mocked-engine harness. Loads chunks like the engine; `Engine(..., screen=True)` models screen scripts. 50 checks. |
| `tools/check_globals.py` | Compiles every script with Lua 5.1 and reads GETGLOBAL/SETGLOBAL from the bytecode: undefined globals, accidental globals, broken includes, missing scene script paths. `--mod <folder>` checks the Probe or Autorun mod. |
| `tools/test_autorun.py` | Offline test of the autorun state machine |
| `tools/run_ingame.py` | In-game runner (below) |
| `scripts/debuglog.lua` | `DebugLog.line(source, text)` writes `level.dcdebug.*` lines. `DebugLog.wrap(name, server/client)` and `DebugLog.guard` record exact error text. |

### In-game runner

`python3 tools/run_ingame.py assumptions|hq|all|boot` and `--collect`.

1. Runs the three offline checks and stops on any failure.
2. Writes `../Demolition Career Autorun/plan.lua`.
3. Starts the game through Steam (`steam://rungameid/1167630`).
4. Sends a guarded Left Shift at the flashing-lights warning: only while
   `teardown.exe` owns the foreground window.
5. **The user presses Play on the mod the runner names.** This is the one
   manual step: global mods do not run in the menu, and nothing can switch mods
   from a level.
6. The Autorun global mod takes over in that level and loads its own scenes
   with `StartLevel` (`MOD/` = the autorun folder). It runs actions and checks,
   writes PASS/FAIL lines to its save data, and quits the game.
7. The runner reads `savegame.xml` (under
   `savegame/mod/local-demolition-career-autorun/dcautorun/out`) and log.txt
   errors, and archives the log under `tools/runs/`.

- The runner refuses to start while Teardown is running.
- Tell the user beforehand which mod to press Play on.
- `log.txt` (`%LOCALAPPDATA%/Teardown`) is only written when the game quits.
- A killed game loses its save output.
- Engine probes live in `Demolition Career Autorun/assumptions.xml` and
  `scripts/assume/`. Check kinds are in its `main.lua` (`line`, `noerror`,
  `nofail`, `body`, `screen`, `bodytag`, `registry`, `focused`); the only
  action kind is `focus`.

### Next test ideas

- **Drive the real launch path.** In the HQ, focus the terminal, write
  `read:<id>` then `launch:<id>` to `level.democareer.office.request`, and let
  `career.lua` start the job. Then check the job scene: the objectives load and
  `job init, error nil` is logged. This writes the user's **real career
  record**, so first give the runner a byte-exact backup and restore of
  `savegame.xml`. Read the results before restoring; the game must be closed.
- **Local co-op:** the menu's "test with 2/4 players" (`mods.testplay`) uses
  `teardown_modtest.exe -mod_test_host/-mod_test_client`. Unexplored.

## Open issues and risks

- **Workshop save split (A9):** the local mod (`local-demolition-career`) and the
  Workshop copy (`steam-3848676905`) keep separate career saves. Decide whether
  that matters.
- **A13:** version 2 scripts run top-level code twice (server and client). Keep
  top-level code free of side effects.
- **A6 unverified:** the Lua library allowlist in `check_globals.py`.
- **Not a git repository.** Parallel sub-agents editing the same files is risky.
  Recommend `git init` (with the user's OK) before delegating, then worktrees or
  strictly disjoint files per agent.

## Architecture review agenda (before delegating missions)

1. **`career.lua` is about 1,130 lines** and does everything: HQ inbox, job
   runtime, kit and stock, objective loaders and evaluators, HUD, co-op player
   upkeep. Split it along those seams into modules following the pattern above.
   For example `objectives.lua` (registry of condition kinds: one
   `loaders[kind]`/`evaluators[kind]` pair per kind), `supplies.lua`, `hud.lua`,
   `office.lua`. The goal is that adding a condition kind or a mission touches
   new files, not shared ones (open/closed). This lets sub-agents work in
   parallel without editing the same file.
2. **`contracts.lua` mixes catalog data and helpers.** Consider one data file
   per mission (included by the catalog) so each mission agent owns its file.
   Keep the ordered `contractOrder` in one place.
3. **New condition kinds needed by jobs 3 to 6:** `footprint` (jobs 4, 5) and
   `deliver`/park (job 5's cart). Jobs 7 and later add drive/checkpoints and
   phases. Each kind gets harness tests, plus in-game checks once a scene exists.
4. **Map import:** `tools/import_map.py` and `tools/career_scene.py` built Marina
   and Muratori Beach. Lee Chemicals, Villa Gordon, Evertides Mall and
   Cullington are next (jobs 3 to 6). Confirm that the scripts generalize
   before handing a map to an agent.
5. Keep the offline checks green after every refactor step. Run
   `run_ingame.py hq` after the refactor (the user presses Play on Demolition
   Career).
