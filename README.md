# Demolition Career

A Teardown content mod: take demolition contracts from a dispatch computer at
headquarters, clear official Tuxedo Labs maps to a spec, and build a career,
solo or with a crew.

## Setup

1. Clone into Teardown's local mods folder (`Documents/Teardown/mods/Demolition Career`).
2. Rebuild the map content, which is not in this repository because it belongs
   to Tuxedo Labs and ships with the game. From WSL or any Python 3:

   ```
   python3 tools/career_scene.py --import
   ```

   This copies each official editable map the career uses into `maps/` and
   writes the career scene files (`marina.xml`, `beach.xml`, ...).
3. Start Teardown and press Play on **Demolition Career**.

## Development

Read `docs/HANDOFF.md` first. The offline checks need the `lupa` package. Its
venv lives in the home folder, not the repo, because OneDrive syncs this folder:

```
python3 -m venv ~/.demolition-career-venv && ~/.demolition-career-venv/bin/pip install lupa uv
V=~/.demolition-career-venv/bin/python
$V tools/check_globals.py
$V tools/test_career.py
$V tools/test_autorun.py
```

West Point Marina, Muratori Beach and the other maps are by Tuxedo Labs.
