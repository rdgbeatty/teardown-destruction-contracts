# cullington · site survey

Offline, 2026-12-16 · installed official `cullington/main.xml` · [Map sources](../missions/map-sources.md) · [Tool limits](../../tools/MAPTOOLS.md)

Selected world bounds in metres, rounded to centimetres. Recheck IDs against the label, parent and bounds after map changes with `maptools.py tree cullington '#ID'`. A single coordinate is an origin only. Prop means an explicit prop or dynamic ancestor. Group extents include children. A cutout removes material. Neither contact nor body independence follows from bounding boxes.

The diagrams plot the proposed inspection rectangles to scale. Overlap may occur on different floors. Unpainted space has no implied clearance. Check adjacent objects with `box` at the listed heights and convert to layer coordinates before authoring.

## cullhalfhouse

[Job 15 · Half a house](../missions/cullhalfhouse.md)

Walls 3 and 4 are unscored. The prop compounds do not justify three independent frame seals. The small cluster #1770 has no full-length scaffold. No fictitious rack. The lamp pocket ends before the slab gauge begins.

![Top view of measured zones for cullhalfhouse](cullhalfhouse.svg)

| Node | Stock landmark or asset | Form | X | Y | Z |
|---|---|---|---|---|---|
| #1678 | `house` | group | 6.49…15.48 | 12.4…18.9 | -22.42…-6.3 |
| #1680 | `foundation` | voxscript | 7.1 | 12.1 | -21.6 |
| #1681 | `wall 1` | group | 7.3…14.9 | 12.5…18.8 | -21.5…-20.9 |
| #1682 | `compound` | compound · prop | 7.3…14.9 | 12.5…18.8 | -21.5…-20.9 |
| #1683 | `wood_framework.vox` | voxbox · prop | 7.50001…14.7 | 12.5…18.8 | -21.2…-21 |
| #1699 | `wall 2` | group | 14.4…15 | 12.5…18.8 | -21.3…-7.5 |
| #1700 | `compound` | compound · prop | 14.4…15 | 12.5…18.8 | -21.3…-7.5 |
| #1701 | `wood_framework.vox` | voxbox · prop | 14.5…14.7 | 12.5…18.8 | -21…-7.9 |
| #1711 | `wall 3` | group | 7.3…14.9 | 12.5…18.8 | -8…-7.4 |
| #1729 | `wall 4` | group | 7.2…7.8 | 12.5…18.8 | -21.4…-7.6 |
| #1745 | `longbeam 2` | voxbox · prop | 11.71…15.48 | 18.8…18.9 | -22.42…-17.3 |
| #1748 | `longbeam 2` | voxbox · prop | 6.49…11.51 | 18.8…18.9 | -10.22…-6.3 |
| #1751 | `longbeam 2` | voxbox · prop | 10.6…14.98 | 18.8…18.9 | -22.33…-16.3 |
| #1753 | `floor_spotlight_industrial_small` | vox · prop | 9.16…10.77 | 12.5…15.8 | -20.46…-18.78 |
| #1770 | `scaffolding` | group | 5.6…8.2 | 12.3…14.3 | -22.72…-20 |
| #1771 | `medium` | vox · prop | 5.6…7.17 | 12.3…13.3 | -21.41…-20 |
| #1772 | `medium` | vox · prop | 5.98…7.4 | 12.3…13.3 | -22.72…-21.49 |
| #1773 | `tiny` | vox · prop | 7.47…8.2 | 12.3…13 | -22.32…-21.58 |
| #1774 | `medium` | vox · prop | 5.68…7.1 | 13.3…14.3 | -21.32…-20.09 |
