# 10 · Under one roof

Isla Estocastica · `islatents` · after `fruststage` · **Built offline** · [Site evidence](../maps/islaestocastica.md#islatents) · [Builder rules](implementation.md)

> We need the field lab open to the sky. Clear the benches and drums, put out any fires and leave the refiner where it stands for extra pay.

## What makes it work

The two-part tent roof covers a work island and a line of drums. Pull one roof half across the other and the same heap has to be moved twice. The refiner tucked under the end makes the fastest shortcut expensive.

## Required +7

Bring both green roof halves and their high supports below the ridge gauge. Strip the lab island and empty the drum strip. Leave no fire in the tent.

![Proposed clearance zones](../maps/islatents.svg)

World metres. Each row is an independent live condition. References identify stock within the strip or the landmark used to position an empty gauge. Check the survey for exclusions.

| Area | X | Z | Floor → cap Y | Condition | Stock references |
|---|---|---|---|---|---|
| A · Fly | -110.1…-96.25 | 22.6…31.8 | 3.8…8.5 | height ≤ 2.55 m | #1985, #2030, #1994, #2020, #2023, #2033, #1990, #2026, #2028 |
| B · Lab | -105.6…-96.7 | 25.4…30.6 | 3.8…6.35 | footprint 90% above 0.35 m (~756 cells) | #1953, #1954, #1955, #1956, #1957, #1958, #1973, #1970 |
| C · Drums | -105.6…-97.2 | 23.1…25.4 | 3.8…6.35 | height ≤ 0.45 m | #1959, #1960, #1961, #1963, #1964 |

**Fire** · Use one fire box matching the Fly prism. Require zero at handoff. No scripted ignition.

## Bonus +3 · Cold shutdown

Keep the refiner tanks #1983 fixed and intact (seal 1/1). Cabinet #1952 is outside the bench survey and may move.

## Dispatch and pacing

Minimum **42 points**, default shared kit. Shared refill of **10 fuel + 2 pipe bombs**.

**Proposed arrival, cabinet and handoff** · Off the short deck edge by the drum end. Verify safe footing and access after collapse.

Work from the refiner end out, sweep the drums clear, then drop the second half outward. Split the two roof halves, drums and lab tables. Even a clean roof collapse leaves six tables and the containers.

First-success estimate in minutes (solo / four) **16–21 / 8–11**. Time required work separately from bonus attempts.

## Before implementation

The second camp #2186 is about 130 m away. Both halves here belong to #1950. No cross-island road or artificial ignition. End nets and low posts outside the paint may stay.

**Probe and playtest** · Reserve A150–A159. Check that #1983 survives dispatch with campaign scripts stripped and accepts a seal. Confirm the deck edges and that support bars block the fly. Try a natural fire and a cold run. If the refiner is removed on import, use the cabinet as the fixed bonus and mark it before launch.

Use the [shared acceptance checks](implementation.md). Bonus loss leaves the required award available. Record any substitution in this brief and update the inbox before shipping.

## Build notes (2026-12-16, offline)

The files are `scripts/missions/islatents.lua`, `islatents-site.xml` (world metres), `tools/scenes/islatents.py`, `tools/tests/test_islatents.py` and [assumptions A150–A157](../assumptions/job-islatents.md). Tags use the `dc_tents_` prefix. None of this has been run in game.

- **Substitution: fire box.** It matches the fly in X/Z and at the top (8.5). It starts at y 3.3, so burning deck planks and joists count as fire in the tent (A152).
- **The refiner carries the stock `explosive` tag** (strength 10) under `carib_destroy_target`. It sits inside the fly and fire boxes, below the 6.35 fly limit, and outside the lab and drums. The scene appends `dc_tents_refiner` after `explosive`. Whether fire or tools detonate it is A151. If it does, the bonus is luck.
- **Unsurveyed hazards near the paint.** Three `explosive` propane props sit around (−106, 3.1, 20.3), south of the fly. An `explosive=2.5` diesel generator body sits at (−111.7, 3.0, 25.7), west of the fly. Both lie outside the fire box and are A156.
- **Arrival.** The spawnpoint is (−93.6, 3.2, 24) facing west. Four co-op spawns at x −93.6 run from z 22.8 to 25.2. The abort post is at (−93.4, 3, 21.6) and the deck cabinet at (−93.4, 3, 27.2). The ground height is estimated from nearby stock origins and is A154.
- **Lab grid.** Generated 756 columns at 0.25 m. The support bars #2020 and #2023 and end post #1990 reach into the lab columns, so these must come down to clear 90%.
