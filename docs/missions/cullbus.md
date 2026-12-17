# 06 · Keep the bus running

Cullington · `cullbus` · After `mallaisle` · **Built offline** · [Current stock version](../../scripts/missions/cullbus.lua) · [Site layer](../../cullbus-site.xml)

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

## Revision status (2026-12-16)

Built in the job layer, mission file, scene spec and harness. Save ID, predecessor, kit, cabinet and 5 + 2 points are unchanged.

- **Gate.** Required `lane` "Side gate" (`dc_cullbus_gate=1..2`): two cells tiled along Z, x -52…-49, z 0.7…1.3 and 1.3…1.9, y 12.6…14.7, default 0.3 m rubble. It leaves 2.9 m of #1271 to the west return and 3.0 m to the garage. It is the fourth required row, ahead of the sign. Yellow stripes on both fence faces sit 0.1 m outside each end of the gate. Briefing: "Open Side gate 3.0 × 2.2 m".
- **Seal move.** The `dc_cullbus_fence` tag moved from #1271 to #1272 (corner -54.7 11.9 1.2, x -55.1…-54.7, z 1.2…10.1). #1270 stays tagged. The bonus row keeps its name, "Fence runs", and its 2/2 count.
- **Harness.** The gate blocks the handoff on its own and an open gate alone does not pass. Both side seals read 2/2 with the gate open, and either one failing costs only the bonus. Re-blocking after a pass works for a heap above the allowance, a heavy piece and a fallen roof across both cells, while scraps below 0.3 m are forgiven. The built scene leaves #1271 untagged.
- **Still open.** Terrain at the gate (A310) is not confirmed offline. The fence material (A311), the corner seal (A312) and the cell reading (A313) are in `probes/cullbus_gate.xml`. A64–A66 still need hand play. No baseline or revised timings yet.
