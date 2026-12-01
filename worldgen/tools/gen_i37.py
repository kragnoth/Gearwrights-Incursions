#!/usr/bin/env python3
"""gen_i37.py - Incursions pass I-37: pre-Incursion landmarks. Run after gen_i36, before `build.py data`. Safe to re-run.

1. Plague house -> a lived house (it's before the plague): rebuilt from the same dogtrot design (gen_pass9_29) with the
   'base' (lived) finish instead of 'ruined' + boarded windows/doors. The quarantined ZOMBIE villager becomes a plain
   villager in the same role: 'Reclusive Scholar', master librarian with the same fixed rare trades (no cure needed).
   No monster spawn override. (Structure id stays dying_world:plague_house.)
2. Abandoned cabins (spruce/oak/dark oak) and smithies (+ arid) -> active places: wear repaired (mossy/cracked -> clean,
   damaged/chipped anvil -> anvil, vines and roof moss off, fires lit), a resident villager each (cabins: spruce
   leatherworker 'trapper', oak + dark oak fletcher 'hunter'; smithy_1 armorer, smithy_2 weaponsmith; arid smithies desert
   type), no monster spawn override. Loot tables unchanged. (Ids keep 'abandoned_' for now.)
3. Stubs (Kragnoth: replaced later by active builds): ruined_chapel and collapsed_minehead leave the landmarks set; their
   worn templates are deleted; structure json, biome tag and an EMPTY template pool stay (`_todo`), so a new build drops in.
   Weights to restore: ruined_chapel 5, collapsed_minehead 9.
"""
import json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nbtrw
from gen_pass4_2a import M, w, OUT
from nbtw import S as NS, B as NB
import gen_i14 as I14

ST, WS, TP = OUT / "structure", OUT / "worldgen/structure", OUT / "worldgen/template_pool"
REPAIR = {M("mossy_cobblestone"): M("cobblestone"), M("mossy_stone_bricks"): M("stone_bricks"),
          M("cracked_stone_bricks"): M("stone_bricks"), M("chipped_anvil"): M("anvil"), M("damaged_anvil"): M("anvil"),
          M("cobweb"): M("air"), M("vine"): M("air"), M("moss_carpet"): M("air"), M("potted_dead_bush"): M("potted_oak_sapling")}
RESIDENTS = {"cabin/cabin_spruce": ("leatherworker", "taiga"), "cabin/cabin_oak": ("fletcher", "plains"),
             "cabin/cabin_dark_oak": ("fletcher", "plains"), "smithy/smithy_1": ("armorer", "plains"),
             "smithy/smithy_2": ("weaponsmith", "plains"), "smithy/smithy_1_arid": ("armorer", "desert"),
             "smithy/smithy_2_arid": ("weaponsmith", "desert")}
STUBS = {"ruined_chapel": "landmarks/ruined_chapel_chapel", "collapsed_minehead": "landmarks/collapsed_minehead_minehead"}


def calm(name):
    p = WS / f"{name}.json"
    j = json.loads(p.read_text())
    j["spawn_overrides"] = {}
    w(p, j)


def plague_house():
    import gen_pass9_29 as G
    r = random.Random(29)
    # same build order as gen_pass9_29.build() so the shared kit state matches
    G.setfam("spruce", {"creole": "fieldstone", "limestone": "fieldstone", "hacienda": "fieldstone"}, "hermit_")
    G.free_cell(G.S.creole_cottage(1).finalize("base"), r, xs=range(2, 7), zs=range(2, 6))
    G.setfam("dark_oak", {"creole": "r_brick", "limestone": "r_brick", "hacienda": "r_brick"}, "tinker_")
    G.free_cell(G.S.forge(1).finalize("base"), r)
    G.setfam("oak", {"creole": "fieldstone", "limestone": "fieldstone", "hacienda": "fieldstone"}, "plague_")
    t = G.S.dogtrot(1).finalize("base")
    x, z = G.free_cell(t, r, xs=(2, 3))
    t.entity(x + .5, 1, z + .5, G.character("plague", "villager", "librarian", "Reclusive Scholar"))
    (ST / "landmarks/plague_house.nbt").write_bytes(t.bytes())
    calm("plague_house")


def active(tpl):
    path = ST / f"{tpl}.nbt"
    s = nbtrw.Struct(path.read_bytes())
    s.ents = [e for e in s.ents if e["nbt"][1].get("id", (0, ""))[1] != "minecraft:villager"]   # idempotent
    for p, (n, pr, nbt) in list(s.b.items()):
        if n in REPAIR: s.b[p] = (REPAIR[n], {} if REPAIR[n] in (M("air"), M("cobblestone"), M("stone_bricks")) else pr, None)
        elif n == M("campfire"): s.b[p] = (n, {**pr, "lit": "true"}, nbt)
    prof, vtype = RESIDENTS[tpl]
    cells = I14.spots(s)
    if cells:
        I14.villager(s, cells[len(cells) // 2], prof, f"minecraft:{vtype}")
    path.write_bytes(s.bytes())
    return bool(cells)


def stub(name, tpl):
    t = ST / f"{tpl}.nbt"
    if t.exists(): t.unlink()
    pool = TP / f"landmarks/{name}.json"
    w(pool, {"_todo": f"I-37 stub: the worn {name} is gone; an active pre-Incursion build replaces it.",
             "fallback": "minecraft:empty", "elements": []})
    j = json.loads((WS / f"{name}.json").read_text())
    j["_todo"] = "I-37 stub: not in any structure set until the replacement build exists."
    j["spawn_overrides"] = {}
    w(WS / f"{name}.json", j)


def main():
    plague_house()
    placed = [active(t) for t in RESIDENTS]
    for n in ("abandoned_cabin", "abandoned_cabin_oak", "abandoned_cabin_dark_oak", "abandoned_smithy", "abandoned_smithy_arid"):
        calm(n)
    for n, t in STUBS.items(): stub(n, t)
    sp = OUT / "worldgen/structure_set/landmarks.json"
    j = json.loads(sp.read_text())
    j["structures"] = [e for e in j["structures"] if e["structure"].split(":")[1] not in STUBS]
    w(sp, j)
    print(f"I-37: plague house lived + Reclusive Scholar; {sum(placed)}/{len(placed)} cabins/smithies staffed; stubs: {', '.join(STUBS)}")


if __name__ == "__main__":
    main()
