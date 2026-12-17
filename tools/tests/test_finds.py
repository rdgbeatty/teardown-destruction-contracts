"""Career finds (docs/ECONOMY.md, exploration budget): the placement manifest
(tools/scenes/_finds.py), its Lua mirror (scripts/finds.lua), the scene edits,
and pickups against fixture bodies. Fixtures need no imported map: the
valuable bodies are added to the mock scene by hand.

Run: python3 tools/test_career.py finds
"""

import os
import sys

import harness
from harness import Engine, RECORD, check, job, office, start
from layer_parser import parse_layer

sys.path.insert(0, os.path.join(harness.MOD, "tools", "scenes"))
from _finds import FINDS  # noqa: E402

OFFICE = "level.democareer.office."
# The job layers built from each map: no find may sit in their measured volumes.
LAYERS = {"westpointmarina": ["marina-yard.xml", "marinaboatdoor-site.xml"], "muratoribeach": ["beach-shade.xml", "beachbar-site.xml"]}


def key(find_id):
    return "valuable." + find_id.encode().hex()


def record(engine):
    raw = engine.reg(RECORD) if RECORD in list(engine.e.reg.keys()) else ""
    return {k: int(v) for k, v in (p.split("=") for p in raw.split(";")[1:])} if raw else {}


def test_manifest():
    print("finds: manifest")
    hq = office({})
    sites = hq.lua.eval("Finds.sites")
    order = list(hq.lua.eval("Contracts.order").values())
    check(sorted(sites.keys()) == sorted(FINDS.keys()), "the Lua and scene manifests list the same maps")
    seen = set()
    for name, finds in FINDS.items():
        lua = [sites[name].finds[i + 1] for i in range(len(sites[name].finds))]
        same = [(f["id"], f["value"]) for f in finds] == [(f.id, f.value) for f in lua]
        check(same, "%s: IDs and values match between the manifests" % name)
        names = [f.get("name") for f in finds if not f.get("stock")]
        check(names == [f.name for f in lua if f.id != "marina_painting1"], "%s: names match" % name)
        check(all(f.clue for f in lua), "%s: every find has a clue" % name)
        new = sorted(f["value"] for f in finds if not f.get("stock"))
        check(new == [50, 100, 150, 200], "%s: four new finds worth $500" % name)
        for f in finds:
            check(f["id"] not in seen, "%s is listed once" % f["id"])
            seen.add(f["id"])
            if not f.get("stock"):
                check(f["id"].startswith("dc_" + name + "_"), "%s follows dc_<map>_<name>" % f["id"])
        contracts = list(sites[name].contracts.values())
        check(all(c in order for c in contracts), "%s: its contracts exist" % name)
    check(any(f["id"] == "marina_painting1" and f["value"] == 35 for f in FINDS["westpointmarina"]),
          "the stock painting is kept at $35")


def test_layout():
    print("finds: outside every measured volume")
    for name, layers in LAYERS.items():
        volumes = []
        for layer in layers:
            volumes += [e for e in parse_layer(os.path.join(harness.MOD, layer)) if e["kind"] == "trigger"]
        for f in FINDS[name]:
            if not f["pos"]:
                continue
            inside = [v for v in volumes if all(v["lower"][i] - 1 <= f["pos"][i] <= v["upper"][i] + 1 for i in range(3))]
            check(not inside, "%s is at least 1 m from every job trigger" % f["id"])


def test_scene_edits():
    print("finds: scene edits")
    import career_scene
    specs = career_scene.load_specs()
    for scene, name in (("marina.xml", "westpointmarina"), ("marinaboatdoor.xml", "westpointmarina"),
                        ("beach.xml", "muratoribeach"), ("beachbar.xml", "muratoribeach")):
        spec = specs[scene]
        if not os.path.isfile(os.path.join(harness.MOD, "maps", spec["namespace"], "main.xml")):
            print("  skip  %s: maps/%s not imported" % (scene, spec["namespace"]))
            continue
        text = "\n".join(career_scene.build(spec, write=False))
        for f in FINDS[name]:
            check(text.count("valuable=%s value=%d" % (f["id"], f["value"])) == 1,
                  "%s: %s is placed once" % (scene, f["id"]))
    # The helper refuses unsafe props.
    lines = ['<scene>', '\t<body dynamic="true">', '\t\t<vox prop="true" object="a"/>', '\t</body>',
             '\t<vox prop="true" object="b">', '\t\t<joint pos="0 0 0"/>', '\t</vox>',
             '\t<vox prop="false" object="c"/>', '\t<vox prop="true" object="d"/>', '</scene>']
    edit = {"id": "dc_test_x", "value": 50, "name": "X"}
    for obj, reason in (("a", "inside a body"), ("b", "with a joint"), ("c", "a static shape")):
        try:
            career_scene.apply_edit(lines, dict(edit, find='object="%s"' % obj))
            refused = False
        except career_scene.SpecError:
            refused = True
        check(refused, "a find %s is refused" % reason)
    wrapped = career_scene.apply_edit(lines, dict(edit, find='object="d"'))
    check(wrapped[8:11] == ['\t<body tags="valuable=dc_test_x value=50" dynamic="true" desc="X">',
                            '\t<vox prop="false" object="d"/>', '\t</body>'], "a loose prop is wrapped in a body")


