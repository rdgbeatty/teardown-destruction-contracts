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

| ID | Assumption | Status | Evidence | Test | Relied on by |
| --- | --- | --- | --- | --- | --- |
| A70 | `IsTriggerEmpty(t, true)` counts a standing shelter built like the stock Cullington one (prop voxboxes jointed to each other and to the static floor) as occupied. | Unverified | none yet; A18 only probed loose bodies | probe `A70` (`probes/stock_props.xml`) | whether `height`, `lane`, `footprint` and `bays` work on stock jointed props as they are |
| A71 | `IsTriggerEmpty(t, true)` counts a standing, unjointed prop voxbox (1 × 1.5 × 0.5 m, resting on the floor) as occupied. A `<body dynamic="true">` block and a static control are logged with it. | Unverified | A18 suggests False | probe `A71` | as A70, for free-standing props |
| A72 | `IsTriggerEmpty(t, true)` counts a standing built-in prop asset (`storage_industrial_set.vox`, object `shelf`, `prop="true"`) as occupied. | Unverified | as A71 | probe `A72` | as A70, for stock furniture and shelving |
| A73 | When a tagged prop shape is cut in two, both pieces carry the tag: `FindShapes(tag, true)` returns two or more shapes. | Unverified | none | probe `A73` | a prop-tracking condition: whether fragments are still found by the tag the scene builder adds |
| A74 | `GetShapeBounds` follows a prop that is knocked over: a 2 m column's top drops below 0.6 m. | Unverified | none | probe `A74` | a prop-tracking condition: "lowered below the limit" from a shape's world bounds |
| A75 | A box trigger with its own `rot="0 45 0"` is tested as a turned box: of two static cubes inside its world bounds, only the one inside the turned box makes it occupied, and `IsPointInTrigger` agrees. | Unverified | none | probe `A75` | measured zones on landmarks at odd angles |
| A76 | As A75, with the trigger unturned inside a group with `rot="0 45 0"`. | Unverified | none | probe `A76` | job layers instanced in a landmark's own frame |
| A77 | `GetTriggerBounds` of a turned trigger returns the world box around it (half extents 1.63 m for the 0.6 × 4 m box at 45 degrees). | Unverified | none | probe `A77` | `deliver`, `fire` and the `height` load check, which read trigger bounds |
| A78 | A `tags` attribute on a built-in `<vox prop="true" file="BUILT-IN/...">` is found by `FindShapes(tag, true)`, and the shape's body is dynamic. | Unverified | A52 found tags on authored dynamic voxboxes | probe `A78` | the scene builder tagging official props in the generated scene |
| A79 | A script can list the loose pieces in a zone: `QueryAabbShapes` on the trigger's bounds returns every dynamic shape there, `GetShapeVoxelCount` gives each one's size, `GetBodyVehicle(body) ~= 0` picks out a vehicle's shapes, and `IsShapeInTrigger` says which are inside. | Unverified | none | probe `A79` (a 500-voxel chunk, two 8-voxel scraps, the stock small forklift) | a size-aware measurement: large rubble and standing props count, small scraps and vehicles do not (user's rubble rule, corrected 2026-12-05) |
