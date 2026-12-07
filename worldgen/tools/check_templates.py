#!/usr/bin/env python3
"""check_templates.py - lint structure templates against the mistakes earlier passes hit (run with -I).

usage: python3 -I worldgen/tools/check_templates.py <nbt dir or file>...   (default: reality_incursions/structure)
Checks, per template:
  ids      every block id has a blockstate in the workbench reference (or Blightworks' repo copy)
  props    property names/values exist in that blockstate (skipped for blocks whose model is builtin)
  ladder   ladders (any *ladder*) have a solid block behind them; doors have both halves and a floor
  light    real light sources within 8 blocks (taxicab) of a spawner that keeps vanilla spawn rules
  hang     hanging lights lower than floor + 3
  jigsaw   connectors sit on the template boundary facing out (or up/down); pools they name exist
Exit status 1 if anything is reported.
"""
import glob, json, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nbtrw

W = Path(__file__).resolve().parents[1]
REF = W / "reference/workbench/extracted_by_origin"
EXTRA = [Path("/home/claude/kragnoth/blightworks/src/main/resources/assets")]
DP = W / "datapack/data"
LIGHT = {"lantern", "soul_lantern", "torch", "wall_torch", "soul_torch", "glowstone", "sea_lantern", "shroomlight", "lava",
         "magma_block", "jack_o_lantern", "end_rod", "campfire", "soul_campfire", "redstone_lamp", "fire", "beacon", "conduit",
         "crying_obsidian", "glow_lichen", "ochre_froglight", "verdant_froglight", "pearlescent_froglight", "candle"}
RENAMED = {"minecraft:grass"}                                              # -> short_grass in 1.20.3
LIGHTLESS = {"minecraft:magma_cube", "minecraft:blaze"}                    # spawn rules ignore light
HANG = ("lantern", "hanging_bulb", "caged_lamp", "gloom_lantern", "chain")
NOT_SOLID = ("air", "water", "lava", "cobweb", "ladder", "torch", "lantern", "candle", "carpet", "pane", "bars", "rail", "button",
             "lever", "chain", "sign", "banner", "skull", "head", "flower", "sapling", "fence", "wall", "door", "trapdoor", "pipe",
             "scaffolding", "crystal", "spawner", "chest", "barrel", "bulb", "lamp", "nixie", "clipboard", "toolbox", "puddle",
             "barbed_wire", "jigsaw")


def blockstates():
    out = {}
    roots = [REF] + EXTRA
    for root in roots:
        for f in glob.glob(str(root / "**/blockstates/*.json"), recursive=True):
            p = Path(f); ns = p.parent.parent.name; out.setdefault(f"{ns}:{p.stem}", p)
    return out


def props_of(path):
    d = json.loads(path.read_text()); out = {}
    if "variants" in d:
        for k in d["variants"]:
            for kv in filter(None, k.split(",")):
                a, b = kv.split("="); out.setdefault(a, set()).add(b)
    else:
        def walk(c):
            if isinstance(c, dict):
                for a, b in c.items():
                    if a in ("OR", "AND"): [walk(x) for x in b]
                    else: out.setdefault(a, set()).update(str(b).lower().split("|"))
        for part in d.get("multipart", []): walk(part.get("when", {}))
    return out


def solid(n): return bool(n) and not any(s in n.split(":")[-1] for s in NOT_SOLID)


