# Seeded fires and drive circuits (A110 to A119)

Engine behaviour that the `seededfire` and `circuit` kinds
(`scripts/conditions/`) rely on. These kinds were added on 2026-12-16 for jobs
10, 18, 19 and 20 (fires) and 11, 14, 17 and 20 (circuits); no job uses them yet.
Offline tests stub these calls (`tools/tests/test_kind_fire_circuit.py`).
Probe: `run_ingame.py assumptions --probes kinds_fire_circuit`.

| ID | Assumption | Status | Evidence | Test | Relied on by |
| --- | --- | --- | --- | --- | --- |
| A110 | `SpawnFire(point)` on a flammable surface (wood) starts a fire that `QueryAabbFireCount` counts in a box around it within 2 s. | Supported | `script_defs.lua` documents both | probe `kinds_fire_circuit` | `seededfire` |
| A111 | A seeded fire burns until extinguished or until its fuel runs out, and may spread; a seed on a non-flammable surface may not burn at all, so each job places its seeds on wood or another flammable stock surface and checks it in game. | Unverified | none | hand play per job | `seededfire` placement |
| A112 | `FindVehicles(tag, true)` returns vehicles tagged with `SetTag` or in XML (a) ; `IsVehicleInTrigger` is true while the vehicle is in a box trigger (b); `GetPlayerVehicle(player)` is that vehicle only while the player drives it (c). | Supported | `script_defs.lua` | probe `kinds_fire_circuit` | `circuit` |
| A113 | `GetBodyVelocity(GetVehicleBody(v))` of a parked vehicle settles at or below 0.5 m/s. | Unverified | none | probe `kinds_fire_circuit` | `circuit` park check |
| A114 | Driving the vehicle into a gate is seen by `IsVehicleInTrigger` in the same tick a driven vehicle enters it, at forklift speeds; a gate 1 m deep is not skipped. | Unverified | none | probe: drive the forklift into the gate, read the `A114 info` lines | `circuit` gate counting |
