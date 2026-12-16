**11 · The press stays** — Quilez Security · `quilezbypass`

The press stays in production while the conveyor comes out. A forklift must be able to bring stock in, turn beside the press and leave through the far side.

**Playtest target** · 15–22 min solo · 8–12 min with four · required work only

**Required +8.** All of the following must pass at handoff.

1. Divide `main_conveyor` at the press into infeed and outfeed runs. Clear 85% of each footprint independently above 0.5 m.
2. Remove the marked transfer assembly beside `machine_press` to 0.6 m. Keep both press seals fixed. Leave a hand-tool approach behind the line.
3. Clear a 2.5 × 3 m bypass from receiving around the press to dispatch. Survey both bends and the full turning pocket. Clear 90% of the separate occupied dispatch staging bay above 0.35 m.

**Bonus +3.** Drive the tagged forklift through the bypass checkpoints in order and park in its service box.

**Supply.** One 15-fuel and 2-bomb allocation in the tool crib. Stage a stock forklift at receiving.

**Crew split.** Start at both ends, assign one player to the transfer assembly and one to the staging bay. Keep a side pocket for scrap.

**Playtest.** Check a nearly untouched outfeed cannot be hidden by a clean infeed. Drive the stock forklift around both bends at the proposed width.

**Offline survey (2026-12-16, map XML only).** `main_conveyor` (#1489) is a `<compound>` of static conveyor pieces (y 21.8..23, x 54.6..73 world) plus a `conveyor_control`. Its pieces cannot be tagged (A61), but footprint columns measure it without tags. `machine_press` (#1488) is one vox at world x 60.1..63.8, z -19.6..-15.1. The large press station is beside it (#1502/#1503). The factory interior is mostly large `.vox` models, so `maptools plan` cannot show the walls or the free floor for the bypass. Survey the route in game first. The bonus forklift drive can use the new `circuit` kind (A112–A114).
