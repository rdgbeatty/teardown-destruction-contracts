# Unattended test runner

| ID | Assumption | Status | Evidence |
| --- | --- | --- | --- |
| M1 | A global mod's script runs in the main menu. | **False** 2026-11-30 | The game sat in `MENU` for 67 s with the autorun mod active and recorded nothing. The script first ran when a level loaded. |
| M2 | `Command("mods.play", ...)` from a level script starts another mod's level. | **False** 2026-11-30 | run 20261130-131616: no level change in 20 s |
| M3 | Save keys set just before `Command("game.quit")` reach `savegame.xml`, and the quit is immediate. | Verified 2026-11-30 | every run. A runner-killed game loses that run's save data. |
| M4 | `steam://rungameid/1167630` starts Teardown with no Steam prompt. | Verified 2026-11-30 | every run |
| M5 | A local global mod is enabled once in the mod manager, and the setting persists. | Verified 2026-11-30 | log.txt: `Active mod: Demolition Career Autorun` |
| M7 | `options.intent` in `options.xml` makes the menu start a stock sandbox at launch. | **False** 2026-11-30 | the menu stayed idle; the engine does not load `options.intent` from `options.xml`. The file was restored byte for byte. |
| M8 | The flashing-lights warning can be skipped without input. | **False** | `data/ui/splash.lua` waits for `InputPressed("any")` after about 5 s. Game files are not modified. |
| M8b | A Left Shift sent with `keybd_event`, only while `teardown.exe` owns the foreground window, passes the warning. | Verified 2026-11-30 | `SPLASH -> MENU_LOADING` at 8.3 s instead of 18 to 20 s by hand. The guard skipped Explorer, Bambu Studio and the terminal. |
| M9 | `MOD/` in `StartLevel` called from a global mod's script is the level's mod. | **False**, useful | It is the calling script's mod: the autorun mod's own `assumptions.xml` loads, and the new level belongs to the autorun mod. Engine probes therefore live in the autorun mod and run from any mod's level. |

The runner therefore needs one manual input per run: Play on the mod it names.
Everything else is automatic: the warning keystroke, scene loads, checks, quit and report.
