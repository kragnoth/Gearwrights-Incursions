#!/usr/bin/env python3
"""gen_i14.py - Incursions pass I-14: research stations are active, the Hollow's lore packages are out.
Run after gen_i13, before `build.py data`. Safe to re-run (staff are re-placed from scratch each run).

1. Derelict twins deleted: research_gate_nether/end_derelict, research_end_derelict, research_nether_derelict,
   nether_foundry_derelict (structures, their template pools and templates), dropped from every set and tag.
2. Hostile 'inhabitants' out: monster spawn_overrides cleared on the research gates, Nether/End stations, sunken lab,
   sculk site and proving grounds; placed shulkers + the elder guardian removed from the templates (allays stay;
   blaze/breeze spawners stay as caged research specimens).
3. Sunken lab (Kragnoth): dry halls, research specimens in tanks, access hatch up top. All its water is drained;
   the hub gets a 7x7 glass tank (elder guardian + 2 guardians) over its plinth, the lab two small tanks (1 guardian
   each); specimens have NoAI (no lasers, no mining fatigue). A ladder up the hub wall ends in a spruce trapdoor in
   the roof (trapdoors hold water back open or shut).
   Staff: villagers with a fixed profession (Xp 1, so they keep it) + iron golems, placed on interior floor cells.
   Start piece (hall / hub / pit / headframe): the station type's whole set + 1 golem; watchposts: 1 golem;
   rooms (library, archive, lab, quarters: 2; other rooms: 1) take the set's professions in turn.
   gatehouse = librarian, cleric, cartographer; Nether/End station = librarian, armorer, toolsmith;
   sunken lab = fisherman, librarian, cartographer; sculk site = librarian, mason; proving = armorer, weaponsmith, fletcher.
4. Lore packages out: the 15 lore_* global loot modifiers (journals + exploration maps in chests), their
   dying_world:lore/* tables and dying_world:map/the_hollow.
"""
import json, random, shutil, sys, zlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nbtrw
import gen_pass5_2 as F
from gen_pass4_2a import w, OUT

D = OUT.parent
ST = OUT / "structure"
TP = OUT / "worldgen/template_pool"
DERELICT = ("research_gate_nether_derelict", "research_gate_end_derelict", "research_end_derelict",
            "research_nether_derelict", "nether_foundry_derelict")
DERELICT_DIRS = [ST / "station/gate_nether_derelict", ST / "station/gate_end_derelict", ST / "station/end_derelict",
                 ST / "station/nether_derelict", ST / "foundry_derelict", TP / "station/gate_nether_derelict",
                 TP / "station/gate_end_derelict", TP / "station/end_derelict", TP / "station/nether_derelict",
                 TP / "foundry_derelict"]
CALM = ("research_gate_nether", "research_gate_end", "research_end", "research_nether", "sunken_research_lab",
        "sculk_research_site", "proving_grounds")
STAFF = {  # template dir -> (profession set, start piece names)
    "station/gate_nether": (("librarian", "cleric", "cartographer"), ("hall",)),
    "station/gate_end": (("librarian", "cleric", "cartographer"), ("hall",)),
    "station/nether": (("librarian", "armorer", "toolsmith"), ("hall",)),
    "station/end": (("librarian", "armorer", "toolsmith"), ("hall",)),
    "station/sunken": (("fisherman", "librarian", "cartographer"), ("hub",)),
    "sculk_camp": (("librarian", "mason"), ("pit",)),
    "station/proving": (("armorer", "weaponsmith", "fletcher"), ("headframe", "hub")),
}
ROOMS2 = ("library", "archive", "lab", "quarters")
ROOMS1 = ("workshop", "garden", "storehouse", "store", "boiler", "containment", "engine", "vault_room", "breeze_tunnel",
          "shack", "bunkhouse", "cook_shack", "tool_shed", "listening_post")
BAD_FLOOR = ("fence", "wall", "door", "pane", "bars", "torch", "lantern", "rail", "leaves", "chain", "ladder", "sign",
             "button", "lever", "trapdoor", "candle", "carpet", "head", "skull", "pot", "rod", "bed", "spawner")
