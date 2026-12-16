# muratoribeach · site survey

Offline, 2026-12-16 · installed official `muratoribeach/main.xml` · [Map sources](../missions/map-sources.md) · [Tool limits](../../tools/MAPTOOLS.md)

Selected world bounds in metres, rounded to centimetres. Recheck IDs against the label, parent and bounds after map changes with `maptools.py tree muratoribeach '#ID'`. A single coordinate is an origin only. Prop means an explicit prop or dynamic ancestor. Group extents include children. A cutout removes material. Neither contact nor body independence follows from bounding boxes.

The diagrams plot the proposed inspection rectangles to scale. Overlap may occur on different floors. Unpainted space has no implied clearance. Check adjacent objects with `box` at the listed heights and convert to layer coordinates before authoring.

## beachbar

[Job 12 · Last orders](../missions/beachbar.md)

#674 is one rotated bar model. Separate counter runs would invent detail. The world-aligned stripe deliberately leaves a fringe near palms #86–87. The lanterns hang on the work itself. No continuous jetty or lantern seals.

![Top view of measured zones for beachbar](beachbar.svg)

| Node | Stock landmark or asset | Form | X | Y | Z |
|---|---|---|---|---|---|
| #86 | `trunk-medium-6` | vox | -58.5…-55.5 | 4.1…17 | 46.8…49.4 |
| #87 | `trunk-medium-6` | vox | -58.1…-55.4 | 3.7…16.6 | 46.7…49 |
| #667 | `roof` | group | -58.06…-48.15 | 9…10.5 | 39.74…47.21 |
| #668 | `roof_side_low` | vox | -54.58…-51.11 | 9…10.5 | 43.22…46.69 |
| #669 | `roof_corner_low` | vox | -52.15…-48.68 | 9…10.5 | 39.74…43.22 |
| #670 | `roof_corner_low` | vox | -57.54…-54.06 | 9…10.5 | 43.74…47.21 |
| #671 | `roof_corner_low` | vox | -58.06…-54.58 | 9…10.5 | 40.78…44.26 |
| #672 | `roof_corner_low` | vox | -51.63…-48.15 | 9…10.5 | 42.7…46.17 |
| #673 | `roof_side_low` | vox | -55.11…-51.63 | 9…10.5 | 40.26…43.74 |
| #674 | `bar` | vox | -56.46…-49.78 | 4.8…9.7 | 41.27…45.59 |
| #675 | `stand` | vox | -53.05…-50.64 | 4.6…5.1 | 40.51…41.7 |
| #678 | `scurvy_tom_tiny` | vox | -55.34…-54.04 | 5.05…7.25 | 41.82…42.14 |
| #679 | `scurvy_tom_small` | vox · prop | -53.7…-51.22 | 7.6…9.4 | 41.42…41.95 |
| #682 | `scurvy_tom` | vox | -55.66…-53.18 | 5…9.3 | 44.71…45.24 |
| #683 | `bluetide sign` | voxbox · prop | -56.58…-55.85 | 6.35…7.94 | 42.22…45.8 |
| #687 | `sign_stand_big` | vox | -53.09…-49.95 | 4.8…8.3 | 44.46…45.49 |
| #704 | `lantern` | voxbox · prop | -54.56…-54.21 | 7.8…8.5 | 42.11…42.46 |
| #707 | `lantern` | voxbox · prop | -51.01…-50.67 | 7.8…8.5 | 41.48…41.83 |
| #710 | `lantern` | voxbox · prop | -55.74…-55.39 | 7.8…8.5 | 42.32…42.66 |
| #717 | `bluepop_can` | vox · prop | -52.74…-52.47 | 5.9…6.3 | 38.08…38.34 |
| #722 | `bluepop_freezer` | vox · prop | -55.49…-54.31 | 4.8…5.8 | 42.55…43.8 |
| #737 | `chair_plastic` | vox · prop | -54.16…-53.34 | 4.8…6 | 37.4…38.22 |
| #738 | `chair_plastic` | vox · prop | -52…-51.4 | 4.8…6 | 38.03…38.63 |
| #739 | `rumbarrel_open` | vox · prop | -53.45…-52.06 | 4.7…6 | 37.56…38.95 |
| #740 | `rumbarrel_open` | vox · prop | -57.02…-55.6 | 4.7…6 | 41.09…42.51 |
