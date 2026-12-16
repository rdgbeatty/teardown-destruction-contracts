# Stock-target rework of jobs 1 to 5 (A90 to A99)

On 2026-12-15 jobs 1 to 5 were moved onto official map geometry, as job 6
was (cullbus). These rows hold what the reworked jobs rely on that no probe
or job run has shown yet. Materials of voxscript-built walls come from reading
the voxscripts and their brush names; the brush palettes' materials were not
decoded (as for A64).

| ID | Assumption | Status | Evidence | Test | Relied on by |
| --- | --- | --- | --- | --- | --- |
| A90 | West Point Marina's stock picnic shed (`walls.lua` with the `wood_panel_blue` outer brush and a wood plank lining, `broofonly.lua` plaster roof on wood laths) breaks with the sledge, and its `foundation.lua` masonry slab does not, so the floor survives as the measuring datum. The arrival on the park plateau (y 10.9, beside a stock deathmatch spawn) is walkable ground that reaches the shed. | Unverified | offline only: the voxscripts and the map's parameters; soft = glass, foliage, dirt, wood, plaster, plastic (`script_defs.lua` `MakeHole`) | `run_ingame.py jobs --jobs marinaclearance` (`job init, error nil`, the shed-floor footprint baseline near 288 columns), then hand play | marinaclearance route (sledge only) and its arrival |
| A91 | Muratori Beach's sun deck furniture, hanging shade and lamp are props the sledge knocks down or breaks; the `hut_props.vox` sunwall screens break with the sledge; the shade's log beam (a prop, y 7.6..7.9, 3.4 m above the deck) comes down when the crew hits or pulls the shade, without the job needing anything but the sledge. The two stock roof posts tagged by `tools/scenes/beach.py` (static `wood_3x3_log` voxboxes, one turned 90 degrees about z) are found by `FindShapes` with their full voxel counts, so the seal kind loads 2. | Unverified | offline only: the map's props and joints (`maptools.py audit muratoribeach shade`); A65 covers tags on stock voxboxes for job 6, also unverified | `run_ingame.py jobs --jobs beachshade` (`job init, error nil`), then hand play | beachshade route (sledge only) and its bonus seals |
