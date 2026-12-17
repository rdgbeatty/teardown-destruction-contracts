# 02 · Last shade of summer

Muratori Beach · `beachshade` · After `marinaclearance` · **Built offline** · [Contract](../../scripts/missions/beachshade.lua) · [Site layer](../../beach-shade.xml)

> The lower deck needs sun and the veranda needs room for breakfast. Take out the shade, clear both levels and leave a way through to the water.

## Revision

The upper seating has its own height check. The walk keeps its four cells. They start beside the stair and stop at the edge. The stairs and the turn between levels are unscored.

The veranda looks like free dumping space until you see the lower deck below it. Carry the sofa sections along the upper floor or drop them first and clear the lower level last.

## Required +3

Lower the shade, lamp, furniture and both deck screens to 0.8 m. Open the 1.5 × 2 m deck walk through the screen. Clear the veranda seating strip to 0.5 m, including the sunbed at the far end.

## Bonus +1

Keep roof posts #456 and #457 fixed (seal 2/2). One carries the shade beam. The new upper strip stops short of the post at the other end.

## Site and measurement

[Official map](map-sources.md) · `muratoribeach/main.xml` · **World**. Coordinates in metres. Surveyed offline.

The sun deck #388 is at Y 4.2. Stair #387 rises to Y 5.5. Three couch pieces #317, #318 and #323, table #328 and sunbed #340 are props. Paint inside wall #428 and rail #393, stopping before rail #392 at Z 64.6. Keep the abandon post at Z 57.4 outside the work.

![Last shade of summer work areas](../maps/beachshade.svg)

| Area | X | Z | Reference → cap Y | Test | Stock nodes |
|---|---|---|---|---|---|
| A · Sun deck | 65.15…69.15 | 47.65…54.55 | 4.2…8.6 | height ≤ 0.8 | #388, #391, #395, #396, #397, #459, #461, #465 |
| B · Deck walk | 66.9…68.4 | 47.5…54.6 | 4.2…6.2 | lane · 0.3 rubble | #395, #397 |
| C · Veranda **new** | 61.2…64.2 | 58.1…64.45 | 5.5…7.35 | height ≤ 0.5 | #317, #318, #323, #328, #340 |

Each lane uses the existing cell bottoms and 0.3 m rubble allowance.

## Dispatch and pacing

Minimum **2 points**. Starter tools only. From the veranda arrival, clear the upper strip before tackling the beam. Split sofa, sunbed and table, hanging shade, and screens. Both levels can be worked immediately.

Target minutes for required work (solo / four) **6–9 / 3–5**. Untimed.

## Playtest checklist

Recheck A91. Check the sunbed registers, the foundation does not, and the sledge can release the beam without breaking a post. Drag a couch section across the stair and test the last walk cell with a fallen screen. If the upper floor clips a foundation, lift the lower trigger face only after checking its actual top.

Check [A270](../assumptions/job-beachshade.md) in game. Compare required-only times with the previous build using the [revision checklist](implementation.md#revising-jobs-18).
