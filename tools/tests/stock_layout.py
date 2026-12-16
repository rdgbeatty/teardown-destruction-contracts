"""Layout checks shared by the jobs that target official map geometry.

Not a test file itself (no test_ prefix): the per-job tests call `check_layer`
with the job's own stock boxes. Coordinates are layer coordinates; the job
layers of the reworked jobs are in world coordinates unless a test says so.
"""

import os
import xml.etree.ElementTree as ET

import harness
import stock_tags
from harness import check

EPS = 1e-6


def inside(lower, upper, box_lower, box_upper, axes=(0, 1, 2)):
    return all(box_lower[i] - EPS <= lower[i] and upper[i] <= box_upper[i] + EPS for i in axes)


def overlaps(a_lower, a_upper, b_lower, b_upper, axes=(0, 1, 2)):
    return all(a_lower[i] < b_upper[i] - EPS and b_lower[i] < a_upper[i] - EPS for i in axes)


def entities(layer):
    return harness.parse_layer(os.path.join(harness.MOD, layer))


def tagged(found, tag):
    return [e for e in found if tag in e["tags"]]


def built_bodies(layer):
    """Names of the groups and bodies that hold a voxbox, walking the raw XML
    (harness.parse_layer keeps only tagged elements)."""
    owners = set()

    def walk(element, owner):
        if element.tag in ("group", "body"):
            owner = element.get("tags") or element.get("name")
        if element.tag in ("voxbox", "vox", "voxagon"):
            owners.add(owner)
        for child in element:
            walk(child, owner)

    walk(ET.parse(os.path.join(harness.MOD, layer)).getroot(), None)
    return owners


def check_layer(job, layer, heights, allowed_builders):
    """heights: [(zone tag, ground tag, limit, stock box or None)].
    allowed_builders: tags of the only bodies that may hold voxels (the abort
    post, supply cabinets)."""
    found = entities(layer)
    volumes = [e for e in found if e["kind"] == "trigger"]
    for zone_tag, ground_tag, limit, stock in heights:
        zone, ground = tagged(found, zone_tag)[0], tagged(found, ground_tag)[0]["pos"]
        check(inside(ground, ground, zone["lower"], zone["upper"], axes=(0, 2)),
              "%s: the %s marker lies inside %s" % (job, ground_tag, zone_tag))
        check(zone["lower"][1] <= ground[1] + limit < zone["upper"][1],
              "%s: the %.1f m limit lies inside %s" % (job, limit, zone_tag))
        check(0 < zone["lower"][1] - ground[1] <= 0.1 + EPS,
              "%s: %s starts just above its floor" % (job, zone_tag))
        if stock:
            check(inside(stock[0], stock[1], [zone["lower"][0], -999, zone["lower"][2]], zone["upper"]),
                  "%s: %s holds its stock target" % (job, zone_tag))
    for seal in [s for s in stock_tags.STOCK.get(layer, []) if not s.get("item")]:
        name = list(seal["tags"])[0]
        check(not any(overlaps(seal["box"][0], seal["box"][1], v["lower"], v["upper"]) for v in volumes),
              "%s: the stock seal %s at %s is outside every work volume" % (job, name, seal["box"][0]))
    for tag in ("dc_spawn", "dc_abort"):
        for entity in tagged(found, tag):
            point = entity["pos"]
            check(not any(inside(point, point, v["lower"], v["upper"], axes=(0, 2)) for v in volumes),
                  "%s: %s at %s is outside the work volumes" % (job, tag, point))
    check(len(tagged(found, "dc_spawn")) == 4, "%s: four co-op spawn points" % job)
    owners = built_bodies(layer)
    check(owners <= set(allowed_builders), "%s: the layer builds nothing but %s (%s)"
          % (job, ", ".join(sorted(allowed_builders)), sorted(o for o in owners if o)))


def check_scene(job, scene, layer, controller, seal_counts, kept=()):
    """The scene spec removes no stock structure, appends the layer and the
    controller, and tags the stock seals; with the map imported, the built
    scene carries each seal tag `seal_counts[tag]` times and keeps the lines
    matching each pattern in `kept`."""
    import career_scene
    spec = career_scene.load_specs()[scene]
    appended = [line for e in spec["edits"] if "append" in e for line in e["append"]]
    appended += [line for e in spec["edits"] if "insert_before" in e for line in e["lines"]]
    check(any("MOD/%s" % layer in line for line in appended) and
          any('param0="scene=%s"' % controller in line for line in appended),
          "%s: the scene loads the job layer and the controller" % job)
    removed = [e["remove_block"] for e in spec["edits"] if "remove_block" in e]
    check(all("multiplayer" in r or "alarmlight" in r or "scripts" in r for r in removed),
          "%s: the scene removes no stock structure (%s)" % (job, removed))
    edits = sorted({e["tags"] for e in spec["edits"] if "tag" in e})
    check(edits == sorted(seal_counts), "%s: the scene tags %s" % (job, ", ".join(sorted(seal_counts)) or "nothing"))
    if os.path.isfile(os.path.join(harness.MOD, "maps", spec["namespace"], "main.xml")):
        lines = career_scene.build(spec, write=False)
        counts = {tag: sum(('tags="%s"' % tag in line) or ('tags="%s ' % tag in line) for line in lines)
                  for tag in seal_counts}
        check(counts == seal_counts, "%s: the built scene carries the seal tags %s" % (job, counts))
        for pattern in kept:
            check(any(pattern in line for line in lines), "%s: the built scene keeps %s" % (job, pattern))
    else:
        print("  (maps/%s not imported: built-scene checks skipped)" % spec["namespace"])