HOSTILE_ENTS = ("minecraft:shulker", "minecraft:elder_guardian")


def is_air(s, p):
    return p in s.b and s.b[p][0] in F.AIRS


def spots(s):
    sx, sy, sz = s.size
    out, loose = [], []
    for (x, y, z), (n, _, _) in s.b.items():
        if y + 2 >= sy or n in F.AIRS or "jigsaw" in n or "water" in n or any(k in n for k in BAD_FLOOR): continue
        if not (is_air(s, (x, y + 1, z)) and is_air(s, (x, y + 2, z))): continue
        if not (0 < x < sx - 1 and 0 < z < sz - 1): continue
        (out if F.covered(s, x, y + 1, z) else loose).append((x, y + 1, z))
    return sorted(out) or sorted(loose)


def villager(s, p, prof, dim_type):
    x, y, z = p
    s.entity(x + .5, y, z + .5, {"id": (8, "minecraft:villager"), "PersistenceRequired": (1, 1), "Xp": (3, 1),
             "VillagerData": (10, {"profession": (8, f"minecraft:{prof}"), "level": (3, 2), "type": (8, dim_type)})})


def golem(s, p):
    x, y, z = p
    s.entity(x + .5, y, z + .5, {"id": (8, "minecraft:iron_golem"), "PersistenceRequired": (1, 1)})


WATERY = ("kelp", "seagrass", "coral", "sea_pickle", "bubble_column")


def drain(s):
    """Sunken lab: the halls were built flooded. Every water cell in its templates is interior (the shells are the
    template bounds), so water -> air, waterlogged -> dry, water plants out, jigsaw final_state water -> air."""
    for p, (b, props, nbt) in list(s.b.items()):
        if b == "minecraft:water" or any(k in b for k in WATERY): s.b[p] = ("minecraft:air", {}, None)
        elif props.get("waterlogged") == "true": s.b[p] = (b, dict(props, waterlogged="false"), nbt)
        elif b == "minecraft:jigsaw" and nbt and nbt[1].get("final_state", (8, ""))[1] == "minecraft:water":
            d = dict(nbt[1]); d["final_state"] = (8, "minecraft:air"); s.b[p] = (b, props, (10, d))


