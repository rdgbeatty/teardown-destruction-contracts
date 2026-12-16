# Overnight economy implementation

## Paste into Claude Code from the mod root

> Take the lead on implementing the Demolition Career economy. Read AGENTS.md, docs/ECONOMY.md and docs/ECONOMY_HANDOFF.md. Work autonomously through the queue below for up to five hours from start, within the current subscription allowance. Write code and tests, run checks and commit completed work. Continue to the next milestone after each green checkpoint. Do not stop at a plan or wait for me to playtest. I will be asleep. Keep a short progress log so another session can resume. Leave a morning report with commits, test results, unverified behavior and the next action.

## Assignment

You own the shared framework for this task. The separate mission-worker brief applies to individual mission builds. Leave jobs 7–20 as stubs. Preserve existing objectives, scoring, stock geometry and player saves. Use the working tree's instructions for git and Python. Inspect status before editing and keep unrelated changes out of commits.

The design in [ECONOMY.md](ECONOMY.md) resolves policy questions. Treat the time boxes as planning estimates. Work down the queue, move unused time forward and reserve the last 25 minutes for verification and handoff. Check time and available usage at checkpoints. Use subscription capacity only. No paid overages, API fallback, permission bypass or automatic restart after reset. Finish early if the queue is complete or the allowance is running low. Keep personal usage data out of git.

Do not launch Teardown, invoke `run_ingame.py`, edit installed game files, edit real saves or require user input overnight. If an engine fact is unknown, record it as Unverified using [the assumptions index](ASSUMPTIONS.md), prepare a probe or manual procedure and continue independent work. Leave speculative purchase types disabled. If an action requires unavailable permission, log it and proceed with authorized work.

## Work queue

### 1. Earn and retain cash · 55 minutes

- Trace `scripts/record.lua`, `contracts.lua`, `job.lua`, `office.lua`, `valuables.lua` and includes in `career.lua`. Read the harness conventions in [the mission reference](MISSION_REFERENCE.md) and the existing career-loop tests. Build the pure economy module, ID-keyed payout table and compatibility tests.
- Wire settlement into successful handoff and HQ catch-up. Add fee, bonus and rank lines to the result in `hud.lua`. Show outstanding amounts in the inbox. Keep the existing score display and auto-return readable. Show any catch-up credit at HQ.
- Prove that repeated HQ entry, a worse replay, bonus improvement, failed handoff, abort after pickup, repeated submission and multiple newly crossed rank thresholds conserve cash. Check the $160 migration example. Include malformed and future-version saves with zero writes.

### 2. Buy and apply upgrades · 55 minutes

- Build server offers, validation, revision checking and one-write purchase handling. Connect effective capacity to `scripts/supplies.lua` and existing crew accounting. Use the actual rank and upgrade definitions. Keep unsupported rows read-only. The capacity path is the first playable candidate. Verify it offline and flag engine confirmation before release.
- Test a first purchase at exactly $100, a repeat of the same request, insufficient cash, cap, bad row, stale quote, locked item and purchase during launch. Reload into job 3 and verify 30 fuel after one step. Check starter-only replays, default players, two-player allocation, cabinet transfers, death, late join and reconnect. Assert no extra stock or base-save writes.

### 3. Make the loop usable · 70 minutes

- Connect `scripts/office-ui.lua`, `terminal.lua`, `office.lua` and `career.lua`. Implement the solo terminal first, then pause and co-op. Add Equipment, quote, confirm, cancel, success and error states. Publish fresh balances. Keep focus guards, separate guest selection, host authority and mail controls. Verify a confirmation cannot launch a contract or mark mail read.
- Exercise all three input paths using the existing harness. Include a guest attempting to spend, two rapid confirmations, a stale screen, focus loss, leaving the computer, paging and returning to dispatch. Add an end-to-end test from new career through jobs 1 and 2, purchase, relaunch and job 3. This is the priority deliverable if time is tight.

### 4. Give players a reason to explore · 65 minutes

- Audit available map XML and resolved instances for valuable IDs, amounts, removable bodies and duplicates. Separate directly observed data from unresolved instances. Report totals by unique map. Use `tools/MAPTOOLS.md` and existing scene-spec helpers. Keep generated scenes, game assets and local paths out of commits.
- Implement shared placement manifests for Marina and Beach with safe stock-body tags, new find descriptions, location counts and clues. Keep the painting. Verify both current scene specs build and leave a reusable hook for their return visits. Never change the controller to award money for an absent object.
- Test two players competing for one item, two different items in one tick, pickup followed by settlement, breakage and retry, reload, and shared IDs across visits using fixtures. No fixture should require imported assets in a clean checkout. Record uncertain placements for inspection.

