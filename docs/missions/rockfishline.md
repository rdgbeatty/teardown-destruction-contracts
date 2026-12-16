**08 · Catch of the day** — Hollowrock Island · `rockfishline`

Hollowrock Fish Sorting landed its last catch this morning, and the hall becomes a net store. The whole sorting line comes out. That means the feed and riser in the hall, the run across the roof, and the chute that hangs over the quay into the harbour. The harbour master has one condition: the public boardwalk under the chute stays open, and in one piece if the crew can manage it. The chute's last stand is bolted to it.

*Redesigned 2026-12-16 from the map. The previous brief asked for "rollers", a receiving pen, a dock and a loader lane that do not exist on Hollowrock. See [brief-review.md](brief-review.md). Nothing here is built or seen in game yet.*

**Playtest target** · 15–22 min solo · 8–12 min with four · required work only

**Design intent.** The line is one machine that climbs through three levels: the hall floor, the upper room and roof deck, and the quay. A crew splits along it without being told. The chute is a chain of jointed steel sections, so the order of the cuts decides where each one lands. Every easy dump lands on someone else's work:

- Roof scrap pushed off the south edge lands in the quay yard.
- Yard scrap pushed over the quay edge lands on the boardwalk.
- The chute's own stand is jointed to the boardwalk.

**Required +6.** All of the following must pass at handoff.

1. **Sorting hall (2).** Empty the hall: clear 85% of its occupied floor above 0.4 m. The survey covers the feed run inside the hall, the foot of the riser, the five pallet stacks of fish cages, the loose pallet and the oil barrels. It leaves out the staircase corner and the fish racks on the east wall.
2. **Upper floor and roof run (2).** Lower the riser head and the corner in the upper room to 0.4 m above its floor. Lower the run across the roof deck, with its stands, to 0.4 m above the deck.
3. **Chute (2).** Bring the chute down. Nothing may stand higher than 0.6 m in the quay yard under it, including the spare belt parts by the fence, or over the berth beyond the boardwalk. Keep a 2 × 2.2 m walkway open along the boardwalk under the chute. The chute stand on the boardwalk blocks it until it is cut away, and scraps under 0.3 m are forgiven.

**Bonus +3.** The harbour master's boardwalk: the boardwalk deck is intact and in place at handoff. Losing it costs only the bonus.

**Supply.** A yard cabinet with 15 fuel and 2 pipe bombs, at the arrival point on the ground west of the hall, next to the stock small forklift. It can be reached on foot from the hall door (the loading-bay steps) and from the quay gate. Balance at the job's 29-point minimum: sledge, spray can, extinguisher, 20-fuel blowtorch, 12-shell shotgun, planks and 6 pipe bombs, plus the cabinet. The gun arrives at 30 points, after this job.

**Crew split.**

- Hall: one or two players work through the west arch door and haul props out onto the loading bay.
- Roof: one player takes the inner stairs, or the outside stair from the Storage level on the east.
- Chute: one player works from the quay yard. The forklift can drag heavy sections out of the yard through the barred gate.

Solo, the order that wastes least is roof, then chute, then hall.

**Playtest.**

- Cut the chute from the roof end first and see where the section over the boardwalk lands.
- Cut the boardwalk stand at its foot first, and check whether the deck stays put (A132).
- Push roof scrap into the yard, then clear it with the forklift through the gate (A135).
- Time the hall, and note the fuel left at handoff (A130).
- Check that one player can do everything in sequence.

**Design choices to confirm**

1. The boardwalk is a required walkway plus an intact-deck bonus. It is not a required seal, because one bad drop would then cost the whole run. Smashing the deck also clears the walkway. That loophole is accepted, because it forfeits the 3-point bonus.
2. No delivery. The fish cages are clutter to clear, not cargo. Salvage can come back in a later job.
3. The cave end of the feed, and the large explosive gas tank beside it, are left out. They make a fourth work area to add if playtest runs short.

### Site (offline survey, 2026-12-16)

