# 05 · Aisle six is moving

The Evertides Mall · `mallaisle` · After `villaglass` · **Built offline** · [Contract](../../scripts/missions/mallaisle.lua) · [Site layer](../../mallaisle-site.xml)

> Take out the dividing rack and open the cart route. The delivery corner needs to fit tomorrow’s load, so move the tank and pallets out of it too.

## What changes

The receiving pocket has its own height check. The cart starts outside at X −15.2. The route bend and parking bay are unchanged. The three lane runs on the plan represent the existing eight cells as contiguous strips.

The empty corner you want for the rack is occupied by a second tank. Shifting that tank into the doorway trades one obstruction for another. The forklift helps but can be left alone.

## Required +5

Lower the rack to 0.6 m. Open the continuous 2 × 2 m cart route through the eight existing cells. Lower the receiving pocket to 0.45 m so a flat pallet may stay but the stack cannot.

## Bonus +2

Park the orange job-layer cart intact in its existing bay just beyond the route. Keep all five delivery points inside for 2 s at rest, core ≥95% and tilt ≤25°. The tank and forklift earn no delivery credit.

## Site and measurement

[Official map](map-sources.md) · `evertidesmall/main.xml` · **Mall layer under the 180° scene root. Negate world X and Z, keep Y**. Coordinates in metres. Surveyed offline.

The rack #616 has a back neighbour #615 that stays. Truck #729 and tank #731 sit west. Truck #728 reaches into the new pocket beside four pallet props #653–656 and the other tank #730. Leave space at the recycling wall, X −12.5, and dock wall, Z 38.3. The orange cart is authored in the site XML.

![Aisle six is moving work areas](../maps/mallaisle.svg)

| Area | X | Z | Reference → cap Y | Test | Stock nodes |
|---|---|---|---|---|---|
| A · Rack | -23…-17.4 | 46.65…47.85 | 6.2…9.75 | height ≤ 0.6 | #616 |
| B · Door | -17.8…-15.8 | 38.4…43.4 | 6.2…8.2 | lane · cells 1–2 | #728 |
| C · Bend | -21.8…-17.8 | 41.4…43.4 | 6.2…8.2 | lane · cells 3–4 | #728, #729 |
| D · West run | -21.8…-19.8 | 43.4…49.6 | 6.2…8.2 | lane · cells 5–8 | #729, #731, #616 |
| E · Receiving | -14.45…-12.8 | 38.75…43.6 | 6.2…8.4 | height ≤ 0.45 | #653, #654, #655, #656, #728, #730 |

Each lane uses the existing cell bottoms and 0.3 m rubble allowance.

## Dispatch and pacing

Minimum **13 points**. Torch, shotgun and 6 extra shells in the southwest corner. Move the loose stock before felling the rack. Divide tank and pallets, west truck, rack and cart route. Handoff still checks the entire route after parking.

Target minutes for required work (solo / four) **11–15 / 6–8**. Untimed.

Dropping the rack leaves the receiving stack and tank to move.

## In-game checks · [A300](../assumptions/job-mallaisle.md)

Recheck A94. Try leaving the lowest two pallets flat and moving the top pair. Push the tank through the door and then back into the first route cell. Test against the pillar at the rack. If the wall scores, inset the pocket and confirm the tank still blocks it.

Follow the [revision checklist](implementation.md#revising-jobs-18). Keep the existing score and save ID.
