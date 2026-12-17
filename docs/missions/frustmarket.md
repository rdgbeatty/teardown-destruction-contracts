# 17 · Market morning

Frustrum · `frustmarket` · after `islaslipway` · **Built offline** · [Site evidence](../maps/frustrum.md#frustmarket) · [Builder rules](implementation.md)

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

## Implementation (2026-12-17, offline)

Files: `scripts/missions/frustmarket.lua`, `frustmarket-site.xml`, `tools/scenes/frustmarket.py`, `tools/tests/test_frustmarket.py`, [assumptions A220–A228](../assumptions/job-frustmarket.md). The inbox message is unchanged. The header stays **Designed** until the grid is generated and the checks pass.

Substitutions and choices:

- **D · Flat pack is x −84.8..−74.8, z −1.5..4.5.** The brief's −75 and 4.55 edges are rounded to whole 0.25 m columns: 40 × 24 = **960 columns**, 816 to clear if all start occupied. The pole ends beyond x −84.8 and crossbar #486 beyond z 4.5 stay outside. The fire box uses the same rectangle, from y 5.2 to 7.0.
- **Floors.** A is measured from y 5.6 (pole bases), so its limit plane is at 6.15. B, C and D are measured from y 5.5. Each zone starts 0.05 m above its floor. C is one zone because no grade change is known along it (A220).
- **Marks.** The tower, spur and fence are their own landmarks. The flat pack has four yellow 0.8 m corner posts just outside the rectangle, not a taped outline: tape would cross the bounds of the lying poles and crossbar. There is no stripe for the height limits.
- **Dumpster #491.** The scene spec moves it 1.5 m west with a `replace` edit on its `pos` (same tilt and turn), out of the fence strip (A224). Nothing else in the stock scene moves.
- **Neighbour.** The scene spec tags house9 window #1469 `dc_market_window`, which gives seal 1/1. The tower volume ends at x −59.65, 0.35 m short of the window and 0.15 m short of house9's foundation.
- **Arrival, cabinet and abort post.** The spawn is at (−66.5, 5.6, −4), facing the tower. The yard cabinet (20 fuel, 6 wires) is at (−67.5, 5.5, −2.4) and the abort post at (−67.5, 5.5, −6). All are 4.3 m or more west of the fence and 11 m or more north of the tower's lengthwise fall. Footing is unverified (A227).
- **Scene spec.** It reuses fruststage's removals: `main.lua`, `sandbox.lua`, the stock spawn, the alarm lights and the multiplayer group.
