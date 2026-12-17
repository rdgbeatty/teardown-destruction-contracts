# Job 19 · Open before the doors do

The [mall survey](../maps/evertidesmall.md#mallreopen) is in world coordinates. The layer uses the opposite X and Z signs under the mall’s root rotation ([A55](job-mallaisle.md)). All four checks remain **Unverified** in Teardown.

| ID | Assumption | Evidence and game check |
|---|---|---|
| A240 | Both intermediate slabs can be breached with the earned kit. | Probe `mallreopen_slabs` uses the installed marble #2682 and striped floor #2620 with parquet #2630. Test a soft/medium hole through each 0.3 m sample. Log the initial and remaining tops. In the actual job try the same route with bombs. Record tool cost, carpet and support remnants. Floor holes are optional. |
| A241 | Debris from the café can reblock a previously clear window row. | The same probe drops a 0.6 m cube through the cuts onto a gauge the size of the window row. A retained bottom floor and unobstructed drop are controls. Repeat at world X 29, Z −41.5 on the stock map. Recheck the HUD after the pile settles and again after removal. |
| A242 | The original stairs and shop entrances connect all three work areas on foot. | Launch `jobs --jobs mallreopen`. From the middle concourse try entrance #2145, then the stairs at #3420 in both directions. Check the supply cabinet and co-op locker before and after collapse. Complete once without opening the slabs. Verify both percentage baselines are positive, each on its own floor. |
| A243 | All three TV shapes load and hold their poses through a careful clearance. | The imported XML keeps #1742’s joint. Source voxel counts are 396 apiece for the small TVs and 1,745 for #2161. Confirm 3/3 on dispatch, check the rear wall #1717 beside the window row and try a finish with a TV broken. The latter should pay 11. |
