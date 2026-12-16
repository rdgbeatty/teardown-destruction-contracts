# quilezsecurity · site survey

Offline, 2026-12-16 · installed official `quilezsecurity/main.xml` · [Map sources](../missions/map-sources.md) · [Tool limits](../../tools/MAPTOOLS.md)

Selected world bounds in metres, rounded to centimetres. Recheck IDs against the label, parent and bounds after map changes with `maptools.py tree quilezsecurity '#ID'`. A single coordinate is an origin only. Prop means an explicit prop or dynamic ancestor. Group extents include children. A cutout removes material. Neither contact nor body independence follows from bounding boxes.

The diagrams plot the proposed inspection rectangles to scale. Overlap may occur on different floors. Unpainted space has no implied clearance. Check adjacent objects with `box` at the listed heights and convert to layer coordinates before authoring.

## quilezbypass

[Job 11 · The press stays](../missions/quilezbypass.md)

The #1489 compound crosses the press bounds. Use only its exposed portions. The high conveyor #1501 passes above the low glass survey. No vehicle route through unseen factory walls. The title describes the premium outcome.

![Top view of measured zones for quilezbypass](quilezbypass.svg)

| Node | Stock landmark or asset | Form | X | Y | Z |
|---|---|---|---|---|---|
| #1488 | `machine_press` | vox | 60.1…63.8 | 21.8…26.5 | -19.6…-15.1 |
| #1489 | `main_conveyor` | group | 54.6…73 | 21.8…24 | -21.6…-15.3 |
| #1491 | `conveyor_end` | vox | 54.6…55.4 | 21.8…23 | -18.4…-16.3 |
| #1492 | `conveyor_centre` | voxbox | 55.4…64.4 | 21.8…23 | -18.4…-16.3 |
| #1493 | `conveyor_corner` | vox | 64.4…67.1 | 21.8…23 | -19…-16.3 |
| #1494 | `conveyor_corner` | vox | 65…67.7 | 21.8…23 | -21.6…-18.9 |
| #1497 | `conveyor_control` | vox | 57.7…59.7 | 21.8…24 | -16.4…-15.3 |
| #1501 | `conveyor_small_elevated` | vox | 74.3…77.6 | 24.4…26.8 | -20.8…-7.8 |
| #1503 | `machine_press_large` | vox | 66…74.8 | 21.8…27.7 | -22.8…-18.3 |
| #1508 | `conveyor_straight_small` | group | 73.4…78.5 | 21.8…25.9 | -12.8…-2.4 |
| #1510 | `conveyor_centre` | voxbox | 74.9…77 | 21.8…23 | -12…-3.2 |
| #1512 | `conveyor_end` | vox | 74.9…77 | 21.8…23 | -3.2…-2.4 |
| #1513 | `small_press_3` | vox | 77…78.5 | 21.8…25.9 | -11.6…-8.9 |
| #1514 | `small_press_3` | vox | 73.4…74.9 | 21.8…25.9 | -11.6…-8.9 |
| #1515 | `conveyor_glass_shield` | voxbox | 75…75.1 | 23…23.9 | -12.3…-6.2 |
| #1516 | `conveyor_glass_shield` | voxbox | 76.8…76.9 | 23…23.9 | -12.3…-6.2 |
| #1517 | `conveyor_control` | vox | 73.9…75 | 21.8…24 | -8.8…-6.8 |
| #1536 | `barrier_low` | vox | 55.6…61.7 | 21.8…25.7 | -19.7…-18.4 |
| #1537 | `barrier_small` | vox | 55.5…56 | 21.8…23.9 | -16.3…-12.8 |
| #11703 | `safe b - door` | vox · prop | 72.53…74.51 | 22.28…22.72 | -3.96…-2.9 |
| #11859 | `safe a - box` | vox · prop | 75.4…76.6 | 22.8…23.8 | -7.1…-5.8 |
| #11866 | `safe a - box` | vox · prop | 65.31…66.72 | 22.8…23.8 | -19.84…-18.52 |
| #11868 | `safe a` | vox · prop | 55.93…57.3 | 22.9…23.9 | -18.02…-16.74 |

## quilezsignoff

[Job 20 · The night shift](../missions/quilezsignoff.md)

