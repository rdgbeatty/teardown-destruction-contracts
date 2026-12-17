# Brief for a mission agent

You are building one Demolition Career contract (a Teardown mod) in your own
git worktree, in parallel with other agents building other contracts. The lead
session integrates your branch, runs the game and talks to the user.

Read, in order:

1. **`docs/MISSION_REFERENCE.md`**: files, interfaces, harness, map tools,
   engine facts and pitfalls, a worked example (job 6) and the checks to run.
   It replaces reading the framework source and the other docs.
2. `docs/MISSION_CATALOG.md`, your job's `docs/missions/<id>.md` and
   `docs/missions/objective-rules.md`.
3. Only if your work touches them: the topic files in `docs/assumptions/`, and
   `docs/HANDOFF.md` for project state.

## Scope for jobs 1–20

For jobs 1–8 use the [revision checklist](missions/implementation.md#revising-jobs-18).
The first seven jobs have live definitions. The revised briefs include a proposed
change and an embedded survey in the layer’s coordinate frame. Job 8 remains a
design pending its belt probe and design review.

For jobs 9–20 read the linked site survey and `docs/missions/implementation.md`.
The first step is to reproduce the targets and check the listed risks.
A node name or a proposed rectangle alone cannot prove a route or physics.
Record contradictions and resolve them against the stock map before building.
Use the probe range in your brief. Keep untested assumptions visible.

Use the updated job brief for the full required checklist. The Lua stub is
only an inbox preview. Mark official structures in place (reference §6).
Survey each proposed area against the map and record any substitutions.
Report separate solo and four-player estimates for required work, including
which tasks can overlap and what remains after the fastest collapse.
Flag untested timing for the lead.

## Hard rules

1. **Never launch Teardown** or run `tools/run_ingame.py`. Only the lead
   session runs the game, one launch at a time, because the user has to press
   Play. Write probes and in-game checks; the lead runs them.
2. **Edit only the files you own** (listed in your job brief; the usual set is
   in the reference, §2). Everything else is shared. Two shared edits are
   allowed:
   - one `#include` line at the end of `scripts/condition-files.lua` for a
     new kind;
   - the `/<id>.xml` line in `.gitignore` for your generated scene.

   For any other shared file (`scripts/objectives.lua`, `scripts/job.lua`,
   `tools/harness.py` and its parts, `career.lua`, another kind, the autorun
   `main.lua` ...), do not make the change: describe the exact change in your
   final report.
3. **Engine assumptions.** Follow reference §9. Behaviour that is not
   Verified goes in `docs/assumptions/job-<id>.md` as **Unverified**. Use the
   ID range your brief reserves, and add one probe scene per topic. Never
   model unverified behaviour in `tools/lua/mock_engine.lua`; stub it locally in
   your test, with the assumption ID in a comment.
4. **The offline checks stay green** after every step (reference §11). Add
   harness tests in `tools/tests/test_<id>.py`, plus `test_kind_<kind>.py`
   for a new kind.
5. **Commit** your work on your worktree's branch. Small commits are fine.
   End each message with
   `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Do not push,
   merge, or touch `main`.
6. **Make design choices yourself** on sound principles: single
   responsibility, and open/closed (new behaviour in new files). Explain them
   briefly in your report. Do not stop to ask questions; record open
   questions in the report.

## In-game checks the lead will run

The lead first runs your probes (`run_ingame.py assumptions --probes ...`). It
then launches your contract through the HQ terminal and checks that the scene
loads and `job init, error nil` is logged. In your report, list anything else
to check in game, for example a `DebugLog` line with baseline numbers that
your kind writes at load.

## Final report

Reply with:

- the branch name and commits;
- the files added or changed;
- the design of anything new (kinds, measurement method), a few sentences
  each;
- every assumption you added (ID, statement, probe scene);
- test results: the last lines of the offline checks;
- the shared-file changes you need from the lead;
- how long you estimate the job takes to play;
- open questions and risks.
