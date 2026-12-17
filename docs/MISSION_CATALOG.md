# Demolition Career missions 1 through 20

Unlock each email on a successful handoff of the previous job. Balance for one player at the required-only score and default capacity. Friends can divide the same work. There is no mission countdown.

## Build status · 2026-12-16

Jobs 1–7 have implementations and **proposed revisions**. Their Lua, scenes and inboxes still describe the earlier work. The revised briefs show the changes and link back to the current versions. Job 7 still needs its first game run. Job 8 is **blocked on A130 and its design decisions**. Jobs 9–20 are **designed from offline surveys** with matching inbox previews. Each is available for a builder to prototype. None has passed a game check. See [acceptance and framework dependencies](missions/implementation.md).

| Job | Player decision | Survey | First question to settle |
|---|---|---|---|
| 01 | Haul the picnic tables out before the roof falls? | [Shed](missions/marinaclearance.md) | Is the new market strip forgiving with a sledge? |
| 02 | Clear the veranda first or risk burying the lower walk? | [Bungalow](missions/beachshade.md) | Can the crew clear both levels without damaging a post? |
| 03 | Where should the end screen fall? | [Fishing house](missions/leeboatslot.md) | Can the last cut spare the sign post? |
| 04 | Where do ten tables go when the south row also needs clearing? | [Greenhouse](missions/villaglass.md) | Does each grid see its own tables? |
| 05 | Where can the second tank go without blocking the cart? | [Stock room](missions/mallaisle.md) | Does the new pocket exclude the wall? |
| 06 | Open the fence before dropping the garage? | [Stop and lot](missions/cullbus.md) | Can both side fences survive the gate cut? |
| 07 | Launch before cutting the frame? | [Boathouse](missions/marinaboatdoor.md) | Can a solo player move the outside scrap? |
| 08 | Use the loading bay for staging or drop its canopy first? | [Fish hall](missions/rockfishline.md) | Can the entry kit break belt material 159? |
| 09 | Save the amp before dropping the rig? | [Club](maps/frustrum.md#fruststage) | Where does the light bar meet the ceiling? |
| 10 | Which half of the roof should land first? | [Field lab](maps/islaestocastica.md#islatents) | Does the refiner survive import? |
| 11 | How close can you cut to a working press? | [Factory](maps/quilezsecurity.md#quilezbypass) | Can the entry kit separate the belt ends? |
| 12 | Use the counter as access or clear it for landing space? | [Tiki bar](maps/muratoribeach.md#beachbar) | Can the sign detach intact? |
| 13 | Keep the floor or turn it into a chute? | [Office](maps/leechemicals.md#leeoffice) | Does the liner break with the entry kit? |
| 14 | Move the cars now or shelter them on their pads? | [Garage](maps/villagordon.md#villapitlane) | Does the bonus lap fit? |
| 15 | Fold inward or pull away from the slab? | [House](maps/cullington.md#cullhalfhouse) | Where does the foundation end? |
| 16 | How do you lift a roof off a boat? | [Workshop](maps/islaestocastica.md#islaslipway) | Does the boat settle inside seal tolerance? |
| 17 | Which way should an eleven-metre tower fall? | [Yard](maps/frustrum.md#frustmarket) | How does ground height change along the fence? |
| 18 | Haul crates first or dig them out later? | [Dock](maps/hollowrockisland.md#rockthreeshifts) | Can one player move the cargo? |
| 19 | Work sideways on each floor or drop through all three? | [Shops](maps/evertidesmall.md#mallreopen) | Can the crew open the intermediate slabs? |
| 20 | Empty the rack or let its contents catch the fall? | [Warehouse](maps/quilezsecurity.md#quilezsignoff) | Can the rack come out beneath the high load? |

## Pacing for jobs 1–20

These are design targets for the first successful run on required work alone. The targets for jobs 1–6 are proposed. Jobs 7–20 keep their previous targets. Times still need playtesting.

| Jobs | Solo | Four players | Main source of work |
| --- | --- | --- | --- |
| 1 | 4–7 min | 2–4 min | Learn coarse demolition and selective cleanup |
| 2 | 6–9 min | 3–5 min | Split work across two levels |
| 3 | 8–12 min | 4–6 min | Try precision cuts beside protected timber |
| 4 | 9–13 min | 5–7 min | Clear two separate occupied areas |
| 5 | 11–15 min | 6–8 min | Make room while keeping a route usable |
| 6 | 13–18 min | 7–10 min | Combine two collapses with a critical sign and gate |
| 7–11 | 15–22 min | 8–12 min | Strip several parts of one site and restore access |
| 12–16 | 22–30 min | 12–17 min | Manage where debris lands across adjoining work areas |
| 17–20 | 30–40 min | 17–24 min | Reopen a whole site and keep earlier work usable |

**Use official map geometry.** Mark the existing structures and tag retained pieces in place. Never build replacement walls, stalls, cradles or other demolition targets. Use the linked site surveys above. The [original landmark audit](missions/landmark-audit.md) is historical. Verify measurements after import. Where a feature is missing or fused to retained scenery, choose a nearby stock equivalent, document the substitution and preserve the amount and type of work. Stage movable stock cargo or vehicles where needed.

**Size the work for both crews.** Give each crew member useful work from arrival. Keep every task possible in sequence for one player. Choose substantial, independently occupied areas. One collapse should leave other work to do. Count large rubble piles by height and forgive scattered scraps. Keep each area’s percentage separate. Survey full routes even where they start empty. Avoid padding with travel, waiting, repeated laps or hunting for fragments.

The first jobs teach the difference between flattening a structure and opening a usable space. The middle jobs ask where the rubble will land and what can be salvaged. The final jobs ask the crew to reopen a working site while keeping several earlier clearances usable. The brief controls the work and the stock survey identifies its physical targets. Dimensions, tolerances, refill quantities and routes are first-playtest values.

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
- [10 · Under one roof](missions/islatents.md) — Isla Estocastica · `islatents`
- [11 · The press stays](missions/quilezbypass.md) — Quilez Security · `quilezbypass`

### Direction and sequencing

- [12 · Last orders](missions/beachbar.md) — Muratori Beach · `beachbar`
- [13 · Down one floor](missions/leeoffice.md) — Lee Chemicals · `leeoffice`
- [14 · The last lap](missions/villapitlane.md) — Villa Gordon · `villapitlane`
- [15 · Half a house](missions/cullhalfhouse.md) — Cullington · `cullhalfhouse`
- [16 · Keep her dry](missions/islaslipway.md) — Isla Estocastica · `islaslipway`

### Final inspections

- [17 · Market morning](missions/frustmarket.md) — Frustrum · `frustmarket`
- [18 · Three shifts at Hollowrock](missions/rockthreeshifts.md) — Hollowrock Island · `rockthreeshifts`
- [19 · Open before the doors do](missions/mallreopen.md) — The Evertides Mall · `mallreopen`
- [20 · The night shift](missions/quilezsignoff.md) — Quilez Security · `quilezsignoff`
