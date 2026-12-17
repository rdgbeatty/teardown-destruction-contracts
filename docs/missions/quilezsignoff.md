# 20 · The night shift

Quilez Security · `quilezsignoff` · after `mallreopen` · **Built offline** · [Site evidence](../maps/quilezsecurity.md#quilezsignoff) · [Builder rules](implementation.md)

> Hand back the Quilez warehouse. Strip the office under the racks, drop the high stock, clear receiving and empty the side stack. Save our first consignment for the full premium.

## What makes it work

The office is tucked under the rack line. The loaded shelf beside it carries a high container and barrels. Removing the shelf quickly may turn a tidy lower stock row into the hardest cleanup of the career.

## Required +12

Lower the office core under the steelwork. Clear the overhead rack span and strip the occupied stock below. Empty the receiving row and side stack. Leave no fire in the central work area.

![Proposed clearance zones](../maps/quilezsignoff.svg)

World metres. Each row is an independent live condition. References identify stock within the strip or the landmark used to position an empty gauge. Check the survey for exclusions.

| Area | X | Z | Floor → cap Y | Condition | Stock references |
|---|---|---|---|---|---|
| A · Office | 43.85…50.6 | 32.65…38.25 | 9.8…13.75 | height ≤ 0.6 m | #2689, #2690, #2708, #2728, #2735, #2753 |
| B · High stock | 53.35…62 | 33.35…37.5 | 9.8…19.15 | height ≤ 3 m | #2125, #2950, #2944 |
| C · Lower stock | 53.25…62 | 32.45…38.1 | 9.8…12.8 | footprint 85% above 0.4 m (805 cells) | #2154, #2157, #2232 |
| D · Receiving | 46.15…62 | 21.05…24.4 | 9.8…13.7 | footprint 90% above 0.4 m (819 cells) | #2142, #2144, #2234, #2253 |
| E · Side stack | 58…62.6 | 25.7…30.3 | 9.8…13.4 | height ≤ 0.4 m | #2371, #2372, #2373 |

**Fire** · X 43.7–62.1, Z 32.4–38.4, Y 9.8–19.15. Require zero at handoff. No scripted ignition.

## Bonus +6 · First consignment

Deliver container #2144 intact to a painted 4 × 4 m square inside the entrance, clear of receiving. One final check covers the whole warehouse.

## Dispatch and pacing

Minimum **132 points**, default shared kit. Shared refill of **25 fuel + 6 wires + 4 bombs**.

**Proposed arrival, cabinet and handoff** · Inside the entrance against the opposite jamb from the delivery pad. Verify safe footing and access after collapse.

Move the consignment before touching receiving. Empty the lower rack or use it to catch the high load. Work the office last if dumping towards it. Split office, rack, receiving and side stack. A single rack fall leaves two independent rows.

First-success estimate in minutes (solo / four) **32–40 / 18–24**. Time required work separately from bonus attempts.

## Before implementation

The production floor and warehouse are at different heights. This finale stays in #2121. Preserve the central pillar exclusion. No forklift carry detector, phase locks or stamp die.

**Probe and playtest** · Reserve A250–A259. Check rack material, actual high stock, roof beam and entrance access. Test a container left over the stripe, a late fire and a last-second spill into receiving. If the consignment cannot move solo, use crate #2253 on pallet #2252 in group #2251 after testing its mass.

Use the [shared acceptance checks](implementation.md). Bonus loss leaves the required award available. Record any substitution in this brief and update the inbox before shipping.

## Offline build

The [site layer](../../quilezsignoff-site.xml) negates world X and Z for the scene's 180° yaw. Both grids use 0.25 m cells and count only occupied columns. The receiving row generates 63 × 13 cells by the centre rule. The high gauge ends below the roof and shares its 12.8 m threshold with the lower grid cap. The office gauge stops short of the east wall #2753. It measures the core, leaving that wall and the pillar outside.

The entrance opening #2669 spans X 36.8–44.8. The square occupies X 39.8–43.8 and Z 20.3–24.3. The nearest stock pallet #2354 starts at X 44.05. The crew arrives on the other side at X 37.5–38.5. The unique 82° pallet group distinguishes the consignment from three other matching containers. Check [A250–A254](../assumptions/job-quilezsignoff.md) before accepting the route.
