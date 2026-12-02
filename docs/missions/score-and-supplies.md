## Score and supplies

| After job | Required points to date | Maximum to date | What the required route gives the next crew |
| --- | ---: | ---: | --- |
| 1 | 2 | 3 | Starter kit for Muratori Beach |
| 2 | 5 | 7 | Blowtorch for the fishing house |
| 6 | 23 | 32 | Shotgun, planks and pipe bombs by the Marina return |
| 11 | 57 | 80 | Bombs and wire by the bar-roof salvage |
| 16 | 101 | 143 | Heavy demolition tools by the final four contracts |
| 20 | 144 | 204 | All stock tool thresholds passed. The 200-point rank allows four missed bonus points. |

Use the installed rank thresholds and upgrade defaults. Award one best per contract, with the run's primary bundle plus its earned bonus. Read the existing `best.marinaclearance` when opening job 2 on an MVP save. Replays can raise a best and unlock rank tools early. Every job's prerequisite is the preceding completion, including when the player earns zero bonus points. The campaign offers 144 required points and 60 optional, including Marina. Weighted bundles compress the research plan's 204-point career into twenty jobs. [Stock ranks](file:///C:/Program%20Files%20(x86)/Steam/steamapps/common/Teardown/data/game.lua) · [Tool capacities and upgrade data](file:///C:/Program%20Files%20(x86)/Steam/steamapps/common/Teardown/data/tools.lua) · [MVP career record](../../scripts/record.lua)

Start each contract with the sledge, spray can and extinguisher. From job 3, enable all tools earned on the host career. For each finite tool, issue one starting stock of its current ammo capacity for the **whole crew**. At default capacity that gives, for example, 20 torch fuel, 12 shotgun shells, 6 pipe bombs, 6 bombs or 6 wires once that tool unlocks. Give the solo player that stock on arrival. In co-op put it in an accessible spawn locker so the crew can choose who carries what. Earned capacity upgrades increase starting stock and carrying capacity. Balance at stock defaults, with normal finite ammo and zero purchases. [Starter-kit logic](../../scripts/supplies.lua) · [Stock tool definitions](file:///C:/Program%20Files%20(x86)/Steam/steamapps/common/Teardown/data/tools.lua)

The quantities printed in each brief are **extra** stock in on-site cabinets, shared across the crew per attempt. A 15-fuel and 2-bomb cabinet stocks both amounts. The server checks range, unlock, remaining stock and the player's free capacity, transfers the minimum using `GetToolAmmo` and `SetToolAmmo`, and leaves any excess for later. Show quantities and phase locks on the HUD. Place supplies on retained ground, reachable on foot even after a bad collapse. Unspent carried ammo goes back to the locker on death or disconnect where observable. Keep a server-side balance for each tool, reconcile expenditure and transfers, and reissue only reconciled remaining stock. Respawn and late join cannot mint another starting allocation. Discard field stock on handoff or abort and rebuild it on a fresh attempt. Qualify engine ammo options separately, especially unlimited ammo, before showing numeric stock in that mode. [Installed tool API declarations](file:///C:/Program%20Files%20(x86)/Steam/steamapps/common/Teardown/data/script_defs.lua)
