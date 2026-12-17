# Job 18 · Three shifts at Hollowrock

Run the `rockthreeshifts_cargo` probe after importing Hollowrock Island. The runner stages the original fish crate, and the second crate uses the built-in medium asset. Both drop 0.2 m onto concrete. The probe logs the mass for the solo hauling test.

| ID | Assumption | Status | Evidence | Test | Relied on by |
| --- | --- | --- | --- | --- | --- |
| A230 | The wrapped BlueTide fish crate is a single dynamic body with one tagged core that settles at the expected floor. | Unverified | #3598 has 944 voxels in a 1.4 × 1 × 1.2 m model offset 0.1 m along X. | Probe A230 checks the core, mass, position and speed. Carry it from the pallet bank to the blue square. | Cold chain fish delivery |
| A231 | The wrapped medium crate settles with a single core on the original body. | Unverified | #3584 has 824 voxels in a centred 1.4 × 1 × 1.2 m model. | Probe A231 checks the core, mass, position and speed. Haul it from the east end to the yellow square. | Cold chain medium delivery |

Check the [actual dock](../missions/rockthreeshifts.md) at minimum rank. Look for an initial container shift, the top container settling into the awning, the quay wall entering either gauge or a lower container reblocking a stripe. Log both crate masses and hauling times, the benefit of wire and whether each delivery is possible solo. Try placing one crate just over a line while the other settles. Verify that losing either cargo still allows a 10-point handoff.
