# Job 10 · Under one roof

All items are **Unverified**. The [brief](../missions/islatents.md) and [survey](../maps/islaestocastica.md#islatents) give the bounds and stock IDs. The offline harness supplies occupancy, point fires and a refiner stand-in. It does not simulate collapse, burning or explosions.

| ID | Assumption | Test in Teardown |
|---|---|---|
| A150 | The refiner #1983 survives dispatch with `sandbox.lua`, `main.lua` and the multiplayer group stripped, and the seal finds exactly one shape. | `run_ingame.py jobs --jobs islatents` logs `job init, error nil`. Check the HUD reads `Refiner tanks • 1 / 1 intact`. #1983 is a static vox in `carib_destroy_target` and keeps its stock `explosive` tag. |
| A151 | The refiner does not detonate from a nearby deck fire or from normal tool use around it. | In the job, burn the deck beside the refiner and cut the west roof bars over it. Record whether it explodes, what breaks, and whether the blast ignites the tent. If it detonates easily, the bonus is luck and needs a redesign. |
| A152 | A fire on the deck planks or joists counts in the fire box, which reaches 0.5 m below the deck top (y 3.3). | Ignite the deck inside the tent and watch the Tent row. Extinguish it, then let fire spread back in and confirm the row fails again. |
| A153 | Metal support bars #2020, #2023, #2026, #2028 and their siblings hold the fly up until cut, and only the torch cuts them. | Pull one roof half and leave the bars. The fly row should stay amber with the bars above 6.35 m. |
| A154 | The arrival, abort post and cabinet at x −93.4…−93.6 stand on open ground near y 3.0 east of the deck, and stay reachable after a collapse. | Spawn solo and in co-op. Check for fall-through or floating posts. Drop both roof halves east and walk back to the cabinet. |
| A155 | The refiner stays within 0.25 m and 10° when the deck under it is cut or the roof lands on it. | Drop the west roof half onto it. Separately cut the planks beside it. Watch the seal row. |
| A156 | No stock natural fire source reaches the tent. The three explosive propane tanks near z 20 and the explosive diesel generator at x −111.7 lie outside the fire box. | Shoot a propane tank and the generator. Record whether fire spreads under the tent. |
| A157 | Lantern props, nets #2000/#2004 and cabinet #1952 do not hold the fly or the lab above their limits after the roof is down. | Drop the roof, then read the fly and lab rows before any cleanup. |

Probe: `islatents_refiner` covers A151 with a stand-in and A152. In it, a static metal box tagged `explosive` (strength 10) sits on a wood deck under a wood roof. A fire spawns 0.5 m away. After 4 s, it counts fires in boxes that start 0.5 m below the deck top and at the deck top, then checks the box's voxels. The rest need the job scene and hand play. A158–A159 are reserved. Nothing has been run.

Target 16–21 minutes solo and 8–11 with four, required work only. No timings recorded.
