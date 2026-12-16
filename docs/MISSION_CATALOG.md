# Demolition Career missions 2 through 20

Keep **Make room at the dock** (`marinaclearance`) as mission 1. Since 2026-12-15 it targets the stock picnic shed in the harbour park: the shed pays two required points and a cleared shed floor one optional point ([spec](missions/marinaclearance.md)). Unlock each subsequent email on a successful handoff of the previous job. The player can finish all twenty jobs solo, with the equipment earned on required work alone. Friends can divide the same work. There is no mission countdown.

## Pacing for jobs 7–20

These are design targets for the first successful run on required work alone. The longer briefs respond to feedback that earlier jobs ended too quickly. Times still need playtesting.

| Jobs | Solo | Four players | Main source of work |
| --- | --- | --- | --- |
| 7–11 | 15–22 min | 8–12 min | Strip several parts of one site and restore access |
| 12–16 | 22–30 min | 12–17 min | Manage where debris lands across adjoining work areas |
| 17–20 | 30–40 min | 17–24 min | Reopen a whole site and keep earlier work usable |

**Use official map geometry.** Mark the existing structures and tag retained pieces in place. Never build replacement walls, stalls, cradles or other demolition targets. The [landmark audit](missions/landmark-audit.md) identifies starting points. The proposed subdivisions, salvage pieces and routes still need a scene survey. Where a feature is missing or fused to retained scenery, choose a nearby stock equivalent, document the substitution and preserve the amount and type of work. Stage movable stock cargo or vehicles where needed.

**Size the work for both crews.** Give each crew member useful work from arrival. Keep every task possible in sequence for one player. Choose substantial, independently occupied areas. One collapse should leave other work to do. Count large rubble piles by height and forgive scattered scraps. Keep each area’s percentage separate. Survey full routes even where they start empty. Avoid padding with travel, waiting, repeated laps or hunting for fragments.

The first jobs teach the difference between flattening a structure and opening a usable space. The middle jobs ask where the rubble will land and what can be salvaged. The final jobs ask the crew to reopen a working site while keeping several earlier clearances usable. Each numbered brief below supplies a stable save ID, an editor landmark, a primary acceptance test, one optional award, and a supply decision. Dimensions, tolerances, refill quantities and routes are first-playtest values.

One file per job is in `docs/missions/`. Read this page, your job's file and the objective rules.

- [Objective rules for the coding agent](missions/objective-rules.md)
- [Score and supplies](missions/score-and-supplies.md)
- [Map sources](missions/map-sources.md)
- [Landmark audit, jobs 7 to 20](missions/landmark-audit.md)
- [Implementation order and acceptance](missions/implementation.md)
- [Review of the mission briefs: what went wrong with job 8](missions/brief-review.md) — read before revising any brief from job 8 on

## The contracts

Each **required** award is paid as a bundle if all its conditions pass. Each **bonus** is a separate all-or-nothing award evaluated on successful handoff. Heights are relative to the marked local floor or deck. A **lane** is a continuous painted clearance gauge with the stated width and headroom. A **footprint** percentage is the cleared share of an initially occupied, marked floor area. A **seal** is a visible, individually tagged protected piece. Measurement and supply rules follow the briefs.


### First contracts

- [01 · Make room at the dock](missions/marinaclearance.md) — West Point Marina · `marinaclearance`
- [02 · Last shade of summer](missions/beachshade.md) — Muratori Beach · `beachshade`
- [03 · Gone fishing](missions/leeboatslot.md) — Lee Chemicals · `leeboatslot`
- [04 · Glass allowance](missions/villaglass.md) — Villa Gordon · `villaglass`
- [05 · Aisle six is moving](missions/mallaisle.md) — The Evertides Mall · `mallaisle`
- [06 · Keep the bus running](missions/cullbus.md) — Cullington · `cullbus`

### Rubble and salvage

- [07 · A boat needs daylight](missions/marinaboatdoor.md) — West Point Marina · `marinaboatdoor`
- [08 · Catch of the day](missions/rockfishline.md) — Hollowrock Island · `rockfishline`
- [09 · Load out the band](missions/fruststage.md) — Frustrum · `fruststage`
- [10 · Two roofs in the rain](missions/islatents.md) — Isla Estocastica · `islatents`
- [11 · The press stays](missions/quilezbypass.md) — Quilez Security · `quilezbypass`

### Direction and sequencing

- [12 · Landward, please](missions/beachbar.md) — Muratori Beach · `beachbar`
- [13 · Down one floor](missions/leeoffice.md) — Lee Chemicals · `leeoffice`
- [14 · The last lap](missions/villapitlane.md) — Villa Gordon · `villapitlane`
- [15 · Half a house](missions/cullhalfhouse.md) — Cullington · `cullhalfhouse`
- [16 · The tide can come in](missions/islaslipway.md) — Isla Estocastica · `islaslipway`

### Final inspections

- [17 · Market morning](missions/frustmarket.md) — Frustrum · `frustmarket`
- [18 · Three shifts at Hollowrock](missions/rockthreeshifts.md) — Hollowrock Island · `rockthreeshifts`
- [19 · Open before the doors do](missions/mallreopen.md) — The Evertides Mall · `mallreopen`
- [20 · Hand back the factory](missions/quilezsignoff.md) — Quilez Security · `quilezsignoff`
