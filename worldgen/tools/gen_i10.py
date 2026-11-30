#!/usr/bin/env python3
"""gen_i10.py - Incursions pass I-10: the world before the corruption. Villages are lived in, strongholds are human.
Run after the Hollow chain and gen_i2/gen_i3/gen_i5, before `build.py data`. Safe to re-run.

1. Survivor villages: the `_ruined` houses leave minecraft:village/<fam>/houses (lived houses only, villagers kept).
2. Abandoned villages are gone: dying_world:abandoned_village_* structures + their biome tags deleted, dropped from the
   settlements set and from every tag / loot-modifier list. Their street/town-centre pools stay (the hamlets use them).
3. Abandoned hamlets stay as rare flavour: weight 12 -> 2 each in the settlements set (~15% of settlements).
4. Scavenger strongholds become human-held fortified settlements (ids unchanged, quest/maps keep working): houses are
   rebuilt from each family's LIVED houses through gen_pass5_2.build (floor repair, fort layer, lookouts, scrap) with
   villager jigsaws kept and no piglins; keep and decor piglins -> people: piglin_brute -> iron golem, the first two
   piglins of a keep -> villagers, a decor guard post -> one iron golem, a camp/cache/scrap piglin -> a villager.
   The keep's bastion loot tables are unchanged.
5. Vanilla bastion remnants back in the Nether and vanilla pillager outposts back (vanilla placement), as
   reality_incursions:bastions / reality_incursions:pillager_outposts (the minecraft sets stay empty; fortress stays
   off; outposts keep 10 chunks from dying_world:settlements).
"""
import json, random, sys, zlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nbtrw
import gen_pass5_2 as F
from gen_pass4_2a import w, OUT

D = OUT.parent  # datapack/data
FAMS = ("plains", "taiga", "savanna", "desert", "snowy")
SH = "dying_world:scavenger_stronghold"
SHD = OUT / "structure/scavenger_stronghold"
HAMLET_WEIGHT = 2


def ent(e, mob):
    e["nbt"] = (10, {"id": (8, mob), "PersistenceRequired": (1, 1)})
    return e


def humanise(path, keep):
    s = nbtrw.Struct(path.read_bytes())
    out, pigs = [], 0
    guard = "guard_" in path.name
    for e in s.ents:
        mob = e["nbt"][1]["id"][1]
        if mob == "minecraft:piglin_brute":
            out.append(ent(e, "minecraft:iron_golem"))
        elif mob == "minecraft:piglin":
            pigs += 1
            if keep and pigs <= 2: out.append(ent(e, "minecraft:villager"))
            elif not keep and guard and pigs == 1: out.append(ent(e, "minecraft:iron_golem"))
            elif not keep and not guard and pigs == 1: out.append(ent(e, "minecraft:villager"))
        else:
            out.append(e)
    if out != s.ents or pigs:
        s.ents = out
        path.write_bytes(s.bytes())


def strongholds():
    F.FLOORISH = F.FLOORISH + ("wood", "terracotta", "sandstone", "mud", "tile", "deepslate", "andesite", "dirt", "path",
                               "gravel", "brick", "ice")
    F.floor_level = lambda s: 0
    F.piglin = lambda *a, **k: None          # houses: no garrison mobs; villagers come from the lived houses' jigsaws
    gone, made, skipped = 0, [], []
    for fam in (None,) + FAMS:               # None = the generic stronghold (plains houses, any land)
        src_fam = fam or "plains"
        hdir = SHD / (f"{fam}/houses" if fam else "houses")
        for old in hdir.glob("*.nbt"):
            old.unlink(); gone += 1
        hdir.mkdir(parents=True, exist_ok=True)
        F.SRC = OUT / f"structure/{src_fam}"
        els = []
        for e in json.loads((OUT / f"worldgen/template_pool/{src_fam}/ruined_houses.json").read_text())["elements"]:
            name = e["element"]["location"].rsplit("/", 1)[1].replace("_ruined", "_lived")
            if not (F.SRC / f"{name}.nbt").exists():
                skipped.append(f"{src_fam}/{name}"); continue
            for fort, share in ((False, .4), (True, .6)):
                s, _ = F.build(name, fort, 1)
                s.ents = [x for x in s.ents if "piglin" not in x["nbt"][1]["id"][1]]   # rooftop crossbow lookout
                tag = "fort" if fort else "plain"
                (hdir / f"{name}_{tag}.nbt").write_bytes(s.bytes())
                loc = f"{SH}/{fam}/houses/{name}_{tag}" if fam else f"{SH}/houses/{name}_{tag}"
                els.append({"weight": max(1, round(e["weight"] * share)), "element": {
                    "element_type": "minecraft:single_pool_element", "location": loc,
                    "processors": "minecraft:empty", "projection": "rigid"}})
        P = OUT / "worldgen/template_pool/scavenger_stronghold" / (f"{fam}/houses.json" if fam else "houses.json")
        w(P, {"fallback": "minecraft:empty", "elements": els})
        made.append(f"{src_fam if fam else 'generic'} {len(els)}")
    for p in SHD.rglob("*.nbt"):
        if "/houses/" in str(p): continue
        humanise(p, p.name.startswith("keep_"))
    return gone, made, skipped


