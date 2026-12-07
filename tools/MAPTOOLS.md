# Map query tools

Use `tools/maptools.py` to look things up in a map, job layer or `.vox` file
instead of writing a parser. It is read-only, needs only Python 3 and the game
install (`TEARDOWN_DIR` to override), and never prints XML.

`MAP` is an official map folder (`leechemicals`, `evertidesmall`, ...), a file in
the mod folder (`mallaisle-site.xml`, `marina.xml`) or any `.xml` path.

## Commands

Find nodes by name, object or tag (regex), or with `--tag`, `--file`, `--type`:

```bash
python3 tools/maptools.py find evertidesmall shelf_row
python3 tools/maptools.py find mallaisle-site.xml --tag dc_mall_lane=1
```

List a subtree, by the `#id` another command printed or by a pattern:

```bash
python3 tools/maptools.py tree leechemicals '#26' --depth 3
```

List objects in a box (`X0 X1 Z0 Z1`, optional `--y`), with positions and bounds:

```bash
python3 tools/maptools.py box evertidesmall -24 -8 37 54 --y 6.25 8.6 --layer-frame
```

Draw the same area from above:

```bash
python3 tools/maptools.py plan evertidesmall -24 -8 37 54 --y 6.25 8.6 --layer-frame
```

Say what a landmark is made of before choosing it as a contract target:

```bash
python3 tools/maptools.py audit cullington '^bus stop$'
python3 tools/maptools.py audit leechemicals '#416'
```

It prints the landmark's frame (square to the world axes or not), its static
and prop voxels, its joints, and its five largest props. Props are shapes with
`prop="true"`, shapes inside one, and shapes in a `<body dynamic="true">`. A
pattern audits the outermost matches only. Voxbox counts are full boxes. Vox
counts are the stored voxels, or the bounding box for a compressed model
(`approx` says how many). Shared ground such as a pad or floor slab counts as
static, so read the prop list as well as the share. The career's
measurements see standing props (pile height, `scripts/measure.lua`) and work
in a turned frame (A75 to A77,
[stock-structures.md](../docs/assumptions/stock-structures.md)).

List the named objects of a `.vox` file with their sizes:

```bash
python3 tools/maptools.py vox MOD/assets/vox/nature/stones.vox --map villagordon --match large
```

## Output

One line per object:

```
#629 vox pallet_shelf @(-10.1 8 51.3) x -11..-9.1 y 8..10 z 50..52.5 storage_industrial_set.vox:pallet_shelf < double_shelf < shelf_row
```

`#id`, type, name (else object or file), `[tags]`, position, `yaw` or `tilted`,
bounds, file or material, then the parent and grandparent. Ids count elements in
document order, so they hold until the file changes.

At most 50 lines are printed. `--limit N` raises the cap, `--limit 0` removes
it, `--wide` stops long lines being cut.

## World and layer coordinates

Coordinates are world coordinates. Some maps rotate or move the whole `<scene>`
(`evertidesmall`, `merlin`, `quilezsecurity`), and the output then says so. Job
layers and elements appended to a career scene are authored *inside* that frame,
so pass `--layer-frame` when reading numbers to write into a `<id>-site.xml`.
The root rotation applying in game is verified (A55); a root `pos` is assumed to
behave the same way.

## What is approximate

None of these were measured in game. Probe before building on one.

- Bounds are axis-aligned, so rotated objects look bigger than they are.
- `vox` bounds assume a bottom-centre pivot for a named object and the
  MagicaVoxel scene origin for a whole file. `mirror*` attributes are ignored.
- Combined `rot` values are applied like `QuatEuler`.
- `voxagon`s with an `axis` attribute have no bounds: they are listed by origin
  only and `plan` does not draw them. `voxscript` output is not generated.
- `<instance>` prefabs are one object at their position, with no bounds. Query
  the prefab or the job layer file itself to see inside.
- `plan` fills each bounding box, so hollow or large `.vox` models (buildings,
  terrain) look solid. Narrow `--y` to cut floors and roofs out.
