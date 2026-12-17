# 06 · Keep the bus running

Cullington · `cullbus` · After `mallaisle` · **Proposed revision** · [Current stock version](../../scripts/missions/cullbus.lua) · [Site layer](../../cullbus-site.xml)

> Take down the shelter and garage, clear the boarding strip and cut a pedestrian entrance through the timber fence. Keep the stop pole standing. Buses still call here.

## What changes

The live bonus protects #1271, the very fence being opened. Move its tag to #1272 in the scene spec and update world marks and tests in the same change. Leave #1270 tagged. The gate is a local opening only. No route across the sloping lot is promised.

The garage roof can land in the yard where passengers need an entrance. Cut the timber opening by hand or use it to get scrap out early. The sign pole remains the first critical loss in the campaign.

## Required +5

Lower the shelter and garage to 0.6 m each. Open the 2 × 2.5 m boarding strip and a 3 m opening through the painted fence. Keep the sign pole #352 fixed (seal 1/1). The compound sign plates are outside the test.

## Bonus +2

Clear 90% of the garage slab above 0.2 m with the existing 0.5 m grid. Keep power pole #2455 and the two side fences #1270 and #1272 fixed (one pole and two fence seals).

## Site and measurement

[Official map](map-sources.md) · `cullington/main.xml` · **World**. Coordinates in metres. Surveyed offline.

The 8.9 m timber run #1271 occupies X −54.9…−46, Z 1.1…1.5. It meets the west return #1272 and garage #1258. The gate leaves at least 2.5 m to each end. The pad #350 and garage slab #1260 are at Y 12.5. Confirm terrain at the gate independently. The parked car is excluded from geometry checks.

![Keep the bus running work areas](../maps/cullbus.svg)

| Area | X | Z | Reference → cap Y | Proposed test | Stock nodes |
|---|---|---|---|---|---|
| A · Shelter | -41.8…-37.6 | -16.3…-7.9 | 12.5…16.4 | height ≤ 0.6 | #374, #378, #381, #384, #387, #392 |
| B · Boarding | -38.8…-36.8 | -16…-7.6 | 12.5…15 | lane · 0.3 rubble | #350, #378, #387 |
| C · Garage | -45.95…-37.75 | 1…14.15 | 12.5…18 | height ≤ 0.6 | #1258, #1260, #1261, #1262 |
| D · Side gate **new** | -52…-49 | 0.7…1.9 | 12.5…14.7 | lane · 0.3 rubble | #1271 |

Keep the boarding cells. Start the proposed gate 0.1 m above confirmed grade. Use the default 0.3 m rubble allowance for both.

## Dispatch and pacing

Minimum **18 points**. Torch, shotgun, planks and 10 extra fuel across the street. Open the gate first, cut the shelter supports and drop the garage away from the pole. Split gate, shelter, garage and curb cleanup. Losing the sign pole still requires a restart.

Target minutes for required work (solo / four) **13–18 / 7–10**. Untimed.

## Before changing the live job

Recheck A64–A66. Check the gate floor at both ends and center. Start the cells just above the highest ground or step them. Confirm cutting the middle of #1271 leaves both side seals valid. Try blocking the gate again with a heap. If terrain prevents a usable opening, shift the paint along that same run before changing the seals.

Follow the [revision checklist](implementation.md#revising-jobs-18). Keep the existing score and save ID.
