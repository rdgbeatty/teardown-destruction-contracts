# Demolition Career (Teardown content mod)
- Read `docs/HANDOFF.md` first (state, design rules, module table); `docs/MISSION_REFERENCE.md` (interfaces, harness, pitfalls). Do not duplicate them here.
- `scripts/` mod Lua; `<id>-site.xml` committed job layers; `tools/` Python tooling and tests; `tools/lua/` test Lua; `tools/autorun/` in-game probe mod.
- `maps/` and generated scene XML are Tuxedo Labs copies: never commit or hand-edit.
- Engine behaviour counts only once verified in game (`docs/ASSUMPTIONS.md`).
- Do not fix things playtesting has not asked for.
- Languages, venv, API definitions: `mem:tech_stack`. Running tools and game: `mem:suggested_commands`.
- Before editing code: `mem:conventions`. Before declaring done: `mem:task_completion`.