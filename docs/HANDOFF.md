# Handoff: state as of 2026-12-17

Read this first, then `docs/ASSUMPTIONS.md` (index of `docs/assumptions/`). The
mission specs are indexed in `docs/MISSION_CATALOG.md` (one file per job in
`docs/missions/`) and the milestone plan is in `docs/PLAN.md`.
Files, interfaces, harness, map tools and pitfalls are in
`docs/MISSION_REFERENCE.md`.

## All 20 jobs built offline

Jobs 1–8 follow the revised briefs. Jobs 9–20 now have scenes and awards. The offline tests cover progression, clearance, optional awards and the 144/204 point totals. Rebuild a fresh checkout with `~/.demolition-career-venv/bin/python tools/career_scene.py --import`. The generated scenes and installed map assets stay outside Git.

**Next up is in-game verification.** No revised mission has been timed or played. Start with `rockfishline_belt` for [A130](assumptions/job-rockfishline.md). Test the stock kit before relying on the conveyor cuts. In the fish hall the deck is optional, the cages count as clutter and the cave stays outside the work. Run `cargo_bodies` for the amp and warehouse container, then check the real joints, drops, vehicle circuit, fire spread and clearance baselines on site. Follow [the checklist](missions/implementation.md) with a solo player and a four-player crew. Use commit `926eca9` for the original jobs 1–7 timing baseline.

## Historical notes

The entries below describe earlier builds and design work.

## Jobs 9–20 redesigned offline (2026-12-16)

Start at the [catalog](MISSION_CATALOG.md) and [implementation checklist](missions/implementation.md). Twelve site-based designs replace the old briefs. Nine map sheets, zone diagrams and updated inbox previews accompany them. No playable jobs were added. The job 8 material probe and design decisions still come first. Use job 9 to prove loose prop delivery before taking on the jointed sign in job 12. The previous notes below describe earlier states.

## Job 7 built offline; job 8 redesigned (2026-12-16)

**Job 7 `marinaboatdoor` is playable in the career (commit 28886ac). It has not been run in game.**
It is built on the stock Boathouse at West Point Marina:

- cut a 3 m water door through the red frontage;
- take the jointed hanging frame down;
- keep a launch channel clear down the slipway;
- float the stock small motorboat to a berth west of the slipway;
- clear the repair bay and walkways to 85%.

The bonus is the boat delivered with its hull intact.

The survey read the map's heightmap offline (slipway, walkways, deep water) and the
stock voxscripts (walls, roof). It changed the brief in five places. They are listed
under "As built" in [marinaboatdoor.md](missions/marinaboatdoor.md); confirm or revert
each. Engine beliefs are A120–A129 in
[job-marinaboatdoor.md](assumptions/job-marinaboatdoor.md).

`career_scene.py` gained an `inline` edit. It expands a BUILT-IN prefab at build time,
so a job can tag a stock vehicle. Generated `marinaboatdoor.xml` is git-ignored; rebuild
it with `python3 tools/career_scene.py marinaboatdoor.xml`.

**Playtest job 7** (a record with jobs 1–6 done, for example via `run_ingame.py jobs --jobs marinaboatdoor`):
1. The job loads with no error and the arrival is on the apron facing the Boathouse door.
2. The HUD shows Water door blocked, Hanging frame 0.9 m, Launch channel (cradle cell
   blocked or open: A129) and the boat's distance to the berth.
3. Cut the frontage above the stock hole with the torch: does 20 + 15 fuel do it (A124)?
4. Drop the frame into the slip: floating wood should block the channel (A128).
5. Drive the boat down the slipway, through the door, into the berth, and step off. The
   Boat row should turn green within a few seconds (A126, A127).
6. Clear the walkways and bay, then hand in: 6 points, 8 with an undamaged hull.

**Job 8 `rockfishline` was redesigned from the map (2026-12-16) and is not built.** The old
brief's rollers, pen, dock and loader lane do not exist on Hollowrock, and the user asked for
a new mission from the site instead. The new design takes out the whole sorting line (hall,
roof run, and the chute over the quay) and keeps the harbour boardwalk the chute is jointed
to: [rockfishline.md](missions/rockfishline.md). Before building it, probe A130 (the belt
material) and ask the user about its three "Design choices to confirm". Hollowrock is imported
(local, git-ignored). Why the old brief failed, and a checklist for revising briefs 9–20:
[brief-review.md](missions/brief-review.md). Jobs 9–20 remain stubs; 10, 11 and 13 have surveys.

