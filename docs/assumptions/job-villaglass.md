# Job 4 · villaglass and the footprint kind (A40 to A49)

The footprint-kind rows (A40 to A46) still hold for the kind. The job-specific
rows were written for the first, contract-built planting bay; since 2026-12-15
job 4 surveys the stock greenhouse tables, which is A93 in
[stock-rework.md](stock-rework.md).

The footprint kind tiles its marked area with thin box triggers (one per
0.25 m cell, written into the job layer by `tools/footprint_grid.py`) and
tests each with `IsTriggerEmpty(column, true)`, the stock demolition filter
the height and lane kinds already use in play. These rows pin down what that
call does on such thin columns. All are probed by one scene,
`tools/autorun/probes/footprint_columns.xml` (script
`scripts/assume/footprint/columns.lua`); every result line prints the
measured values (`occ@<top y>` or `empty`, demolition filter / plain test).

| ID | Assumption | Status | Evidence | Test | Relied on by |
| --- | --- | --- | --- | --- | --- |
| A40 | `IsTriggerEmpty(t, true)` on a 0.25 × h × 0.25 m column is voxel-exact: it reports voxels inside the column (a one-voxel glass pane too), not a shape's bounding box, so after `MakeHole` cuts a slot through one column of a wall that column reads empty while its neighbours stay occupied, and a column 0.1 m beside a pane reads empty. | Inconclusive | run 20261202-081131: every column occupied before; after a 70-voxel MakeHole slot column 4's top only dropped 1.45 to 1.35 m (the slot did not clear the whole column, so the probe needs a taller cut); the glass pane column read occupied and the one beside it empty. stock `demolish.lua` uses it for a demolition zone; the height kind's reading drops as material is removed (jobs 1 and 2 played by hand) | probe `A40` | footprint kind (columns clear as material goes) |
| A41 | A column whose bottom is 0.05 m above a static floor does not see the floor, and a column lying entirely inside solid voxels reads occupied. | Verified 2026-12-02 | run 20261202-081131 | probe `A41` | footprint columns start at ground + cutoff + 0.05 m, which keeps the permanent deck out; bench tops and planters fully enclosing a column count |
| A42 | `IsTriggerEmpty(t, true)` ignores small loose debris (a one-voxel cube) but counts substantial loose bodies (a 6-voxel cube, a 1 m plank). The probe prints which of 1, 2, 3, 4 and 6-voxel cubes count, so the threshold is recorded. | **False** 2026-12-02 | run 20261202-081131: 1, 2, 3, 4 and 6-voxel cubes and a 1 m plank all read empty under the demolition filter (plain test: occupied). See A18. `script_defs.lua`: "If true, small debris and vehicles are ignored" | probe `A42` | footprint kind: tiny debris excluded, deposited rubble included |
| A43 | `IsTriggerEmpty(t, true)` ignores a vehicle (the stock small forklift) that the plain test reports. | Verified 2026-12-02 | run 20261202-081131: forklift empty under the filter, occupied in the plain test. `script_defs.lua`, as for A42 | probe `A43` | footprint kind: vehicles excluded |
| A44 | A player standing in a column does not make it occupied for `IsTriggerEmpty(t, true)`. | Verified 2026-12-02 | run 20261202-081131 | probe `A44` | footprint kind (a crew member in the bay at sampling); also the height and lane kinds |
| A45 | Cutting the legs of a static compound with `MakeHole` frees the part above as a dynamic body that falls, and a column under the fallen 0.6 m slab still reads occupied (top below 1.0 m after the drop). | **False** 2026-12-02 | run 20261202-081131: the fallen table top reads empty under the demolition filter (plain test: top at 0.77 to 0.81 m). See A18. the beach sunshade compound falls when its posts are cut (job 2, by hand) | probe `A45` | villaglass: racks and screen sections fall as rubble that the footprint counts |
| A46 | A scene with 1100 box triggers on one tag loads, `FindTriggers(tag, true)` returns all of them, and one tick can test each with `IsTriggerEmpty(t, true)`; the count under a timber slab is 264 (up to 299 if columns touching its faces count). | Verified 2026-12-02 | run 20261202-081131: 1100 columns found, 264 occupied in one sweep | probe `A46` | villaglass grid (1100 columns, 585 tested per sample) |

## South starter row · A290

| ID | Assumption | Status | Evidence | Test | Relied on by |
| --- | --- | --- | --- | --- | --- |
| A290 | The three edge_1 tables contribute independently of the north beds. The south wall and glass rib leave no permanent obstruction. | Unverified | Rechecked A93 offline. The stock survey at world X −14.25…−4.35 and Z 24.15…25.15 finds #3934–3936 and six planters. The low grid ends at layer Y 28.3. | Use the actual stock scene as the probe with `run_ingame.py jobs --jobs villaglass`. Compare the two footprint log lines (987 and 75 total columns). Haul the three tables out one at a time, check that each raises the south percentage, then move a table back onto a cleared patch before handoff. | Job 4 second footprint |
