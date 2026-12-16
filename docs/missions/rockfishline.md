**08 · Catch of the day** — Hollowrock Island · `rockfishline`

Fish sorting is closing the whole line, from feed to discharge. The buyer wants a working roller, and the dock crew needs a clear run to collect it.

**Playtest target** · 15–22 min solo · 8–12 min with four · required work only

**Required +6.** All of the following must pass at handoff.

1. Mark three distinct runs in `fish_sorting` on the jointed belts themselves. The `fishes_conveyor` group names the fish. Lower the feed and discharge runs to 0.8 m above their own decks.
2. Strip the middle sorting run and its supports. Clear 85% of its occupied footprint above 0.4 m. Keep the boardwalk under the survey.
3. Recover either of two marked rollers with its outer seal intact in the receiving pen. Open a 2.5 × 2.5 m loader lane from the dock past all three runs to the edge of the pen. Include the turn into the pen approach.

**Bonus +3.** Deliver the second roller intact as well.

**Supply.** Provide a stock loader. The dock cabinet, one 15-fuel and 2-pipe-bomb allocation. Keep the roller cores mobile and recoverable. The delicate outer seals determine intact delivery.

**Crew split.** Separate the two end crews, strip the middle and use the loader to catch or recover a roller.

**Playtest.** Deliver the second roller after losing the first. Losing both must offer a retry. A dropped belt across the turn must block handoff.

**Offline survey (2026-12-16, not built).** Hollowrock Island, `maptools.py tree hollowrockisland "#3252"` (world coordinates).

- **Building.** `fish_sorting` floor 1 is a concrete slab at y 3.9, with walls.lua x -53.8..-44.1, z -49.3..-30.6, up to y 8. A concrete loading bay lies outside the west wall (x -55.5..-53.7, z -50.3..-40.4) under a prop plank roof. Floor 2 is at y 8.3 and the roof at y 12.2.
- **The three runs** (`conveyor` group; the stock `conveyorbelt*.vox` voxboxes):
  - *Feed.* The `VerticalConveyor` floor run at y 4.1..5 along x -47.4..-45.9, from z -42.1 inside the building out through the north wall to z -23.3. It is static voxboxes on stands; outside, the stands reach y 3.1.
  - *Middle.* The riser at x -52.5..-51, from y 4.3 up to 9.9 near z -39, and the `corner` group on floor 2 at y 9.9..10.8. Static.
  - *Discharge.* `to_outside` at y 9.1..10 along x -50.3..-48.8. It runs from z -35.7 on floor 2, through the south wall, then out as jointed props sloping down to y 5.4 at z -65.7. Its stands reach y 2.6..3.1.
- **Fish.** `fishes_conveyor` holds 20 fish props on the belts.
- **Floor clutter.** Crates, barrels, pallet stacks (x -46.9..-44.3, z -49.8..-44.5) and a shelf.
- **Loader.** A stock small forklift stands by the loading bay at -55.4 3 -36.1.
- **No rollers.** Nothing on the map is a roller, drum or spool near the line. The nearest cable drums are about 40 m away (`Cable drums and beams`, -13 3.3 -9.7). The belt end pieces are parts of static voxboxes and cannot be separated. The brief's "recover a marked roller" needs a design call: stage stock cable drums as the rollers, deliver another stock prop, or drop the delivery for a different award.
- **Draft heights.** "To 0.8 m above their own decks" needs two zones for the feed (inside at y 3.9, outside on the ground at about y 3.1) and one under the discharge (ground about y 3, still to be sampled from the heightmap).
