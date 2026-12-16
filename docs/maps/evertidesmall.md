# evertidesmall · site survey

Offline, 2026-12-16 · installed official `evertidesmall/main.xml` · [Map sources](../missions/map-sources.md) · [Tool limits](../../tools/MAPTOOLS.md)

Selected world bounds in metres, rounded to centimetres. Recheck IDs against the label, parent and bounds after map changes with `maptools.py tree evertidesmall '#ID'`. A single coordinate is an origin only. Prop means an explicit prop or dynamic ancestor. Group extents include children. A cutout removes material. Neither contact nor body independence follows from bounding boxes.

The diagrams plot the proposed inspection rectangles to scale. Overlap may occur on different floors. Unpainted space has no implied clearance. Check adjacent objects with `box` at the listed heights and convert to layer coordinates before authoring.

## mallreopen

[Job 19 · Open before the doors do](../missions/mallreopen.md)

The car stage #486 is far across the mall. These are the actual home furnishings and electronics shops below the café. The floor holes are optional player choices. The counter is part of the combined café percentage.

![Top view of measured zones for mallreopen](mallreopen.svg)

| Node | Stock landmark or asset | Form | X | Y | Z |
|---|---|---|---|---|---|
| #486 | `car stage` | group | 70.16…78.81 | 4.9…9.4 | -47.94…-38.33 |
| #1717 | `store_beige_natural.vox` | voxbox | 26.4…31.8 | 9.7…13.7 | -40.9…-40.6 |
| #1726 | `table_wood_wall_mounted` | vox | 29.8…31.3 | 10.6…10.8 | -42…-41 |
| #1727 | `table_wood_wall_mounted` | vox | 28.3…29.8 | 10.6…10.8 | -42…-41 |
| #1728 | `table_wood_wall_mounted` | vox | 26.8…28.3 | 10.6…10.8 | -42…-41 |
| #1730 | `monitor_crt_orange` | vox · prop | 30.4…31.1 | 10.8…11.6 | -41.6…-40.9 |
| #1733 | `monitor_crt_blue` | vox · prop | 29.3…30 | 10.8…11.6 | -41.6…-40.9 |
| #1734 | `monitor_crt_pink` | vox · prop | 28.2…28.9 | 10.8…11.6 | -41.6…-40.9 |
| #1735 | `monitor_crt_yellow` | vox · prop | 27…27.7 | 10.8…11.6 | -41.6…-40.9 |
| #1742 | `tv_7_mini` | vox | 33.1…34.9 | 11.2…12.3 | -38.3…-38.1 |
| #1745 | `table_2` | vox | 27.6…29.4 | 9.7…10.5 | -44…-43.2 |
| #1746 | `table_2` | vox | 29.4…31.2 | 9.7…10.5 | -44…-43.2 |
| #1747 | `table_2` | vox | 31.2…33 | 9.7…10.5 | -44…-43.2 |
| #1748 | `table_2` | vox | 27.6…29.4 | 9.7…10.5 | -44.8…-44 |
| #1749 | `table_2` | vox | 29.4…31.2 | 9.7…10.5 | -44.8…-44 |
| #1750 | `table_2` | vox | 31.2…33 | 9.7…10.5 | -44.8…-44 |
| #1751 | `tv_7_mini` | vox | 26.4…26.6 | 11.2…12.3 | -46.4…-44.6 |
| #1754 | `monitor_crt` | vox · prop | 28.2…28.9 | 10.5…11.3 | -44.4…-43.7 |
| #1756 | `monitor_crt` | vox · prop | 31.9…32.6 | 10.5…11.3 | -44.4…-43.7 |
| #1760 | `monitor_crt` | vox · prop | 29.8…30.5 | 10.5…11.3 | -44.2…-43.5 |
| #2141 | `store_decoration_wood.vox` | voxbox | 26.7…27 | 14…18 | -42.4…-38.2 |
| #2153 | `kitchen1_set` | vox | 22.8…26.8 | 14…17 | -38.1…-34.2 |
| #2154 | `small_table` | vox · prop | 27.2…27.9 | 14…14.9 | -37.8…-37.1 |
| #2155 | `couch` | vox · prop | 28.28…31.22 | 14…15.1 | -34.35…-33.25 |
| #2156 | `couch_2` | vox · prop | 28.18…31.32 | 14…15.3 | -35.35…-34.24 |
| #2157 | `armchair` | vox · prop | 27.11…28.29 | 14…15.7 | -39.96…-38.44 |
| #2158 | `table_1` | vox · prop | 28.24…29.36 | 14…14.7 | -40.36…-39.24 |
| #2159 | `seat_cushion` | vox · prop | 27.01…28.19 | 14…14.6 | -41.59…-40.41 |
| #2160 | `armchair` | vox · prop | 28.17…29.33 | 14…15.4 | -42.4…-41.17 |
| #2161 | `tv_wall` | vox | 28…31.7 | 14.3…17.4 | -31.6…-31.3 |
| #2170 | `counter` | vox | 31.2…31.8 | 14…15.1 | -42.3…-41.4 |
| #2174 | `counter` | vox | 31.2…31.8 | 14…15.1 | -38.7…-37.8 |
| #2175 | `cashregister` | vox | 31.3…31.7 | 15.1…15.5 | -40.2…-39.6 |
| #2689 | `topcafe` | group | 26.5…40.3 | 18.3…22.9 | -54.1…-23.3 |
| #2726 | `cafe_counter` | vox | 27.2…33.8 | 18.3…20 | -49.8…-48.3 |
| #2727 | `espressomachine` | vox · prop | 27.3…28.2 | 19.5…20 | -49.3…-48.7 |
| #2728 | `cashregister` | vox · prop | 29.1…29.7 | 19.5…19.9 | -49.5…-49.1 |
| #2749 | `sofatable` | vox · prop | 31.6…32.49 | 18.3…18.9 | -45.24…-43.89 |
| #2750 | `sofa` | vox · prop | 30.05…31.25 | 18.3…19.5 | -45.82…-43.08 |
| #2751 | `armchair` | vox · prop | 32.54…33.97 | 18.3…19.5 | -46.19…-44.76 |
| #2752 | `armchair` | vox · prop | 32.53…34 | 18.3…19.5 | -44.22…-42.75 |
| #2761 | `cafetable` | vox | 31.4…32.2 | 18.3…19.4 | -40.5…-39.6 |
| #2767 | `cafetablelong` | vox | 27.1…27.9 | 18.3…19.4 | -40.7…-38 |
| #2771 | `cafetablelong` | vox | 27.1…27.9 | 18.3…19.4 | -45.4…-42.7 |
