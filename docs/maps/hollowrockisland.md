# hollowrockisland · site survey

Offline, 2026-12-16 · installed official `hollowrockisland/main.xml` · [Map sources](../missions/map-sources.md) · [Tool limits](../../tools/MAPTOOLS.md)

Selected world bounds in metres, rounded to centimetres. Recheck IDs against the label, parent and bounds after map changes with `maptools.py tree hollowrockisland '#ID'`. A single coordinate is an origin only. Prop means an explicit prop or dynamic ancestor. Group extents include children. A cutout removes material. Neither contact nor body independence follows from bounding boxes.

The diagrams plot the proposed inspection rectangles to scale. Overlap may occur on different floors. Unpainted space has no implied clearance. Check adjacent objects with `box` at the listed heights and convert to layer coordinates before authoring.

## rockthreeshifts

[Job 18 · Three shifts at Hollowrock](../missions/rockthreeshifts.md)

Sheds #763 and #1703 are on opposite sides of the island. The three shifts left work at one dock. The two awning models are static. There is no staged winch, bollard count or ordered inspection.

![Top view of measured zones for rockthreeshifts](rockthreeshifts.svg)

| Node | Stock landmark or asset | Form | X | Y | Z |
|---|---|---|---|---|---|
| #763 | `Shed 2` | group | 35.8…50.1 | 6.6…10.3 | 59.3…64.6 |
| #1703 | `Shed 1` | group | -30.63…-21.5 | 5.6…8.1 | -60.6…-55.6 |
| #3576 | `group` | group | -27.67…-25.53 | 4.2…6.6 | 6.6…9.62 |
| #3582 | `medium` | vox · prop | -27.53…-26.07 | 4.4…5.4 | 8.26…9.54 |
| #3583 | `medium` | vox · prop | -27.38…-25.82 | 4.4…5.4 | 6.71…8.09 |
| #3584 | `medium` | vox · prop | -27.3…-26.1 | 5.6…6.6 | 7.7…9.1 |
| #3586 | `medium` | vox · prop | -27.67…-25.53 | 4.2…4.4 | 6.6…8.2 |
| #3588 | `medium` | vox · prop | -42.58…-40.42 | 5.4…5.6 | 11.18…12.82 |
| #3594 | `medium` | vox · prop | -42.56…-40.44 | 4.4…4.6 | 11.22…12.78 |
| #3595 | `medium` | vox · prop | -42.65…-40.55 | 4.2…4.4 | 9.13…10.67 |
| #3596 | `crate_medium_fish_bluepop` | vox · prop | -42.42…-40.98 | 4.4…5.4 | 9.28…10.53 |
| #3597 | `crate_medium_fish_bluepop` | vox · prop | -42.42…-40.98 | 4.4…5.4 | 7.57…8.82 |
| #3598 | `crate_medium_fish_bluepop` | vox · prop | -42.43…-40.97 | 5.4…6.4 | 7.37…8.64 |
| #3599 | `medium` | vox · prop | -42.75…-40.65 | 4.2…4.4 | 7.33…8.87 |
| #3600 | `medium` | vox · prop | -47.02…-45.58 | 4.2…4.4 | 17.19…19.21 |
| #3601 | `crate_medium_fish_bluepop` | vox · prop | -46.91…-45.69 | 4.4…5.4 | 17.39…18.81 |
| #3602 | `medium` | vox · prop | -49.13…-47.67 | 4.2…4.4 | 17.18…19.22 |
| #3608 | `medium` | vox · prop | -49.13…-47.67 | 5.4…5.6 | 17.18…19.22 |
| #3623 | `wooden_wall_stand` | vox | -41.8…-35.7 | 7.1…9.1 | 6.7…10.5 |
| #3624 | `wooden_wall_stand` | vox | -34.7…-28.6 | 8.8…10.8 | 6.7…10.5 |
