# 14 · The last lap

Villa Gordon · `villapitlane` · after `leeoffice` · **Built offline, not played** · [Site evidence](../maps/villagordon.md#villapitlane) · [Builder rules](implementation.md) · [Assumptions A190–A199](../assumptions/job-villapitlane.md)

> Strip both banks of trophy shelves. Leave us a clear pit straight and give the west race car one last run through the garage for a bonus.

## What makes it work

Four long shelves climb each side wall. The high shelves are easier to bring down together, but a bad fall fills the straight. Move the car early to protect it or leave it on display while the walls come down.

## Required +9

Remove all eight shelf runs inside the paint and clear the full pit straight between the displays and door. Loose trophies count where they land.

![Proposed clearance zones](../maps/villapitlane.svg)

World metres. Each row is an independent live condition. References identify stock within the strip or the landmark used to position an empty gauge. Check the survey for exclusions.

| Area | X | Z | Floor → cap Y | Condition | Stock references |
|---|---|---|---|---|---|
| A · West shelves | 53.85…54.6 | 118.3…126 | 2.3…8.1 | height ≤ 0.4 m | #5100, #5121, #5122, #5123, #5152 |
| B · East shelves | 74…74.75 | 118.3…126 | 2.3…8.1 | height ≤ 0.4 m | #5124, #5125, #5126, #5127, #5154 |
| C · Pit straight | 61.3…66.3 | 117.2…132.3 | 2.3…5.3 | lane 5 × 3 m, rubble 0.3 m | #5081, #5103, #5104, #5105 |

## Bonus +4 · Victory lap

Drive west car #3770 through three numbered boxes and park on the east pad #5104 at rest. Moving #3771 off that pad first makes room. Its position is unscored. Only #3770 earns circuit credit.

## Dispatch and pacing

Minimum **73 points**, default shared kit. Shared refill of **20 fuel + 4 wires**.

**Proposed arrival, cabinet and handoff** · Beside the west display pad, off the driving line. Verify safe footing and access after collapse.

Move both cars, strip high to low, sweep the straight and drive. Split each bank into high and low work or assign a driver and sweeper. Losing the car leaves the entire required strip playable.

First-success estimate in minutes (solo / four) **18–25 / 10–14**. Time required work separately from bonus attempts.

## Before implementation

Use authored 5 × 3 m gate footprints centered at (56,130), (64,120), (64,129) in X/Z, spanning Y 2.3–5.3. Test a loop from the west pad through the throat and back to the east pad. Park inside the pad with a 0.5 m inset. The circuit checks order, not direction. No three fictional partitions or trophy seals.

**Probe and playtest** · Reserve A190–A199. Test inline vehicle tagging, powered door movement, suspension rest and turn space with the actual car. Try reverse gear and the wrong car. If a turn fails, use a straight out-and-back with the same vehicle and park. No bonus if the tagged car is lost.

**As built (offline)** · Layer `villapitlane-site.xml`, scene spec `tools/scenes/villapitlane.py`, mission `scripts/missions/villapitlane.lua`, test `tools/tests/test_villapitlane.py`. Shelf zones are height ≤ 0.4 m from world Y 2.35 over a 2.3 floor marker. The straight is five adjacent 3.02 m lane cells (rubble 0.3 m). All three gates are 5 m in X by 3 m in Z. The park box is the east pad inset 0.5 m, from the pad top. The cabinet (20 fuel, 4 wires), abort post and arrival stand at the west end of the west pad. The only scene edit beyond the stock strip-out is the inline `vehicle` tag `dc_pit_car` on #3770.

Use the [shared acceptance checks](implementation.md). Bonus loss leaves the required award available. Record any substitution in this brief and update the inbox before shipping.
