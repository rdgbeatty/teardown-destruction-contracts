# 11 · The press stays

Quilez Security · `quilezbypass` · after `islatents` · **Built offline** · [Site evidence](../maps/quilezsecurity.md#quilezbypass) · [Builder rules](implementation.md)

> We are retiring three short sections of line. Free the feed, cut back the elbow and strip the glass run. We pay extra for all three presses left in place.

## What makes it work

Leave the belt inside the machine. Work up to the jaws from two sides, then deal with a glass-sided conveyor across the hall. The empty strip beside a press is a tempting place to dump another line’s scrap.

## Required +8

Take the feed and the inner bend down to their painted stubs. Clear the marked portion of the glass line, including any stock left on it.

![Clearance zones](../maps/quilezbypass.svg)

World metres. Each row is an independent live condition. References identify stock within the strip or the landmark used to position an empty gauge. Check the survey for exclusions.

| Area | X | Z | Floor → cap Y | Condition | Stock references |
|---|---|---|---|---|---|
| A · Feed | 54.5…59.9 | -18.35…-16.45 | 21.8…24.3 | height ≤ 0.35 m | #1491, #1492, #11868 |
| B · Elbow | 64.2…65.9 | -21.65…-16.2 | 21.8…24.3 | height ≤ 0.35 m | #1493, #1494, #11866 |
| C · Glass line | 74.65…77.15 | -8.7…-2.3 | 21.8…24.2 | footprint 90% above 0.35 m (260 cells) | #1510, #1512, #1515, #1516, #1517, #11859 |

## Bonus +3 · Three presses

Keep press #1488 and both small presses #1513 and #1514 fixed (seal 3/3). The large station #1503 is outside the cut.

## Dispatch and pacing

Minimum **49 points**, default shared kit. Shared refill of **20 fuel + 6 shells**.

**Arrival and supplies** · Spawn on factory floor #849, X 59–60 and Z −13.4…−12.4. The cabinet and crew abort post flank the arrivals at X 57.6 and 61.6. Use the ordinary handoff from the job site. Check footing and access after collapse in game.

Move stock out first, cut the two ends back towards the paint, then strip the glass run. Split the feed, elbow, glass and hauling. No single drop clears both lines.

First-success estimate in minutes (solo / four) **17–22 / 9–12**. Time required work separately from bonus attempts.

## Offline verification

The [job layer](../../quilezbypass-site.xml) reverses world X and Z under the scene’s 180° yaw. The imported geometry matches all three proposed cuts. No target substitution was needed. The feed has 0.05 m clearance from both #1536 and #1497. The elbow stops 0.1 m before #1503. The glass test includes the edge of #1517 and ends 0.2 m below #1501. Safe door #11703 stops 0.14 m short of the glass test. Other loose doors on pallet #11873 start beyond the aisle.

The [scene spec](../../tools/scenes/quilezbypass.py) tags three individual presses outside the conveyor compounds. The imported prototype turret lacks its original light switch script, so the spec uses the map’s own `nolight.lua` and adds its `eye` tag to the same lamp.

## In-game checklist

Leave control #1497 and the guard rails outside the feed stripe. The #1489 compound crosses the press bounds. Use only its exposed portions. The high conveyor #1501 passes above the low glass survey. No vehicle route through unseen factory walls. The title describes the premium outcome.

**Probe and playtest** · Run [A160–A162](../assumptions/job-quilezbypass.md) for conveyor materials, three seals and the site check. Check #1536/#1537 and adjacent safe doors against trigger edges. Place a safe back on the feed at submission. If the belt shares a shape with the press in game, move that cut farther out and repeat the seal test.

Use the [shared acceptance checks](implementation.md). Bonus loss leaves the required award available. Record any substitution in this brief and update the inbox before shipping.
