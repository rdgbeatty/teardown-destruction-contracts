# leechemicals · site survey

Offline, 2026-12-16 · installed official `leechemicals/main.xml` · [Map sources](../missions/map-sources.md) · [Tool limits](../../tools/MAPTOOLS.md)

Selected world bounds in metres, rounded to centimetres. Recheck IDs against the label, parent and bounds after map changes with `maptools.py tree leechemicals '#ID'`. A single coordinate is an origin only. Prop means an explicit prop or dynamic ancestor. Group extents include children. A cutout removes material. Neither contact nor body independence follows from bounding boxes.

The diagrams plot the proposed inspection rectangles to scale. Overlap may occur on different floors. Unpainted space has no implied clearance. Check adjacent objects with `box` at the listed heights and convert to layer coordinates before authoring.

## leeoffice

[Job 13 · Down one floor](../missions/leeoffice.md)

The short wall, stair and ceiling remain outside scope. There is no second stair partition or invented stores route. The lower fire box uses the Understorey bounds. Inspect the office lights above the ceiling cut.

![Top view of measured zones for leeoffice](leeoffice.svg)

| Node | Stock landmark or asset | Form | X | Y | Z |
|---|---|---|---|---|---|
| #1445 | `wood_planks.vox` | voxbox | 59.4…64 | 5.4…6 | -2.9…10.6 |
| #1550 | `ceiling_fluorecent_medium_bluewhite2` | vox | 61.6…61.9 | 8.8…9.1 | 5.5…7.1 |
| #1554 | `wallterminal1` | vox | 60.9…62.9 | 6.8…8 | 9.9…10.4 |
| #1556 | `acoustic_panels` | voxbox | 59.5…63.9 | 9.1…9.3 | -2.9…10.5 |
| #1558 | `green_wall` | voxbox | 63.9…64 | 6…9.2 | -2.7…10.5 |
| #1559 | `green_wall` | voxbox | 59.6…64 | 6…9.2 | 10.5…10.6 |
| #1608 | `shelf` | vox · prop | 63.02…63.9 | 2…3.9 | 3.78…5.93 |
| #1609 | `shelf` | vox · prop | 63.03…63.91 | 2…3.9 | 1.27…3.42 |
| #1617 | `gastank_red_narrow` | vox · prop | 63.1…63.76 | 3.6…3.9 | 3.91…5.75 |
| #1618 | `gastank_red_narrow` | vox · prop | 63.07…64.02 | 3…3.3 | 3.92…5.78 |
| #1619 | `gastank_red_narrow` | vox · prop | 63…63.66 | 2.4…2.7 | 1.41…3.25 |
| #1620 | `gastank_red_narrow` | vox · prop | 63.1…63.76 | 2.4…2.7 | 4.21…6.05 |
| #1623 | `linoleum_flooring` | voxbox | 59.7…63.9 | 6…6.1 | -2.8…10.5 |
| #1624 | `long_wall` | vox | 59.4…59.7 | 6…9.2 | -2.9…10.5 |
| #1628 | `long_wall_metal-security` | vox | 59.5…59.6 | 6.7…8.9 | -2.6…10.4 |
| #1629 | `large` | vox | 62.8…63.9 | 6.4…7.2 | 7.9…9.9 |
| #1630 | `large` | vox | 62.8…63.9 | 6.3…7.1 | 1.95…3.95 |
| #1631 | `large` | vox | 62.8…63.9 | 6.3…7.1 | -0.25…1.75 |
| #1634 | `chair_2` | vox · prop | 61.6…62.7 | 6.1…7.2 | 8.5…9.6 |
| #1635 | `chair_2` | vox · prop | 61.79…62.71 | 6.1…7.2 | 2.29…3.21 |
| #1648 | `machine_1` | vox · prop | 62.84…63.86 | 6.1…7.1 | -1.26…-0.32 |
| #1652 | `stairs` | voxbox | 61.7…63.2 | 2…6 | -6.9…-2.9 |
