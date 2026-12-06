# Objective measurement

| ID | Assumption | Status | Evidence | Test | Relied on by |
| --- | --- | --- | --- | --- | --- |
| A18 | `IsTriggerEmpty(t, true)` (the demolition filter) counts standing structure and ignores loose bodies of every size probed: 1 to 6-voxel cubes, a 1 m plank, a 0.6 m crate, a 2 m steel strap, a fallen table top. The plain test (`false`) sees them all, and vehicles too. | Verified 2026-12-02 | run 20261202-081131, probes A42, A45, A34a, A34b (all read empty with the filter, occupied without) | those probes. **Narrowed 2026-12-06 (A85):** every body probed here was light; the filter goes by mass, and heavy loose bodies (1125 kg, 2400 kg) are counted | `height`, `lane`, `footprint`: light rubble does not block a gauge or count against a clearance; heavy pieces do |
