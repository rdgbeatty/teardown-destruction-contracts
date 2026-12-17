# 08 · Catch of the day

Hollowrock Island · `rockfishline` · After `marinaboatdoor` · **Built offline, A130 unverified** · [Contract](../../scripts/missions/rockfishline.lua)

Hollowrock Fish Sorting landed its last catch this morning, and the hall becomes a net store. Remove the painted sorting line and the loading canopy. That means the feed and riser in the hall, the run across the roof, and the chute that hangs over the quay into the harbour. The harbour master has one condition: the public boardwalk under the chute stays open, and in one piece if the crew can manage it. One chute stand meets the deck.

*Redesigned 2026-12-16 from the map. The previous brief asked for "rollers", a receiving pen, a dock and a loader lane that do not exist on Hollowrock. See [brief-review.md](brief-review.md). See [engine checks](../assumptions/job-rockfishline.md) before playtesting.*

**Playtest target** · 15–22 min solo · 8–12 min with four · required work only

## What changes

The west canopy gives the hall crew a choice. Drop it first and haul the cages through the debris, or use the sheltered platform for staging and take the roof off last. The new checks also catch a suspended chute over the walkway and the two oil barrels beyond the main survey.

The line is one machine that climbs through three levels: the hall floor, the upper room and roof deck, and the quay. A crew splits along it without being told. The chute is a chain of jointed steel sections, so the order of the cuts decides where each one lands. Every easy dump lands on someone else's work:

- Roof scrap pushed off the south edge lands in the quay yard.
- Yard scrap pushed over the quay edge lands on the boardwalk.
- The stand has foot joints at deck height. Verify attachment in A131.

## Required +6

1. **Hall and loading bay (+2).** Clear 85% of the occupied hall footprint above 0.4 m. Lower the two-barrel corner to 0.45 m. Strip the canopy, both posts and any heaps left on the painted loading platform to 0.6 m. Keep the stair corner and fish racks out of the test.
2. **Upper floor and roof (+2).** Bring the marked riser head, corner and roof belt down to 0.4 m above their respective floors. Leave a small unpainted return under the stair.
3. **Chute (+2).** Lower the yard and berth to 0.6 m above their own reference levels. Open the 2 × 2.2 m walk and remove the marked hanging span above it. The walk alone misses a severed belt caught overhead.

## Bonus +3

Keep the harbour boardwalk deck #4265 intact and in its original pose (seal 1/1). Losing it costs only the bonus.

**Supply.** A yard cabinet with 15 fuel and 2 pipe bombs, at the arrival point on the ground west of the hall, next to the stock small forklift. Verify it can be reached on foot from the hall door (the loading-bay steps) and from the quay gate. Balance at the job's 29-point minimum: sledge, spray can, extinguisher, 20-fuel blowtorch, 12-shell shotgun, planks and 6 pipe bombs, plus the cabinet. The gun arrives at 30 points, after this job.

**Crew split.**

- Hall: one or two players work through the west arch door and haul props out onto the loading bay.
- Roof: one player takes the inner stairs, or the outside stair from the Storage level on the east.
- Chute: one player works from the quay yard. Test whether the forklift can drag sections through the gate (A135). Keep a solo route independent of that shortcut.

For a first solo attempt try roof, chute, hall, then canopy. A fourth player can start on the loading platform while the hall crew works inside.

**Playtest.**

- Cut the chute from the roof end first and see where the section over the boardwalk lands.
- Cut the boardwalk stand at its foot first, and check whether the deck stays put (A132).
- Push roof scrap into the yard, then clear it with the forklift through the gate (A135).
- Time the hall, and note the fuel left at handoff (A130).
- Check that one player can do everything in sequence.

**Implementation decisions**

1. The boardwalk is a required walkway plus an intact-deck bonus. It is not a required seal, because one bad drop would then cost the whole run. Smashing the deck also clears the walkway. That loophole is accepted, because it forfeits the 3-point bonus.
2. No delivery. The fish cages are clutter to clear, not cargo. Salvage can come back in a later job.
3. The cave end of the feed, and the large explosive gas tank beside it, are left out. Use the existing canopy for the extra work instead of extending into the cave.

### Site (offline survey, 2026-12-16)

