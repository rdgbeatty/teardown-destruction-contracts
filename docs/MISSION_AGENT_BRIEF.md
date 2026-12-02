# Brief for a mission agent

You are building one Demolition Career contract (a Teardown mod) in your own
git worktree, in parallel with other agents building other contracts. The lead
session integrates your branch, runs the game and talks to the user. Read, in
order: `docs/HANDOFF.md`; `docs/ASSUMPTIONS.md` (the index) and the topic files
under `docs/assumptions/` that your work touches; `docs/MISSION_CATALOG.md`,
your job's `docs/missions/<id>.md` and `docs/missions/objective-rules.md`; then
`scripts/missions/beachshade.lua` and `beach-shade.xml` as a complete worked
example.

## Hard rules

1. **Never launch Teardown** or run `tools/run_ingame.py`. Only the lead
   session runs the game, one launch at a time, because the user has to press
   Play. Write probes and in-game checks; the lead runs them.
2. **Edit only the files you own** (listed in your job brief). Everything else
   is shared. If you need a change to a shared file (`scripts/objectives.lua`,
   `tools/harness.py` and its parts, `career.lua`, another kind, the autorun `main.lua`,
   ...), do not make it: describe the exact change in your final report.
3. **Engine assumptions.** Any engine behaviour your code relies on that is not
   already Verified in `docs/assumptions/` goes into your job's file there
   as **Unverified**, with an ID from your reserved range, and gets a probe:
   one scene `tools/autorun/probes/<your id>_<topic>.xml` with an
   `expect: <ids>` comment, scripts under
   `tools/autorun/scripts/assume/<your id>/`, results through
   `ProbeLog.result(source, id, passed, detail)` (see `probes/core.xml`,
   `scripts/assume/player.lua`). Probes run in a bare scene of the autorun mod:
   build the fixture they need with voxboxes, and make each check print the
   measured values in its detail text so a failure is diagnosable from the log.
   Do not model unverified behaviour in the shared mock (`tools/mock_engine.py`
   `ENGINE`). A test may stub it locally with `Engine(..., extra_lua=...)` or a
   `before_main` snippet, with a comment naming the assumption ID.
4. **Offline checks stay green** after every step, and you add harness tests:
   ```
   V=<venv python given in your brief>
   $V tools/check_globals.py && $V tools/check_globals.py --mod tools/autorun
   $V tools/test_career.py && $V tools/test_autorun.py
   ```
   Your tests go in `tools/tests/test_<your id>.py` (and
   `tools/tests/test_kind_<kind>.py` for a new condition kind) with a `run()`
   function using `from harness import ...` (see `tools/harness.py` and the
   core tests in `tools/core_tests/`). `$V tools/test_career.py <your id>`
   runs the core tests plus yours.
