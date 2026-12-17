# Job 3 · leeboatslot (A30 to A39)

These rows were written for the first, contract-built fishing house (straps,
winch bars, fish crates). Since 2026-12-15 job 3 targets the stock house and
no longer relies on them; A30 and A31 still hold as engine facts. The rework's
own assumption is A92 in [stock-rework.md](stock-rework.md).

| ID | Assumption | Status | Evidence | Test | Relied on by |
| --- | --- | --- | --- | --- | --- |
| A30 | A `voxbox` with `template="metal"` is material `metal`, a medium-strength material: a soft-only hole (`MakeHole(p, r, 0, 0)`, the sledge's class) removes no metal voxels but cuts wood, and a soft+medium hole (`MakeHole(p, r, r, 0)`, the torch's class) cuts metal. | Verified 2026-12-02 | run 20261202-081131: soft hole cut 0 of 10 metal, 39 wood voxels; soft+medium cut 3 metal. stock tool texts: sledge "medium damage on weak materials", blowtorch "cuts through metal, wood and plastic" | probe `A30` (`probes/leeboatslot_fittings.xml`) | leeboatslot straps and winch bars as torch fittings |
| A31 | A static voxbox whose only static contact (a timber post) is destroyed becomes a dynamic body and falls. | Verified 2026-12-02 | run 20261202-081131: post destroyed, bar dynamic, fell 1.5 m | probe `A31` (`probes/leeboatslot_fittings.xml`) | leeboatslot sledge route: breaking the heavy posts frees the straps and winch bar |
| A32 | The piece of a static metal voxbox cut free by two torch-class holes between its supports falls away (no static remnant floats in place). | Verified 2026-12-02 | run 20261202-081131: no static or dynamic remnant left between the cuts | probe `A32` (`probes/leeboatslot_fittings.xml`) | leeboatslot torch route: two cuts per strap or bar, about 8 cuts per bay within 20 fuel |
| A33 | In play, the sledge does not remove `template="metal"` voxels and the blowtorch cuts a 0.1 × 0.1 m strap in about 1 to 1.5 fuel. | Unverified | tool texts as for A30 | hand check by the lead (tools cannot be fired from a script): in leeboatslot, swing the sledge at a strap, then torch one strap end and read the fuel | leeboatslot balance (20 fuel, no refill); the job stays completable by sledge if this is wrong |
| A34a | `IsTriggerEmpty(cell, true)` counts a loose 0.6 × 0.4 × 0.4 m wood crate (`<body dynamic="true">`) as blocking, not as small debris. | **False** 2026-12-02 | run 20261202-081131: the loose crate's cell reads empty under the demolition filter (A18) | probe `A34a` (`probes/leeboatslot_fittings.xml`) | leeboatslot difficulty only: the fish crates must be carried out of the gauge |
| A34b | `IsTriggerEmpty(cell, true)` counts a loose 2 m × 0.1 × 0.1 m steel strap piece as blocking. | **False** 2026-12-02 | run 20261202-081131: the loose 2 m strap's cell reads empty under the demolition filter (A18) | probe `A34b` (`probes/leeboatslot_fittings.xml`) | leeboatslot difficulty only: freed straps and bars must be carried out |

## A280 · Casting end · Unverified

The turned casting zone sees the end planks and inland upright while allowing a stub beside the sign post. The [site survey](../missions/leeboatslot.md) and layer checks establish the bounds offline. This uses the same pile measurement as [A92](stock-rework.md).

Probe `leeboatslot_casting` compares a representative 2.2 m target with a 0 m control in matching boxes. Confirm the actual props on the stock map with `tools/run_ingame.py jobs --jobs leeboatslot`. Check for a clean job load and a red Casting end marker at dispatch. Cut the planks 0.4 m from the protected post, check all three seals and drop a plank back across the slip. Confirm handoff after clearing the obstruction.
