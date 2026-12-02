# Players, screens and the registry

| ID | Assumption | Status | Evidence | Test | Relied on by |
| --- | --- | --- | --- | --- | --- |
| A4 | In server code, player ID 0 (or no ID) means the host, for example `GetPlayerScreen()`, `InputPressed("interact")` and `SetPlayerScreen(s)`. In single player the host's ID is 1. | Verified 2026-11-30 | run 20261130-132754, probes `A4a`/`A4b` | probes `A4a`, `A4b` | `career.lua` solo inbox |
| A5 | A `#version 2` screen script gets `server`/`client` callbacks and can `ServerCall`. | **False** 2026-11-30 | log.txt: `Error compiling` for `terminal.lua` and the probe. `server` is nil in screen scripts, as in every stock screen script. This was why the dispatch computer did nothing. | `test_career.py` screen mode (no `server`, `client` or `shared`) | `terminal.lua` now uses `draw()` and the registry |
| A5a | A screen script's version 1 `draw()` runs. | Verified 2026-11-30 | run 20261130-133051 | probe `A5a`; `hq` plan (`terminal: draw`) | `terminal.lua` |
| A5b | A screen script reads `level.*` keys written by level scripts. | Verified 2026-11-30 | run 20261130-133051 | probe `A5b` | `terminal.lua` reads the published inbox |
| A5c | Level scripts read `level.*` keys a screen script writes. | Verified 2026-11-30 | run 20261130-133051 | probe `A5c` | terminal requests reach `career.lua` |
| A9 | `savegame.mod.<key>` persists to `savegame.xml`, filed under the mod's ID (`savegame/mod/<mod id>/<key>`). | Verified 2026-11-29 | Probe counter in `savegame.xml` under `local-demolition-career-probe` | `run_ingame.py` reads it | career record. The local copy (`local-demolition-career`) and the Workshop copy have separate career saves. |
| A10 | `DebugPrint` output does not reach `log.txt`. | Observed 2026-11-30 | the probe's `Phase 0` lines are missing from log.txt | none | the reason for `debuglog.lua`'s registry channel |
| A11 | `log.txt` restarts on each launch, is written to disk only when the game quits, and records load and compile errors without the Lua error text. | Observed 2026-11-30 | `Error compiling: .../career.lua` with no message. The log was empty on disk while the game ran. | `run_ingame.py` archives each run's log under `tools/runs/` | runner error report |
| A12 | `level.*` registry keys are shared by every script in a level, including client code, screens and global mods. | Verified 2026-11-30 | the autorun mod collects lines from career, terminal and probe scripts | `hq` and `assumptions` plans | `debuglog.lua`, autorun collector |