The survey used the map XML (`maptools.py`, world coordinates, `fish_sorting` #3252) and the `fishisland.png` heightmap. The heightmap was read by the same method as A122: default scale 64, voxscript #4605 at (-92.9, 1.4, 24), turned 90°. Sea level is y 1.7.

- **Hall.** The concrete floor is at y 3.9, a 0.9 m slab on ground at y 3.0. The brick walls (`walls.lua`, a medium material) enclose x -53.8..-44.1, z -49.3..-30.6. The ceiling slab is at y 8.3.
  - A west arch door (a hinged metal door prop, frame z -49.3..-44.3) opens onto the loading-bay platform (x -55.5..-53.7, y 3.9, steps at its north end). The platform #3293 sits under a plank awning #3287 on posts #3288 and #3289. Joints #3290–3292 are at the wall. The brush #3807 also counts. Keep the stone steps #3294 and brick arch #3258 outside the gauge.
  - The north wall has the belt hole into the cave tunnel.
  - Clutter: six loaded pallets. Five stand along the east side in stacks of two, two and one (#3305–3314). A sixth (#3315–3316) sits by the riser. There are two yellow oil barrels (#3303–3304) in the north-east corner, three crates under the staircase and three blue explosive barrels beside it (#3318–3320), and fish racks with hanging fish along the east wall at y 7.4.
- **The line, in order.**
  - *Feed* (static). Belt #3447 at x -47.4..-45.9, y 4.1..5.0, from z -41.3 to the north wall (10.7 m inside the hall). It continues into the cave to z -23.3, which is out of scope.
  - *Riser* (static). Flat belt #3443 at x -52.5..-51, y 4.3..5.2, z -43.8..-39.2. Incline #3441 rises from y 5.2 to 9.9 through the slab hole (x -52.7..-50.8, z -40..-38.1).
  - *Upper room* (static). The `corner` group at y 9.8..10.8, x -52.7..-50, z -40.1..-36.8, and the head of the run (#3407/#3408) from z -35.7. The room also holds shelves, a table, a crate and a red gas bottle (explosive) against its east wall. They are beside the work, not part of it.
  - *Roof run.* Static #3407 at y 9.1..10, z -45.9..-36.3, passes through the room's south wall onto the roof deck (y 8.6, z -50.4..-40.4) on stands #3409–#3411. Then comes jointed prop #3412 (z -45.9..-50.5) with stand #3413 at the roof edge. The stair up to the top roof (x -49.3..-45.5, z -42..-40.5) climbs over the run's east side.
  - *Chute* (jointed props). Each stand is a child shape of its section, so it moves with it.
    - #3416 runs from the roof edge to z -55.2 at y 9.1..10. Its stand #3417 has foot joints into the quay at y 3.1.
    - #3422 slopes from y 10 to 7.3 over z -54.9..-60.5. Its stand #3423 has foot joints at y 2.6, the boardwalk's deck top.
    - #3426 slopes to y 5.4 at z -65.7 over the water. Its stand #3428 goes into the seabed (y -3.1), and end piece #3427 sits at z -66.5.
  - *Fish.* `fishes_conveyor` holds 20 small fish props on the belts and the ground. They count only where they pile up.
- **Quay yard.** Ground at y 3.0, x -53.5..-45.3, z -50.3..-56.2.
  - Its west side is the restricted-area fence (x -53.7) with a barred gate (z -54..-52.2, 1.8 m). The east side is stone stairs up to the Storage level (x -45.2..-43.9). The quay edge wall is at z -56.2..-57.1.
  - Stop the east edge at X −45.65 to avoid clipping crate #3803. Spare belt parts lie by the fence: stand prop #3855 (4.9 m tall) and corner prop #3856.
  - The stock `teamspawn` is at (-47.5, 3.1, -51.1).
- **Boardwalk.** `harbor` #4265 is one plank prop of 39.9 × 3.1 m (x -84..-44.1, z -60.1..-57, deck top y 2.6, about 37,000 voxels). It is jointed (rotstrength 0.1) to four log piles about 10 m apart, the last at x ≈ -53.6. Start the walk at X −53.1 to clear the pile #4273 which protrudes to Y 3.2. Its east 9.5 m, inside the fish-sorting fence, runs under the chute.
- **Forklift.** The stock `forklift small` stands at (-55.4, 3.0, -36.1) on the ground west of the hall. It reaches the yard only through the barred gate, and cannot climb the 0.9 m onto the hall floor.

## Measurement plan

![Hall and upper floor](../maps/rockfishline.svg)

![Discharge](../maps/rockfishline-quay.svg)

World metres. The diagrams show the main rectangles. Use the table for the short stair-side cut. Convert to layer coordinates, check scene edits with `career_scene.py --check` and inspect generated surfaces in game. The hall rectangles share a baseline. Each height row has its own trigger and reference.

The hall starts inside the west door frame #3258–3260. The feed end stops short of the explosive barrels. The oil corner catches #3303–3304 without surveying the east wall. The roof stair #3373 overlaps the original roof bounds in plan. Split the cut at Z −42.1 and leave its eastern edge clear of the stair.

| Condition | Box | Ground / floor | Test |
| --- | --- | --- | --- |
| Hall footprint | X −52.95…−44.9, Z −49…−36.3 plus X −48.3…−44.9, Z −36.3…−30.9 | Y 3.9, cap 7.8 | 85% above 0.4 m, 0.3 m cells. Offline grid 1,350 columns of 2,048 allowed. Occupancy needs a game run |
| Oil corner | X −45.6…−44.45, Z −33.75…−31 | Y 3.9, cap 5.6 | 0.45 m |
| Loading canopy | X −55.95…−54, Z −50.25…−40.45 | Y 3.9, cap 8.6 | 0.6 m |
| Upper room | X −53.1…−48.4, Z −40.3…−35.4 | Y 8.6, cap 12 | 0.4 m. Check generated wall #3362 at the belt opening |
| Roof run | X −50.8…−48.3, Z −50.3…−42.1 | Y 8.6, cap 11 | 0.4 m |
| Stair-side belt | X −50.8…−49.45, Z −42.1…−40.9 | Y 8.6, cap 11 | 0.4 m. Exclude #3373 and #3377 |
| High chute | X −51…−48.25, Z −60.3…−56.1 | Y 4.8, cap 10.5 | Height ≤0.1 m above the overhead reference, catching #3422 and #3423 |
| Quay yard | x -53.4..-45.65, z -56.1..-50.45, to y 11.5 | y 3.0 | 0.6 m |
| Berth | x -51.5..-47.5, z -67.0..-60.3, to y 10.5 | sea level y 1.7 | 0.6 m |
| Boardwalk walkway | lane cells x -53.1..-44.4, z -59.6..-57.6 | y 2.6, headroom 2.2 m | default 0.3 m rubble |
| Boardwalk seal | shape #4265 | | `seal`, count 1, keep 1 |

Every condition uses an existing kind: `footprint`, `height`, `lane` and `seal`. No new kind is needed.

**Engine beliefs to record before building (A130–A139 reserved, all Unverified)**

- **A130 (probe first).** The blowtorch cuts the belts and stands, and pipe bombs and the shotgun break them. Palette indices 125–128 are the same as job 7's metal frontage (A124). Index 159, the dark belt surface and most of each belt, has not been decoded. If it is hard, the kit at 29 points cannot clear the hall or the roof, and the job needs rethinking. Probe it with `GetShapeMaterialAtIndex` on a belt voxel.
- **A131.** Each chute section and its stand form one body. The boardwalk stand's foot joints (y 2.6) attach it to the boardwalk deck, and the quay stand's attach it to the ground.
- **A132.** The boardwalk deck stays in place once the chute stand is cut, and its east end is not held up by that stand. If it is, the bonus needs a different measure.
- **A133.** Water is not geometry for `IsTriggerEmpty`, so the berth zone sees only material above sea level.
- **A134.** Steel sections that fall into the harbour sink below the berth zone. Planks float below 0.6 m.
- **A135.** The small forklift passes the 1.8 m barred gate once its door is opened or broken, and can push or lift a belt section.
- **A136.** The canopy can be detached with the entry kit. Check the arch survives outside the trigger and a fallen canopy blocks the platform.
- **A137.** The narrowed roof strip detects belt #3407 without counting the stair. Test the exposed strip and a clean deck separately.
- **A138.** The two yellow barrels register before play and the upper survey excludes permanent fittings. Verify a clean corner and check the hall baseline.

Time the full sequence with the unchanged cabinet. If solo exceeds 22 minutes mainly because of the added work, try removing the oil-corner check first. Keep the canopy decision and the overhead check. Follow the [revision checklist](implementation.md#revising-jobs-18).
