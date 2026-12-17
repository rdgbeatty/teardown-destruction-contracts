# Job 5 · mallaisle and the deliver kind (A50 to A59)

The deliver-kind rows still hold. A54 was written for the first layer's
shelf-run dogleg; since 2026-12-15 job 5 targets the stock rack and room
(A94 in [stock-rework.md](stock-rework.md)), and the cart's route is the new
2 m cart route.

| ID | Assumption | Status | Evidence | Test | Relied on by |
| --- | --- | --- | --- | --- | --- |
| A50 | A dynamic body's frame is its `<body>` element: (a) `GetBodyTransform` at init returns the authored pos; (b) a child voxbox's `GetShapeLocalTransform` pos is its authored pos; (c) after the body tumbles, `TransformToParentPoint(GetBodyTransform(b), p)` maps a body-local point onto the matching shape's world position, and `QuatRotateVec(rot, up)` agrees with it. | Verified 2026-12-02 | run 20261202-081131: probes A50a, A50b, A50c | probe `A50a`/`A50b`/`A50c` (`probes/deliver_cart.xml`) | `deliver` extremities and tilt; mallaisle cart points |
| A51 | `GetBodyVelocity` / `GetBodyAngularVelocity` read a falling body as moving (above 0.5 m/s) and a settled body as at rest (at most 0.1 m/s and 0.2 rad/s) within about 4 s of a 1.2 m drop. | Partly false | run 20261202-081131: A51b passed (settled 0.000 m/s); A51a failed: a falling body read 0.00 m/s at 0.31 s | probe `A51a`/`A51b` (`probes/deliver_cart.xml`) | `deliver` rest check and dwell timer |
| A52 | `FindBodies(tag)` finds a `<body dynamic="true">` by its tag, `FindShapes(tag)` finds a tagged voxbox in it, `GetShapeBody(shape)` returns that body, and `IsBodyDynamic` is true. | Verified 2026-12-02 | run 20261202-081131 | probe `A52` (`probes/deliver_cart.xml`) | `deliver` load (one named item, its core seal) |
| A53 | `MakeHole` in a dynamic body's tagged shape lowers `GetShapeVoxelCount`; the shape keeps a valid handle and its body. | Verified 2026-12-02 | run 20261202-081131: 44 of 60 voxels left, handle and body kept | probe `A53` (`probes/deliver_cart.xml`) | `deliver` intact check (95% of core voxels, still on the item) |
| A54 | One player on foot can carry or push the stock cart (wood deck, metal handle, about 90 voxels) through the 2 m dogleg into the end bay. | Unverified (hand check) | run 20261202-081131: stock cart mass 66.0 kg, deck 60 voxels | hand check in the mallaisle playthrough; the `deliver_cart` probe logs `A54 info: stock cart mass` | mallaisle bonus |
| A55 | A layer `<instance>` directly under a `<scene rot="0 180 0">` lands in the same frame as the scene's other direct children (The Evertides Mall's root has that rotation), and its box triggers stay axis-aligned. | Verified 2026-12-02 | run 20261202-081131: layer location and trigger size match the direct children | probe `A55` (`probes/mallaisle_rootrot.xml`); it also logs whether the root rotation applies at all | every coordinate in `mallaisle-site.xml` and the arrival spawn |

## Receiving pocket · A300

| ID | Assumption | Status | Evidence | Test | Relied on by |
| --- | --- | --- | --- | --- | --- |
| A300 | The east tank and pallet stack block the receiving pocket, while the walls and a pair of flat pallets leave it passable. | Unverified | Rechecked A94 offline. The layer survey intersects #730, #653–656 and the end of #728. Two flat pallets reach 6.6 m, below the 6.65 m threshold. The floor ends at 6.2 m and the roof starts at 9.7 m. | Use the actual stock scene as the probe with `run_ingame.py jobs --jobs mallaisle`. Move the truck and upper pallets, leave the tank, then push it into the first lane cell. Check that the pocket clears while the lane blocks. Verify handoff after moving the tank off both. | Job 5 third required condition |
