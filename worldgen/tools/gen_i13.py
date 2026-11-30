#!/usr/bin/env python3
"""gen_i13.py - Incursions pass I-13: living hamlets (reality_incursions) next to the abandoned ones.
Run after gen_i10, before `build.py data`. Safe to re-run.

reality_incursions:hamlet_<fam> for plains/taiga/savanna/desert/snowy (no swamp: it has no lived houses yet):
- copies of the family's survivor-village street pieces: a middle street (straight16_1/2, straight10_1) whose two ends
  take an "arm" (end_1 dead end, or corner_1 bend that closes with the family's street_end), so a hamlet is one short
  street of LIVED village houses (minecraft:village/<fam>/houses, lived only since I-10, villagers included), ~4-10
  houses; size 2.
- biomes = the family's survivor-village biomes + a few flat biomes nothing settled (EXTRA).
- settlements set: weight 8 each next to the abandoned hamlets' 2 -> per biome 80% living / 20% abandoned hamlets;
  also listed in #minecraft:village.
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nbtrw
from gen_pass4_2a import w, OUT

D = OUT.parent
RI = D / "reality_incursions"
FAMS = ("plains", "taiga", "savanna", "desert", "snowy")
START = (("straight16_1", 2), ("straight16_2", 2), ("straight10_1", 1))   # middle street: houses both sides
ARMS = (("end_1", 3), ("corner_1", 1))                                    # each end: a dead end or a bend
WEIGHT = 8
EXTRA = {  # flat biomes no settlement used (9-92's steep list stays out)
    "plains": ["regions_unexplored:glistering_meadow"],
    "taiga": ["minecraft:dark_forest"],
    "savanna": ["minecraft:sparse_jungle", "atmospheric:sparse_rainforest", "regions_unexplored:sparse_rainforest"],
    "desert": [],
    "snowy": [],
}


def main():
    made = []
    for fam in FAMS:
        def piece(name, onward, pool, wt):
            s = nbtrw.Struct((OUT / f"structure/{fam}/streets/{name}.nbt").read_bytes())
            for p, (n, props, nbt) in list(s.b.items()):
                if n == "minecraft:jigsaw" and nbt and nbt[1]["pool"][1] == f"minecraft:village/{fam}/streets":
                    d = dict(nbt[1]); d["pool"] = (8, onward)
                    s.b[p] = (n, props, (10, d))
            dst = RI / f"structure/{fam}/hamlet/{name}.nbt"
            dst.parent.mkdir(parents=True, exist_ok=True); dst.write_bytes(s.bytes())
            return {"weight": wt, "element": {"element_type": "minecraft:single_pool_element",
                    "location": f"reality_incursions:{fam}/hamlet/{name}", "processors": "minecraft:empty",
                    "projection": "rigid"}}
        start = [piece(n, f"reality_incursions:{fam}/hamlet/arms", "start", wt) for n, wt in START]
        arms = [piece(n, f"dying_world:{fam}/street_ends", "arms", wt) for n, wt in ARMS]
        w(RI / f"worldgen/template_pool/{fam}/hamlet/start.json", {"fallback": "minecraft:empty", "elements": start})
        w(RI / f"worldgen/template_pool/{fam}/hamlet/arms.json", {"fallback": f"dying_world:{fam}/street_ends", "elements": arms})
        w(RI / f"tags/worldgen/biome/has_structure/hamlet_{fam}.json", {"replace": False, "values":
            [f"#dying_world:has_structure/village_{fam}"] + [{"id": b, "required": False} for b in EXTRA[fam]]})
        j = json.loads((OUT / f"worldgen/structure/village_{fam}.json").read_text())
        j.update({"biomes": f"#reality_incursions:has_structure/hamlet_{fam}",
                  "start_pool": f"reality_incursions:{fam}/hamlet/start", "size": 2, "max_distance_from_center": 48})
        w(RI / f"worldgen/structure/hamlet_{fam}.json", j)
        made.append(fam)
    sp = OUT / "worldgen/structure_set/settlements.json"
    j = json.loads(sp.read_text())
    j["structures"] = [e for e in j["structures"] if not e["structure"].startswith("reality_incursions:hamlet_")]
    j["structures"] += [{"structure": f"reality_incursions:hamlet_{f}", "weight": WEIGHT} for f in FAMS]
    w(sp, j)
    vp = D / "minecraft/tags/worldgen/structure/village.json"
    j = json.loads(vp.read_text())
    j["values"] = [v for v in j["values"] if "reality_incursions:hamlet_" not in v] + [f"reality_incursions:hamlet_{f}" for f in FAMS]
    w(vp, j)
    print("I-13: living hamlets:", ", ".join(made))


if __name__ == "__main__":
    main()
