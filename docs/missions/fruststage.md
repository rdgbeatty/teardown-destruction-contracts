# 09 · Load out the band

Frustrum · `fruststage` · after `rockfishline` · **Built offline** · [Site evidence](../maps/frustrum.md#fruststage) · [Builder rules](implementation.md)

> The band has gone home. Take out the stage, clear the front row and save our amp if you can. The pool table is booked for tonight.

## What makes it work

Two frames share one stage. The jointed goalpost can come down with the deck, but the light bar hangs farther forward. Dragging the rig towards the pool table buys space at the cost of a very short landing strip.

## Required +7

Drop the rig below the painted line, strip the raised timber deck and clear the front-row furniture. The backcloth and side wall can stay.

![Proposed clearance zones](../maps/fruststage.svg)

World metres. Each row is an independent live condition. References identify stock within the strip or the landmark used to position an empty gauge. Check the survey for exclusions.

| Area | X | Z | Floor → cap Y | Condition | Stock references |
|---|---|---|---|---|---|
| A · Rig | -16.1…-9.85 | 0.7…3.3 | 5.8…10.32 | height ≤ 2.7 m | #2557, #2559, #2563, #2567, #2570, #2572, #2574 |
| B · Stage | -15.45…-9.8 | 2.5…6.15 | 5.8…8.45 | footprint 85% above 0.25 m (~345 cells) | #2536, #2540, #2545, #2547, #2550, #2556 |
| C · Front row | -16.5…-10 | -0.5…2.5 | 5.8…8.45 | height ≤ 0.35 m | #2512, #2513, #2514, #2515, #2516 |

## Bonus +3 · Encore

Park amp #2555 intact in an authored 2 × 2 m square on the club floor beside the pool table, clear of the front row. Keep pool table #2472 fixed (seal 1/1).

## Dispatch and pacing

Minimum **35 points**, default shared kit. Shared refill of **10 fuel + 6 shells**.

**Proposed arrival, cabinet and handoff** · Club floor beside the seating, outside the fall line. Verify safe footing and access after collapse.

For the bonus carry the amp first, pull the uprights inward, then peel up the boards and sweep the front. Split amp rescue, lights, deck and chairs. A falling goalpost leaves the suspended span and deck.

First-success estimate in minutes (solo / four) **14–19 / 7–10**. Time required work separately from bonus attempts.

## Before implementation

The two named speakers are in house11’s attic (#4048–4049). House13 has a real amp. No street haul, dolly or inspection lock. The 2.7 m gauge is relative to the club floor, even above the raised stage.

**Probe and playtest** · Reserve A140–A149. Check the gap between the light bar and slab #2450, the floor under #2540 and a flat pad beside #2472. Try a hanging light at 8.6 m and a snapped amp. Use the `cargo` edit in `tools/career_scene.py` for the loose amp (match `stage_and_instruments.vox` and `object="amp"`). The body inherits its pose. If the amp cannot be tagged, keep only the pool-table bonus.

Use the [shared acceptance checks](implementation.md). Bonus loss leaves the required award available. Record any substitution in this brief and update the inbox before shipping.

## Implementation (2026-12-17, offline)

Files: `scripts/missions/fruststage.lua`, `fruststage-site.xml`, `tools/scenes/fruststage.py`, `tools/tests/test_fruststage.py`, [assumptions A140–A147](../assumptions/job-fruststage.md). The inbox message is unchanged.

Substitutions and choices:

- **B · Stage ends at x −9.85, not −9.8.** At −9.8 the last 0.25 m column row would reach x −9.7 and sit over the kept side wall #2541, leaving 15 columns that can never clear. The deck grid is 22 × 15 = **330 columns**, not ~345, and needs 281 clear. The rig gauge already stops at −9.85.
- **Painted line.** A yellow 0.1 m stripe at y 8.45–8.55 on the club's east wall face (x −9.4, z 1–2.5) marks the 8.5 m gauge. It sits outside every volume.
- **Encore square.** It is a 2 × 2 m square, x −17.9..−15.9, z −3.2..−1.2, west of the pool table, as a box from y 5.75 to 7.35. The amp marks are 0.05 m inside a body-local box derived from the survey (A141). There is no tilt rule, so an amp on its side counts.
- **Arrival, cabinet and abort post.** The spawn is at (−18.9, 5.9, −2.4). The club cabinet (10 fuel, 6 shells) stands at (−19.7, 5.8, −4.4) by the south wall and the abort post at (−19.6, 5.8, −0.6). All are west of the rig's fall line and east of the washroom wall (x −20.3).
- **Scene spec.** It removes `main.lua`, `sandbox.lua`, the stock spawn, the alarm lights and the multiplayer group. It tags the pool table `dc_stage_pool` and wraps the stage amp (`stage_and_instruments.vox`, not the `guitar.vox` amp elsewhere) as cargo `dc_stage_amp` / `dc_stage_amp_core`.