def tank(s, x0, x1, z0, z1, y0, y1, keep_floor):
    """Glass specimen tank: walls on the rim x0..x1 / z0..z1 from y0 to y1-1, glass lid at y1, water inside.
    Only air cells change (furniture stays); keep_floor leaves the y0 plinth inside as it is (water fills its air)."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            rim = x in (x0, x1) or z in (z0, z1)
            for y in range(y0, y1 + 1):
                cur = s.b.get((x, y, z), ("minecraft:air",))[0]
                if cur not in F.AIRS: continue
                if y == y1 or rim: s.b[(x, y, z)] = ("minecraft:glass", {}, None)
                else: s.b[(x, y, z)] = ("minecraft:water", {"level": "0"}, None)


def specimen(s, x, y, z, mob):
    s.entity(x, y, z, {"id": (8, mob), "NoAI": (1, 1), "PersistenceRequired": (1, 1), "Silent": (1, 1)})


def hatch(s, x, z, facing):
    """Access hatch: ladder up the hub wall to a spruce trapdoor in the roof (closed or open, it keeps the sea out)."""
    top = s.size[1] - 1
    for y in range(1, top):
        if s.b.get((x, y, z), ("minecraft:air",))[0] in F.AIRS:
            s.b[(x, y, z)] = ("minecraft:ladder", {"facing": facing, "waterlogged": "false"}, None)
    s.b[(x, top, z)] = ("minecraft:spruce_trapdoor", {"facing": facing, "half": "top", "open": "false",
                        "powered": "false", "waterlogged": "false"}, None)


def sunken_extras(s, name):
    if name == "hub":
        tank(s, 5, 11, 5, 11, 1, 11, True)
        specimen(s, 8.5, 3, 8.5, "minecraft:elder_guardian")
        specimen(s, 7.0, 7, 7.0, "minecraft:guardian"); specimen(s, 10.0, 8, 10.0, "minecraft:guardian")
        hatch(s, 1, 3, "east")
    elif name == "lab":
        tank(s, 2, 5, 2, 5, 1, 6, False); tank(s, 7, 10, 2, 5, 1, 6, False)
        specimen(s, 4.0, 2, 4.0, "minecraft:guardian"); specimen(s, 9.0, 2, 4.0, "minecraft:guardian")


def staff():
    n_v = n_g = 0
    for d, (profs, starts) in STAFF.items():
        vtype = "minecraft:snow" if False else "minecraft:plains"
        for f in sorted((ST / d).glob("*.nbt")):
            name = f.stem
            s = nbtrw.Struct(f.read_bytes())
            s.ents = [e for e in s.ents if e["nbt"][1]["id"][1] not in HOSTILE_ENTS
                      and e["nbt"][1]["id"][1] not in ("minecraft:villager", "minecraft:iron_golem")
                      and not ("NoAI" in e["nbt"][1] and "guardian" in e["nbt"][1]["id"][1])]
            if d == "station/sunken":
                drain(s); sunken_extras(s, name)
            base = name.replace("_inner", "").replace("_outer", "")
            if base in starts: plan = list(profs) + ["golem"]
            elif base == "watchpost": plan = ["golem"]
            elif base in ROOMS2: plan = ["?", "?"]
            elif base in ROOMS1: plan = ["?"]
            else: plan = []
            if plan:
                r = random.Random(zlib.crc32(f"{d}/{name}".encode()))
                cells = spots(s)
                r.shuffle(cells)
                k = zlib.crc32(name.encode())
                for i, what in enumerate(plan):
                    if i >= len(cells): break
                    if what == "golem": golem(s, cells[i]); n_g += 1
                    else:
                        prof = what if what != "?" else profs[(k + i) % len(profs)]
                        villager(s, cells[i], prof, vtype); n_v += 1
            f.write_bytes(s.bytes())
    return n_v, n_g


def strip_ids(o, bad):
    if isinstance(o, dict):
        return {k: strip_ids(v, bad) for k, v in o.items()}
    if isinstance(o, list):
        return [strip_ids(v, bad) for v in o
                if not (isinstance(v, str) and bad(v))
                and not (isinstance(v, dict) and any(isinstance(x, str) and bad(x) for x in v.values()))]
    return o


def main():
    gone = 0
    # 1. derelicts
    for s in DERELICT:
        p = OUT / f"worldgen/structure/{s}.json"
        if p.exists(): p.unlink(); gone += 1
    for d in DERELICT_DIRS:
        if d.exists():
            gone += sum(1 for _ in d.rglob("*") if _.is_file()); shutil.rmtree(d)
    bad = lambda v: v.lstrip("#") in {f"dying_world:{s}" for s in DERELICT}
    for p in D.rglob("*.json"):
        t = p.read_text()
        if "_derelict" not in t: continue
        j = json.loads(t); j2 = strip_ids(j, bad)
        if j2 != j: w(p, j2)
    # 2. calm stations
    for s in CALM:
        p = OUT / f"worldgen/structure/{s}.json"
        j = json.loads(p.read_text())
        tgt = j["delegate"] if j.get("type") == "lithostitched:delegating" else j
        tgt["spawn_overrides"] = {}
        w(p, j)
    # 3. staff (sunken lab drained, tanks + hatch)
    n_v, n_g = staff()
    # 4. lore packages
    lore = sorted((OUT / "loot_modifiers").glob("lore_*.json"))
    for p in lore: p.unlink(); gone += 1
    for d in (OUT / "loot_table/lore", OUT / "loot_table/map"):
        if d.exists(): gone += sum(1 for _ in d.rglob("*.json")); shutil.rmtree(d)
    g = D / "neoforge/loot_modifiers/global_loot_modifiers.json"
    j = json.loads(g.read_text()); j["entries"] = [e for e in j["entries"] if not e.startswith("dying_world:lore_")]
    w(g, j)
    print(f"I-14: {gone} files deleted (derelicts + lore), staff placed: {n_v} villagers, {n_g} iron golems")


if __name__ == "__main__":
    main()
