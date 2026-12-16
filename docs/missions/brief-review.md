## Review of the mission briefs: what went wrong with job 8

*Written 2026-12-16 for the agent that will make a full pass over the mission briefs (jobs 8 to 20). The user's verdict on the old job 8 brief: the "rollers" were a hallucination, and the user does not want the design bent to fit it. They want a handful of fun, engaging destruction missions built from what the maps really contain. Job 8 was redesigned from the map in [rockfishline.md](rockfishline.md). This file says how the old brief went wrong, so the same thing can be caught in the others.*

### How the old brief was built

Each pass rewrote the text of the pass before it, and no pass looked at the map until the last one.

1. **Catalog line (9b12092).** "Retire the end of the `fishes_conveyor` in `fish_sorting`. Paint a receiving pen on the floor and mark two removable belt sections with bright rollers." The rollers were *paint*, markers for two belt sections that were to be the cargo. The text named the fish group as if it were the conveyor.
2. **Landmark audit (2026-12-05).** Job 8 row: "the conveyor belts themselves (jointed props) and boardwalk planks; `fishes_conveyor` is the fish on them." Two of its three claims were over-generalized. Only the four discharge sections are jointed; the feed, riser and roof run are static. The "boardwalk planks" were the loading-bay awning. The real boardwalk is in the `harbor` group, not in `fish_sorting` at all.
3. **Expansion pass (1ebf1ec).** This pass was asked for more required work and solo and co-op pacing. It turned the paint into objects ("Recover either of two marked rollers with its outer seal intact", "Keep the roller cores mobile", "The delicate outer seals determine intact delivery"). It also pasted the audit's correction in as an instruction ("Mark three distinct runs ... on the jointed belts themselves. The `fishes_conveyor` group names the fish."). It added a dock, a receiving pen and a 2.5 × 2.5 m loader lane "from the dock past all three runs", and garbled the awning into "Keep the boardwalk under the survey".
4. **Survey (bf0a26e).** The first look at the map found no rollers, no pen and no dock. It recorded the gap as "a design call" and left the brief standing.

### Failure patterns, with job 8 evidence

| Pattern | In job 8 | How to catch it |
| --- | --- | --- |
| **Paraphrase drift.** An authored marker or stand-in becomes a required stock object after a rewrite | "mark ... belt sections with bright rollers" became "recover either of two marked rollers" with seals and cores | For each noun the brief scores (target, cargo, seal, pen, route end), cite a stock node (`#id`, bounds) or say it is job-layer paint, trigger, cabinet or spawn. Anything else is invented |
| **Names read as meaning** | `fishes_conveyor` taken as the conveyor; the audit's "boardwalk" was an awning | Read what a node *is* (`maptools tree`, `audit`), not what its name suggests |
| **Review notes pasted in as rules** | "The `fishes_conveyor` group names the fish" as a numbered requirement | Every sentence in "Required" should map to a condition kind and its fields. A sentence that maps to none is a note or an error |
| **Template escalation.** Work is added by clause count | Each item has a footprint %, a W × H lane and "include the turn", whatever the site | Size the work from material on the map (metres of steel, props to clear, levels), not from clauses. [Missions longer](../MISSION_CATALOG.md#pacing-for-jobs-720) means more real work, not more rules |
| **Vehicles placed without checking access** | A loader lane into a hall whose floor is 0.9 m above the ground the forklift stands on | Check step heights, door widths and gates along every vehicle route |
| **Mechanics the framework lacks, stated as routine** | "Either of two" deliveries (the `deliver` kind is one item and `permanentLoss`); "losing both must offer a retry" (no item reset exists); "catch a roller with the loader" | Name the kind for each condition. If none fits, write "needs a new kind" and say why, so the user sees the cost |
| **Geometry that contradicts the test** | "Lower to 0.8 m above their own decks" for a feed belt that stands 1.1 m above its floor (a 0.3 m job), and a discharge run that is mostly on a roof deck | Measure the target against the threshold before writing the number |
| **The site's real hook missed** | The chute is jointed to the public boardwalk, and roof scrap lands in the yard: the best physics puzzle on the site, which no pass mentioned | Before writing rules, list what can fall on what. Fun in these jobs comes from where things land |
| **Contradicts the project's own rules** | Rollers needed custom props, against "use official map geometry ... never build replacement ... demolition targets" | Check every brief against the catalog's rules: stock targets marked in place, and only movable stock cargo staged |

### Root cause

The briefs were written from landmark names and a one-line audit, then expanded to meet pacing targets, all before anyone surveyed the site. Each rewrite treated the previous text as fact. The survey came last and recorded blockers instead of sending the brief back. Survey first, then write the rules from what the survey found.

### Checklist for each brief in the pass

1. Survey the landmark (`maptools.py audit`, `tree`, `box`, `plan`; the heightmap for ground heights, as in A122). Write down the levels, doors, step heights, static and prop parts and joints.
2. For each scored noun, give a stock `#id` or mark it as job-layer authored. Remove anything else, or replace it with a real stock equivalent and record the substitution.
3. Map each required sentence to `height`, `footprint`, `lane`, `seal`, `deliver`, `bays`, `fire`, `seededfire` or `circuit`, with its fields. Flag anything that needs a new kind or a core change.
4. Check each threshold against the measured geometry (heights above floor, footprint column count under 2,048, lane width against door width).
5. Check that the kit at the job's minimum points can do the work (materials: soft, medium, hard; see `MakeHole` in `script_defs.lua`). Material palettes have not been decoded. Mark this as an assumption and probe it.
6. Name the site's physical hook: what falls on what, and what the crew must protect. Write a one-paragraph design intent.
7. Estimate solo and four-player time from the work, and keep the catalog budgets (required and bonus points per job).
8. Keep a "Design choices to confirm" list for the user, rather than deciding silently.

### Leads in the other briefs

These come from a name search only (`maptools.py find <map> <name>`), which misses unnamed nodes. Treat them as leads, not findings.

- **Job 18 `rockthreeshifts`.** "Recover the intact marked winch": no node matches `winch` on Hollowrock. "Three dock bollard seals": no `bollard`, though there are `dockingpole` vox nodes. This looks like the roller pattern.
- **Job 20 `quilezsignoff`.** "The second, fragile stamp die": no `stamp` or `die` match on Quilez Security.
- **Job 9 `fruststage`.** "Tagged speaker cabinet": two `speaker` vox nodes exist, so check that one is movable cargo. The audit's "jointed lighting truss" does not match `truss` by name; find its node.
- **Jobs 16 and 17.** "Mark three existing obstructions" and "Mark two existing stall-sized structures or frontage sections" are placeholders. The author did not know what stands there.
- **Jobs 10, 11 and 13** already have surveys that found gaps: the tents are 130 m apart; the factory walls are `walls.lua`, so openings are invisible offline; the second stair-side partition is missing. Resolve these from the map, not by adding rules.
- Every brief from job 9 on repeats the template (footprint %, W × H lane, "include the turn"). Check that each lane has a real purpose and a vehicle or walker that can use it.