def check(f, BS, cache):
    _, r = nbtrw.read(open(f, "rb").read())
    pal = r["palette"][1][1]; size = r["size"][1][1]; dv = r.get("DataVersion", (3, 9999))[1]
    at, issues = {}, []
    for b in r["blocks"][1][1]:
        st = pal[b["state"][1]]
        props = {k: v[1] for k, v in st.get("Properties", (10, {}))[1].items()} if "Properties" in st else {}
        at[tuple(b["pos"][1][1])] = (st["Name"][1], props, b.get("nbt", (10, {}))[1])
    for name, props, _ in {(v[0], json.dumps(v[1], sort_keys=True), 0) for v in at.values()}:
        props = json.loads(props)
        if name in RENAMED and dv < 3698: continue                             # old template: the game's datafixer renames it
        if name not in BS: issues.append(f"ids: {name} has no blockstate"); continue
        if name not in cache: cache[name] = props_of(BS[name])
        known = cache[name]
        if not known: continue
        for k, v in props.items():
            if k in ("waterlogged", "powered", "has_book", "distance", "signal_fire", "charge", "persistent") or k not in known and k in ("facing", "half", "type", "rotation", "axis"): continue
            if k not in known: issues.append(f"props: {name} has no '{k}'")
            elif v not in known[k] and not (v == "none" and {"low", "tall"} & known[k]) and not (v in ("true", "false") and {"true", "false"} & known[k]): issues.append(f"props: {name} {k}={v} not in {sorted(known[k])}")
    nm = lambda x, y, z: at.get((x, y, z), ("",))[0]
    BACK = {"north": (0, 0, 1), "south": (0, 0, -1), "east": (-1, 0, 0), "west": (1, 0, 0)}
    for (x, y, z), (n, p, nbt) in at.items():
        short = n.split(":")[-1]
        if "ladder" in short and p.get("facing") in BACK:
            dx, dy, dz = BACK[p["facing"]]
            if not solid(nm(x + dx, y, z + dz)): issues.append(f"ladder: {n} at {x},{y},{z} has nothing behind ({nm(x + dx, y, z + dz) or 'void'})")
        if short.endswith("door") and "trap" not in short and p.get("half") == "lower":
            if nm(x, y + 1, z) != n: issues.append(f"door: {n} at {x},{y},{z} missing upper half")
            if not solid(nm(x, y - 1, z)) and nm(x, y - 1, z) not in ("",): issues.append(f"door: {n} at {x},{y},{z} has no floor")
        if any(h in short for h in HANG) and p.get("hanging", "true") == "true" and short not in ("chain",) and "facing" not in p or short == "hanging_bulb":
            fy = next((yy for yy in range(y - 1, -1, -1) if solid(nm(x, yy, z))), None)
            if fy is not None and y - fy < 3: issues.append(f"hang: {n} at {x},{y},{z} hangs at floor + {y - fy} (rule: >= floor + 3)")
        if n == "minecraft:spawner":
            sd = nbt.get("SpawnData", (10, {}))[1]
            mob = sd.get("entity", (10, {}))[1].get("id", (8, ""))[1]
            if "custom_spawn_rules" in sd or mob in LIGHTLESS: continue
            for (a, b, c), (m, mp, _) in at.items():
                ms = m.split(":")[-1]
                lit = ms in LIGHT and mp.get("lit", "true") == "true" or mp.get("lit") == "true" and m.split(":")[0] != "blightworks"
                if lit and abs(a - x) + abs(b - y) + abs(c - z) <= 8:
                    issues.append(f"light: spawner {x},{y},{z} has {m} lit at {a},{b},{c}")
        if n == "minecraft:jigsaw":
            o = p.get("orientation", ""); face = o.split("_")[0]
            edge = {"north": z == 0, "south": z == size[2] - 1, "west": x == 0, "east": x == size[0] - 1,
                    "up": y == size[1] - 1, "down": y == 0}.get(face)
            if face in ("north", "south", "east", "west") and not edge: issues.append(f"jigsaw: {x},{y},{z} faces {face} but isn't on that boundary")
            pool = nbt.get("pool", (8, "minecraft:empty"))[1]
            if pool != "minecraft:empty":
                ns, path = pool.split(":")
                if not (DP / ns / "worldgen/template_pool" / f"{path}.json").exists(): issues.append(f"jigsaw: pool {pool} missing")
    return issues


def main():
    args = sys.argv[1:] or [str(DP / "reality_incursions/structure")]
    files = []
    for a in args: files += [a] if a.endswith(".nbt") else sorted(glob.glob(f"{a}/**/*.nbt", recursive=True))
    BS, cache, bad = blockstates(), {}, 0
    for f in files:
        iss = sorted(set(check(f, BS, cache)))
        if iss:
            bad += 1; print(os.path.relpath(f, DP)); [print("   ", i) for i in iss[:25]]
            if len(iss) > 25: print(f"    ... {len(iss) - 25} more")
    print(f"{len(files)} templates, {bad} with issues")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
