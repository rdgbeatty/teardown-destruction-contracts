# Rubble height and instant feedback (A80 to A89)

The user chose to judge rubble by **pile height** (2026-12-05): loose material
may not stand higher than an allowance above the floor, so a heap must be
blasted down and a scatter is fine. A pointer should lead the crew to the
tallest remaining piece near the end. The user also wants destruction
feedback much faster than the 5 s survey. These rows ask what the engine
gives for both. Probe scenes `tools/autorun/probes/rubble_feedback.xml` (A80 to A87,
script `scripts/assume/rubble/feedback.lua`) and `measure_rays.xml` (A88,
A89, script `rays.lua`). PASS means the hypothesis as
written holds; every reading is logged either way.

**Results (run 20261206-175319).** The height measure stands on verified
ground: the plain test reports a heap's top and a scatter's low top (A86)
and ignores players (A80), but sees vehicles even when told to reject them
(A87); a downward ray with `QueryRejectVehicle` does skip them. Damage shows
in the same tick (A84), and explosion and shot events arrive the next tick
with positions (A82, A83), so instant local feedback is possible. Rejections
accumulate for one query (A88) and a ray started inside material hits at
once (A89, run 20261207-205910). Tags do not
follow new fragments (A81), so stock props are measured by geometry. The
demolition filter goes by mass (A85), which explains A72 against A70/A71.

| ID | Assumption | Status | Evidence | Test | Relied on by |
| --- | --- | --- | --- | --- | --- |
| A80 | A player standing in a column does not make the plain test `IsTriggerEmpty(t, false)` occupied (A44 showed this for the filter only). | Verified 2026-12-06 | run 20261206-175319: host inside the column; plain empty, filter empty | probe `A80` | measuring rubble height with the plain test while the crew stands in the zone |
| A81 | When a cut severs a tagged prop column, both pieces carry the tag (A73 retried with a cut that severs). Untagged dynamic shapes near the column are counted as well. | **False** 2026-12-06 | run 20261206-175319: the standing stub kept the tag (116 voxels, y to 0.92); the severed top that fell is a new **untagged** shape (101 voxels). Tags do not follow new fragments, so measure stock props by geometry, not by tag | probe `A81` | tracking tagged stock props after they break |
| A82 | A script `Explosion` raises an `explosion` event that `GetEventCount("explosion")` reads in `server.tick`, with its position. Same tick and the next ticks are both logged. | Verified 2026-12-06 | run 20261206-175319: not readable in the tick of the call; one event the next tick, position (12.00 0.50 10.00), strength 0.5 | probe `A82` | re-measuring only around an explosion, at once |
| A83 | A script `Shoot` raises a `projectilehit` event naming the shape hit. | Verified 2026-12-06 | run 20261206-175319: not readable in the tick of the call; the next tick names the block's shape at (12.00 1.00 -3.25) | probe `A83` | re-measuring around gun and shotgun hits, at once |
| A84 | After `MakeHole` on static structure, the plain test's highest point and `GetShapeVoxelCount` change in the same tick (no wait for the next frame). | Verified 2026-12-06 | run 20261206-175319: MakeHole removed 54; in the same tick the plain top went 1.95 to 1.65 and voxels 320 to 266 | probe `A84` | per-swing feedback in the tick the damage happens |
| A85 | The demolition filter counts a standing steel prop block (10 × 15 × 5 voxels) but not the same block in wood; a large wood block (20 × 15 × 20) and every body's mass are logged. Explains A72 against A70/A71 if mass or material decides. | Verified 2026-12-06 | run 20261206-175319: wood 750 voxels, mass 300: ignored; steel 750 voxels, mass 1125: counted; wood 6000 voxels, mass 2400: counted. The filter goes by **mass** (threshold between 300 and 1125), not material. A18's "every size" only probed light bodies | probe `A85` | knowing when the filter sees a prop at all |
| A86 | The plain test's highest point is the top of a loose heap (three stacked 0.3 m cubes: about 0.9 m) and stays near the floor for a flat scatter of scraps (under 0.2 m). | Verified 2026-12-06 | run 20261206-175319: heap plain top 0.85 (filter empty); scatter plain top 0.05 (filter empty) | probe `A86` | rubble height allowance and the tallest-piece pointer |
| A87 | A downward `QueryRaycast` with `QueryRejectVehicle` passes through a parked vehicle to the floor, and without it stops on the vehicle; whether `QueryRejectVehicle` also affects `IsTriggerEmpty` is logged. | Verified 2026-12-06 | run 20261206-175319: ray down from 4 m hits the forklift at 2.40, with `QueryRejectVehicle` the floor at 4.00. `IsTriggerEmpty` ignores `QueryRejectVehicle` (top 1.25 both ways) | probe `A87` | leaving vehicles out of a height measure without asking the crew to park outside |
| A88 | `QueryRejectVehicle` called for two vehicles before one `QueryRaycast` rejects both: a ray down through either passes to the floor. | Verified 2026-12-07 | run 20261207-205910: plain rays hit both forklifts at 2.70; after rejecting both, both rays reach the floor at 4.00 | probe `A88` (`probes/measure_rays.xml`, two stock small forklifts) | `scripts/measure.lua` with two vehicles in one zone (with one rejection only, the other vehicle could hold a zone) |
| A89 | A downward `QueryRaycast` that starts inside a static voxbox reports a hit within 0.1 m. | Verified 2026-12-07 | run 20261207-205910: hit at 0.00 from inside the column; control from 0.5 m above hit at 0.50 | probe `A89` | `Measure.lowShare`: columns under material that pokes through the zone's top. If false they read as low and the pointer can show early; it never decides a pass |