## Morning handoff: overnight economy session (2026-12-15/16)

The [economy](ECONOMY.md) is implemented and green offline. **None of it has been run in game.**
The progress log is at the end of [ECONOMY_HANDOFF.md](ECONOMY_HANDOFF.md), and engine
beliefs are A100–A106 in [economy.md](assumptions/economy.md).

**Commits on `main` (pushed):**

| Commit | What |
| --- | --- |
| e92866d | `scripts/economy.lua` and its wiring: contract and rank cash at handoff, HQ catch-up, capacity shop on all three HQ views |
| 7f74f78 | Finds: `tools/valuables_audit.py`, the scene builder's `find` edit, four finds each at Marina and Beach, inbox and HUD counts |
| aa22c68 | `tools/economy_report.py` balance report and its regression test |
| 1cceccd | New condition kinds `seededfire` and `circuit` for later jobs, with tests and a probe scene |
| c0ecf38 | Offline surveys and blockers for jobs 10, 11 and 13, written into their briefs |

**Checks at the last commit:** `check_globals` (65 + 22 scripts, 0 problems),
`test_career` (766 checks, 0 failures; economy 117, finds 70, report 4,
fire/circuit kinds 21),
`test_autorun` (0 failures), `career_scene --check` (all 6 specs ok),
`git diff --check` clean. Local `marina.xml` and `beach.xml` were rebuilt with
the finds. They are generated and ignored by git. Run `python3 tools/career_scene.py marina.xml beach.xml` on another machine.

**What works offline**

- Handoff pays the first-completion fee and the first full bonus once each
  ($50/$25 for jobs 1–2 up to $500/$250 for 17–20), plus every newly reached
  `gRanks` cash award, in the same single record write. The result card shows
  fee, bonus, earlier work, rank award, balance and "Finds already banked".
- HQ entry pays anything owed (legacy $35 save → $160) once and shows "Back pay
  credited $N" in the header. Records with unknown payments, impossible upgrade
  steps or a future version show an error and are never written.
- Equipment tab (solo terminal, solo pause inbox, co-op computer): rows from
  `gRanks`/`gTools`; only **capacity (ammo)** rows are for sale. Other rows show
  "Not available yet". Flow: select, Buy upgrade, Confirm/Cancel, then Purchasing...,
  then the answer. Each request carries the shop revision, so a repeated or stale
  request debits nothing. Co-op: left/right switch Mail/Equipment, up/down
  choose. The host's interact quotes and a second interact buys; guests only browse.
  Mail stepping in co-op is now up/down only; left/right used to step mail too.
- Jobs with `earnedTools` start with the bought capacity as the runtime
  maximum, carry limit and one crew-wide starting stock (job 3: 30 fuel
  after one step). Jobs 1–2 keep the starter kit.
- Finds: Marina has the painting ($35) plus a computer ($50), vase ($100),
  records box ($150) and drill ($200). Muratori Beach has a life ring ($50),
  bedside lamp ($100), snorkel ($150) and megaphone ($200). The props and the
  `where` notes are in `tools/scenes/_finds.py`. The inbox shows "Finds on this site: n of m" and a clue; the job HUD shows the count.

**Jobs 7–20 (your late request).** No job layer was built. I surveyed jobs 10, 11
and 13 from the map XML. Each one depends on geometry the offline tools can't
show: job 10's 130 m route over terrain, job 11's interior of large `.vox` models,
and job 13's factory walls generated by a voxscript, which hide its entrance and
stores. Guessing those routes would mean rework after the first look in game.
Instead I built the two framework pieces several later jobs share:

- `seededfire` (jobs 10, 18, 19, 20) seeds one fire per marked spot at dispatch
  and passes when the yard has no flame.
- `circuit` (jobs 11, 14, 17, 20) counts a tagged vehicle driven through numbered
  gates in order, then requires it parked at rest.