5. **Commit** your work on your worktree's branch (small commits are fine),
   ending each message with
   `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Do not push,
   merge, or touch `main`.
6. Make design choices yourself on sound principles (single responsibility,
   open/closed: new behaviour in new files). Explain them briefly in your
   report. Do not stop to ask questions; record open questions in the report.

## How a contract is built

- **Mission data:** `scripts/missions/<id>.lua` already exists as a stub. Turn
  it into a full entry (see `beachshade.lua`): `sceneId`
  (`demolitioncareer<id>`), `file` (`MOD/<id>.xml`), inbox text, `earnedTools =
  true`, `supplies`, `awards`. Keep the catalog's required and bonus point
  totals exactly (a core test checks 144 required / 204 total). A mission file
  only fills `CareerCatalog.<id>` and reads no other module at its top level
  (check_globals enforces it).
- **Condition kinds:** existing kinds are `height`, `lane`, `seal`, `fire`
  (`scripts/conditions/`). A new kind is a new file that adds
  `ObjectiveKinds.<kind> = { load, evaluate, summary, tick?, permanentLoss? }`
  (interface in `scripts/objectives.lua`) plus an include line in
  `scripts/condition-files.lua`. Lines for `footprint` and `deliver` already
  exist; another new kind file needs its include line added by you (that is the
  one shared-file edit you may make, one line, at the end of the list).
- **Job layer:** `<id>-site.xml` at the mod root, a `<prefab>` in the official
  map's authored coordinates (`maptools.py --layer-frame`; they differ from
  world coordinates where `<scene>` is rotated, A55), holding everything the
  contract adds:
  targets, trigger zones, ground locations, lane cells, seals, supply cabinets,
  the `dc_handoff` post and `dc_handoff_marker` location, and the co-op group
  (`layer="careercoop"`: four `dc_spawn` locations, the `dc_abort` post and,
  if you want one, a `dc_locker`). Box triggers are centred in X/Z and extend
  upward from their position (see `beach-shade.xml`).
- **Scene spec:** `tools/scenes/<id>.py` exists as a starter: it removes the
  map's stock controllers and appends the job layer and the career controller.
  Set the arrival spawn point (TODO in the file). Build with
  `python3 tools/career_scene.py --import <id>.xml` (imports the official map
  into your worktree's git-ignored `maps/` the first time; 30 to 65 MB).
- **Finding a site:** the official map is
  `/mnt/c/Program Files (x86)/Steam/steamapps/common/Teardown/mods/<map>/main.xml`
  (read-only). Query it with `tools/maptools.py` (`find`, `tree`, `box`,
  `plan`, `vox`; see `tools/MAPTOOLS.md`) instead of reading the XML or writing
  your own parser: search for the catalog's landmark name and find a flat
  floor and its height.
  Place new geometry on surfaces you have located in the XML; you cannot see
  the game, so prefer simple, robust placement: an open area near the
  landmark, flat floors, a clear walking route from the arrival spawn to the
  work and to the handoff post. Put the arrival spawn, the handoff post and
  any cabinet on retained ground, reachable on foot after a bad collapse.
  Author new destructible structures with `voxbox` (`template="wood"`,
  `"glass"`, `"metal"` ...) as the beach job does, unless the map's own
  geometry at the landmark is separable and clearly suitable. Record the
  coordinates you derived, and how, in comments in the job layer.
- **Size the work generously.** The user played jobs 1 and 2: fun, working,
  but short. Aim at the top of the catalog's time band (jobs 2 to 6: 4 to 8
  minutes on a first successful run) or a little beyond, with more material,
  larger structures and a second approach where the brief allows. Balance at
  the minimum rank the required route guarantees (below) with stock ammo.
- **Tools at the minimum guaranteed score:** job 3 enters at 5 points
  (sledge, spray can, extinguisher, blowtorch with 20 fuel), job 4 at 9 (same
  kit), job 5 at 13 (+ shotgun), job 6 at 18 (+ shotgun, planks). Supply
  cabinets add the extra stock the brief names (`supplies` field; the body
  carries the tag).

## Testing in the mock

`tools/harness.py` parses tagged `trigger`, `location`, `body`, `voxbox` and
`screen` elements (position only, nested `pos` summed, no rotation) from the
layer files you pass to `job(...)`. Occupancy is faked per trigger
(`engine.e.occupied[handle] = highest Y` or `None`), seal damage via
`engine.e.voxels[handle]`, positions by editing `engine.e.entities[h].pos`.
Cover at least: the job loads with no `jobError`; a required-only finish pays
exactly the required points and records the best; each bonus pays on its own;
each required condition blocks the handoff while it fails; the HUD lines; and
anything your kind does that is new. If the parser needs to understand more
XML (rotations, `vox`, nested bodies), extend it in your own test file (wrap
or post-process `harness.parse_layer`), not in `harness.py`, and report it.

## In-game checks the lead will run

The lead runs your probes (`run_ingame.py assumptions --probes ...`) and then
launches your contract through the HQ terminal and checks that the scene loads
and `job init, error nil` is logged. List in your report anything else that
should be checked in game (for example: a debug line your kind logs at load
with its baseline numbers).

## Final report

Reply with: the branch name and commits; files added or changed; the design
of anything new (kinds, measurement method) in a few sentences each; every
assumption you added (ID, statement, probe scene); test results (the last
lines of the four offline checks); the shared-file changes you need from the
lead; how long you estimate the job takes to play; open questions and risks.