### 5. Balance and harden · 30 minutes

- Add a repeatable offline report for all 20 jobs using each mission's actual points, economy table, installed prices and thresholds. Compare the four routes in the design. Show cumulative cash before each job, first affordable purchases and how many supported steps can be bought. Separate proposed finds from verified ones. Include an invariant for cash earned minus spending and a regression for 144/204 points.
- If ahead, expand the find audit and safe placements to the other four playable maps, one verified scene at a time. Add tests for interrupted sessions and prepare runtime probes for other upgrade properties. Prioritize finishing and testing earlier milestones over extra features.

### 6. Morning handoff · last 25 minutes

Run the checks below. Record the last passing commit, changed files, test totals, actual collectible counts, remaining gaps and the first failing case or next task in `docs/HANDOFF.md`. Update the economy status and distinguish offline results from engine evidence. Commit and push completed green work per AGENTS.md. If interrupted, preserve incomplete work separately from green commits and document its state. Never discard user changes.

## Checks at each checkpoint

Run focused tests while iterating and the full offline checks before each completed commit. Follow the repository's module export and globals rules. Keep the shared mock limited to verified engine behavior.

```bash
V=~/.demolition-career-venv/bin/python
"$V" tools/check_globals.py &&
"$V" tools/check_globals.py --mod tools/autorun &&
"$V" tools/test_career.py &&
"$V" tools/test_autorun.py &&
git diff --check
```

For scene edits also run `"$V" tools/career_scene.py --check` with local imports. Check `git status --short` for generated files. If a dependency is absent, record exactly which checks were skipped.

## Morning playtest on a disposable profile

1. Complete jobs 1 and 2 without bonuses or finds. Confirm 5 points and $100. Buy one fuel step. Expect $0 and 30 fuel in job 3 after restarting.
2. Replay Marina. Collect the painting and abort. Expect $35 and no second painting. Improve the first job to perfect for another $25. Repeat for $0. Check that the original campaign save is untouched.
3. Collect a new find on each pilot map. Verify the approach, clue, highlight and count, then replay and check that removal leaves objectives unchanged.
4. In co-op, try a guest purchase, then a host purchase. Verify one debit, one shared starting allocation and no extra stock after reconnect. Inspect UI scaling, controller navigation and stale price feedback.

## Progress log

- 2026-12-15 · Milestones 1–3 (offline green): `scripts/economy.lua` (payout table, settlement, HQ catch-up, offers, purchase), wired into `job.lua`, `office.lua`, `supplies.lua`, `hud.lua`, `office-ui.lua`, `terminal.lua`. Tests: `tools/tests/test_economy.py`. Engine rows: [A100–A103](assumptions/economy.md). Not run in game.
- 2026-12-15 · Milestone 4 (offline green): finds. Audit (`tools/valuables_audit.py`): the ten installed maps hold one directly tagged valuable, `marina_painting1` ($35); `BUILT-IN/` prefab instances are not on disk and stay unresolved (counts per map in the tool's output). Placed four finds each ($50/$100/$150/$200) on loose stock props at Marina and Muratori Beach through the scene builder's new `find` edit (`tools/scenes/_finds.py`, mirrored in `scripts/finds.lua`); jobs 7 and 12 share the pools via `find_edits(<map>)`. Inbox and job HUD show finds left and a clue. Tests: `tools/tests/test_finds.py`. Rows A104–A106. Not run in game.
- 2026-12-15 · Milestone 5 (offline green): `tools/economy_report.py` walks the four routes with the real `economy.lua`, the installed shop and each contract's points (stubs use their declared budgets); `tools/tests/test_economy_report.py` pins the route totals ($8,000 / $13,035 / $22,500 / $27,535), 144/204 points and cash conservation. Finding: both bonus routes buy every supported capacity step ($15,450) and still end with $7,050 (no finds) to $12,085 left. Once only capacity is for sale, the late rank money has nothing to buy. Revisit before release: verify more upgrade properties (A100 pattern) or trim the late rank cash.