def strip_ids(o, bad):
    if isinstance(o, dict):
        return {k: strip_ids(v, bad) for k, v in o.items()}
    if isinstance(o, list):
        out = []
        for v in o:
            if isinstance(v, str) and bad(v): continue
            if isinstance(v, dict) and any(isinstance(x, str) and bad(x) for x in v.values()): continue
            out.append(strip_ids(v, bad))
        return out
    return o


def main():
    # 1. lived-only village houses
    for fam in FAMS:
        p = D / f"minecraft/worldgen/template_pool/village/{fam}/houses.json"
        j = json.loads(p.read_text())
        j["elements"] = [e for e in j["elements"] if "_ruined" not in str(e["element"].get("location", ""))]
        w(p, j)
    # 2. abandoned villages out
    deleted = []
    for fam in FAMS + ("swamp",):
        for p in (OUT / f"worldgen/structure/abandoned_village_{fam}.json",
                  OUT / f"tags/worldgen/biome/has_structure/abandoned_village_{fam}.json"):
            if p.exists(): p.unlink(); deleted.append(str(p.relative_to(D)))
    bad = lambda v: v.lstrip("#").startswith("dying_world:abandoned_village_")
    for p in D.rglob("*.json"):
        t = p.read_text()
        if "dying_world:abandoned_village_" not in t: continue
        j = json.loads(t)
        w(p, strip_ids(j, bad))
    # 3. hamlets rare
    sp = OUT / "worldgen/structure_set/settlements.json"
    j = json.loads(sp.read_text())
    for e in j["structures"]:
        if "abandoned_hamlet_" in e["structure"]: e["weight"] = HAMLET_WEIGHT
    w(sp, j)
    # 4. human strongholds
    gone, made, skipped = strongholds()
    # 5. bastions + pillager outposts
    # vanilla sets stay empty (validate.py rule); the real sets live in reality_incursions
    for v in ("nether_complexes", "pillager_outposts"):
        w(D / f"minecraft/worldgen/structure_set/{v}.json", {"structures": [], "placement": {
            "type": "minecraft:random_spread", "spacing": 34, "separation": 8, "salt": 0}})
    RI = D / "reality_incursions/worldgen/structure_set"
    w(RI / "bastions.json", {
        "structures": [{"structure": "minecraft:bastion_remnant", "weight": 1}],
        "placement": {"type": "minecraft:random_spread", "spacing": 27, "separation": 4, "salt": 30084232}})
    w(RI / "pillager_outposts.json", {
        "structures": [{"structure": "minecraft:pillager_outpost", "weight": 1}],
        "placement": {"type": "minecraft:random_spread", "spacing": 32, "separation": 8, "salt": 165745296,
                      "frequency": 0.2, "frequency_reduction_method": "legacy_type_1",
                      "exclusion_zone": {"other_set": "dying_world:settlements", "chunk_count": 10}}})
    print(f"I-10: deleted {len(deleted)} abandoned-village files, {gone} old stronghold house templates; "
          f"stronghold houses: {'; '.join(made)}; no lived copy: {skipped or 'none'}")


if __name__ == "__main__":
    main()
