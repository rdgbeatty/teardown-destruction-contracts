# Career economy

Proposed implementation for the [overnight handoff](ECONOMY_HANDOFF.md).

**Status (2026-12-15):** contract cash, rank cash, HQ catch-up and the capacity shop are implemented and pass the offline tests (`tools/tests/test_economy.py`). None of it has been run in game; see [A100–A103](assumptions/economy.md). It sets the policy for [plan §3](PLAN.md#3-add-career-tools-upgrades-and-valuables).

## What the player experiences

1. Read a contract at HQ. See the points, outstanding fee, optional bonus and how many finds remain at that location.
2. Decide whether to search before demolition. A valuable pays immediately, even if the crew later abandons the job. A broken find returns next attempt unless collected.
3. Hand in the job. See points gained, new unlocks, fee, bonus, rank cash and closing balance. Label finds as already banked. Replays show what is still available.
4. Return to HQ and choose a permanent upgrade or save for the next unlock. The host's purchases benefit everyone on the next dispatch. Starting supplies replenish each job for free.

For example, finishing the first two required jobs earns 5 points and $100. The player can buy the first fuel upgrade immediately, taking capacity from 20 to 30 for job 3. Finding the Marina painting leaves $35 after that purchase. Completing both bonuses leaves another $50. A player who skipped exploring can still finish every job.

## Income

Keep sequential mail, the sum of contract bests, automatic tool unlocks and the existing 144 required / 204 perfect points. Money never buys points or access. Use these proposed dollar amounts per job, keyed by stable ID in one table. Freeze amounts once released. Catch missing or duplicate IDs in tests.

| Jobs | First completion | First full bonus | Cumulative fees | Cumulative fees with bonuses |
| --- | ---: | ---: | ---: | ---: |
| 1–2 | $50 | $25 | $100 | $150 |
| 3–6 | $100 | $50 | $500 | $750 |
| 7–11 | $200 | $100 | $1,500 | $2,250 |
| 12–16 | $300 | $150 | $3,000 | $4,500 |
| 17–20 | $500 | $250 | $5,000 | $7,500 |

- A successful first perfect run pays both amounts. An improved replay pays just the missing bonus. Equal or worse replays, aborted jobs and failed submissions earn no new contract cash. Keep any collected valuables. Never multiply payouts by player count.
- Read cash ranks from installed `gRanks`. Automatically credit every newly eligible threshold with settlement. Current thresholds pay $1,000 at 130, $2,000 at 140, $3,000 at 160, $4,000 at 180 and $5,000 at 200. Show the award in the receipt. Automatic credit replaces the proposed physical HQ cash pickup. Tool ranks still grant tools automatically.
- Keep supplies in the field separate from money. No upkeep, per-use charges, selling, repeat farming or paid retries. Preserve meaningful choices by keeping stock prices. A completionist still has several upgrades to prioritize.

### Exploration budget

An offline scan of the ten installed editable maps' top-level `main.xml` files found only `marina_painting1` ($35) directly on a body. Instances and runtime contents need auditing. See [research §7](RESEARCH.md#7-can-valuables-use-the-mods-persistence). Do not promise collectibles the loaded scene lacks.

Target **$500 per unique map** across ten locations, plus the original painting. Start with four finds worth $50, $100, $150 and $200. Count additional discovered stock finds toward that $500 before filling gaps. Preserve their exact IDs, values and locations. Report overages. A second contract on the same map shares the same pool.

| Find | Placement principle |
| --- | --- |
| $50 | A short detour visible from a normal approach, teaching the pickup highlight |
| $100 | A believable object in a side room a player might overlook |
| $150 | A clue in the environment leads to an upper floor or back room |
| $200 | A short access puzzle with a nearby visual clue and a solo solution at the first visit's minimum rank |

Pilot Marina and Muratori Beach. Give each find a specific name and location note for testers. Prefer small, loose, nonessential stock props tagged in place via the scene spec. Inspect that the **body** can be removed safely. Avoid joints, seals, shared structures, cargo, supply routes, footprint baselines and anything that changes an objective when deleted. Preserve the stock geometry rule. If there is no safe candidate, document the gap. Use the same placement helper across variants and IDs like `dc_westpointmarina_ledger`. Never derive identity from body handles, scene order or job ID. Reuse the existing notification and nearby highlight. Show a location total and a broad clue, with no permanent waypoint.

### Balance checks

The local `data/tools.lua` has 29 upgrade rows. Summing the step counts times prices gives $32,450 for all rows, including $15,450 for capacity rows. Recompute against the installed build in a report. These are reference budgets, not guaranteed shop availability. With the planned $5,035 in finds, gross lifetime income before spending is as follows.

| Route through job 20 | Contracts | Ranks | Finds | Total |
| --- | ---: | ---: | ---: | ---: |
| Required only | $5,000 | $3,000 | $0 | $8,000 |
| Required and all finds | $5,000 | $3,000 | $5,035 | $13,035 |
| All bonuses, no finds | $7,500 | $15,000 | $0 | $22,500 |
| Everything | $7,500 | $15,000 | $5,035 | $27,535 |

The final $12,000 of optional rank money arrives late. It mainly funds replays. Inspect balances **before** jobs 7, 12, 17 and 20 as well as the final total. In playtests compare a no-purchase run with a crew spending early. If upgraded crews trivialize a job, adjust the independent work areas using the [catalog](MISSION_CATALOG.md). If the shop runs out of supported purchases, revisit income before release. Keep the minimum route viable.

## Implementation boundaries

### One host record

Keep `savegame.mod.demolitioncareer.record` and its version 1 integer fields. Missing keys mean zero. Keep `cash`, `best.*`, `latest.*`, `gained.*`, mail and the existing hex-encoded valuable keys intact. Add only compatible fields.

| Key | Meaning |
| --- | --- |
| `paid.<id>` | 0 unpaid, 1 fee paid, 2 fee and bonus paid |
| `rankcash.<score>` | 1 once credited |
| `upgrade.<tool>.<property>` | Purchased step count, never the runtime value |
| `shoprev` | Monotonic revision incremented on each successful purchase |

Use lower-case safe IDs compatible with the parser. Validate against the catalog. Preserve unknown well-formed fields. Fail closed on unreadable or unsupported records, invalid amounts or impossible owned steps. Do not reset the career. Never write base campaign keys. Keep purchases and collected flags out of transient level state.

Implement a pure economy module for reward eligibility, reconciliation, shop offers and purchase validation. Keep engine I/O in the existing server modules. Register exports with the globals checker and include the module once after its dependencies. The screen consumes published data and needs no save access.

**Settlement algorithm**

1. Read the latest valid record immediately before mutation. On a successful submission update best, latest and gained using the current logic in `scripts/job.lua`. Compute the eligible tier from best versus the sum of required awards and the full award total. Use the declared required/bonus budgets for future stubs. Validate positive totals. Never grant income for an unplayed job.
2. For every eligible contract, credit each tier above its saved paid tier exactly once. Then compute score from bests and credit each eligible unclaimed cash rank. Return an itemized receipt. Separate arrears from the current job.
3. Commit all changes with **one** `CareerRecord.write`. Publish the receipt after success. A second submission must leave both cash and claims unchanged. Keep existing completion guards and transition behavior.
4. Run the same reconciliation on HQ entry before publishing, even on an old save. Write only if changed. Show a one-time catch-up summary. A legacy record with perfect job 1, required job 2 and $35 in cash becomes $160, with the painting flag untouched. Reopening HQ remains $160. Never infer prior payment from cash on hand.

Keep `Valuables.take` as an immediate independent transaction. Re-read the current record for each pickup, mail change, purchase and settlement. Do not retain a stale writable copy across ticks or yield between read and write. Restore visibility from saved claims on supported reloads. Keep quicksave disabled pending engine verification.

### HQ shop

- Add an Equipment tab to the solo terminal, solo pause inbox and co-op computer. Preserve mail selection, paging and launch behavior. Show balance, next unlock, owned value → next value, price, and a clear locked, unavailable, unaffordable or maxed state. Show the cash remaining after a purchase. One deliberate confirmation buys one step. Disable repeat input while pending. Guests browse read-only.
- Build ordered offers from `gRanks` and `gTools` on the server. For each supported property use default + owned steps × step, capped at max. Use the installed per-step price. Start with capacity. Keep other properties unavailable until their runtime effect has been verified. Do not charge for an unverified effect.
- Publish display rows and revision under `Contracts.officeKey` via `Office.publish`. Keep display selection per viewer. The solo screen is a separate version 1 script. Extend the focused request parser in `office.lua` and sender in `terminal.lua` together. Use a distinct buy action with a bounded row ID and revision, e.g. `buy:3_7`. Resolve against the same stable server row order. Invalidate stale quotes on catalog changes. The solo pause action retains its HQ and focus guards. Co-op uses server-observed player input, distance, active viewer and `IsPlayerHost`. Do not trust a client-supplied player ID.
- In HQ only, reject pending transitions, malformed or stale requests, invalid viewer, locked tool, unsupported property, cap, bad price and insufficient funds. Recompute eligibility, cost and next step from authoritative data and the latest record. Debit, increment the step and advance revision in one write. Republish and acknowledge success or explain rejection. Two requests for the same revision can debit at most once. A rejection changes nothing.
- At dispatch, `Supplies.prepareKit` uses effective capacity for the runtime maximum, player carry limit and **one** crew-wide starting allocation. Respect `earnedTools`. Jobs 1–2 retain the starter kit on replay. Cabinet quantities stay fixed. Reconnect, death and late join never refill the whole stock. Keep equipment purchases permanent across relaunch and independent of guest careers. Verify runtime behavior on a disposable profile.
