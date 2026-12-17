# 13 · Down one floor

Lee Chemicals · `leeoffice` · after `beachbar` · **Built offline** · [Site evidence](../maps/leechemicals.md#leeoffice) · [Builder rules](implementation.md)

> Take the long wall off the platform office and empty the lab. Clear the tank shelves underneath. Keep both green walls for the next tenant if you can.

## What makes it work

The shelves upstairs sit over the tank racks. The slab is a useful workbench until somebody opens a hole. The old office can become a chute, but anything that goes through lands in the lower inspection.

## Required +8

Lower the long wall and its liner. Strip the occupied office interior. Empty the rectangle around both lower tank shelves and put out fires in that lower rectangle.

![Original survey before the lower inset](../maps/leeoffice.svg)

World metres. Each row is an independent live condition. References identify stock within the strip or the landmark used to position an empty gauge. Check the survey for exclusions.

| Area | X | Z | Floor → cap Y | Condition | Stock references |
|---|---|---|---|---|---|
| A · Long wall | 59.3…59.85 | -2.5…10.3 | 6.1…9 | height ≤ 0.55 m | #1624, #1628 |
| B · Fit-out | 59.85…63.85 | -2.4…9.5 | 6.1…8.65 | footprint 90% above 0.35 m (768 cells) | #1629, #1630, #1631, #1634, #1635, #1648 |
| C · Understorey | 59.9…63.75 | 1…6.3 | 2…5.3 | height ≤ 0.45 m | #1608, #1609, #1617, #1618, #1619, #1620 |

The lower rectangle ends 0.30 m earlier than the original survey diagram. The factory wall reaches X 63.9 and its warning sign #1425 reaches 63.8. All four tanks and both shelves still cross the marked area. The [assumption notes](../assumptions/job-leeoffice.md) cover the liner and seals.

**Fire** · The lower fire box uses the Understorey bounds. Require zero at handoff. No scripted ignition.

## Bonus +4 · Green return

Keep both green walls #1558–1559 fixed (seal 2/2).

## Dispatch and pacing

Minimum **65 points**, default shared kit. Shared refill of **20 fuel + 4 wires**.

**Arrival, cabinet and handoff** · At the foot of stair #1652 on retained factory floor. Verify safe footing and access after collapse.

Clear the lower shelves before making a drop, pull the wall away from the return, then check below again. Split lower shelves, upper fittings, long wall and debris collection. Dropping the office contents rarely empties the lower floor.

First-success estimate in minutes (solo / four) **22–28 / 12–15**. Time required work separately from bonus attempts.

## First game checks

The short wall, stair and ceiling remain outside scope. There is no second stair partition or invented stores route. Inspect the office lights above the ceiling cut.

**Probe and playtest** · Run the `leeoffice_liner` probe for A180–A181. Check the liner material, merged wall shapes and ceiling clearance. Try both an intact slab and a hole. A tank or plank on the lower shelf line must block handoff. If the green walls merge, protect the single resolved wall shape only after a tag probe.

Use the [shared acceptance checks](implementation.md). Bonus loss leaves the required award available. Record any substitution in this brief and update the inbox before shipping.
