# 04 · Glass allowance

Villa Gordon · `villaglass` · After `leeboatslot` · **Built offline** · [Contract](../../scripts/missions/villaglass.lua) · [Site layer](../../villaglass-site.xml)

> Clear the north planting beds and the first three benches along the south wall. Our nursery stock is staying on the middle table between them.

## What changes

The second footprint checks the south starter row with its own grid and baseline. The strip generates 75 columns before occupancy sampling. Reusing one percentage would let the ten northern tables subsidize an untouched portion of the smaller row. The remaining south beds have no clearance requirement.

The easiest place to pile the north beds is now a second work site. The four valuable planters sit between the two jobs. Players can carry tables round the side or dismantle them in place.

## Required +4

Clear 85% of the occupied north beds and 85% of the occupied south starter row independently. Both use 0.4 m cells, a 0.4 m cutoff and the same low ceiling. Leave the other two south tables outside the paint.

## Bonus +2

Keep middle-row planters #3990–3993 fixed (seal 4/4). Show the four counted props before the player swings.

## Site and measurement

[Official map](map-sources.md) · `villagordon/main.xml` · **Villa layer inside Everything, yaw 180°. World X = 46.3 − layer X, world Y = layer Y − 19.3 and world Z = 98.7 − layer Z**. Coordinates in metres. Surveyed offline.

South table instances #3935, #3934 and #3936 stand at layer X 52.2, 55.6 and 59.0, Z 73.9. The next table is at X 62.4. Planters #3940 and #3945–3949 sit on the selected three. Avoid the low south wall at Z 73.4 and stop below the central glazed rib at Y 28.35. This is a low survey of occupied columns, so it does not require clearing the canopy.

![Glass allowance work areas](../maps/villaglass.svg)

| Area | X | Z | Reference → cap Y | Test | Stock nodes |
|---|---|---|---|---|---|
| A · North beds | 49.6…68.4 | 84.4…92.8 | 27.4…28.3 | footprint 85% · 0.4 | #3994, #4011, #3954, #3955, #3965, #3966 |
| B · Starter row | 50.65…60.55 | 73.55…74.55 | 27.4…28.3 | footprint 85% · 0.4 | #3935, #3934, #3936, #3940, #3945, #3946, #3947, #3948, #3949 |

## Dispatch and pacing

Minimum **9 points**. Torch and sledge, plus 10 fuel by the west door. Work the small row first to learn where the kept plants are. Give one player that row, two the north benches and one the edge tables. Keep the west exit usable for hauling.

Target minutes for required work (solo / four) **9–13 / 5–7**. Untimed.

Moving or breaking the north tables leaves all three south tables to clear.

## In-game checks · [A290](../assumptions/job-villaglass.md)

Recheck A93. Verify all three tabletops contribute to the new baseline and the wall contributes nothing. Knock a table into the other row and recheck both. If the inset misses the boards, reshape the strip around the actual table legs. Do not raise the ceiling into the rib.

Follow the [revision checklist](implementation.md#revising-jobs-18). Keep the existing score and save ID.
