# 03 · Gone fishing

Lee Chemicals · `leeboatslot` · After `beachshade` · **Built offline** · [Contract](../../scripts/missions/leeboatslot.lua) · [Site layer](../../leeboatslot-site.xml)

> We need the hut down, the slip open and the end screen gone for casting. The club wants its fish sign back in the same place.

## Revision

The end screen has its own height check. It lies beyond the last side of the slip at Z 3.55. The trigger and its ground marker share the house transform.

The far screen almost touches a protected post. A broad swing clears planks quickly. A short torch cut can stop them taking the sign support along for the ride.

## Required +4

Lower the hut end to 0.8 m and open the existing 2 × 2 m slip across the platform. Lower the marked far screen and its inland upright to 0.6 m. The short return at the sign post may stay.

## Bonus +1

Keep the fish sign #474 and water-side posts #468 and #470 fixed (seal 3/3). The inland upright #469 is a demolition target.

## Site and measurement

[Official map](map-sources.md) · `leechemicals/main.xml` · **Fishing house #416, local to the layer group at (−73.1, 1.1, 61.8), yaw 258°. The deck is Y 1.2 here and 2.3 in world space**. Coordinates in metres. Surveyed offline.

In house coordinates the three planks #434, #437 and #440 occupy Z 4.3–4.4 up to Y 3.4. Upright #469 starts at X 2.5. Protected #468 ends at X −0.3, leaving 0.4 m before the new cut. Beam #471 and hanging net #417 run along the water side. The hut roof logs include #500–504.

![Gone fishing work areas](../maps/leeboatslot.svg)

| Area | X | Z | Reference → cap Y | Test | Stock nodes |
|---|---|---|---|---|---|
| A · Hut | -1.1…3.3 | -9.3…-4.4 | 1.2…4.7 | height ≤ 0.8 | #461, #463, #466, #467, #500, #524 |
| B · Slip | -0.8…3.1 | 1.55…3.55 | 1.2…3.2 | lane · 0.3 rubble | #417, #431, #443, #519 |
| C · Casting end **new** | 0.1…3.15 | 3.8…4.5 | 1.2…3.7 | height ≤ 0.6 | #434, #437, #440, #469 |

Each lane uses the existing cell bottoms and 0.3 m rubble allowance.

## Dispatch and pacing

Minimum **5 points**. First torch job, 20 fuel and no refill. Free the inland post, pull the screen away from the slip and use the sledge on the hut. Split the roof, hut contents, slip and precision cut.

Target minutes for required work (solo / four) **8–12 / 4–6**. Untimed.

## Playtest checklist

Recheck A92. Check the trigger in the house frame and test the bonus after pulling the end boards. Drop one across the slip after it passes. If the planks tear the protected post loose every time, shorten the cut from the water end and leave a wider stub.

Check [A280](../assumptions/job-leeboatslot.md) in game. Compare required-only times with the previous build using the [revision checklist](implementation.md#revising-jobs-18).
