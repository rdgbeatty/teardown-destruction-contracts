# Stock structures (A70 to A79)

Can a mission measure the official map's own structures instead of rebuilding
them? Many stock landmarks are made of props: voxboxes or vox files with
`prop="true"`, often held together by `<joint>`s (Cullington's bus shelter, the
mall's storage shelves). A18 showed the demolition filter ignores loose bodies,
but every body it probed was lying loose. These rows ask about props that are
still standing, and about landmarks that are turned at angles other than
multiples of 90 degrees (Lee Chemicals' fishing house, -102; Muratori Beach's
shade, jetty and tiki bar, 100 to 170).

Every probe logs all its readings whichever way it goes. PASS means the
hypothesis as written holds.

**Results (run 20261205-204045).** Turned triggers work, whether the trigger
or its group is turned (A75 to A77), so odd-angle landmarks need only the
offline tools to learn rotation. The demolition filter ignores a standing
jointed shelter and standing prop blocks (A70, A71) but counts the built-in
storage shelf (A72): its rule is not "every dynamic body", and A18's "loose
bodies of every size" is a rule about mass (A85: a 300 kg block is ignored, 1125 kg and
2400 kg blocks are counted). The plain
test sees every prop. A script can list the loose pieces in a zone with their
sizes and pick out vehicles (A79), and a fallen prop's bounds follow it
(A74). A cut prop's fallen piece does not keep the tag (A81, which retried A73
with a cut that severs).

| ID | Assumption | Status | Evidence | Test | Relied on by |
| --- | --- | --- | --- | --- | --- |
| A70 | `IsTriggerEmpty(t, true)` counts a standing shelter built like the stock Cullington one (prop voxboxes jointed to each other and to the static floor) as occupied. | **False** 2026-12-05 | run 20261205-204045: filter empty, plain occupied top 2.55; the shelter stood (roof top 2.62, authored 2.60); post and roof dynamic, `IsBodyJointedToStatic` true, asleep | probe `A70` (`probes/stock_props.xml`) | whether `height`, `lane`, `footprint` and `bays` work on stock jointed props as they are |
| A71 | `IsTriggerEmpty(t, true)` counts a standing, unjointed prop voxbox (1 × 1.5 × 0.5 m, resting on the floor) as occupied. A `<body dynamic="true">` block and a static control are logged with it. | **False** 2026-12-05 | run 20261205-204045: prop voxbox filter empty, plain occupied top 1.45; the `<body dynamic>` block the same; the static control occupied in both | probe `A71` | as A70, for free-standing props |
| A72 | `IsTriggerEmpty(t, true)` counts a standing built-in prop asset (`storage_industrial_set.vox`, object `shelf`, `prop="true"`) as occupied. | Verified 2026-12-05 (unexplained) | run 20261205-204045: filter occupied top 1.85, plain the same; the shelf is dynamic, not jointed, asleep, 505 voxels. Contradicts A70 and A71 (a 750-voxel wood block is ignored): the filter's rule is not "every dynamic body". Mass or material may decide it (the shelf is metal; masses were not logged) | probe `A72` | as A70, for stock furniture and shelving |
| A73 | When a tagged prop shape is cut in two, both pieces carry the tag: `FindShapes(tag, true)` returns two or more shapes. | Inconclusive; settled by A81 (**False**: fragments lose the tag) | run 20261205-204045: one tagged shape before (320 voxels) and after (262 voxels, lying: y -0.02 to 0.42). The hole did not sever the column, it toppled whole, so the split was never tested | probe `A73` | a prop-tracking condition: whether fragments are still found by the tag the scene builder adds |
| A74 | `GetShapeBounds` follows a prop that is knocked over: a 2 m column's top drops below 0.6 m. | Verified 2026-12-05 | run 20261205-204045: column top 2.02 before the push, 0.42 after | probe `A74` | a prop-tracking condition: "lowered below the limit" from a shape's world bounds |
| A75 | A box trigger with its own `rot="0 45 0"` is tested as a turned box: of two static cubes inside its world bounds, only the one inside the turned box makes it occupied, and `IsPointInTrigger` agrees. | Verified 2026-12-05 | run 20261205-204045: only the cube inside the turned box occupies it (top 0.35); `IsPointInTrigger` agrees | probe `A75` | measured zones on landmarks at odd angles |
| A76 | As A75, with the trigger unturned inside a group with `rot="0 45 0"`. | Verified 2026-12-05 | run 20261205-204045: same as A75 with the turn on a parent group | probe `A76` | job layers instanced in a landmark's own frame |
| A77 | `GetTriggerBounds` of a turned trigger returns the world box around it (half extents 1.63 m for the 0.6 × 4 m box at 45 degrees). | Verified 2026-12-05 | run 20261205-204045: half extents 1.63 and 1.63; transform yaw 45.0 | probe `A77` | `deliver`, `fire` and the `height` load check, which read trigger bounds |
| A78 | A `tags` attribute on a built-in `<vox prop="true" file="BUILT-IN/...">` is found by `FindShapes(tag, true)`, and the shape's body is dynamic. | Verified 2026-12-05 | run 20261205-204045: 1 shape tagged, 505 voxels, dynamic | probe `A78` | the scene builder tagging official props in the generated scene |
| A79 | A script can list the loose pieces in a zone: `QueryAabbShapes` on the trigger's bounds returns every dynamic shape there, `GetShapeVoxelCount` gives each one's size, `GetBodyVehicle(body) ~= 0` picks out a vehicle's shapes, and `IsShapeInTrigger` says which are inside. | Verified 2026-12-05 | run 20261205-204045: chunk 500 voxels inside, both 8-voxel scraps inside, 3 forklift shapes flagged by `GetBodyVehicle`, no others | probe `A79` (a 500-voxel chunk, two 8-voxel scraps, the stock small forklift) | a rubble measurement by volume, one of the candidates in HANDOFF.md "Rubble: measure by pile height" (not chosen) |
