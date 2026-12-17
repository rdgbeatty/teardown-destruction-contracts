# Engine assumptions

Everything the mod believes about Teardown's engine, with its evidence and the
test that checks it. The offline tools (`tools/tdlua.py`, `test_career.py`,
`check_globals.py`) model only the behaviour listed here. Three bugs came from
engine beliefs that the mock engine shared and the real engine did not:
`MOD/` includes, text-pasted includes, and version 2 screen scripts.

## Workflow

1. Before building on a new engine behaviour, add it to its topic file as **Unverified**.
2. Write a probe that prints `PASS <id>` or `FAIL <id>`. Engine probes are
   scenes of the autorun mod, whose source is `tools/autorun/` (the runner
   deploys it to `../Demolition Career Autorun/`). One scene per probe:
   `tools/autorun/probes/<name>.xml` with an `expect: <ids>` comment, scripts
   under `tools/autorun/scripts/assume/`, and `ProbeLog.result(source, id,
   passed, detail)` for each result. New probes are found automatically.
   Mod smoke tests are plan steps in `tools/run_ingame.py`.
3. Run it with `python3 tools/run_ingame.py assumptions --probes <name>` and
   press Play on the mod the runner names. Record the result, date and run ID.
   Only the lead session runs the game; sub-agents add the row and the probe
   and leave the status Unverified.
4. Only then model the behaviour in the offline tools (`tools/lua/mock_engine.lua`
   `ENGINE`). Until then a test may stub the call locally with
   `Engine(..., extra_lua=...)`, naming the assumption ID in a comment.

Status values: **Verified** (seen in game), **False** (seen in game not to
hold), **Supported** (stock code or documentation agrees, not yet seen in
game), **Unverified**.

## Mission jobs 3 to 6

New engine behaviour that a job relies on goes in its own file in `docs/assumptions/`, with IDs
from its reserved range, so parallel work does not collide. Status starts as
**Unverified**; the lead session runs the probes.

## Index

| Topic | IDs |
| --- | --- |
| [Script loading](assumptions/script-loading.md) | A1, A2, A3, A6, A7, A8, A14, A16, A15, A17, A13 |
| [Players, screens and the registry](assumptions/players-screens-registry.md) | A4, A5, A5a, A5b, A5c, A9, A10, A11, A12 |
| [Objective measurement](assumptions/objective-measurement.md) | A18 |
| [Unattended test runner](assumptions/test-runner.md) | M1, M2, M3, M4, M5, M7, M8, M8b, M9 |
| [Job 3 · leeboatslot (A30 to A39)](assumptions/job-leeboatslot.md) | A280, A30, A31, A32, A33, A34a, A34b |
| [Job 4 · villaglass and the footprint kind (A40 to A49)](assumptions/job-villaglass.md) | A290, A40, A41, A42, A43, A44, A45, A46 |
| [Job 5 · mallaisle and the deliver kind (A50 to A59)](assumptions/job-mallaisle.md) | A300, A50, A51, A52, A53, A54, A55 |
| [Job 6 · cullbus (A60 to A69)](assumptions/job-cullbus.md) | A310 to A313, A60, A61, A62, A63, A64, A65, A66 |
| [Stock structures (A70 to A79)](assumptions/stock-structures.md) | A70, A71, A72, A73, A74, A75, A76, A77, A78, A79 |
| [Rubble height and instant feedback (A80 to A89)](assumptions/rubble-height.md) | A80, A81, A82, A83, A84, A85, A86, A87, A88, A89 |
| [Stock-target rework of jobs 1 to 5 (A90 to A99)](assumptions/stock-rework.md) | A90 to A94 |
| [Career economy (A100 to A109)](assumptions/economy.md) | A100 to A106 |
| [Seeded fires and drive circuits (A110 to A119)](assumptions/kinds-fire-circuit.md) | A110 to A114 |
| [Job 7 · marinaboatdoor (A120 to A129)](assumptions/job-marinaboatdoor.md) | A320, A120 to A129 |
| [Job 1 · marinaclearance](assumptions/job-marinaclearance.md) | A260 |
| [Job 2 · beachshade](assumptions/job-beachshade.md) | A270 |
| [Job 8 · rockfishline](assumptions/job-rockfishline.md) | A130 to A138 |
| [Job 10 · islatents](assumptions/job-islatents.md) | A150 to A157 |
| [Job 11 · quilezbypass](assumptions/job-quilezbypass.md) | A160 to A162 |
| [Job 12 · beachbar](assumptions/job-beachbar.md) | A170 and A171 |
| [Job 13 · leeoffice](assumptions/job-leeoffice.md) | A180 to A184 |
| [Job 14 · villapitlane](assumptions/job-villapitlane.md) | A190 to A198 |
| [Job 15 · cullhalfhouse](assumptions/job-cullhalfhouse.md) | A200 to A202 |
| [Job 9 · fruststage](assumptions/job-fruststage.md) | A140 to A147 |
| [Job 16 · islaslipway](assumptions/job-islaslipway.md) | A210 to A213 |
| [Job 17 · frustmarket](assumptions/job-frustmarket.md) | A220 to A228 |
| [Job 18 · rockthreeshifts](assumptions/job-rockthreeshifts.md) | A230 and A231 |
| [Job 19 · mallreopen](assumptions/job-mallreopen.md) | A240 to A243 |
| [Job 20 · quilezsignoff](assumptions/job-quilezsignoff.md) | A250 to A254 |
