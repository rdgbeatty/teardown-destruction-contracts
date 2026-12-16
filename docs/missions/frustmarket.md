# 17 · Market morning

Frustrum · `frustmarket` · after `islaslipway` · **Designed, offline only** · [Site evidence](../maps/frustrum.md#frustmarket) · [Builder rules](implementation.md)

> The old industrial yard is becoming a market. Take down the scaffold tower, open the boundary and clear the stack of scaffold parts. The neighbour would like their window back in one piece.

## What makes it work

A tall tower straddles a brick spur and a long timber fence. Topple it lengthwise and it fills the future boundary opening. Topple it towards the house and the closest window is at risk. Across the yard a second scaffold is already lying flat.

## Required +10

Reduce the tower and its intersecting wall ends. Lower the remaining brick spur and the entire painted fence strip. Strip the flat scaffold stock and extinguish any fires in its rectangle.

![Proposed clearance zones](../maps/frustmarket.svg)

World metres. Each row is an independent live condition. References identify stock within the strip or the landmark used to position an empty gauge. Check the survey for exclusions.

| Area | X | Z | Floor → cap Y | Condition | Stock references |
|---|---|---|---|---|---|
| A · Tower | -64.4…-59.65 | -29.65…-20.1 | 5.6…17.1 | height ≤ 0.55 m | #436, #437, #438, #439, #442, #449, #451, #453, #730, #732, #733 |
| B · Brick spur | -68.6…-64.4 | -25.15…-24.15 | 5.5…8.6 | height ≤ 0.5 m | #730, #731 |
| C · Fence | -61.85…-61.15 | -20.1…11.7 | 5.5…8.1 | height ≤ 0.45 m | #733, #491 |
| D · Flat pack | -84.8…-75 | -1.5…4.55 | 5.5…7 | footprint 85% above 0.25 m (~1000 cells) | #470, #471, #472, #473, #479, #481, #486 |

**Fire** · Use the Flat pack bounds. Require zero at handoff. No scripted ignition.

## Bonus +4 · Neighbour

Keep house9 window #1469 fixed (seal 1/1).

## Dispatch and pacing

Minimum **101 points**, default shared kit. Shared refill of **20 fuel + 6 wires**.

**Proposed arrival, cabinet and handoff** · On the yard side halfway along the fence, outside its fall line. Verify safe footing and access after collapse.

Start with the tower, then clear the fence in either direction. Split the flat stock, two fence ends and tower. A tower collapse leaves over thirty metres of separate fence.

First-success estimate in minutes (solo / four) **26–34 / 14–19**. Time required work separately from bonus attempts.

## Before implementation

The monument #859 is over 100 m from the tower. The new market uses yard #489. Move green dumpster #491 away from the boundary. No stalls or van route. Adjacent tanks #554–555 are beyond the paint.

**Probe and playtest** · Reserve A220–A229. Check ground height along the fence, the dumpster overlap and whether the thin horizontal pieces register. Split at grade changes. Try a tower fall towards the window and a pile on the fence line. Probe the window tag before scoring it.

Use the [shared acceptance checks](implementation.md). Bonus loss leaves the required award available. Record any substitution in this brief and update the inbox before shipping.
