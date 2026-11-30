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

Read `docs/HANDOFF.md` first. The offline checks need the `lupa` package:

```
python3 -m venv .venv && .venv/bin/pip install lupa
.venv/bin/python tools/check_globals.py
.venv/bin/python tools/test_career.py
.venv/bin/python tools/test_autorun.py
```

West Point Marina, Muratori Beach and the other maps are by Tuxedo Labs.
