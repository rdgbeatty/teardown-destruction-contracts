# 12 · Last orders

Muratori Beach · `beachbar` · after `quilezbypass` · **Built offline** · [Site evidence](../maps/muratoribeach.md#beachbar) · [Builder rules](implementation.md)

> Close the tiki bar for good. Pull the roof down, strip the bar and clear the chairs from the apron. Save the little Scurvy Tom sign for our new place.

## What makes it work

The hanging sign sits between the customer side and the roof. Get it free while the counter is still a step up, or sort through a fallen roof for it later. The apron doubles as the easiest place to land debris.

## Required +8

Clear the crown above the high stripe, strip the bar body and fittings, then leave the whole customer apron open. Standing objects and piles can block any section at handoff.

![Clearance zones](../maps/beachbar.svg)

World metres. Each row is an independent live condition. References identify stock within the strip or the landmark used to position an empty gauge. Check the survey for exclusions.

| Area | X | Z | Floor → cap Y | Condition | Stock references |
|---|---|---|---|---|---|
| A · Crown | -58.2…-48.1 | 39.6…46.55 | 4.8…10.8 | height ≤ 3 m | #668, #669, #670, #671, #672, #673 |
| B · Bar | -56.75…-49.65 | 41.2…45.9 | 4.8…7.8 | footprint 90% above 0.45 m (499 cells) | #674, #678, #682, #683, #687, #722 |
| C · Counter apron | -56.65…-51.15 | 37.6…41.2 | 4.8…7.8 | lane 5.5 × 3 m, rubble 0.35 m | #717, #737, #738, #739, #740 |

The imported heightmap rises from red channel 47 on the level beach to 53 in the proposed apron corner and 58 behind the eastern counter. The apron shifts west and starts 0.2 m closer to the chairs. All five targets still intersect its three cells. Each cell starts at Y 4.95. The low step #675 also reaches the last cell and may need cutting. The bar grid stops short of the bank east of X −52.5. Both parts share a single 90% baseline.

## Bonus +3 · Last orders

Recover #679 intact to the yellow 4 × 3 m collection pad at X −48…−44, Z 38.4…41.4. Leave all four sign corners inside for two seconds at rest. Only the small hanging face counts, distinct from #678 and #682.

## Dispatch and pacing

Minimum **57 points**, default shared kit. Shared refill of **15 fuel + 3 bombs**.

**Arrival and supplies** · The four spawns, cabinet and abort post stand on the path east of the bar, just outside the pad. Verify safe footing and access after collapse.

Free the sign and move it out, work the roof away from the apron, then clear the core. Split sign, two roof flanks and furniture. The counter body and loose chairs survive a roof-only shortcut.

First-success estimate in minutes (solo / four) **21–27 / 11–15**. Time required work separately from bonus attempts.

## In-game checks

#674 is one rotated bar model. Separate counter runs would invent detail. The world-aligned stripe deliberately leaves a fringe near palms #86–87. The sign has two child joints. The lanterns hang on the work itself. No continuous jetty or lantern seals.

**Probe and playtest** · Run [A170 and A171](../assumptions/job-beachbar.md) with the imported sign. Check the floor and shoreline against the apron, sign joints, release and carrying distance. Drop the sign just outside the pad. If joint-preserving body tagging fails, substitute the loose freezer #722 and resize the pad.

Use the [shared acceptance checks](implementation.md). Bonus loss leaves the required award available. Record any substitution in this brief and update the inbox before shipping.
