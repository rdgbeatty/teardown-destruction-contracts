# 19 · Open before the doors do

The Evertides Mall · `mallreopen` · after `rockthreeshifts` · **Built offline** · [Site evidence](../maps/evertidesmall.md#mallreopen) · [Builder rules](implementation.md)

> Three tenants are moving out on the same day. Strip the café, the showroom and the computer displays below. Leave the TV wall and both little screens for the next tenants.

## What makes it work

The shops stack over each other. A hole in the café can feed the showroom. Another hole can bury the computer island. The crew can use that vertical shortcut if they leave the bottom floor until last.

## Required +11

Strip the café counter and seating together, clear the showroom furniture and sales counter, and lower both electronic display runs. Every floor is checked separately.

![Clearance zones](../maps/mallreopen.svg)

World metres. Each row is an independent live condition. References identify stock within the strip or the landmark used to position an empty gauge. Check the survey for exclusions.

| Area | X | Z | Floor → cap Y | Condition | Stock references |
|---|---|---|---|---|---|
| A · Café | 26.95…34.25 | -50…-37.85 | 18.3…20.5 | footprint 90% above 0.35 m (1,421 cells) | #2726, #2749, #2750, #2751, #2752, #2761, #2767, #2771, #2727, #2728 |
| B · Show flat | 27.1…31.9 | -42.3…-33 | 14…17.35 | footprint 85% above 0.4 m (703 cells) | #2154, #2155, #2156, #2157, #2158, #2160, #2170, #2174, #2159, #2175 |
| C · Computer island | 27.45…33.15 | -45…-43 | 9.7…12 | height ≤ 0.3 m | #1745, #1746, #1747, #1748, #1749, #1750, #1754, #1756, #1760 |
| D · Window display | 26.7…31.45 | -42.15…-40.95 | 9.7…12 | height ≤ 0.3 m | #1726, #1727, #1728, #1730, #1733, #1734, #1735 |

## Bonus +4 · Keep broadcasting

Retain the showroom TV wall #2161 and both electronics screens #1742 and #1751 in place (seal 3/3).

## Dispatch and pacing

Minimum **121 points**, default shared kit. Shared refill of **20 fuel + 6 bombs**.

**Arrival and supplies** · Start outside showroom entrance #2145 on the middle concourse at X 35–36, Z −34.6…−33.6, Y 14. The blue crew locker and red refill cabinet stand on opposite sides of the arrivals at X 35, Z −32.1 and −36.3. The abort post is beside the cabinet. Use ordinary handoff from anywhere on site.

Choose between taking furniture out sideways and making a chute. Work down if opening floors. Split café, showroom, computer island and window row. A straight drop cannot clear both offset electronics strips.

First-success estimate in minutes (solo / four) **29–38 / 16–22**. Time required work separately from bonus attempts.

## Offline verification

The [layer](../../mallreopen-site.xml) uses the [survey](../maps/evertidesmall.md#mallreopen) bounds on the original shops. It reverses X and Z under the mall’s 180° rotation. The café grid combines seating, plants, cupboards and counter on slab #2682. The showroom uses slab #2620 with parquet #2630. Grid counts above include empty columns. Only occupied columns enter each floor’s percentage. The electronics tests start 5 cm above tile #1944. The window row stops 5 cm short of rear wall #1717.

The [scene spec](../../tools/scenes/mallreopen.py) tags the three screens in place, preserving the joint on #1742. The crew can try the stairs at X 41–43, Z −40…−35.4 (#3420). A drop at X 29, Z −41.5 passes through both upper surveys into the window row and misses the computer island. Try clearing that row last.

## In-game checklist

The car stage #486 is far across the mall. These are the actual home furnishings and electronics shops below the café. The floor holes are optional player choices. The counter is part of the combined café percentage.

**Probe and playtest** · Run [A240–A243](../assumptions/job-mallreopen.md). Inspect all three floor slabs and walkable routes. Try a drop near X 29, Z −41.5. Verify lower debris reblocks the window row and the rear wall stays outside. If the decks resist opening, retain independent extraction by floor and time the stairs.

Use the [shared acceptance checks](implementation.md). Bonus loss leaves the required award available. Record any substitution in this brief and update the inbox before shipping.
