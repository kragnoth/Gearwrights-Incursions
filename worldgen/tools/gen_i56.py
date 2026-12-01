#!/usr/bin/env python3
"""gen_i56.py - Incursions pass I-56: placed villagers carry their trades, so worldgen can't deadlock.

Kragnoth's 0.1.30 run hard-locked (ModernFix watchdog, 40-120 s ticks). Thread dump: a chunk-generation worker placing a
structure template (StructureTemplate.addEntitiesToWorld -> ProtoChunk.addEntity -> Entity.save -> Villager.addAdditional
SaveData -> getOffers -> updateTrades -> VillagerTrades$TreasureMapForEmeralds -> findNearestMapStructure ->
ServerChunkCache.getChunk.join()) waits for a chunk that only the server thread can load, while the server thread waits
on that worker: a deadlock. Any villager in a template with no "Offers" tag rolls its trades the moment worldgen saves it,
and map trades (cartographers, and Supplementaries' adventurer maps) search for structures.

Fix: every villager in every structure template under worldgen/datapack gets an explicit "Offers" tag with two plain
level-1 trades for its profession (no maps); professionless villagers / nitwits get an empty list. Later levels still
roll their trades normally, at run time, on the server thread (where a structure search is safe).
Runs LAST in the regen order (after every generator that places villagers); safe to re-run (skips villagers that
already have Offers).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nbtrw

DATA = Path(__file__).resolve().parents[1] / "datapack/data"
M = "minecraft:"

# profession -> [(buy item, buy count, sell item, sell count, max uses)]   two plain level-1 trades, no maps
TRADES = {
    "farmer":        [("wheat", 20, "emerald", 1, 16), ("emerald", 1, "bread", 6, 16)],
    "librarian":     [("paper", 24, "emerald", 1, 16), ("emerald", 9, "bookshelf", 1, 12)],
    "cartographer":  [("paper", 24, "emerald", 1, 16), ("emerald", 7, "map", 1, 12)],
    "armorer":       [("coal", 15, "emerald", 1, 16), ("emerald", 5, "iron_helmet", 1, 12)],
    "toolsmith":     [("coal", 15, "emerald", 1, 16), ("emerald", 1, "stone_axe", 1, 12)],
    "weaponsmith":   [("coal", 15, "emerald", 1, 16), ("emerald", 3, "iron_axe", 1, 12)],
    "mason":         [("clay_ball", 10, "emerald", 1, 16), ("emerald", 1, "brick", 10, 16)],
    "cleric":        [("rotten_flesh", 32, "emerald", 1, 16), ("emerald", 1, "redstone", 2, 12)],
    "fisherman":     [("string", 20, "emerald", 1, 16), ("emerald", 1, "cooked_cod", 6, 16)],
    "fletcher":      [("stick", 32, "emerald", 1, 16), ("emerald", 1, "arrow", 16, 12)],
    "leatherworker": [("leather", 14, "emerald", 1, 16), ("emerald", 3, "leather_leggings", 1, 12)],
    "butcher":       [("chicken", 14, "emerald", 1, 16), ("emerald", 1, "rabbit_stew", 1, 12)],
    "shepherd":      [("white_wool", 18, "emerald", 1, 16), ("emerald", 2, "shears", 1, 12)],
}


def offer(buy, nb, sell, ns, uses):
    return {"buy": (10, {"id": (8, M + buy), "count": (3, nb)}), "sell": (10, {"id": (8, M + sell), "count": (3, ns)}),
            "uses": (3, 0), "maxUses": (3, uses), "rewardExp": (1, 1), "xp": (3, 2), "priceMultiplier": (5, 0.05),
            "specialPrice": (3, 0), "demand": (3, 0)}


def offers_for(nbt):
    vd = nbt.get("VillagerData", (10, {}))[1]
    prof = vd.get("profession", (8, "minecraft:none"))[1].split(":")[-1]
    return (10, {"Recipes": (9, (10, [offer(*t) for t in TRADES.get(prof, [])]))}), prof


def main():
    files = changed = 0
    by_prof = {}
    for f in sorted(DATA.glob("*/structure/**/*.nbt")):
        tree = nbtrw.read(f.read_bytes())
        ents = tree[1].get("entities")
        if not ents:
            continue
        dirty = False
        for e in ents[1][1]:
            n = e.get("nbt", (10, {}))[1]
            if n.get("id", (8, ""))[1] in (M + "villager",) and "Offers" not in n:
                n["Offers"], prof = offers_for(n)
                by_prof[prof] = by_prof.get(prof, 0) + 1
                dirty = True; changed += 1
        if dirty:
            f.write_bytes(nbtrw.write(tree)); files += 1
    print(f"villagers given trades: {changed} in {files} templates  {dict(sorted(by_prof.items()))}")


if __name__ == "__main__":
    main()
