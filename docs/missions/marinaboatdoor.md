**07 · A boat needs daylight** — West Point Marina · `marinaboatdoor`

The marina needs the boat afloat and the Boathouse ready for the next repair. The obvious place to dump the door is the water the boat needs to cross.

**Playtest target** · 15–22 min solo · 8–12 min with four · required work only

**Required +6.** All of the following must pass at handoff.

1. Open the full 3 × 3 m water door through the existing Boathouse frontage. Keep a boat-width channel clear from the cradle through the threshold to open water. Survey the submerged draft as well as the headroom.
2. Strip the marked crosspieces of the stock `boat hanging structure` to 0.5 m above the sill. Float the tagged boat upright into the outside berth, beyond the channel.
3. Empty the engine repair bay on the landward side. Clear 85% of its occupied floor above 0.4 m and open a continuous 2 × 2.5 m service aisle from the apron to the cradle. Include the engine blocks in the survey. Leave room to move them outside the aisle.

**Bonus +2.** Deliver the boat with its two varnished trim seals intact.

**Supply.** Stage a small stock boat in the cradle. One 15-fuel refill on the landward apron. Give the boat a reset-to-cradle interaction with a fresh hull if lost. Reset also resets its bonus seals and berth credit, with the bonus forfeited for that run.

**Crew split.** Work the frontage, hanging frame, engine bay and apron from separate sides. The boat handler checks the channel before release.

**Playtest.** Try a door panel lodged below the waterline and a block left on the aisle. Verify a reset after the frame is gone puts the boat in a usable starting pose without rebuilding the frame.

**As built (2026-12-16, offline, not yet run in game).** `scripts/missions/marinaboatdoor.lua`, `marinaboatdoor-site.xml`, `tools/scenes/marinaboatdoor.py`, tests in `tools/tests/test_marinaboatdoor.py`, assumptions A120 to A129 in [job-marinaboatdoor.md](../assumptions/job-marinaboatdoor.md). The survey changed the brief in five places. Each change is for the designer to confirm or revert:

1. **The door.** The stock frontage is not closed. It stands 1.9 m above the water, and the stock `hole` at its foot is 6.8 m wide. The boat already fits under it (A125). The door gauge is 3 m wide and runs from 0.7 m below the waterline to just under the trim, which is the full wall height above the walkways. The crew cuts about 3 × 1.45 m of red sheet metal above the stock hole.
2. **The frame.** The required condition takes the whole hanging frame off its band (y 6.9 to 8.3 over the slip), not "crosspieces to 0.5 m above the sill". The frame is four jointed beams with no sill. Where it lands is the job: in the slip it blocks the channel and wood floats (A128); on the boat it costs the bonus.
3. **The bay.** One footprint covers the landward repair bay and both walkways along the slip: an engine block, a propeller, a ladder, three shelves, four barrels and two cones. The crew must clear 85% above 0.4 m. The walkway props are the ones that fall into the slip. The separate service aisle was dropped: the bay is 3.6 m deep, and its footprint already covers the aisle.
4. **The boat.** It is the stock small motorboat already on the slipway, inlined from its prefab so the job can tag it (A120). The berth is open water west of the slipway, 8 × 7 m, so the boat fits either way round. The stock boat has no separate varnished trim pieces, so the bonus is "hull intact" (95% of its voxels) instead of two trim seals.
5. **Not built yet.** There is no reset-to-cradle interaction. A boat that sinks or breaks up fails the job; the crew abandons it and accepts it again, as with a lost seal. The item-reset framework is still open, and jobs 14 and 16 need it too.

Points: required 6 (water door and frame 2, launch channel and boat 2, repair bay 2), bonus 2 (hull intact). Kit at the 23-point minimum: sledge, spray can, extinguisher, 20-fuel torch, shotgun, planks, pipe bombs, plus the 15-fuel cabinet on the landward apron.