Both are documented in `MISSION_REFERENCE.md` §4 (A110–A114), and probe
`kinds_fire_circuit` checks them. Run it with
`run_ingame.py assumptions --probes kinds_fire_circuit`. The surveys are appended to
`docs/missions/{islatents,quilezbypass,leeoffice}.md`. Still missing from the
framework: item reset (job 7 and others) and phased inspections.

**Open problems and decisions for you**

1. **Balance:** both bonus routes buy every capacity step ($15,450) and still
   end with $7k–12k unspent (`python3 tools/economy_report.py`). Either verify
   more upgrade properties for sale or trim the late rank cash before release.
2. Every find placement is a desk choice from the map XML (A106). Walk to each,
   judge the approach and clue, and swap any that feel wrong (one line each in
   `_finds.py` and `scripts/finds.lua`).
3. Co-op controls changed (left/right are now tabs). Say if you want another
   binding.
4. I can't read `/usage` from inside a session, so I couldn't monitor the
   allowance directly. I worked milestone by milestone and pushed each one when green.

**Playtest on a disposable profile (in this order)**

1. New career. Finish jobs 1 and 2 at required only, without finds: expect 5 points and
   $100 on the second card. At HQ buy blowtorch fuel (Equipment, Confirm):
   expect $0 and "Owned 30". Launch job 3: the torch should hold 30 fuel (A100).
2. Replay Marina, take the painting, abandon: expect $35. Replay to perfect:
   +$25 bonus only. Repeat perfect: $0 ("No new contract cash").
3. Walk to each new find at Marina and Beach. Check the highlight, the "Picked up"
   notice text (A105), the HUD count and the inbox clue. Replay and confirm the
   objectives still measure the same.
4. Co-op: a guest tries to buy (nothing happens), then the host buys once. Check one debit
   and one shared 30-fuel stock. Reconnect or die: no extra stock. Check that the tool
   and upgrade names in the Equipment list read as words, not `loc@` keys (A101).

## Start here (session ending 2026-12-15)

