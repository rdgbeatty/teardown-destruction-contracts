# Mission reference

Read this before you build or change a contract (mission). It covers the files a
mission touches, the interfaces it fills, the test harness, the map tools, the
engine facts and pitfalls that matter, a worked example and the checks to run.
With your job's spec (`docs/missions/<id>.md`) and
`docs/missions/objective-rules.md`, you should not need the framework source.
Everything below was checked against the code on 2026-12-02 (`main` at
`2895652`). Where the code and the docs disagree, the code wins:
[Disagreements](#disagreements-found-2026-12-02) lists each one found.

## 1. Architecture in one paragraph

Teardown runs each `#include` as its own chunk, and chunks share only globals
(A2). Included chunks run before the includer's body (A3). Shared files keep
their internals `local` and export one global table at the bottom. Includes are
paths relative to the including file, never `MOD/` (A1). A script includes each
file once (A15, enforced by `check_globals.py`). Two **registries** are filled
by many files: `CareerCatalog` (one entry per contract, from
`scripts/missions/<id>.lua`) and `ObjectiveKinds` (one entry per condition
kind, from `scripts/conditions/<kind>.lua`). `scripts/career.lua` is the
controller in every scene. It reads the scene param `scene=<id>` and looks up
`Contracts.catalog[<id>]`. With no param it runs the HQ. `scripts/terminal.lua`
(the HQ screen, a version 1 script) also includes the missions and the kinds,
to draw briefings.

## 2. Files a mission adds or edits

| File | Status | What goes in it |
| --- | --- | --- |
| `scripts/missions/<id>.lua` | Exists as a stub for every job | The contract entry (§3). Keep the stub's `required`/`bonus` totals as the award points. |
| `<id>-site.xml` (mod root) | New, committed | Job layer: one `<prefab>` holding everything the contract adds (§5) |
| `tools/scenes/<id>.py` | Exists for jobs 1–6 only. Create it for job 7 and later | Scene spec: script and multiplayer removals, `tag` edits on stock seals, the arrival spawn, the layer instance, the controller (§6) |
| `<id>.xml` (mod root) | Generated, **git-ignored** | Built by `tools/career_scene.py`. Never commit it: it contains Tuxedo Labs map content |
| `tools/tests/test_<id>.py` | New | Harness tests with a `run()` function (§8) |
| `scripts/conditions/<kind>.lua` | New, only for a new kind | The kind (§4) |
| `tools/tests/test_kind_<kind>.py` | New, only for a new kind | Kind tests against a small test layer |
| `docs/assumptions/job-<id>.md` | New if you rely on unverified engine behaviour | Assumption rows (§9) |
| `tools/autorun/probes/<id>_<topic>.xml` and `tools/autorun/scripts/assume/<id>/*.lua` | New if you add assumptions | Probe scene and script (§9) |

Shared files that a new mission needs changed:

- **`.gitignore`**: add `/<id>.xml` under "Generated career scenes". Do this
  before any `git add`. Otherwise the generated scene gets committed.
- **`scripts/condition-files.lua`**: one `#include "conditions/<kind>.lua"`
  line at the end, only for a new kind.
- **`docs/ASSUMPTIONS.md`** index: one row for a new `job-<id>.md`.

Already in place, do not edit: the `contractOrder` entry in
`scripts/contracts.lua` and the include in `scripts/mission-files.lua`.

## 3. Contract interface (`scripts/missions/<id>.lua`)

A mission file only fills the registry and reads no other module at its top
level (`check_globals.py` enforces this). Version 2 scripts run top-level code
twice (A13), so the file must be a plain assignment with no side effects.

```lua
-- <id>: see docs/missions/<id>.md. Job layer: <id>-site.xml.
CareerCatalog = CareerCatalog or {}
CareerCatalog.<id> = {
	sceneId = "demolitioncareer<id>",   -- StartLevel ID
	file = "MOD/<id>.xml",              -- generated career scene
	title = "<Map name>", sender = "...", subject = "...",
	message = "...",                    -- inbox body
	instructions = "...",               -- extra briefing text (terminal)
	earnedTools = true,                 -- every job from 3 on
	supplies = {                        -- optional on-site cabinets
		{ tag = "dc_<id>_fuel", name = "Fuel cabinet", items = { blowtorch = 10 } },
	},
	awards = {
		{ name = "...", required = true, points = 5, conditions = { { kind = "height", name = "...", ... }, ... } },
		{ name = "...", required = false, points = 2, conditions = { ... } },
	},
}
```

How the code uses these fields:

- **Playable** means `file`, `sceneId` and `awards` are all set
  (`Contracts.playable`). A stub has `required`/`bonus` numbers instead of
  `awards`. `Contracts.points` sums award points by `required`. The core test
  requires 20 contracts, **144 required and 204 total** points. So your award
  points must equal the stub's `required` and `bonus` exactly.
- **Awards.** An award passes when every condition in it passes (AND). Points
  are paid per passing award. A finish is accepted only when every
  `required = true` award passes. To express OR, write it inside one kind (see
  `bays`).
- **Finishing.** There is no handoff post. When every award passes (bonuses
  included) a 5 s countdown starts; a fresh measurement at its end must still
  pass them all, and any failing sample cancels it. Once the required work is
  done, any crew member can hold interact for 1.5 s, aiming at nothing usable,
  to finish early. The HUD turns passing rows green and shows a banner for
  each state.
- **Sampling.** `Job` measures every condition every second, 0.25 s after an
  explosion or shot or while a crew member holds the tool button, and again,
  fresh, at the finish. Every condition is **live at the finish**: nothing latches. Each kind's
  `tick` runs every server tick. The career record stores `best.<id>`,
  `latest.<id>` and `gained.<id>`. A replay pays only the gain over the best.
- **`earnedTools`** adds every rank tool whose threshold is at or below the
  host's career score, at stock upgrade levels. Each finite tool gets **one
  crew-wide starting stock** of its default capacity. Without `earnedTools`
  the crew gets only the starter kit (sledge, spray can, extinguisher).
- **`supplies`.** For each entry, `FindBody(tag)` locates the cabinet body,
  which gets the `interact` tag. An item counts only if the tool is in the
  crew's kit **and** has an ammo capacity. Items for locked or unlimited tools
  are dropped silently. **A missing cabinet body is skipped silently, with no
  `jobError`**, so test that the cabinet shows on the HUD
  (`"<name>: <n> <unit>"` in `shared.supplies`).
- **Load errors.** If a kind's `load` returns `nil, message`, `shared.jobError` holds the message,
  the HUD shows it, the log reads `job init, error <message>`, and nothing is
  measured.

**Tools at the minimum guaranteed score** (the sum of earlier jobs' required
points; rank thresholds from the installed `data/game.lua`; ammo defaults
from `data/tools.lua`):

| Job | Enters at | Rank tools on the required route (default stock) |
| --- | ---: | --- |
| 3 | 5 | blowtorch (20 fuel) |
| 4 | 9 | blowtorch |
| 5 | 13 | + shotgun (12) |
| 6 | 18 | + planks (8) |
| 7, 8 | 23, 29 | + pipe bombs (6) |
| 9 | 35 | + gun (6) |
| 10, 11 | 42, 49 | + bombs (6) |
| 12 | 57 | + wire (6) |
| 13 | 65 | + rocket (6) |
| 14 | 73 | + leaf blower |
| 15 | 82 | + booster (6) |
| 16 | 91 | + turbo (6) |
| 17 | 101 | + explosive (4) |
| 18 | 111 | + rifle (6) |
| 19, 20 | 121, 132 | + steroid (2) |

The starter kit is always present. Balance the job at its entry score with
stock ammo, plus the cabinets the brief names. Keep a margin of about 25% on
the main consumable.

**Sizing.** Use the [catalog pacing table](MISSION_CATALOG.md#pacing-for-jobs-120)
and the assigned brief for jobs 1–20. Budget for required work alone at the
entry score, both solo and with four players.

## 4. Condition kinds

### Kind interface (`scripts/objectives.lua`)

```lua
ObjectiveKinds = ObjectiveKinds or {}
ObjectiveKinds.<kind> = {
	load = function(condition) return target end,           -- or nil, "message naming condition.name"
	evaluate = function(condition, target) return pass, statusText, markers end,
	summary = function(condition) return "briefing line" end,
	tick = function(condition, target, dt) end,             -- optional, every server tick
	permanentLoss = true,                                   -- optional
}
```

- `load` runs once at job start, before players act. It finds the tagged
  entities, records baselines and validates the authored data. Fail loudly
  here rather than measure the wrong thing.
- `evaluate` is a fresh measurement. `markers` is a list of
  `{ pos = Vec, text = string, pass = bool }` drawn in the world.
- `summary` is the briefing line in the inbox and terminal. It also runs in
  the terminal screen script, so a kind file must not touch `server`, `client`
  or `shared`, or read `Objectives.*`, at its top level. Read helpers inside
  functions only.
- `permanentLoss`: if a **required** condition of this kind fails, the
  snapshot sets `requiredLost` and `lostName`. The HUD then says
  "`<name>` was lost. Abandon from the pause menu and accept the job again."
- `Objectives.validate()` (core test) requires `load`, `evaluate` and
  `summary` to be functions.
- Helpers: `Objectives.taggedTriggers(tag)` returns triggers sorted by
  numeric tag value (`tag=1`, `tag=2` ...). `Objectives.triggerCenter(t)`
  returns a trigger's centre. `Objectives.quatAngle(a, b)` returns the angle
  between two rotations in degrees. `Objectives.kind(name)` returns a
  registered kind.

### Existing kinds (fields as read by the code)

| Kind | Fields | Measures | Passes when |
| --- | --- | --- | --- |
| `height` | `zone` (trigger tag), `ground` (location tag), `limit` m | Pile height: `Measure.top(zone)` (anything but players and vehicles) minus ground Y | height ≤ limit (+0.0001). Load fails if the ground is outside the zone's X/Z, if ground + limit is outside the zone's Y, or if the zone is **already clear** at load. Once most of the floor is within the limit the marker points at the tallest piece |
| `lane` | `cells` (trigger tag with `=1..n`), `width`, `headroom` (briefing only), `rubble` m (optional) | Per cell: `IsTriggerEmpty(cell, true)`, and `Measure.top(cell)` against the cell bottom + `rubble` (default in `lane.lua`) | no cell is blocked by either. The marker sits over the first blocked cell's highest point |
| `seal` | `seals` (shape tag), `count` (must equal the shapes found with >0 voxels), `keep` | Per shape: valid, ≥95% of its voxels, ≤0.25 m and ≤10° from its start pose | intact ≥ `keep`. `permanentLoss` |
| `fire` | `zones` (trigger tag) | `QueryAabbFireCount` per box | 0 fires |
| `footprint` | `zone` (trigger tag, may span several boxes), `ground`, `cutoff` m, `share` 0–1, `cell` (default 0.25), `columns` (default `<zone>_column`) | Generated column triggers (§6) with anything in them at load (`Measure.top`) form the baseline. Counts the clear ones | cleared ≥ ceil(share × baseline). Load fails if the grid is missing, stale, over 2048 columns, or the baseline is empty. Logs `footprint: <name> baseline a of b columns, c to clear` |
| `deliver` | `item` (exactly one body tag), `destination` (box trigger tag), `points` (≥2 body-local `{x,y,z}`), `dwell` s (default 2), `core`/`trim` (optional shape tags on the item), `tilt`° (optional), `place` (briefing name) | Every point inside the box, the body at rest (≤0.1 m/s, ≤0.2 rad/s), the core ≥95%, the trim within pose tolerance, the tilt; `tick` runs the dwell timer | all of these now and the dwell full. `permanentLoss` |
| `bays` | `bays = { { name, short, lane, frames }, ... }` (≥2, the same list in each condition), `mode` `"open"`/`"spare"`, `frames` (seals per bay), `width`, `headroom`, `length` | Delegates to `lane` and `seal` | open: any bay's lane is clear. spare: the chosen spare bay keeps every frame |
| `seededfire` | `zones` (as `fire`), `seeds` (location tag, each inside a zone) | Starts one fire per seed at load (`SpawnFire`), then as `fire` | 0 fires in its boxes. One condition per yard. A110, A111 unverified in game |
| `circuit` | `vehicle` (exactly one tagged vehicle), `gates` (trigger tag `=1..n`), `park` (trigger tag), `place` (briefing name) | `tick`: the next gate counts when a player drives the vehicle into it; the completed drive latches; a replaced vehicle starts over | drive complete and the vehicle in the park box at rest (live). A112 to A114 unverified |

Outside the current framework and unnecessary for the redesigned jobs 9–20 are phases and ordered
inspections, item reset interactions, and multi-tick surveys with two
passing sweeps. A job that needs one adds it as a new kind (new behaviour in
a new file). If the core in `objectives.lua` or `job.lua` must change, write up
the change instead of making it.

## 5. Job layer (`<id>-site.xml`)

```xml
<prefab version="2.0.0">
	<group name="<Contract title>">           <!-- exactly ONE root element (A17) -->
		... targets, triggers, locations, seals, cabinets ...
		<group name="Career Co-op arrival" layer="careercoop">
			<location tags="dc_spawn" pos="..." rot="0 0 0"/>  <!-- x4 -->
			<body name="Abandon contract post" tags="dc_abort unbreakable" pos="..."> ... </body>
			<!-- optional: <body tags="dc_locker unbreakable"> crew locker -->
		</group>
	</group>
</prefab>
```

| Tag | Element | Read by | Required |
| --- | --- | --- | --- |
| `dc_abort` | body | `job.lua` (host only) | no, but every job has one |
| `dc_spawn` | location ×4 | `crew.lua`, co-op only | for co-op |
| `dc_locker` | body | `supplies.lua`, co-op only | no |
| your `supplies[].tag` | body | `supplies.lua` | silently skipped if missing |

Layer rules:

- **One root element.** An `<instance>` loads only the prefab's first
  top-level element (A17). The core test `test_job_layers` checks this for
  every `<prefab>` file in the mod root.
- **Never tag anything inside a `<compound>`.** A compound merges its children,
  so their tags cannot be found (A61, False). `test_job_layers` checks this.
  Put seals and tagged parts beside the compound as plain voxboxes.
- **Coordinates are layer frame.** The instance sits inside the map's root
  `<scene>` transform (A55: verified for `rot`; a root `pos` is assumed to work
  the same). Read map numbers with `maptools.py ... --layer-frame`.
  `--layer-frame` undoes only the `<scene>` transform. Many maps instead wrap
  everything in a moved top-level group (Marina "everything", Lee Chemicals
  "scene", Villa Gordon "Everything"); appended elements sit outside it, so
  numbers copied from inside that group are wrong. Either write world numbers
  (as `leeboatslot-site.xml` does) or append the spawn and instance inside a
  group with the same `pos`/`rot` (as `tools/scenes/villaglass.py` does). Job 4
  shipped floating 20 m up from this mistake.
- `<trigger type="box" size="X Y Z">`: `pos` is the **bottom centre**. The
  box is centred in X/Z and extends upward by Y.
- `<voxbox size="X Y Z">` is in voxels (0.1 m), and `pos` is its
  **minimum corner**. `template="wood|glass|metal|concrete|masonry"` or
  `material="..."` both work. Wood and glass are soft (the sledge breaks
  them). Metal is medium: the blowtorch cuts it, the sledge does not (A30, A60;
  hand play still owed, A33).
- Positions nest: a child `pos` adds to its parent's, turned by the parent's
  `rot`. To mark a landmark at an odd angle, put its triggers in a group with
  the landmark's turn (`rot="0 a 0"`): the engine tests turned triggers as
  turned boxes (A75 to A77), and the harness and `footprint_grid.py` follow
  the turn. Keep the layer's root group unmoved and unturned.
- Tag the floor, posts and cabinets `unbreakable` where they must survive.
  Put the arrival, the abort post and any cabinet on retained
  ground, reachable on foot after a bad collapse.
- Keep seals and retained scenery **outside** every measured volume. Keep the
  limit plane of a `height` zone inside the zone. Start lane cells 0.1–0.15 m
  above the floor (a floor allowance).
- Record in XML comments where each number came from (the map element,
  summed transforms, the floor height). Every existing layer does this.

## 6. Scene spec and generated files

`tools/scenes/<id>.py` defines `SCENE = { "file", "map", "namespace"? ,
"edits" }`. `namespace` defaults to `map`, which gives the import folder
`maps/<namespace>/`. Edits are applied in order. Each pattern is a Python
regex matched per line, and must match exactly `count` lines (default 1;
`"all"` means one or more). A game update that moves things then fails
loudly.

```python
{"remove_line": r'<script file="sandbox\.lua"/>'}
{"remove_block": r'^\t<group name="multiplayer">', "count": 1}   # opening line through its closing tag
{"replace": pattern, "with": text}
{"insert_before": pattern, "lines": [...], "offset": 0}
{"tag": r'<voxbox name="roof" pos="-3\.2 2\.9 ', "tags": "dc_<id>_roof"}   # adds to the element's tags
{"tag": r'<group name="bus stop"', "tags": "dc_<id>_shelter", "shapes": True}   # every shape in the block
{"append": [ '<spawnpoint name="... arrival" pos="..." rot="0 0 0"/>',
             '<instance file="MOD/<id>-site.xml"/>',
             '<script file="MOD/scripts/career.lua" param0="scene=<id>"/>' ]}
```

Always remove the map's `main.lua`, `sandbox.lua`, the stock spawnpoint, and
the `multiplayer` group (ammo pickups, deathmatch spawns). Also remove any
alarm or heist scripts. Do not remove stock geometry to rebuild it: target it
where it stands and `tag` what a condition must find (jobs 1 to 6 all do since
2026-12-15). The arrival `<spawnpoint>` lives in the spec, not in the layer.
In the tests, list each tagged stock shape in `tools/stock_tags.py`: the harness
adds it as a stand-in entity, since the layer does not carry it. Check the
layout with `tools/tests/stock_layout.py`: `check_layer` keeps seals, spawns and
the abort post out of the work volumes and checks that the layer builds
nothing; `check_scene` checks that the spec removes no stock structure and
that the built scene carries the tags. When the stock target is turned, put
the triggers in a group with its pose (job 3); footprint grids follow the
turn.

`tag` marks official geometry where it stands, so a condition can find it
without a rebuilt copy. With `"shapes": True` it tags every voxbox, vox and
voxagon in the matched block and skips the members of a `<compound>` (their
tags are not findable, A61); tagging one such member fails. Run
`tools/maptools.py audit <map> <landmark>` first to see whether the landmark is
static or made of props, and read
[stock-structures.md](assumptions/stock-structures.md) for what the
conditions can measure on props.

Generated files:

- `python3 tools/career_scene.py --import <id>.xml` imports the official map
  into the git-ignored `maps/` (30–65 MB, first time only) and writes
  `<id>.xml`. `--check` writes nothing. The core test `test_scene_specs`
  applies every spec whose map is imported.
- `$V tools/footprint_grid.py <id>` writes the column triggers of every
  footprint condition into `<id>-site.xml`, between generated comments. Run it
  again after changing a zone, the ground, the cutoff or the cell. Use
  `--check` to test for staleness (`tools/tests/test_turned.py` checks every
  contract's grids). A zone turned about the vertical axis (its own `rot` or
  a group's) gets a grid laid out in its own frame, each column turned alike;
  all of one condition's zone triggers must share the turn, and tilted zones
  are refused. Needs `lupa`.

## 7. Map tools (`tools/maptools.py`)

Read-only queries on official maps, job layers and `.vox` files. Never parse
map XML yourself. `MAP` is an official map folder name (`cullington`,
`evertidesmall` ...), a mod-root file (`cullbus-site.xml`, `marina.xml`), or a
path. Official maps live at
`/mnt/c/Program Files (x86)/Steam/steamapps/common/Teardown/mods/<map>/main.xml`.
Map folders per job: `docs/missions/map-sources.md`.

```bash
python3 tools/maptools.py find  MAP [REGEX] [--tag KEY[=VAL]] [--type voxbox] [--file REGEX]
python3 tools/maptools.py tree  MAP '#26' --depth 3          # subtree by #id or pattern
python3 tools/maptools.py box   MAP X0 X1 Z0 Z1 [--y Y0 Y1] [--origin] [--all-types]
python3 tools/maptools.py plan  MAP X0 X1 Z0 Z1 [--y Y0 Y1] [--step M] [--thin M]   # top-down map
python3 tools/maptools.py vox   FILE.vox [--map MAP] [--match REGEX]
# all: --layer-frame (layer coordinates), --limit N (default 50, 0 = none), --wide
```

Each output line reads
`#id type name [tags] @(x y z) yaw|tilted x a..b y a..b z a..b file < parent < grandparent`.
The `#id`s count elements in document order. Output uses world coordinates by
default and says when the map's root is rotated or moved (`evertidesmall`,
`merlin`, `quilezsecurity`). Pass **`--layer-frame`** for numbers you will
write into a job layer.

None of the following is measured in game:

- Bounds are axis-aligned, so rotated objects look bigger than they are.
- `.vox` bounds assume a bottom-centre pivot.
- `voxagon`s with an `axis`, and `<instance>` prefabs, have no bounds.
- `plan` fills whole bounding boxes, so narrow `--y` to cut out roofs and
  floors.

Typical site search: `find` the brief's landmark name, `tree` its group, then
`box`/`plan` around it with a narrow `--y` to find a flat floor and its top Y.

## 8. Test harness (`tools/harness.py`)

The harness runs the real mod scripts under Lua 5.1 (`lupa`) against a fake
engine (`tools/lua/mock_engine.lua`). The fake engine models only
verified behaviour. It checks logic, wiring, text and point maths. It cannot
check physics, placement or play time.

**Layer parsing** (`tools/layer_parser.py`) turns every *tagged* element of
the given layer files into an entity: `kind` (the element name), `tags`
(dict; `a=1` gives `{"a": "1"}`), `pos` (world position, parent positions
and `rot` composed) and `rot` (quaternion). Triggers get `lower`/`upper`, the
world box around the turned box as `GetTriggerBounds` returns it (A77), and
`axes`/`size` so the mock's `IsPointInTrigger` tests the turned box (A75). Voxboxes get `voxels` = x·y·z. Like the engine, a prefab keeps only its
first root element, and tagged compound children are dropped. Handles are
1-based indexes in document order. Lookup functions by entity kind:
`FindTrigger(s)` takes `trigger`, `FindLocation(s)` takes `location`,
`FindBody`/`FindBodies` take `body`, **`FindShapes` takes `voxbox` only** (a
tagged `<vox>` is invisible to the mock), and `FindScreen` takes `screen`. The
`true` (global) argument is ignored.

**API**

```python
from harness import Engine, job, start, office, check, RECORD, MOD, \
    occupy_footprint, set_footprint_share, footprint_columns
import harness  # harness.parse_layer(path) for layout tests

engine = Engine(registry, [LAYER], "<id>", multiplayer=False, players=(0,), extra_lua=None)
engine.load("career.lua", before_main=LUA)  # before_main runs after the includes, before career.lua's body
start(engine)                               # server.init() + client.init(): job load happens here
# shortcut: engine = job(registry, "<id>", LAYER, ...)  (loads, does not start; no before_main)
hq = office(registry)                       # HQ scene, started, with dc_computer and the terminal screen
```

| Engine member | Use |
| --- | --- |
| `handle(tag, kind=None)` / `handles(tag)` | entity handle(s) by tag |
| `tick(count=1, dt=1/60)` | `server.tick`. Input is cleared after each tick. `engine.lua.globals().server.tick(1.1)` forces one sample |
| `press(player, "interact")` | input for the next tick. Aim first with `engine.e.aim[player] = handle` |
| `draw()` | runs `client.draw()` (or the screen's `draw()`) and returns every `UiText` string |
| `reg(key)` / `e.reg` | registry |
| `e.occupied[h] = y` / `None` | trigger occupancy both tests see (structure, heavy pieces): `IsTriggerEmpty` returns `false, {cx, y, cz}`, or empty when `None`. Drives height, lane, footprint, bays |
| `e.loose[h] = y` | light loose material or light props: only the plain test sees it |
| `e.piles[n] = {lower, upper}` | light loose boxes in the world: the plain test sees the part inside a trigger, rays hit them (see `tools/tests/test_measure.py`) |
| `e.vehicles[n] = {vehicle, body, lower, upper}` | vehicle boxes: the plain test sees them, `QueryRejectVehicle` hides them from the next ray |
| `e.events[kind] = n` | `GetEventCount` (`explosion`, `projectilehit`) |
| `e.voxels[h] = n` | a shape's current voxel count (seals, cores) |
| `e.entities[h].pos = lua.table_from([x, y, z])` | move a location, body or shape (seal displacement) |
| `e.fires = n` | what **every** `QueryAabbFireCount` returns |
| `e.ammo["p:tool"]`, `e.tools["p:tool"]` | ammo and enabled tools per player |
| `e.started` | `{sceneId, file, layers}` of the last `StartLevel` |
| `e.screen`, `e.uiScreen` | the player's screen and the drawing screen (terminal tests) |

Shared state after `start`: `g = engine.lua.globals().shared`;
`g.jobError`; `g.awards[i].conditions[j].text` and `["pass"]`; `g.markers`;
`g.requirementsMet`; `g.requiredLost`; `g.supplies` (HUD lines); `g.result`
(`points`, `best`, `gained`) after a successful submit. `server.targets` is
`nil` until load. A footprint baseline must be occupied **before** `start()`
(`occupy_footprint`). Afterwards, use `set_footprint_share(engine, zone, s)`.

**Career record.** `registry = {RECORD: "1;best.<prev>=n;...;mail.<prev>=1;..."}`
sets the career score that `earnedTools` reads. See `MIN_RECORD` in
`tools/tests/test_cullbus.py`. An empty registry gives score 0 (starter kit).

**Unverified engine calls.** Stub them in your test with `extra_lua=` or
`before_main=`, and name the assumption ID in a comment. Never add them to
`ENGINE`. `GetShapeBody`, `GetBodyVelocity`, `GetBodyAngularVelocity`,
`TransformToParentPoint` and friends are not in `ENGINE`. Reuse
`from test_kind_deliver import DELIVER_STUBS` (it sets `engine.velocity`,
`engine.spin`, `engine.shapeBody`), as `test_mallaisle.py` does. If the
parser must understand more XML, post-process `harness.parse_layer` in your
own test file (as `test_cullbus.layer_boxes` does) and report it.

**What to cover** (see `tools/tests/test_cullbus.py` for all of these):

- the layout of the layer itself: volumes contain their targets, seals and
  posts sit outside the volumes, and the scene spec appends the right lines;
- briefing text in the terminal (`office` → `read:<id>` / `launch:<id>`
  requests → `Engine(..., screen=True).load("terminal.lua")`);
- load without `jobError`, the kit at the entry score, and the HUD lines;
- each required condition blocking the finish on its own;
- a required-only finish paying exactly the required points and saving
  `best.<id>`;
- each bonus paying on its own, and a replay paying only the gain;
- seal loss and `requiredLost`;
- cabinets;
- co-op stock;
- anything new your kind does.

### Test Lua (`tools/lua/`)

Longer Lua used by the tests lives in `tools/lua/*.lua`, loaded with
`harness.lua_source(name)`: the fake engines, the deliver stubs and the
`briefing_lines` query. One-line queries and fixtures that Python formats stay
inline.

### Teardown API definitions (editor and Serena)

The game ships LuaLS definitions for the engine API in its `data/` folder
(`script_defs.lua`; also `voxscript_defs.lua` and a `td_vscode_plugin.lua`
that is not used here). `.luarc.json` loads `script_defs.lua` from the default
Steam path under WSL; edit it if the game is elsewhere. It also allows the
`include` global and turns off the checks that `#include` lines and probe
scripts trip, so `tools/check_globals.py` remains the authority on includes and
syntax. These definitions describe signatures, not verified behaviour (see
`docs/ASSUMPTIONS.md`). Text searches are still needed before renaming a Lua
symbol: reference search does not see Lua inside Python strings.

## 9. Engine assumptions and pitfalls

Workflow (`docs/ASSUMPTIONS.md`): any engine behaviour you rely on that is not
already **Verified** in `docs/assumptions/` goes into
`docs/assumptions/job-<id>.md` as **Unverified**, with an ID from your
reserved range. So far job N has used A{N}0–A{N}9; your brief names the
range. Add a probe for each one:

- one scene `tools/autorun/probes/<id>_<topic>.xml` (a bare scene of the
  autorun mod, with a voxbox floor, the fixture and
  `<script file="MOD/scripts/assume/<id>/<topic>.lua"/>`);
- an `expect: A71 A72` comment in that scene (the runner refuses a scene
  without it);
- a script starting `#version 2` and `#include "../probelog.lua"`, which
  reports with `ProbeLog.result("<id>", "A71", passed, detail)`. Print the
  measured values in `detail`, so a failure can be diagnosed from the log.

`MakeHole(pos, soft, medium, hard)` stands in for tools: soft means the
sledge, medium means the blowtorch. Template: `probes/cullbus_physics.xml`
with `scripts/assume/cullbus/physics.lua`. Only the lead session runs probes
(`run_ingame.py assumptions --probes <name>`).

**Facts that shape missions**

- **Rubble counts by pile height (2026-12-06).** `height`, `lane`,
  `footprint` and `bays` measure the highest point of anything in a zone
  except players and vehicles (`scripts/measure.lua`): standing props and
  heaps count, scraps lower than the allowance (the height limit, the
  footprint cutoff, the lane's rubble allowance) do not. The stock demolition
  filter `IsTriggerEmpty(t, true)` alone ignores light loose bodies and light
  props (A18, A70, A71) and counts heavy ones (A85); lanes still apply it too.
  A vehicle never blocks a zone (rays, A87). Not yet played in game.
- **Design rules (user, 2026-12-02; rubble corrected 2026-12-05).** A large
  rubble pile should count and scattered pieces be forgiven (pile height,
  above).
  Leave a reasonable margin, as jobs 1 and 2 do
  (height limits 0.6 to 0.8 m). Size targets for a four-player crew.
- Players (A44) and vehicles (A43) never occupy a trigger under the filter.
  A column 0.05 m above a static floor does not see the floor (A41).
- Physics: a static voxbox whose only static contact is destroyed becomes
  dynamic and falls (A31). A torch-cut piece of a static metal box falls away
  (A32). A static `<compound>` stays up while any part still touches the
  ground (A62).
- Dynamic bodies: a `<body dynamic="true">` frame is its element. Child
  voxbox local positions are their authored positions (A50). `FindBodies`,
  `FindShapes` and `GetShapeBody` work on dynamic bodies (A52), and
  `MakeHole` lowers voxel counts (A53). Velocity read 0 m/s on a falling body
  at 0.31 s (A51, partly false), so the dwell is what guards `deliver`.
- 1100 triggers on one tag load, and one tick can test them all (A46). The
  footprint cap is 2048 per condition.
- `log.txt` is written only when the game quits, and `DebugPrint` does not
  reach it (A10, A11). Use `DebugLog.line(source, text)` (`level.dcdebug.*`)
  for anything the lead should read from a run. The footprint kind logs its
  baseline.
- Saves: `savegame.mod.*` keys persist (A9). The local and Workshop copies
  keep separate saves.
- Lua: only base, string, table, math and coroutine (A6, unverified; no `io`,
  `os`, `require` or `loadstring`).
- Single player's host ID is 1 in game (A4). The harness uses 0 by default.
  Never hard-code a player ID.

**Pitfalls that bit earlier jobs**

- A second root group in a layer silently vanishes in game (A17).
- Tags inside a `<compound>` are not found, so a seal there gives
  "Expected 1 seals ... found 0" (A61).
- A rotated map root (`evertidesmall`) needs layer-frame coordinates (A55).
- A `height` zone that is already clear at load, or a ground marker outside
  the zone, is a load error.
- A stale or missing footprint grid is a load error: run
  `footprint_grid.py` again.
- A cabinet with a mistyped tag, or stocking a tool the crew has not
  unlocked, fails silently.
- Generated `<id>.xml` must be git-ignored before your first commit.
- Kind or mission files that read other modules at the top level fail
  `check_globals.py`.

## 10. Worked example: job 6, `cullbus`

The most complete job, and the model for targeting **official geometry**:
`height` twice, `lane`, `seal` on stock shapes, `footprint`, a cabinet,
earned tools. Reworked 2026-12-15 from a contract-built shelter to the stock
one plus a stock garage. Read these files in full when you need detail.

1. **Spec** (`docs/missions/cullbus.md`): take down the stock bus shelter and
   the Beige house garage, clear the boarding strip and side gate, keep the stock bus stop
   sign. Bonus: clear the garage slab, keep the power pole and two fence runs.
   Required 5, bonus 2.
2. **Site** (`maptools.py find cullington "bus stop"`, then `tree`, `audit`
   and `box`): the "bus stop" group's foundation is the pad, x −41.8..−36.8,
   z −16.1..−1.2, top y 12.5; the shelter is jointed metal and glass props.
   The garage (`#1258`) is built by voxscripts: its extents and materials come
   from reading `data/built-in/voxscript/{foundation,walls,roof}.lua` with the
   group's parameters (slab top y 12.5, walls x −46.0..−38.1, z 1.3..14.1,
   ridge about y 17.7; wood and plaster). Cullington's root is not rotated, so
   world coordinates equal layer coordinates. The derivation is the comment at
   the top of `cullbus-site.xml`.
3. **Mission file** (`scripts/missions/cullbus.lua`):

   ```lua
   earnedTools = true,
   supplies = { { tag = "dc_cullbus_fuel", name = "Fuel cabinet", items = { blowtorch = 10 } } },
   awards = {
   	{ name = "Clear the stop and the lot", required = true, points = 5, conditions = {
   		{ kind = "height", name = "Shelter", zone = "dc_cullbus_shelter_zone", ground = "dc_cullbus_ground", limit = 0.6 },
   		{ kind = "lane", name = "Boarding strip", cells = "dc_cullbus_strip", width = 2, headroom = 2.5 },
   		{ kind = "height", name = "Garage", zone = "dc_cullbus_garage_zone", ground = "dc_cullbus_lot_ground", limit = 0.6 },
           { kind = "lane", name = "Side gate", cells = "dc_cullbus_gate", width = 3, headroom = 2.2 },
   		{ kind = "seal", name = "Bus stop sign", seals = "dc_cullbus_sign", count = 1, keep = 1 },
   	} },
   	{ name = "Clean handover", required = false, points = 2, conditions = {
   		{ kind = "footprint", name = "Garage slab", zone = "dc_cullbus_lot_footprint",
   			ground = "dc_cullbus_lot_ground", cutoff = 0.2, share = 0.9, cell = 0.5 },
   		{ kind = "seal", name = "Power pole", seals = "dc_cullbus_pole", count = 1, keep = 1 },
   		{ kind = "seal", name = "Fence runs", seals = "dc_cullbus_fence", count = 2, keep = 2 },
   	} },
   },
   ```

4. **Layer** (`cullbus-site.xml`, one root group "Keep the bus running"): only
   marks, triggers, the cabinet and spawns; it builds nothing.

   ```xml
   <voxbox ... color=".93 .78 .24"/>   <!-- strip paint, below the gauge cells -->
   <trigger tags="dc_cullbus_shelter_zone" pos="-39.7 12.55 -12.1" type="box" size="4.2 3.85 8.4"/>
   <location tags="dc_cullbus_ground" pos="-39.7 12.5 -12.1"/>          <!-- pad top -->
   <trigger tags="dc_cullbus_strip=1" pos="-37.8 12.65 -14.95" type="box" size="2 2.35 2.1"/>  <!-- ... =4 -->
   <trigger tags="dc_cullbus_gate=1" pos="-50.5 12.6 1.0" type="box" size="3 2.1 0.6"/>
   <trigger tags="dc_cullbus_gate=2" pos="-50.5 12.6 1.6" type="box" size="3 2.1 0.6"/>
   <trigger tags="dc_cullbus_garage_zone" pos="-41.85 12.55 7.575" type="box" size="8.2 5.45 13.15"/>
   <trigger tags="dc_cullbus_lot_footprint" pos="-41.95 12.55 7.65" type="box" size="7.9 5.45 12.9"/>
   <location tags="dc_cullbus_lot_ground" pos="-41.9 12.5 7.6"/>        <!-- slab top -->
   <body name="Fuel cabinet" tags="dc_cullbus_fuel unbreakable" pos="-27.3 12.2 -7.45"> ... </body>
   <group name="Career Co-op arrival" layer="careercoop"> 4× dc_spawn, dc_abort </group>
   <!-- footprint grid dc_cullbus_lot_footprint_column: generated by tools/footprint_grid.py -->
   ```

   The stock front supports (0.3 m metal) start in the strip's end cells and
   must be cut flush; the strip cells start 0.15 m above the pad, so the paint
   stays below them. The garage volumes stop at x −45.95 and z 14.15 so the
   fence runs that meet its corners stay outside; every seal is outside every
   volume.
5. **Scene spec** (`tools/scenes/cullbus.py`): removes `main.lua`,
   `sandbox.lua`, the spawnpoint and the `multiplayer` group, and removes no
   stock structure. Four `tag` edits mark the seals where they stand: the sign
   pole voxbox (`dc_cullbus_sign`; the sign plates are a compound, A61), the
   electric pole vox (`dc_cullbus_pole`) and two fence brush voxboxes
   (`dc_cullbus_fence`). Protect #1270 and #1272 so #1271 can be cut. It then appends the arrival spawn
   `pos="-39.6 12.5 -2.6"`, the instance and the controller with
   `param0="scene=cullbus"`. `.gitignore` lists `/cullbus.xml`.
6. **Generate**:
   - `$V tools/footprint_grid.py cullbus` (needs `lupa`, §11)
   - `python3 tools/career_scene.py --import cullbus.xml`
7. **Tests** (`tools/tests/test_cullbus.py`): the maps are not committed, so
   `STOCK_SEALS` adds stand-in shapes with the seal tags at the stock shapes'
   world corners, and the stock boxes the layout checks use are constants
   from `maptools.py`. When `maps/cullington` is imported, `test_layout` also
   builds the scene and counts the tags. `site()` builds the engine with an
   18-point `MIN_RECORD`, occupies the shelter zone at y 16.1, the garage zone
   at the ridge and the two end strip cells, occupies the footprint baseline,
   then calls `start`. Helpers:
   - `finish_required()` clears the occupancy;
   - `submit()` calls `engine.finish()`: a fresh sample, then interact held
     for 1.6 s aiming at nothing;
   - `sample()` ticks 5.1 s.

   Test functions: `test_layout`, `test_briefing`, `test_load_kit_and_hud`,
   `test_cabinet`, `test_required_blocks_handoff`, `test_sign_loss`,
   `test_bonus`, `test_coop_stock`, all called from `run()`.
8. **Probes** (`probes/cullbus_physics.xml`, A60–A62): material tiers and the
   compound behaviour behind the first, contract-built version; A60's tiers
   still apply (steel supports need the torch, glass the sledge). The rework's
   own assumptions (A64 to A66) are checked by the job run and hand play.
   Rows: `docs/assumptions/job-cullbus.md`.
9. **In game** (lead): `run_ingame.py jobs --jobs cullbus` should log
   `job init, error nil` (all four seal tags found) and a garage slab
   footprint baseline near its 416 columns. Not run since the rework.

## 11. Verification commands

From the mod folder in WSL. The tools need `lupa`:
set `V=~/.demolition-career-venv/bin/python` (setup in `AGENTS.md`).

```bash
$V tools/check_globals.py && $V tools/check_globals.py --mod tools/autorun   # "0 problem(s)" twice
$V tools/test_career.py            # core tests + every tools/tests/test_*.py; ends "0 failure(s)"
$V tools/test_career.py <id>       # core tests + test files whose name contains <id>
$V tools/test_autorun.py           # autorun state machine; ends "0 failure(s)"
$V tools/footprint_grid.py <id> --check                 # if the job has footprint conditions
python3 tools/career_scene.py --check                   # specs still apply to the imported maps
git status --short                                      # no generated <id>.xml, no maps/
```

Lead only (launches Teardown; the user presses Play on the mod named):
`python3 tools/run_ingame.py assumptions --probes <id>_<topic>`,
`python3 tools/run_ingame.py jobs --jobs <id>`, or `full --jobs <id> --probes ...`.
Expected in a job run: `job init, error nil`, plus any `DebugLog` lines your
kind writes. Hand play then checks the arrival, placement, play time and ammo
use.

## Disagreements found (2026-12-02)

Checked against the code. Nothing was changed in code by this document.

1. **`docs/HANDOFF.md` code-layout table and A13 note** name
   `Contracts.add("<id>", { ... })` and `Objectives.register(kind, { ... })`.
   Neither function exists. The code uses registry assignment:
   `CareerCatalog.<id> = { ... }` and `ObjectiveKinds.<kind> = { ... }`. That
   assignment is what makes the A13 double run harmless.
2. **`scripts/conditions/footprint.lua` header comment** says the demolition
   filter "ignores small debris and vehicles, counts substantial rubble".
   A18 (Verified) and A42 (False) show it ignores loose bodies of every size
   probed. Fixed 2026-12-06: the kind now measures pile height
   (`scripts/measure.lua`), so heaps above the cutoff count.
3. **`scripts/missions/mallaisle.lua` instructions** say "debris in the
   corners blocks the cart route". Since 2026-12-06 it does, for pieces
   standing higher than the lane's rubble allowance (not yet played).
4. **`tools/tests/test_kind_deliver.py` / `test_mallaisle.py`** describe
   A50, A52 and A53 as unverified stubs. They were Verified on 2026-12-02 but
   are still stubbed locally, not modelled in `tools/lua/mock_engine.lua` (workflow
   step 4 owed).
5. **The old `docs/MISSION_AGENT_BRIEF.md`** was stale in several places. It
   listed four kinds (there are seven) and include lines only for footprint
   and deliver (bays has one too). It said a starter scene spec exists for
   every job (only jobs 1–6 have one). It cited `beachshade.lua` for
   `earnedTools = true`, which beachshade, as job 2, does not set. It did not
   mention the `.gitignore` line. The brief now points here.