def add_find(engine, find_id, value, pos=(0, 0, 0)):
    lua = engine.lua
    index = max(int(k) for k in engine.e.entities.keys()) + 1
    engine.e.entities[index] = lua.table_from({"kind": "body", "pos": lua.table_from(list(pos)),
                                               "tags": lua.table_from({"valuable": find_id, "value": str(value)})})
    return index


BROKEN = "broken = {} function IsBodyBroken(h) return broken[h] == true end"  # local stub, A105


def beach(registry, contract="beachshade", players=(0,), extra_lua=BROKEN):
    engine = job(registry, contract, "beach-shade.xml", multiplayer=len(players) > 1, players=players,
                 extra_lua=extra_lua)
    ring = add_find(engine, "dc_muratoribeach_lifering", 50)
    lamp = add_find(engine, "dc_muratoribeach_lamp", 100)
    engine.e.occupied[engine.handle("dc_beach_shade_zone")] = 6.8
    engine.e.occupied[engine.handle("dc_veranda_zone")] = 6.4
    start(engine)
    return engine, ring, lamp


BASE = "1;best.marinaclearance=2;paid.marinaclearance=1;cash=50;mail.beachshade=1"


def test_pickups():
    print("finds: pickups")
    engine, ring, lamp = beach({RECORD: BASE}, players=(1, 2))
    shared = engine.lua.globals().shared
    check(shared.finds.left == 4 and shared.finds.total == 4, "the HUD counts the beach's four finds")
    check(any("Finds on this site: 4 of 4 left" in t for t in engine.draw()), "and shows the count")
    for p in (1, 2):
        engine.e.aim[p] = ring
        engine.press(p, "interact")
    engine.tick()
    check(record(engine)["cash"] == 100, "two players grabbing one find are paid once")
    check(engine.e.entities[ring].deleted, "the find is removed")
    check(shared.finds.left == 3, "the count drops")
    calls = [c for c in engine.e.clientCalls.values() if c == "client.valuablePickup"]
    check(len(calls) == 1, "one pickup notice")

    engine2, ring2, lamp2 = beach({RECORD: BASE}, players=(1, 2))
    engine2.e.aim[1] = ring2
    engine2.e.aim[2] = lamp2
    engine2.press(1, "interact")
    engine2.press(2, "interact")
    engine2.tick()
    check(record(engine2)["cash"] == 200, "two different finds in one tick both pay")

    # Pickup, then the handoff settles on top of it.
    engine3, ring3, _ = beach({RECORD: BASE})
    engine3.e.aim[0] = ring3
    engine3.press(0, "interact")
    engine3.tick()
    engine3.e.aim[0] = 0
    engine3.e.occupied[engine3.handle("dc_beach_shade_zone")] = 4.5
    engine3.e.occupied[engine3.handle("dc_veranda_zone")] = None
    result = engine3.finish()
    check(result is not None and result.fee == 50 and result.bonusCash == 25 and result.cash == 175,
          "a find then a perfect handoff: $50 + $50 + $75 = $175 (got %s)" % (result and result.cash))
    check(any("Finds already banked" in t for t in engine3.draw()), "the receipt labels finds as banked")

    # Breakage: a broken find stops being a find this visit and returns next time.
    engine4, ring4, _ = beach({RECORD: BASE})
    engine4.lua.execute("broken[%d] = true" % ring4)
    engine4.tick()
    engine4.e.aim[0] = ring4
    engine4.press(0, "interact")
    engine4.tick()
    check(record(engine4)["cash"] == 50, "a broken find pays nothing")
    retry, ring5, _ = beach(dict(engine4.e.reg.items()))
    check(not retry.e.entities[ring5].deleted and "interact" in list(retry.e.entities[ring5].tags.keys()),
          "it is back on the next attempt")

    # Reload: a collected find is deleted on load, on any contract of the map.
    reload, ring6, lamp6 = beach(dict(engine.e.reg.items()))
    check(reload.e.entities[ring6].deleted and not reload.e.entities[lamp6].deleted,
          "a collected find stays gone on reload")
    later, ring7, _ = beach(dict(engine.e.reg.items()), contract="beachbar")
    check(later.e.entities[ring7].deleted, "and on the map's later contract (job 12)")
    check(later.lua.globals().shared.finds.left == 3, "which shares the count")
    before = later.reg(RECORD)
    later.e.aim[0] = ring7
    later.press(0, "interact")
    later.tick()
    check(later.reg(RECORD) == before, "a removed find cannot be collected twice")


def test_inbox():
    print("finds: inbox")
    registry = {RECORD: BASE + ";" + key("dc_muratoribeach_lifering") + "=1"}
    hq = office(registry)
    check(hq.reg(OFFICE + "c.beachshade.finds") == 3 and hq.reg(OFFICE + "c.beachshade.findstotal") == 4,
          "the inbox counts finds left on the beach")
    check(hq.reg(OFFICE + "c.beachshade.clue") == "The bungalow bedroom was furnished by a designer.",
          "the clue is for the cheapest find left")
    check(hq.reg(OFFICE + "c.marinaclearance.findstotal") == 5, "the marina counts its painting and four new finds")
    term = Engine(dict(hq.e.reg.items()), [], None, screen=True)
    term.load("terminal.lua")
    term.e.uiScreen = 2
    term.e.screen = 2
    texts = term.draw()
    check(any(t.startswith("Finds on this site: 3 of 4 still to collect") for t in texts), "the briefing shows them")
    check(any("Pays $50 on completion" in t for t in texts), "and what the contract pays")


def run():
    test_manifest()
    test_layout()
    test_scene_edits()
    test_pickups()
    test_inbox()
