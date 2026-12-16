# villagordon · site survey

Offline, 2026-12-16 · installed official `villagordon/main.xml` · [Map sources](../missions/map-sources.md) · [Tool limits](../../tools/MAPTOOLS.md)

Selected world bounds in metres, rounded to centimetres. Recheck IDs against the label, parent and bounds after map changes with `maptools.py tree villagordon '#ID'`. A single coordinate is an origin only. Prop means an explicit prop or dynamic ancestor. Group extents include children. A cutout removes material. Neither contact nor body independence follows from bounding boxes.

The diagrams plot the proposed inspection rectangles to scale. Overlap may occur on different floors. Unpainted space has no implied clearance. Check adjacent objects with `box` at the listed heights and convert to layer coordinates before authoring.

## villapitlane

[Job 14 · The last lap](../missions/villapitlane.md)

Use authored 5 × 3 m gate footprints centered at (56,130), (64,120), (64,129) in X/Z, spanning Y 2.3–5.3. Test a loop from the west pad through the throat and back to the east pad. Park inside the pad with a 0.5 m inset. The circuit checks order, not direction. No three fictional partitions or trophy seals.

![Top view of measured zones for villapitlane](villapitlane.svg)

| Node | Stock landmark or asset | Form | X | Y | Z |
|---|---|---|---|---|---|
| #3770 | `racingcar_red` | instance | 48.6 | 2.4 | 137.2 |
| #3771 | `racingcar_red` | instance | 64.6 | 2.4 | 137.2 |
| #5081 | `large_black` | vox · prop | 59.4…68.2 | 2.4…6.3 | 116.7…116.8 |
| #5092 | `cement_light.vox` | voxbox | 74.9…75.3 | 2.3…9.7 | 114.9…126.7 |
| #5097 | `cement_light.vox` | voxbox | 53.3…53.7 | 2.3…9.7 | 114.9…126.7 |
| #5100 | `counter-top_brush` | voxbox | 53.8…54.5 | 3.5…3.6 | 118.4…125.9 |
| #5103 | `hardwood_dark.vox` | voxbox | 53.8…74.8 | 2.2…2.3 | 117…126.7 |
| #5104 | `counter-top_brush` | voxbox | 58.9…69.1 | 2.3…2.4 | 132.6…141.9 |
| #5105 | `counter-top_brush` | voxbox | 43…53.2 | 2.3…2.4 | 132.6…141.9 |
| #5121 | `counter-top_brush` | voxbox | 53.8…54.5 | 4.9…5 | 118.4…125.9 |
| #5122 | `counter-top_brush` | voxbox | 53.8…54.5 | 6.3…6.4 | 118.4…125.9 |
| #5123 | `counter-top_brush` | voxbox | 53.8…54.5 | 7.7…7.8 | 118.4…125.9 |
| #5124 | `counter-top_brush` | voxbox | 74.1…74.8 | 7.7…7.8 | 118.4…125.9 |
| #5125 | `counter-top_brush` | voxbox | 74.1…74.8 | 6.3…6.4 | 118.4…125.9 |
| #5126 | `counter-top_brush` | voxbox | 74.1…74.8 | 4.9…5 | 118.4…125.9 |
| #5127 | `counter-top_brush` | voxbox | 74.1…74.8 | 3.5…3.6 | 118.4…125.9 |
| #5152 | `gearbox` | vox · prop | 53.98…54.36 | 3.6…4.1 | 119.84…120.23 |
| #5154 | `helmet_silver` | vox · prop | 74.22…74.68 | 3.6…4.3 | 118.97…119.43 |
