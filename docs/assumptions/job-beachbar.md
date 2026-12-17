# Job 12 · Last orders

Run the `beachbar_sign` probe with Muratori Beach imported. The runner stages the original sign asset. The beam in this isolated test checks attachment, not the exact roof geometry or player cuts.

| ID | Assumption | Status | Evidence | Test | Relied on by |
| --- | --- | --- | --- | --- | --- |
| A170 | The small sign stays suspended by both joints when its prop is wrapped in one dynamic body. | Unverified | The generated scene retains the original transform and both joint offsets. The stock face has 346 voxels. | Probe A170 logs the joint count, mass and body height after 0.6 s. Confirm the same sign hangs over the actual counter. | Bonus initialization |
| A171 | Releasing the joints leaves a usable cargo body and core. | Unverified | The local face spans 2.5 × 1.8 × 0.1 m. At least 329 voxels must survive. | Probe A171 deletes both joints and checks for a drop with the same body and core. In the job, cut the supports with the entry kit and carry the sign to the pad. | Bonus delivery |

In the job scene, check the apron after moving both chairs, barrels, can and step. Look for sand blocking the first strip or a permanent obstruction in the rear grid. Confirm 499 columns in the footprint log, a nonzero baseline and clear handoff after a roof drop and cleanup. Check pad tape, solo carrying distance, spawn, cabinet access and timings as described in the [brief](../missions/beachbar.md).
