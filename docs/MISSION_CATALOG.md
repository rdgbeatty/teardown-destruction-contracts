# Demolition Career missions 2 through 20

Keep **Make room at the dock** (`marinaclearance`) as mission 1. Since 2026-12-15 it targets the stock picnic shed in the harbour park: the shed pays two required points and a cleared shed floor one optional point ([spec](missions/marinaclearance.md)). Unlock each subsequent email on a successful handoff of the previous job. The player can finish all twenty jobs solo, with the equipment earned on required work alone. Friends can divide the same work. There is no mission countdown.

**Design rules (2026-12-02, rubble corrected 2026-12-05).** A large pile of rubble must be destroyed; small scattered pieces count as destroyed. It is measured by pile height (HANDOFF.md, "Rubble: measure by pile height"; `scripts/measure.lua`). Leave a reasonable margin, as jobs 1 and 2 do. Size maps and targets for a crew of four, who bring four times the destructive power. The job specs have not been revised for this yet.

The first jobs teach the difference between flattening a structure and opening a usable space. The middle jobs ask where the rubble will land and what can be salvaged. The final jobs ask the crew to reopen a working site while keeping several earlier clearances usable. Each numbered brief below supplies a stable save ID, an editor landmark, a primary acceptance test, one optional award, and a supply decision. Dimensions, tolerances, refill quantities and routes are first-playtest values.

One file per job is in `docs/missions/`. Read this page, your job's file and the objective rules.

- [Objective rules for the coding agent](missions/objective-rules.md)
- [Score and supplies](missions/score-and-supplies.md)
- [Map sources](missions/map-sources.md)
- [Landmark audit, jobs 7 to 20](missions/landmark-audit.md)
- [Implementation order and acceptance](missions/implementation.md)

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
