**13 · Down one floor** — Lee Chemicals · `leeoffice`

The factory wants the upstairs office stripped and the space underneath ready for deliveries. The fastest way to empty the office fills the downstairs sorting area.

**Playtest target** · 22–30 min solo · 12–17 min with four · required work only

**Required +8.** All of the following must pass at handoff.

1. Strip the `Platform Office` perimeter walls and the interior fit-out. Clear 90% of each occupied footprint separately above deck +0.4 m.
2. Lower each of two stair-side partitions to 0.6 m above its own landing. Open a 1.5 × 2 m walking route down the stairs using stepped cells.
3. Empty the occupied downstairs sorting area beside the drop bay to 85% above 0.35 m. Open a 2.5 × 3 m lane across the drop bay from the lower entrance to stores, including the turn under the office.

**Bonus +4.** Recover the tagged desk plate intact in the stores bin.

**Supply.** Separate cabinets give 15 fuel at the upper landing and 2 bombs at the lower entrance. Exclude the permanent slab from both floor surveys.

**Crew split.** Split the upstairs work, put one player on the stairs and one below. Agree where panels can land before emptying the office.

**Playtest.** Drop a panel after the lower lane passes. Only the lower survey should change. Verify no permanent slab or stair tread enters a sample.

**Offline survey (2026-12-16, map XML only, not seen in game).** `Platform Office` (#1621) is square to the world axes and 97% static: linoleum deck x 59.7..63.9, z -2.8..10.5, top y 6.1, on a wood-plank slab (#1445, y 5.4..6.0) that belongs to the factory body. That slab is the permanent deck to exclude. Walls: `long_wall` (x 59.4..59.7) and `short_wall` (z -3..-2.7) with metal-security liners (#1627, #1628), plus the green walls x 63.9 and z 10.5 (#1558, #1559, part of the factory body). Fit-out: three `wallshelf` units on the east wall, two chairs, a plant, lab props, a `cabinet_metal_gray` instance and the door instance at the stair head. The stair (#1652) runs x 61.7..63.2 from y 2.0 at z -6.9 up to y 6.0 at z -2.9 (45°, 1.5 m wide). Stepped lane cells fit it exactly. The only lower partition by the stair is a metal plate (#1649, x 59.4..59.6, y 2..5.4, z -2.9..-2.6). The brief's second stair-side partition needs a substitute. Under the office (y 2..5.4) are the sorting area's two shelves of red gas tanks (**explosive**, #1617–#1620) and two green dumpsters. Machine rows stand at x ≈ 50 and ≈ 57 with an aisle x 52..55.5. **Blocker:** the factory's outer walls are the voxscript `walls.lua` (#1402), so the lower entrance, the stores and the drop-bay openings are not in the XML. Look at them in game before placing the lane.