**Jobs 1 to 6 all target official map geometry now** (committed and pushed).
After cullbus, the user asked for the other missions to be reworked the same
way. Each job layer now adds only triggers, footprint grids, supplies, spawns,
the abort post (and job 5's cart and bay tape). Scene specs remove no stock
structure, only scripts, the stock spawn, alarms and the multiplayer group.
Seals are stock shapes tagged in place by the spec's `tag` edits.

| Job | Stock target | Required | Bonus |
| --- | --- | --- | --- |
| 1 marinaclearance | the harbour park picnic shed (#3707) | shed to 0.8 m | clean the shed floor (footprint) |
| 2 beachshade | the bungalow sun deck's beam and hanging shade | deck to 0.8 m + 1.5 m walkway through the south sunwall | two stock roof posts (seal) |
| 3 leeboatslot | Lee Chemicals' fishing house (turned 258°; triggers in a turned group) | hut end to 0.8 m + 2 × 2 m boat slip through the sign end | the fish sign and the two slip posts (seal) |
| 4 villaglass | the greenhouse's ten north tables with their planters | 85% of the north beds (footprint under the glazed rib) | the four planters on the kept mid_1 table (seal) |
| 5 mallaisle | the stock room's steel pallet rack, trucks and tank | rack to 0.6 m + 8-cell cart route | park the stock cart (deliver) |
| 6 cullbus | the stock shelter and Beige house garage | unchanged | unchanged |

Points are unchanged (required 144 of 204). Offline checks are green, and the
real scenes have been built. Shared test helpers:
`tools/stock_tags.py` holds the stand-ins for tagged stock seals, and
`tools/tests/stock_layout.py` holds the layout and scene-spec checks. Job 3's
two-bay choice was dropped because the stock shack has no second bay. The
`bays` kind keeps its tests on `tools/tests/fixtures/bays-layer.xml`. The new
assumptions are A90 to A94 in
[stock-rework.md](assumptions/stock-rework.md). All are **Unverified**.

**None of jobs 1 to 6 has been run in game since its rework.** Next, in order:

1. **Ask the user to run `run_ingame.py jobs`** (all six). Expect `job init,
   error nil` for each. That verifies the seal tags are found (A65, A91,
   A92, A93). Read each footprint debug line's baseline: the Marina shed
   floor, the Villa north beds (about 246 columns, A93), and the cullbus
   garage (416 columns).
2. **Then hand-play jobs 1 to 6.** Check that each stock target breaks with
   the job's kit: the picnic shed and fishing house with the sledge, and the
   mall rack with the torch or shotgun (A94; its material is assumed metal).
   Check that arrivals land on reachable ground (Marina plateau, Beach
   veranda, Lee shore). Check that job length suits solo and four players.
   Cullbus's own checks follow (old items).
3. Cullbus notes still open: is the tallest-piece pointer seen now (it was
   not seen on 2026-12-15)? Does the fuel last (A66)? The garage zone's west
   edge (x -45.95) sits a few centimetres inside the west wall.
4. **Jobs 7–20** have expanded [briefs and pacing targets](MISSION_CATALOG.md).
   The catalog and agent brief now require official geometry. The jobs remain
   unimplemented. Survey the proposed areas and time both crew sizes in game.

### Playtest 2026-12-15 (user, cullbus, solo)

- Tallest-piece pointer: **never seen**. Not diagnosed; it only shows once
  85% of the zone floor is within the limit and something still stands
  above it, so a shelter that drops in one go may never reach that state.
- 1 s / 0.25 s feedback: **feels great**, no delay noticed. Keep it.
- 0.6 m shelter height limit: **perfect**. (The 0.3 m lane rubble
  allowance is a separate value; not commented on, still a proposal.)
- Difficulty: **too easy**, "should have been harder".
- Frame rate: no cost seen, on an over-spec machine; weaker machines untested.
- The contract shelter **looks unnatural** next to the stock scenery (flat
  one-colour voxboxes against hand-painted `.vox` assets). The user asked
  for cullbus to be **reworked to target the stock shelter** (docs #1 in
  practice) and chose to add the stock garage to make it harder. Done the
  same day; see "Start here".

Running the game: only the lead session runs it, and the user must press
Play. The user runs `~/.demolition-career-venv/bin/python
tools/run_ingame.py full --probes <names> --timeout 600` (or `jobs`, or
`assumptions --probes <names>`), then clicks into Teardown and presses Play
on Demolition Career. If Play is not pressed, the runner times out and
prints the **previous** run's save data: check the run ID in the output
before reading any result. Results land in `tools/runs/`.

## Design rules from the user (2026-12-02)

- **Large rubble counts, small rubble is forgiven** (corrected 2026-12-05;
  the 2026-12-02 note said no rubble counts, which was captured wrongly).
  Blasting the big leftover chunks of a collapsed building down to nothing is
  satisfying; hunting one missed scrap across a big area is not. **Judge the
  pile, not the piece** (user, 2026-12-05): a large pile of rubble must be
  destroyed or blown up; small scattered pieces count as destroyed. How to
  measure it: pile height (below). Since 2026-12-06 the height, lane and
  footprint kinds measure it (`scripts/measure.lua`); not yet played in game.
- **Leave a reasonable margin.** Hunting for one or two spare voxels is not
  good gameplay. Jobs 1 and 2 balance this well (height limits of 0.6 to
  0.8 m above the ground).
- **Size for four players.** A crew of four has four times the destructive
  power, so maps that already feel too small solo feel far smaller in co-op.
  Balance target size and amount of work around that.

## Use the official structures (user, 2026-12-05)

The user's intent is that contracts target **existing structures in the
official maps**, not new buildings added to them. Jobs 1 to 6 drifted: jobs 3
and 6 removed the stock structure and rebuilt a copy, and jobs 1, 2, 4 and 5
built their targets (job 6 reworked onto stock geometry 2026-12-15). Two
causes, both now handled in the tooling:

- **Props.** Many stock structures are props (dynamic bodies, often jointed).
  The demolition filter that `height`, `lane`, `footprint` and `bays` use may
  ignore standing props as it ignores loose ones (A18). Settled: it goes by
  mass (A85), so the kinds now use the plain test through
  `scripts/measure.lua`, which sees standing props.
- **Turned landmarks.** Box triggers and footprint grids assume the landmark
  is square to the world axes. Only Lee's fishing house (-102°) and Muratori
  Beach's shade, jetty and tiki bar (100° to 170°) are not. Settled: turned
  triggers work in game (A75 to A77), and since 2026-12-06 the harness and
  `footprint_grid.py` follow turns (turned footprint grids are laid out in
  the zone's own frame).

Done (2026-12-05): the probe `tools/autorun/probes/stock_props.xml`
(A70 to A79, run 20261205-204045: turned triggers work; the filter ignores
standing prop blocks and a jointed shelter but counts a metal shelf; see
stock-structures.md), `maptools.py audit` (what a landmark is made of), the scene
spec `tag` edit (tag official geometry in place), and
[the jobs 7 to 20 landmark audit](missions/landmark-audit.md).

Done since: the probes (A70 to A89), the tooling session (2026-12-06/07:
pile-height measure, pointer, faster sampling, turned frames in the offline
tools). Remaining: the playtest and docs #1/#2 in "Start here".

### Rubble: measure by pile height (user, 2026-12-06)

The user chose **pile height** from the candidates below. Values are not
decided: propose them, do not write them in as rules. Also wanted: a pointer
to the tallest remaining piece once the structure is down to rubble, and much
faster destruction feedback than the 5 s survey (`sampleInterval` in
`scripts/job.lua`), to revisit after a little playtesting. Engine questions:
[rubble-height.md](assumptions/rubble-height.md) (A80 to A87, run
20261206-175319: height and instant feedback are feasible; vehicles need a
ray or must leave the zone; tags do not follow fragments; the filter goes
by mass).

**Built 2026-12-06, not yet played in game.** The user chose rays for
vehicles: "A crashed or immobile vehicle can be a major mission-blocking
annoyance."

- `scripts/measure.lua`: the highest point of anything in a trigger except
  players and vehicles (plain test; downward rays rejecting the vehicle when
  a vehicle could be the highest point). Height, lane and footprint use it;
  bays through lane. Lanes still also use the demolition filter, so a gauge
  never gets easier than before.
- Pointer: the height kind's marker moves to the tallest remaining piece
  once a coarse ray grid finds most of the zone's floor within the limit.
  Footprint and lane markers already point at the fullest block and the
  first blocked cell (now over its highest point).
- Feedback: a full sample every second, and one 0.25 s after an explosion
  or shot event or while a crew member holds the tool button.
- Not built: an instant local re-check (instead of a full early sample), HUD
  reactions to a hit, seal-damage warnings, outlines on target shapes.

Values in the code are proposals awaiting playtest, not rules: the pointer
share (`pointerShare` 0.85 in `height.lua`), the lane rubble allowance
(`defaultRubble` 0.3 m above the cell bottom in `lane.lua`, overridable per
condition with `rubble`), and the sample intervals (`sampleInterval` 1 s,
`quickInterval` 0.25 s in `job.lua`). A88 and A89 are verified (run
20261207-205910), and in the same run jobs 1 to 6 all load with the new
measure. Job 4's planting bay baseline read 532 of 1100 columns; the only
earlier in-game figure (585, run 20261202-082204) dates from when the layer
floated above the map, so they do not compare. The footprint load line now
also logs the filter-alone count and the vehicles near the zone, to confirm
on the next run that the new measure never sees less. Not yet measured: the
cost of sampling every second on the largest footprints; not yet hand-played.

Candidates that were considered (as proposed before the probes; the built
version differs as described above):

- **Pile density** (the user's opening example): at most about 0.25 m³ of
  loose material per square metre of floor. Needs new engine reads (A79) and
  apportioning each piece over cells; cell edges can split one pile in two.
- **Pile height**: loose material may not stand higher than an allowance
  above the floor (for example 0.4 m), measured with the plain
  `IsTriggerEmpty(t, false)` on the column grids the footprint kind already
  generates (A18: the plain test sees loose bodies). Reuses verified engine
  behaviour; vehicles must be out of the zone (A43), players in the plain
  test are unprobed.
- Per-piece size (rejected: the user wants piles judged, not pieces), share
  of original material removed (cannot tell one heap from a scatter), and
  pile clustering (closest in meaning, too costly and unstable).

## TODO

- [ ] Rebalance map and target sizes for a four-player crew.
- [ ] Review removing the "4 player co-op" selections in single-player: they
  launch four windows that do not do much. First check whether any test relies
  on them (`docs/INSTALL.txt` describes the four-player option as a local
  multiplayer test), and whether the mod controls the selection at all.

## Where things stand

- **Repository:** git, `main` at https://github.com/rdgbeatty/teardown-destruction-contracts
  (public). Map content copied from Tuxedo Labs' official maps (`maps/`, the
  generated scene files such as `marina.xml`) is not committed. Rebuild it with
  `python3 tools/career_scene.py --import`.
- **Playable contracts:** jobs 1 to 6: `marinaclearance` (`marina.xml` +
  `marina-yard.xml`), `beachshade` (`beach.xml` + `beach-shade.xml`), and
  `leeboatslot`, `villaglass`, `mallaisle`, `cullbus` (`<id>.xml` +
  `<id>-site.xml`). All six load in game from the HQ terminal (runs
  20261202-081131 and 20261202-082204). Jobs 3 to 6 have **not been played by
  hand yet**: placement, balance and play time are unchecked. Jobs 7 to 20 are
  catalog stubs (mail only, no scene).
- **Confirmed by the user by hand (2026-11-30):** E on the HQ computer, Accept,
  playing jobs 1 and 2, and contract completion all work in single player.
  The jobs are fun but short. Size later jobs larger, especially as stronger
  tools and explosives unlock.
- **Condition kinds:** `height`, `lane`, `seal`, `fire`, `footprint` (job 4:
  generated column triggers, `tools/footprint_grid.py`), `deliver` (job 5),
  `bays` (job 3: open either of several bays, keep the spare one's seals).
- **Rubble counts by pile height (2026-12-06, not yet played).** Height,
  lane, footprint and bays measure the highest point of anything in a zone
  except players and vehicles (`scripts/measure.lua`), so standing props and
  heaps count and low scatter does not. Jobs 1 to 6 were tuned under the old
  filter, which ignored light loose pieces and light props: their balance
  needs a playtest.
- **Co-op:** tested and works. The user played it with friends through a Steam
  Workshop upload (reported 2026-12-02; jobs and build not recorded). The
  automated checks only mock it.

## Code layout (module pattern, A2/A3/A14)

Teardown runs each `#include` as its own chunk; chunks share only globals. A
shared file keeps its internals `local` and exports **one** global table at the
bottom. Consumers import what they use into locals at the top and `assert`
their dependencies. New exported tables go in `MODULE_EXPORTS` in
`tools/check_globals.py`. Includes are paths relative to the including file
(never `MOD/`). A script includes each file once (A15, enforced).

| File | Exports | Responsibility |
| --- | --- | --- |
| `scripts/career.lua` | callbacks | Composition root: wires `server.*`/`client.*` to the modules. HQ when no `scene` param, job site otherwise. |
| `scripts/contracts.lua` | `Contracts` | Career order (`contractOrder`), office constants, starter kit, `Contracts.add`, budget helpers |
| `scripts/mission-files.lua` | — | Manifest: includes `missions/<id>.lua` for all 20 contracts |
| `scripts/missions/<id>.lua` | — | One contract's data: `Contracts.add("<id>", { ... })` |
| `scripts/objectives.lua` | `Objectives` | Condition-kind registry, `load`/`tick`/`sample` of a contract's conditions, shared helpers |
| `scripts/condition-files.lua` | — | Manifest: includes `conditions/<kind>.lua` |
| `scripts/conditions/<kind>.lua` | — | One kind: `Objectives.register(kind, { load, evaluate, summary, tick?, permanentLoss? })` |
| `scripts/record.lua` | `CareerRecord` | Career save record |
| `scripts/office.lua` | `Office` | HQ inbox: publish, read/launch validation, solo terminal, pause inbox, co-op inbox |
| `scripts/office-ui.lua` | `OfficeUi` | Inbox drawing, shared by the HQ HUD and the terminal screen |
| `scripts/terminal.lua` | `draw()` | Version 1 screen script (A5 false): writes requests to `level.democareer.office.request` |
| `scripts/measure.lua` | `Measure` | Pile height: the highest point in a trigger except players and vehicles (`top`), vehicles near a box, and the low share of a zone's floor for the pointer |
| `scripts/job.lua` | `Job` | Job site flow: load objectives, 1 s sampling (0.25 s after hits), auto-finish countdown, hold-to-finish, abort, interactions, result |
| `scripts/hud.lua` | `Hud` | Job checklist (green rows when done), completion banner, world markers (pinned to the screen edge while open), result card, respawn countdown |
| `scripts/supplies.lua` | `Supplies` | Career kit, crew locker, supply cabinets |
| `scripts/crew.lua` | `Crew` | Player join, death, respawn, leave |
| `scripts/valuables.lua` | `Valuables` | Stock collectibles, once per career |
| `scripts/transition.lua` | `Transition` | Every scene change |
| `scripts/debuglog.lua` | `DebugLog` | `level.dcdebug.*` lines for the autorun collector |

**Adding a mission** touches only files it owns: `scripts/missions/<id>.lua`
(already present as a stub for every job), its job layer `<id>-site.xml`, its
scene spec `tools/scenes/<id>.py` (starter specs exist for jobs 3 to 6), its
tests `tools/tests/test_<id>.py`, and its probes. **Adding a condition kind**
means writing `scripts/conditions/<kind>.lua` plus one include line in
`condition-files.lua` (already added for `footprint` and `deliver`).

Scene naming for new jobs: the career scene is `<id>.xml` (generated, git
ignored) and the job layer is `<id>-site.xml` (committed). Jobs 1 and 2 keep
their original names.

## Tooling

All tools run from WSL in the mod folder and need `lupa`, from the venv
`~/.demolition-career-venv` (outside the repo because OneDrive syncs it; see `AGENTS.md`).

| Tool | What it does |
| --- | --- |
| `tools/tdlua.py` | Engine loading rules shared by all tools (install path, include resolution, chunk splitting) |
| `tools/harness.py` | Mocked engine shared by the tests. `ENGINE` (`tools/lua/mock_engine.lua`) models only verified behaviour; layers are parsed by `tools/layer_parser.py`; `Engine(..., extra_lua=...)` for local stubs. `office()`, `job()`, `start()`, `check()` |
| `tools/test_career.py` | Core career tests and scene-spec checks (`tools/core_tests/`), then every `tools/tests/test_*.py` `run()`. `test_career.py <name>` filters the discovered files |
| `tools/maptools.py` | Compact read-only map queries: `find`, `tree`, `box`, `plan`, `vox`, `audit` (`tools/MAPTOOLS.md`). Job scenes instance their `<id>-site.xml`, which these queries do not follow, and scene coordinates are world coordinates (job layers may sit in a moved frame) |
| `tools/footprint_grid.py` | Writes footprint column grids into a job layer; turned zones get turned grids. `--check` for staleness; `tools/tests/test_turned.py` checks every contract |
| `tools/check_globals.py` | Compiles every script with Lua 5.1 and reads globals from the bytecode: undefined or accidental globals, broken includes, duplicate includes, missing scene script paths. `--mod tools/autorun` checks the autorun mod |
| `tools/test_autorun.py` | Offline test of the autorun state machine |
| `tools/import_map.py` | Copies an official map into `maps/<namespace>/` with namespaced `MOD/` paths. Editor metadata (`name="instance=..."`) is ignored |
| `tools/career_scene.py` | Builds each career scene from `tools/scenes/<scene>.py` (removals, then the arrival spawn, job layer and controller). `--import` imports missing maps; `--check` writes nothing |
| `tools/run_ingame.py` | In-game runner (below) |
| `tools/autorun/` | Source of the Demolition Career Autorun mod (deployed by the runner) |

Tests of the 2026-12-06 tooling: `tools/tests/test_measure.py` (pile height
through height, lane and footprint; the mock's `e.piles`, `e.loose`,
`e.vehicles`) and `tools/tests/test_turned.py` (turned layers and grids).
Also run `career_scene.py --check` after scene-spec changes.

The three offline checks are `check_globals.py` (plus `--mod tools/autorun`),
`test_career.py` and `test_autorun.py`. Keep them green after every step.

### In-game runner

`python3 tools/run_ingame.py boot|assumptions|hq|smoke|all` and `--collect`.
`--probes a,b` selects probe scenes for `assumptions` and `smoke`.

1. Runs the offline checks and stops on any failure.
2. Deploys `tools/autorun/` to `../Demolition Career Autorun/` and writes its `plan.lua`.
3. Starts the game through Steam (`steam://rungameid/1167630`).
4. Sends a guarded Left Shift at the flashing-lights warning: only while
   `teardown.exe` owns the foreground window.
5. **The user presses Play on the mod the runner names.** This is the one
   manual step: global mods do not run in the menu, and nothing can switch mods
   from a level.
6. The Autorun global mod takes over: checks in place, or loads its own probe
   scenes with `StartLevel` (`MOD/` = the autorun folder). It writes PASS/FAIL
   lines to its save data and quits the game.
7. The runner reads `savegame.xml` and log.txt errors, and archives the log
   under `tools/runs/`.

- Only the lead session runs the game, one launch at a time, and tells the
  user beforehand which mod to press Play on. Sub-agents never launch it.
- The runner refuses to start while Teardown is running.
- `log.txt` (`%LOCALAPPDATA%/Teardown`) is only written when the game quits.
- A killed game loses its save output.
- Plan check kinds are in `tools/autorun/main.lua` (`line`, `noerror`,
  `nofail`, `body`, `screen`, `bodytag`, `registry`, `focused`); the only
  action kind is `focus`.

### In-game results of the architecture pass

- Run 20261130-140915 (`smoke`): HQ loads on the module architecture; probes
  A2 to A5c, A14 and A16 pass.
- Run 20261130-141806 (`jobs`): the real launch path works for jobs 1 and 2:
  HQ terminal read and launch requests, job scene loads (`job init, error
  nil`), abort request, back to the HQ, next job. Marina loads from its new
  `maps/westpointmarina/` asset paths. `savegame.xml` restored byte for byte.

`python3 tools/run_ingame.py jobs [--jobs id,id]` launches every playable
contract (or the listed ones) this way in one game launch. It injects a fixture
career record that unlocks them and restores `savegame.xml` afterwards.

- Runs 20261202-081131 (`full`) and 20261202-082204: jobs 1 to 6 launch from
  the HQ terminal and load with `job init, error nil`; footprint baselines
  585/1100 (villaglass), 120/120 per shelf run (mallaisle), 476/476
  (cullbus). Probe results are in docs/assumptions/ (A17, A18, A30 to A62).

### Hand checks still owed (playthroughs)

- Every job 3 to 6: arrival point, placement against the map, play time, and
  whether the work is long enough. Record fuel used (A33, A63) and whether one
  player can move the mall cart (A54).
- A40 (thin columns voxel-exact) is inconclusive: the probe's cut did not
  clear a whole column. A51a: a falling body read 0 m/s at 0.31 s (the deliver
  kind's rest check may pass a moving cart; the 2 s dwell inside the bay still
  applies).

### Next test ideas

- **Local co-op:** the menu's "test with 2/4 players" (`mods.testplay`) uses
  `teardown_modtest.exe -mod_test_host/-mod_test_client`. The windows it opens
  do not do much (see TODO).
- **Objective checks in game:** a plan step that damages a target from script
  (for example `MakeHole`) and checks the HUD status changes.

## Open issues and risks

- **Finish flow and job 4 fix not yet played (2026-12-05).** The handoff post
  is gone: every award passing starts a 5 s countdown to completion, and any
  crew member can hold interact (E) to finish once the required work is done.
  Job 4's layer now sits inside Villa Gordon's "Everything" frame (it floated
  ~20 m up before). Unverified in game: `InputDown("interact", player)` for
  remote players, `UiRotate`, `GetTime`, the edge-pinned marker maths and
  how the new HUD reads.

- **Workshop save split (A9):** the local mod (`local-demolition-career`) and the
  Workshop copy (`steam-3848676905`) keep separate career saves.
- **A13:** version 2 scripts run top-level code twice (server and client). Keep
  top-level code free of side effects; `Contracts.add` and
  `Objectives.register` are idempotent for this reason.
- **A6 unverified:** the Lua library allowlist in `check_globals.py`.
- **Marina keeps the stock `multiplayer` group** (ammo pickups, deathmatch
  spawns), unlike Beach. That reproduces the original hand-made copy; review it
  now that co-op is in use.
- **Objective sampling is synchronous** (one full sample every second, every
  0.25 s while the crew is hitting things, and on submit; it was every 5 s
  before 2026-12-06, and the cost on the largest footprints is unmeasured). The catalog asks for multi-tick surveys with two passing sweeps for
  large footprints; add that to `objectives.lua` if a kind's cost requires it.
