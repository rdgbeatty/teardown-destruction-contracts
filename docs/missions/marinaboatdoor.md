# 07 · A boat needs daylight

West Point Marina · `marinaboatdoor` · After `cullbus` · **Built offline** · [Current offline build](../../scripts/missions/marinaboatdoor.lua) · [Site layer](../../marinaboatdoor-site.xml)

> Get the boat out, give the next one a taller opening and clear the repair floor. The scrap outside the west wall needs to go too. Extra pay for an undamaged hull.

## Repair scope

Repair checks west scrap independently of the single 0.25 m footprint across three boxes. Preserve the four stepped channel cells and water door between them. Use the existing berth at X 35.5…43.5, Z 27…34, Y 0.5…4.5. No replacement boat or reset interaction exists. If the boat is lost, abandon and reaccept.

The boat may already fit through the hole. Launching early protects it from the overhead frame but leaves floating wreckage in a channel the crew still has to clear. The west scrap pile takes away a convenient dumping spot.

## Required +6

Water door (+2) requires the existing door gauge and the high frame band clear. Launch (+2) requires the live channel and upright boat in the berth. Repair (+2) requires 85% of the occupied bay and walkways above 0.4 m cleared, plus the new scrap pocket at or below 0.5 m. All three awards are required.

## Bonus +2

Keep the same boat parked with hull core ≥95% (+2). The job measures four body points, 2 s at rest and tilt ≤25° for both deliveries. Only the bonus requires the intact core. There are no separate trim seals.

## Site and measurement

[Official map](map-sources.md) · `westpointmarina/main.xml` · **World**. Coordinates in metres. Surveyed offline.

Boathouse #3090 has an opening #3092 below the red frontage. Cut the sheet above it up to the trim. Frame #3113–3116 hangs at Y 7.4–7.8. Motorboat #3805 is stock. The inside engine #3149 and propeller #3143 stay in the footprint. Outside, scrap #3138 and #3139 stands 1.4 m high on the west apron. Stop short of the west wall at X 42.2 and clear of edge post #30.

![A boat needs daylight work areas](../maps/marinaboatdoor.svg)

| Area | X | Z | Reference → cap Y | Test | Stock nodes |
|---|---|---|---|---|---|
| A · Water door | 45.6…48.6 | 34.9…36.1 | 1.2…6.65 | lane · full opening | #3091, #3092, #3093 |
| B · Frame | 45.2…49.1 | 36…47.6 | 6.9…8.3 | height ≤ 0.1 | #3113, #3114, #3115, #3116 |
| C · Repair bay | 42.55…51.85 | 44.3…47.9 | 3.8…6.7 | footprint 85% · 0.4 | #3109, #3143, #3149 |
| D · West walk | 42.55…43.95 | 36…44.3 | 3.8…6.7 | same footprint | #3102, #3103, #3106, #3111 |
| E · East walk | 50.65…51.85 | 36…44.3 | 3.8…6.7 | same footprint | #3104, #3105, #3110 |
| F · West scrap **new** | 38.7…42.05 | 46.4…48.1 | 3.8…6 | height ≤ 0.5 | #3138, #3139 |

The diagram shows the building work and new pocket. Keep the channel at X 45.9…48.5 from Z 40 to 30.1, interrupted by the wider water door. Read the four stepped bottoms in the XML. Water is provisionally at Y 1.9. The frame uses a reference stripe at Y 6.9 above the deck.

## Dispatch and pacing

Minimum **23 points**. Torch, shotgun, planks, pipe bombs and 15 fuel on the apron. Try the launch before cutting the frame. Split the door, rails, repair floor and outside pile. The boat handler can clear scrap during the sheet cut.

Target minutes for required work (solo / four) **15–22 / 8–12**. Untimed.

## First game checks

Recheck A120–A129. Compare launch-first and frame-first runs. Check A129 at the cradle and put a piece below the waterline. Confirm both scrap props register and can be hauled without using the whole fuel supply. If the pocket clips the wall, inset its east edge. Record the cost of a lost boat.

Even a clean frame drop leaves the outside scrap, bay clearance and boat delivery. Compare against the previous build using the [revision checklist](implementation.md#revising-jobs-18). No baseline or revised timings have been recorded.
