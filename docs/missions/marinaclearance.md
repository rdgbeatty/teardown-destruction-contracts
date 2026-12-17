# 01 · Make room at the dock

West Point Marina · `marinaclearance` · First contract · **Proposed revision** · [Current stock version](../../scripts/missions/marinaclearance.lua) · [Site layer](../../marina-yard.xml)

> The market opens here tomorrow. Bring down the picnic shed and give us a flat strip across the middle for the first row of stalls. We pay extra for the rest of the floor.

## What changes

The current job checks only shed height before paying the required award. Add one height check for the stall row. Keep the full-floor bonus separate. No delivery, fragile item or second building in the tutorial.

Do you pull the two tables out before dropping the roof, or let the roof break them up? Both tables stand almost a metre tall. The first swing teaches the difference between a low building and usable space.

## Required +2

Lower the entire blue shed to 0.8 m. Leave the marked market strip at most 0.45 m high, including heaps that fall back onto it.

## Bonus +1

Clear 90% of the originally occupied shed floor above 0.4 m. Keep the existing 0.5 m grid. The strip alone cannot earn the bonus.

## Site and measurement

[Official map](map-sources.md) · `westpointmarina/main.xml` · **World**. Coordinates in metres. Surveyed offline.

The four openings are in stock wall script #3708. The roof comes from #3716 and #3718. Tables #3725 and #3726 span opposite ends of the new stripe. Slab #3714 sets Y 11. The stone cap #274 ends outside the stripe. Rock #365 has broad bounds but the existing voxel survey found its highest intrusion at Y 11.3.

![Make room at the dock work areas](../maps/marinaclearance.svg)

| Area | X | Z | Reference → cap Y | Proposed test | Stock nodes |
|---|---|---|---|---|---|
| A · Park shed | -64.7…-54.1 | -19.8…-10.8 | 11…16.8 | height ≤ 0.8 | #3707, #3708, #3714, #3716, #3718 |
| B · Market strip **new** | -62.15…-55.15 | -16.6…-14.6 | 11…13 | height ≤ 0.45 | #3725, #3726 |

## Dispatch and pacing

Minimum **0 points**. Starter tools only. Keep the approach from the park plateau. Move a table out of the painted row, then pull the shed away from it. Four players can take the two table ends and two opposite walls.

Target minutes for required work (solo / four) **4–7 / 2–4**. Untimed.

## Before changing the live job

Recheck A90. Try the fastest roof collapse and put a 0.6 m heap back on the stripe. The stripe should fail while the shed height stays green. Test a clean slab against the rock. If the extra pass is mostly tiny scraps, narrow the stripe to the table centers before changing the whole shed tolerance.

Follow the [revision checklist](implementation.md#revising-jobs-18). Keep the existing score and save ID.
