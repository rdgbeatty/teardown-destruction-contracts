## Implementation order and acceptance

### Revising jobs 1–8

The first seven briefs describe proposed changes to existing contracts. Each last row marked **new** joins the required bundle. Keep all earlier conditions unless the brief explicitly changes them. In job 6 move the fence seal in the same patch as the opening. Job 8 still needs its first implementation. Resolve A130 and the three design choices in the brief first.

1. Record a baseline playthrough on the current build before comparing times. Use the same required-only save, default capacities and crew size for both runs. The [catalog](../MISSION_CATALOG.md#pacing-for-jobs-120) gives proposed early targets. The timing clock excludes briefing, loading, bonus work and retries.
2. Read the embedded survey, linked layer XML and Lua together. The rectangles for 3, 4 and 5 are in the existing local frames. Preserve offsets, floor markers and the lane filter. Mark each new condition in the world and show it in the briefing. Place new height markers inside their own rectangles. For job 4 add an independent grid, then regenerate both grids.
3. Update the scene spec if needed, customer mail, HUD, harness and assumption notes together. Recheck A90–A94 for jobs 1–5, A64–A66 for job 6 and A120–A129 for job 7. Reserve A260–A269 through A320–A329 in blocks of ten for new behaviour in jobs 1–7 respectively. Do not change save IDs, predecessors, starter tools, earned stock, pay or award totals.
4. For each revision leave just the new work standing. Reject handoff, clear it, pass, then re-block it. Keep bonuses optional. Try the fastest collapse, log what is left for each player and compare with the baseline. If most extra time goes into chasing small fragments, change the bounds before tightening tolerances. Run the [reference checks](../MISSION_REFERENCE.md#11-verification-commands) and record what remains untested.

### Handoff for jobs 9–20

Start with the [catalog](../MISSION_CATALOG.md), linked site sheet, brief and [reference](../MISSION_REFERENCE.md). Preserve the save ID, predecessor, required and bonus budgets and economy entries. The short Lua preview is customer mail. A site sheet is evidence about the installed stock map. The brief defines scoring. When these disagree, reproduce the geometry, correct the brief and update the preview together.

**Designed** means the site and proposed tests have been compared offline. **Blocked** means a named prerequisite prevents the design from working. Mark **Ready to implement** after reproducing the site, resolving critical probes and reviewing the proposed tests. Mark **Built offline** after scene generation, harness and static checks. Mark **Playtested** with build, player count, timing, entry kit and outstanding issues. Keep the catalog and job header together.

### Translate the brief

1. Reproduce the named nodes in the installed map. Node IDs follow XML order. Use names, parents, object files and bounds to match imported content. Check neighbouring groups, hidden prefab contents and generated walls. Confirm soil, water, deck and stair levels on site. A survey diagram shows measurement limits only.
2. Paint stock targets in place. All labels, boxes, floor references, recovery pads, gauges, supply cabinets, spawn and handoff points are job-layer additions. Keep handoff reachable on foot after a collapse. Verify pad sizes on level ground outside all work and spawn zones. No new target geometry or staged vehicles are needed.
3. Convert world bounds to layer space. For each height or footprint use a separate zone, floor reference inside its X/Z bounds and the stated cap. Start just above the retained surface. Verify height fails at dispatch. Generate footprint grids at 0.25 m. Estimated cells include empty space and edge rounding. Require a nonzero occupied baseline and at most 2,048 generated cells per condition. Check a clean reference clearance and the first failing height or column count.
4. Tile each lane along Z with adjacent cells spanning the stated X and Y. Use the lane filter plus rubble test even on a strip starting clear. Split at slope changes. When a high strip overlaps a low test, inspect both. A height limit permits anything below the stripe. A footprint only counts occupied baseline columns. Never promise a through-route or intact floor on the strength of either test.
5. Group all required rows including any fire condition into one award and all bonus conditions into another. Check everything live at submission except completed drive history. Test a fresh obstruction after a pass, bonus loss, and solo completion without any optional equipment or asset. For bonus failure tell the player what was lost and let them finish. Use the host’s existing restart for a fresh attempt.
6. Before relying on new engine behaviour, create the reserved assumption entries and probes. The lead runs the game. Recheck the brief before changing objectives if a probe fails. Report genuinely shared changes separately.

### Framework dependencies

| Jobs | Additional test | Builder check |
|---|---|---|
| 9, 12, 18, 20 | `deliver` for each bonus item | Tag exactly one body per item and its core shape. Use opposing body-local extremities, ≥95% core, 2 s at rest inside the pad. Test each separately and all together. |
| 9, 10, 11, 13, 15, 16, 17, 19 | Fixed `seal` bonus | Use the exact count and keep values. Check initial pose, a displaced intact piece and a broken one. |
| 10, 13, 17, 20 | `fire` | One bounded volume per job. Test ignition, extinction and spread back before submission. |
| 14 | `circuit` bonus | Verify A112–A114, ordered entries while driving, final rest and replacement invalidation. |

**Cargo is the shared technical risk.** All five primary delivery candidates are stock prop vox nodes. The condition requires a body tag. A shape tag alone cannot establish delivery. Prototype #2555 first, preserving the stock transform and converting the loose prop to a single tagged dynamic body in the generated scene if necessary. Do not use the cash find edit. Verify the core belongs to the resolved body. #679 has two child joints, so test joint retention separately before relying on the sign. If a reusable edit is needed, have the lead add it once. Mark pads and counted pieces visibly.

No new condition kind is planned. Ordered inspections, phase-triggered fires, joint forklift/pallet detection, item replacement and multi-sweep submission are outside these designs. Do not delay independent jobs for them. The [objective rules](objective-rules.md) explain the current checks.

### Review and playtest

Have a fresh reviewer reproduce each scoring target and try to disprove the proposed solution before marking it ready. Ask whether a retained object makes success impossible, a clear job starts green, or one collapse erases every task. Try the quickest shortcut with the minimum kit. Keep solo and crew estimates separate from actual results. Prioritize jobs 9, 12, 14, 15, 17, 18 and 19 for short-run checks. If the stock work is too light, survey adjacent real work before expanding.

1. **Time the required work.** Use the [catalog targets](../MISSION_CATALOG.md#pacing-for-jobs-120). Time from gaining control to successful submission at minimum entry rank and default capacity. Record solo and four-player first successes separately, excluding retries, menus and loading. Log each work area's time, concurrent tasks, idle players, supplies spent, resets and the last obstruction. Record a separate full-bonus finish. Test a dry player at each cabinet and recovery after vehicle loss.

   If a crew finishes early, try the quickest collapse again. Expand an independent stock work area if that shortcut clears most of the job. If solo runs drag, shorten hauling or ease cleanup tolerances. Keep about 25% spare on the main consumable and adjust shared refills after measurement. Retest both crew sizes after changes.
2. **Run a campaign regression.** Check all 19 predecessors, rank 5 on a minimum job 2 finish, a 144-point required-only career, and a 204-point perfect career. Put rubble back in a cleared lane before handing in. Move a sealed piece intact, knock a plank into a lower floor's sample, destroy a bonus item, and try two simultaneous pickups and submissions. In solo and a local four-player lobby, cover join, death, reconnect, host abort, replay, return to HQ and full relaunch. Verify the host's saved bests, the one-time $35 Marina painting across both Marina jobs, and that base-campaign and guest saves remain independent. For in-engine smoke tests, use the project's installation and lobby procedure. [Playtest instructions](../INSTALL.txt) · [Original milestone plan](../PLAN.md)