The survey used the map XML (`maptools.py`, world coordinates, `fish_sorting` #3252) and the `fishisland.png` heightmap. The heightmap was read by the same method as A122: default scale 64, voxscript #4605 at (-92.9, 1.4, 24), turned 90°. Sea level is y 1.7.

- **Hall.** The concrete floor is at y 3.9, a 0.9 m slab on ground at y 3.0. The brick walls (`walls.lua`, a medium material) enclose x -53.8..-44.1, z -49.3..-30.6. The ceiling slab is at y 8.3.
  - A west arch door (a hinged metal door prop, frame z -49.3..-44.3) opens onto the loading-bay platform (x -55.5..-53.7, y 3.9, steps at its north end). The platform sits under a jointed plank awning on two log posts (#3287).
  - The north wall has the belt hole into the cave tunnel.
  - Clutter: five two-high pallet stacks with fish cages (x -46.9..-44.3, z -49.8..-44.5), a pallet (x -50.8..-49.1, z -44.1..-41.5), two oil barrels in the north-east corner, three crates and a machine group under the staircase in the north-west corner, and fish racks with hanging fish along the east wall at y 7.4.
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
  - Spare belt parts lie by the fence: stand prop #3855 (4.9 m tall) and corner prop #3856.
  - The stock `teamspawn` is at (-47.5, 3.1, -51.1).
- **Boardwalk.** `harbor` #4265 is one plank prop of 39.9 × 3.1 m (x -84..-44.1, z -60.1..-57, deck top y 2.6, about 37,000 voxels). It is jointed (rotstrength 0.1) to four log piles about 10 m apart, the last at x ≈ -53.6. Its east 9.5 m, inside the fish-sorting fence, runs under the chute.
- **Forklift.** The stock `forklift small` stands at (-55.4, 3.0, -36.1) on the ground west of the hall. It reaches the yard only through the barred gate, and cannot climb the 0.9 m onto the hall floor.

**Starting zones for the builder.** These are world coordinates. Convert them with `--layer-frame` and check them against geometry with `career_scene.py --check`.

| Condition | Box | Ground / floor | Test |
| --- | --- | --- | --- |
| Hall footprint | x -53.5..-44.9, z -49.0..-36.3 and x -48.8..-44.9, z -36.3..-30.9 | y 3.9, ceiling y 7.8 (below the light fittings) | 85% above 0.4 m. Use 0.3 m cells, because 0.25 m gives about 2,140 columns, over the 2,048 cap |
| Upper room | x -53.2..-48.4, z -40.3..-35.4, to y 12.0 | y 8.6 | 0.4 m |
| Roof deck | x -50.8..-48.3, z -50.3..-40.9, to y 11.0 | y 8.6 | 0.4 m. Check that the top-roof stair clears y 11.0 |
| Quay yard | x -53.4..-45.4, z -56.1..-50.45, to y 11.5 | y 3.0 | 0.6 m |
| Berth | x -51.5..-47.5, z -67.0..-60.3, to y 10.5 | sea level y 1.7 | 0.6 m |
| Boardwalk walkway | lane cells x -53.4..-44.4, z -59.6..-57.6 | y 2.6, headroom 2.2 m | default 0.3 m rubble |
| Boardwalk seal | shape #4265 | | `seal`, count 1, keep 1 |

Every condition uses an existing kind: `footprint`, `height`, `lane` and `seal`. No new kind is needed.

**Engine beliefs to record before building (A130–A139 reserved, all Unverified)**

- **A130 (probe first).** The blowtorch cuts the belts and stands, and pipe bombs and the shotgun break them. Palette indices 125–128 are the same as job 7's metal frontage (A124). Index 159, the dark belt surface and most of each belt, has not been decoded. If it is hard, the kit at 29 points cannot clear the hall or the roof, and the job needs rethinking. Probe it with `GetShapeMaterialAtIndex` on a belt voxel.
- **A131.** Each chute section and its stand form one body. The boardwalk stand's foot joints (y 2.6) attach it to the boardwalk deck, and the quay stand's attach it to the ground.
- **A132.** The boardwalk deck stays in place once the chute stand is cut, and its east end is not held up by that stand. If it is, the bonus needs a different measure.
- **A133.** Water is not geometry for `IsTriggerEmpty`, so the berth zone sees only material above sea level.
- **A134.** Steel sections that fall into the harbour sink below the berth zone. Planks float below 0.6 m.
- **A135.** The small forklift passes the 1.8 m barred gate once its door is opened or broken, and can push or lift a belt section.
