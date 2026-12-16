# frustrum · site survey

Offline, 2026-12-16 · installed official `frustrum/main.xml` · [Map sources](../missions/map-sources.md) · [Tool limits](../../tools/MAPTOOLS.md)

Selected world bounds in metres, rounded to centimetres. Recheck IDs against the label, parent and bounds after map changes with `maptools.py tree frustrum '#ID'`. A single coordinate is an origin only. Prop means an explicit prop or dynamic ancestor. Group extents include children. A cutout removes material. Neither contact nor body independence follows from bounding boxes.

The diagrams plot the proposed inspection rectangles to scale. Overlap may occur on different floors. Unpainted space has no implied clearance. Check adjacent objects with `box` at the listed heights and convert to layer coordinates before authoring.

## fruststage

[Job 09 · Load out the band](../missions/fruststage.md)

The two named speakers are in house11’s attic (#4048–4049). House13 has a real amp. No street haul, dolly or inspection lock. The 2.7 m gauge is relative to the club floor, even above the raised stage.

![Top view of measured zones for fruststage](fruststage.svg)

| Node | Stock landmark or asset | Form | X | Y | Z |
|---|---|---|---|---|---|
| #2450 | `concrete_wet_gray.vox` | voxbox | -27.1…-9 | 10.4…10.6 | -5.2…7.1 |
| #2472 | `pooltable` | vox | -15.5…-11 | 5.8…6.8 | -3.2…-1.2 |
| #2512 | `chair_1` | vox · prop | -16.31…-15.69 | 5.8…6.9 | 1.14…1.75 |
| #2513 | `chair_1` | vox · prop | -16.3…-15.8 | 5.8…6.9 | 0.45…0.95 |
| #2514 | `chair_1` | vox · prop | -15.1…-14.6 | 5.8…6.9 | 0.55…1.05 |
| #2515 | `chair_1` | vox · prop | -14.42…-13.35 | 5.8…6.3 | 0.24…1.41 |
| #2516 | `large_table` | vox · prop | -15.8…-14.9 | 5.8…6.6 | -0.13…1.87 |
| #2535 | `stage` | group | -16…-9.7 | 5.8…10.4 | 1.1…6.6 |
| #2536 | `wood_framework.vox` | voxbox | -10…-9.8 | 5.8…6.3 | 2.7…6.6 |
| #2540 | `wood_planks_nogaps.vox` | voxbox | -15.3…-9.7 | 6.3…6.4 | 2.6…6.4 |
| #2541 | `wood_hardwood.vox` | voxbox | -9.8…-9.7 | 6.3…10.4 | 2.6…6.4 |
| #2545 | `mic` | vox · prop | -13.25…-12.66 | 6.4…7.9 | 3.06…3.73 |
| #2547 | `floordrum` | vox · prop | -10.9…-10 | 6.4…7.1 | 5…5.9 |
| #2550 | `kick` | vox · prop | -11.8…-11 | 6.4…7.2 | 4…4.6 |
| #2555 | `amp` | vox · prop | -15.11…-14.15 | 6.4…7.5 | 5.32…6 |
| #2556 | `guitar` | vox · prop | -13.91…-13.21 | 6.38…8.05 | 5.26…6.32 |
| #2557 | `tross.vox` | voxbox | -16…-9.7 | 10…10.4 | 1.1…1.6 |
| #2559 | `light` | vox · prop | -14.72…-14.02 | 9…10.03 | 0.84…1.83 |
| #2563 | `light` | vox · prop | -13.12…-12.42 | 9…10.03 | 0.84…1.83 |
| #2567 | `light` | vox · prop | -11.52…-10.82 | 9…10.03 | 0.84…1.83 |
| #2570 | `tross.vox` | voxbox · prop | -15.1…-14.7 | 6.4…10.3 | 2.7…3.2 |
| #2572 | `tross.vox` | voxbox · prop | -10.3…-9.9 | 6.4…10.3 | 2.7…3.2 |
| #2574 | `tross.vox` | voxbox · prop | -14.7…-10.3 | 9.9…10.3 | 2.7…3.2 |
| #4048 | `speaker` | vox · prop | -38…-37.5 | 16.9…17.7 | -21.2…-20.7 |
| #4049 | `speaker` | vox · prop | -38…-37.5 | 16.9…17.7 | -23.2…-22.7 |

## frustmarket

[Job 17 · Market morning](../missions/frustmarket.md)

The monument #859 is over 100 m from the tower. The new market uses yard #489. No stalls or van route. The stock fire box uses Flat pack bounds. Adjacent tanks #554–555 are beyond the paint.

![Top view of measured zones for frustmarket](frustmarket.svg)

| Node | Stock landmark or asset | Form | X | Y | Z |
|---|---|---|---|---|---|
| #434 | `scafolding` | group | -64.32…-59.8 | 5.5…16.8 | -29.54…-20.3 |
| #436 | `pole` | voxbox | -60.5…-59.9 | 5.6…16.7 | -21.7…-21.1 |
| #437 | `pole` | voxbox | -60.4…-59.8 | 5.7…16.8 | -28.9…-28.3 |
| #438 | `pole` | voxbox | -63.7…-63.1 | 5.6…16.7 | -21.6…-21 |
| #439 | `pole` | voxbox | -63.6…-63 | 5.6…16.7 | -28.8…-28.2 |
| #442 | `crossbar` | voxbox | -63.4…-63.3 | 12.3…12.9 | -28.4…-21.4 |
| #449 | `plank 26` | voxbox | -61.4…-60.5 | 14.1…14.4 | -28.8…-20.3 |
| #451 | `plank 26` | voxbox | -62.4…-61.5 | 10.92…14.49 | -28.85…-20.58 |
| #453 | `plank 26` | voxbox | -61.4…-60.5 | 8.01…11.67 | -28.9…-20.67 |
| #468 | `scafolding` | group | -85.83…-74.38 | 5.43…6.55 | -1.32…5.14 |
| #470 | `pole` | voxbox | -85.51…-74.38 | 5.44…6.36 | -1.32…0.21 |
| #471 | `pole` | voxbox | -85.83…-74.71 | 5.6…6.2 | 0.42…1.73 |
| #472 | `pole` | voxbox | -85.73…-74.61 | 5.43…6.36 | 1.61…2.81 |
| #473 | `pole` | voxbox | -85.79…-74.67 | 5.6…6.2 | 3.06…4.12 |
| #479 | `plank 26` | voxbox | -83.14…-74.63 | 5.44…6.52 | 0…1.25 |
| #481 | `plank 26` | voxbox | -85.06…-76.24 | 5.65…6.55 | 2.5…3.6 |
| #486 | `crossbar` | voxbox | -84.98…-77.98 | 5.58…6.12 | 3.81…5.14 |
| #489 | `first industrial yard` | group | -95.7…-61.59 | 5.4…10 | -24.55…11.4 |
| #491 | `dumpster_plastic_green` | vox · prop | -63.12…-61.59 | 5.4…7.19 | -1.12…0.69 |
| #554 | `gastank_red_narrow` | vox · prop | -86.02…-85.71 | 5.8…6.3 | -1.44…0.36 |
| #555 | `gastank_red_narrow` | vox · prop | -86.69…-85.74 | 6.08…6.69 | -1.62…0.19 |
| #730 | `brick_steel_black.vox` | voxbox | -67.9…-62 | 5.5…8.4 | -25…-24.3 |
| #731 | `brick_steel_black.vox` | voxbox | -68.5…-67.9 | 5.5…8.4 | -25…-24.3 |
| #732 | `brick_steel_black.vox` | voxbox | -62…-61.3 | 5.5…8.4 | -24.9…-24.3 |
| #733 | `wood_plank.vox` | voxbox | -61.7…-61.3 | 5.5…7.9 | -24.3…11.8 |
| #859 | `Frederick Frustrum monument` | group | 42…44.1 | 5.6…11.4 | -25.4…-23.1 |
| #1469 | `4` | vox | -59.3…-58.6 | 6.6…9.5 | -27.1…-25.2 |