The production floor and warehouse are at different heights. This finale stays in #2121. Preserve the central pillar exclusion. Fire box X 43.7–62.1, Z 32.4–38.4, Y 9.8–19.15. No forklift carry detector, phase locks or stamp die.

![Top view of measured zones for quilezsignoff](quilezsignoff.svg)

| Node | Stock landmark or asset | Form | X | Y | Z |
|---|---|---|---|---|---|
| #2124 | `Containers` | group | 49.81…61.93 | 9.8…19.2 | 33.51…43.89 |
| #2125 | `Large` | vox · prop | 56.83…61.93 | 17.3…19.2 | 33.51…37.43 |
| #2142 | `group` | group | 46.31…52.5 | 9.8…11.9 | 21.02…24.52 |
| #2144 | `Container` | vox · prop | 46.35…48.35 | 10…11.9 | 21.15…24.07 |
| #2152 | `group` | group | 57.92…62 | 9.8…11.9 | 32.39…35.62 |
| #2154 | `Container` | vox · prop | 58.35…59.35 | 10…11.9 | 32.39…35.22 |
| #2157 | `Container` | vox · prop | 60.29…61.61 | 10…11.9 | 32.62…35.53 |
| #2230 | `group` | group | 53.99…57.09 | 9.8…11.9 | 36.9…39.76 |
| #2232 | `Container` | vox · prop | 54…56.94 | 10…11.9 | 37.54…39.22 |
| #2234 | `group` | group | 53.08…63.31 | 9.8…13 | 21.14…24.06 |
| #2251 | `Large box on pallet` | group | 53.92…56.07 | 11.4…13 | 21.25…23.94 |
| #2252 | `large` | vox · prop | 54.03…55.86 | 11.4…11.6 | 21.25…23.94 |
| #2253 | `large` | vox · prop | 53.92…56.07 | 11.6…13 | 21.36…23.84 |
| #2371 | `Crates` | group | 58.11…62.46 | 9.8…12.6 | 24.83…31.23 |
| #2372 | `large` | vox | 59.9…62.3 | 9.8…11.2 | 25.19…27.24 |
| #2373 | `large` | vox | 59.99…62.25 | 11.2…12.6 | 26.38…28.25 |
| #2392 | `Barrels` | group | 49.95…55.36 | 17.3…18.6 | 33.65…36.35 |
| #2410 | `propane on pallet` | group | 57.4…60.09 | 9.8…10.4 | 38.26…40.19 |
| #2668 | `Holes` | group | 36.8…44.8 | 9.8…15.2 | 19…19.7 |
| #2669 | `Entrance (cutout)` | voxbox | 36.8…44.8 | 9.8…15.2 | 19…19.7 |
| #2673 | `Crossbeam` | voxbox | 33.3…63.5 | 19.2…20.7 | 37.6…37.9 |
| #2675 | `Pillar` | compound | 50.9…51.7 | 9.8…19.2 | 37.3…38.1 |
| #2689 | `Center office` | group | 43.7…51.9 | 9.8…13.5 | 32.6…38.3 |
| #2690 | `Back wall` | compound | 44.2…51.4 | 10…13.4 | 32.8…33.3 |
| #2708 | `Front wall` | compound | 44.2…50.9 | 10…13.4 | 37.6…38.1 |
| #2728 | `Roof` | compound | 43.7…51.9 | 13.4…13.5 | 32.6…38.3 |
| #2735 | `Sidewall` | compound | 43.8…44.4 | 10…13.4 | 32.7…38.2 |
| #2753 | `Sidewall` | compound | 51.3…51.8 | 10…13.4 | 32.7…37.7 |
| #2768 | `compound` | compound | 44…51.6 | 9.8…10.1 | 32.9…38 |
| #2789 | `Section` | group | 51.8…63.4 | 9.8…14.6 | 32.6…38.4 |
| #2810 | `Horizontal` | group | 52.8…62.4 | 13.9…14.6 | 32.9…38.1 |
| #2829 | `Girder_TileSmallPlateB_01` | voxbox | 50.7…50.9 | 13.6…14.9 | 37.1…38.4 |
| #2844 | `Section` | group | 51.8…63.4 | 9.8…14.6 | 19.7…25.5 |
| #2944 | `plate` | voxbox | 58…63.3 | 14.6…14.7 | 33.3…37.7 |
| #2950 | `plate` | voxbox | 52…57.9 | 14.6…14.7 | 33…38 |
