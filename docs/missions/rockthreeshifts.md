# 18 · Three shifts at Hollowrock

Hollowrock Island · `rockthreeshifts` · after `frustmarket` · **Built offline** · [Site evidence](../maps/hollowrockisland.md#rockthreeshifts) · [Builder rules](implementation.md)

> One crew left the awnings up, one left pallets under them and one blocked dispatch. Clear all three messes. We can still sell two marked crates if they arrive intact.

## What makes it work

Two awnings at different elevations overlook the ends of the same apron. The low one barely clears the stacked fish crates. Carry the top crates out first or gamble on finding them after demolition.

## Required +10

Bring both awnings below the headroom stripe, clear the pallet bank and the opposite stack, and empty dispatch. All five checks stay live together.

![Clearance zones](../maps/rockthreeshifts.svg)

World metres. Each row is an independent live condition. References identify stock within the strip or the landmark used to position an empty gauge. Check the survey for exclusions.

| Area | X | Z | Floor → cap Y | Condition | Stock references |
|---|---|---|---|---|---|
| A · Low awning | -42…-35.55 | 6.75…10.65 | 4.2…9.3 | height ≤ 2.6 m | #3623 |
| B · High awning | -34.85…-28.45 | 6.75…10.65 | 4.2…11.1 | height ≤ 2.6 m | #3624, #3580 |
| C · Pallet bank | -42.85…-40.75 | 7.15…13 | 4.2…6.8 | height ≤ 0.35 m | #3588, #3594, #3596, #3597, #3598 |
| D · Other end | -27.9…-25.55 | 6.6…9.8 | 4.2…6.8 | height ≤ 0.35 m | #3582, #3583, #3584 |
| E · Dispatch | -49.3…-45.45 | 17…19.4 | 4.2…6.8 | height ≤ 0.35 m | #3601, #3608 |

The built-in red container prefab adds work the original survey missed. Its body measures 2.4 × 2.6 × 6 m. The four lower containers reach the stripe and #3580 sits on top, starting at Y 6.8. Move it or cut back the part inside the gauge. The low bank stops short of the west container #3581. The east stack clears the raised courses #4564–4565. Both awning checks start 5 cm inside their rear edges to avoid counting the quay backing.

## Bonus +4 · Cold chain

Park fish crate #3598 and medium crate #3584 intact on separate 3 × 3 m squares beside dispatch. The blue square for fish centres on (−49.5, 14.9) in X/Z. The yellow square for the east stack centres on (−46, 14.9). Each crate needs all eight corners inside for two seconds at rest and at least 95% of its core. Both must remain there together.

## Dispatch and pacing

Minimum **111 points**, default shared kit. Shared refill of **20 fuel + 6 wires**.

**Arrival and supplies** · The crew, cabinet and abort post stand east of the squares between dispatch and the bank. The stock survey at X −51.1…−41.5, Z 13.3…16.5 found only the ambient trigger. The `fishisland.png` heightmap stays at red 111 throughout this rectangle, consistent with Y 4.2. Verify safe footing and access after collapse.

Use dispatch first to create carrying room. Move the crates before the awnings, then sweep the ends. Split the two ends, the high span and dispatch. Neither awning clears dispatch by itself.

First-success estimate in minutes (solo / four) **25–33 / 14–19**. Time required work separately from bonus attempts.

## In-game checks

Sheds #763 and #1703 are on opposite sides of the island. The three shifts left work at one dock. The two awning models are static. There is no staged winch, bollard count or ordered inspection.

**Probe and playtest** · Run [A230 and A231](../assumptions/job-rockthreeshifts.md). Check apron elevations, actual backing behind both awnings, crate mass and a solo path to both squares. Test one delivered crate rolling out as the other arrives. If only one can be hauled solo, keep only that delivery for the bonus.

Use the [shared acceptance checks](implementation.md). Bonus loss leaves the required award available. Record any substitution in this brief and update the inbox before shipping.
