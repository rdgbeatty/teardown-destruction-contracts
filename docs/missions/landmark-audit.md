> Historical reconnaissance. Jobs 9–20 have new offline designs and several changed sites. Use the [current catalog and surveys](../MISSION_CATALOG.md) for targets.

## Landmark audit, jobs 7 to 20 (2026-12-05)

What each brief's official landmark is made of, from
`tools/maptools.py audit <map> '<landmark>'` (offline, from the map XML and
.vox files). **Static** voxels are scenery the current conditions measure.
**Prop** voxels are dynamic bodies: since 2026-12-06 the conditions measure
them as they stand (pile height, `scripts/measure.lua`; the demolition filter
alone ignored light ones, A70 to A72 in
[stock-structures.md](../assumptions/stock-structures.md)). **Square** means
the landmark's frame is turned by a multiple of 90 degrees; turned frames are
handled too (A75 to A77, and the offline tools since 2026-12-06). Shares include shared floors and pads,
so read the prop list as well (`audit` prints the largest props).

| Job | Landmark | Square | Static share | Largest props |
| --- | --- | --- | --- | --- |
| 7 marinaboatdoor | `Boathouse` | yes | 36% | engine blocks and the jointed boat hanging structure |
| 8 rockfishline | `fish_sorting` | yes | 87% | the four discharge-chute sections (jointed props; the feed, riser and roof run are static) and the loading-bay awning planks (jointed; corrected 2026-12-16, this read "boardwalk planks"; the harbour boardwalk is the separate `harbor` group); `fishes_conveyor` is the fish on them |
| 9 fruststage | `stage` | yes | 70% | the jointed lighting truss |
| 10 islatents | `manufactering tent` / `chemical tent` | yes | 95% / 76% | tent fittings (jointed) |
| 11 quilezbypass | `main_conveyor` / `machine_press` | yes | 100% / 100% | none |
| 12 beachbar | `tiki bar` | **no (100°)** | 73% | buoys and fittings; the group's bounds also reach far-off buoys |
| 13 leeoffice | `Platform Office` | yes | 97% | a fan blade |
| 14 villapitlane | `Racing garage` | yes | 100% | none worth naming |
| 15 cullhalfhouse | `Under construction` | yes | 27% | the timber framework walls (the house frame is props) |
| 16 islaslipway | `boat workshop` | yes | 42% | the jointed shack panels |
| 17 frustmarket | `Square` | yes | 100% | none worth naming |
| 18 rockthreeshifts | `Shed 1` / `Shed 2` / `loadingdock` | yes | 40% / 25% / 21% | awnings (jointed), crates and pallets |
| 19 mallreopen | `car stage` / `topcafe` | yes | 100% / 82% | café furniture |
| 20 quilezsignoff | `bd_safe_factory` / `bd_warehouse` | yes | 92% / 93% | machinery and shelving |

Jobs 2 to 6, for comparison: Lee's `fishing house` is 73% static but turned
-102°, which is why job 3 rebuilt it. Cullington's bus shelter is all props
(the 88% static is its concrete pad), which is why job 6 rebuilt it. Since
2026-12-15 job 6 targets the stock shelter and the stock Beige house garage
(100% static voxscripts) instead.

**Reading.** Jobs 11, 13, 14, 17, 19 and 20 could target the official
structure under the old filter. Jobs 7, 8, 9, 15, 16 and 18 needed standing
props to be measured, and job 12 needed turned triggers: both are handled
since 2026-12-06 (pile height; turned frames), not yet played in game. Job 10 is mostly static, but its brief targets the tent structures, so
check which parts the tents' frames are.
