# Rubble height and instant feedback (A80 to A89)

The user chose to judge rubble by **pile height** (2026-12-05): loose material
may not stand higher than an allowance above the floor, so a heap must be
blasted down and a scatter is fine. A pointer should lead the crew to the
tallest remaining piece near the end. The user also wants destruction
feedback much faster than the 5 s survey. These rows ask what the engine
gives for both. Probe scene `tools/autorun/probes/rubble_feedback.xml`,
script `scripts/assume/rubble/feedback.lua`. PASS means the hypothesis as
written holds; every reading is logged either way.

| ID | Assumption | Status | Evidence | Test | Relied on by |
| --- | --- | --- | --- | --- | --- |
| A80 | A player standing in a column does not make the plain test `IsTriggerEmpty(t, false)` occupied (A44 showed this for the filter only). | Unverified | none | probe `A80` | measuring rubble height with the plain test while the crew stands in the zone |
| A81 | When a cut severs a tagged prop column, both pieces carry the tag (A73 retried with a cut that severs). Untagged dynamic shapes near the column are counted as well. | Unverified | A73 inconclusive | probe `A81` | tracking tagged stock props after they break |
| A82 | A script `Explosion` raises an `explosion` event that `GetEventCount("explosion")` reads in `server.tick`, with its position. Same tick and the next ticks are both logged. | Unverified | stock `robot.lua` reads the event (legacy script) | probe `A82` | re-measuring only around an explosion, at once |
| A83 | A script `Shoot` raises a `projectilehit` event naming the shape hit. | Unverified | stock `robot.lua` reads it | probe `A83` | re-measuring around gun and shotgun hits, at once |
| A84 | After `MakeHole` on static structure, the plain test's highest point and `GetShapeVoxelCount` change in the same tick (no wait for the next frame). | Unverified | A53 saw counts drop, timing not logged | probe `A84` | per-swing feedback in the tick the damage happens |
| A85 | The demolition filter counts a standing steel prop block (10 × 15 × 5 voxels) but not the same block in wood; a large wood block (20 × 15 × 20) and every body's mass are logged. Explains A72 against A70/A71 if mass or material decides. | Unverified | A72 (steel shelf counted), A71 (wood block ignored) | probe `A85` | knowing when the filter sees a prop at all |
| A86 | The plain test's highest point is the top of a loose heap (three stacked 0.3 m cubes: about 0.9 m) and stays near the floor for a flat scatter of scraps (under 0.2 m). | Unverified | A18 (plain test sees loose bodies), heights not checked | probe `A86` | rubble height allowance and the tallest-piece pointer |
| A87 | A downward `QueryRaycast` with `QueryRejectVehicle` passes through a parked vehicle to the floor, and without it stops on the vehicle; whether `QueryRejectVehicle` also affects `IsTriggerEmpty` is logged. | Unverified | `script_defs.lua` documents the raycast filter | probe `A87` | leaving vehicles out of a height measure without asking the crew to park outside |
