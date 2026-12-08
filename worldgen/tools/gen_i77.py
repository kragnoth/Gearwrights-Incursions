#!/usr/bin/env python3
"""gen_i77.py - Incursions pass I-77: the Crimson dig (reality_incursions:cult_dig).

Kragnoth: cultists only at special dig sites cloned from the minehead's obelisk find, and only once a player has unlocked
Infusion. One surface piece: an open-cut pit around an Eldritch Obelisk on glyphed ancient stone (the I-42 thaumic find),
dressed as a Crimson Cult camp - red tallow candles round the rim, red banners, an A-frame tent of red wool, a lectern,
skulls, a dead soul campfire, a ladder down; a chest (reality_incursions:chests/cult_dig) holds the Crimson Rites book
(60%) and cult odds and ends, so the research path (book + scanning a cultist) works from here.
Spawns: spawn_overrides (monster, bounding box): Crimson Knight 6, Cleric 4, Ranger 1 - the only monsters inside the
site. KubeJS (server_scripts/progression/64_cult_digs.js) cancels natural cultist spawns unless a player within 48 blocks
has completed thaumaturge:infusion, and only in darkness (cultists have no spawn-placement rules).
Placement: own set reality_incursions:cult_digs, spacing 52 / separation 20; biomes = the mound list.
Safe to re-run. Regen order: after gen_i71, before gen_i59 (its chest table gets Luck quality).
"""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_pass4_2a import w, OUT
from gen_i41 import P, M, TT, NV, finalize, skull, candle

DP = OUT.parent
RI = DP / "reality_incursions"
NBT = RI / "structure/cult_dig"
LOOT = "reality_incursions:chests/cult_dig"
S, G, C = 21, 4, 10          # size, ground level (template y of the surface), centre


def site():
    t = P(S, 12, S, 7701); r = t.r
    for x in range(S):
        for z in range(S):
            d = math.hypot(x - C, z - C) + r.uniform(-.4, .4)
            t.put(x, 0, z, M("stone"))
            for y in range(1, G):
                # terraced pit: floor y1 inside r<4.5, a step at y2 to r<6, y3 to r<7.3
                hole = (y >= 1 and d < 4.5) or (y >= 2 and d < 6.0) or (y >= 3 and d < 7.3)
                if hole: t.put(x, y, z, M("air"))
                else:
                    top = y == G - 1
                    t.put(x, y, z, (M("coarse_dirt") if r.random() < .35 else M("grass_block") if top and d > 9 else M("dirt"))
                          if top else (M("stone") if y == 1 and r.random() < .5 else M("dirt")))
            for y in range(G, 9):                       # clear the camp
                if d < 9.5: t.put(x, y, z, M("air"))
            if 7.3 <= d < 9.5 and r.random() < .25: t.put(x, G - 1, z, M("gravel"))   # spoil
    # the find: glyphed ancient stone round an Eldritch Obelisk (the minehead's thaumic find)
    for x in range(C - 2, C + 3):
        for z in range(C - 2, C + 3):
            if (x, z) != (C, C): t.put(x, 0, z, TT("stone_ancient_glyphed") if (x + z) % 2 else TT("stone_ancient_tile"))
    t.put(C, 0, C, TT("stone_ancient_tile"))
    for p in range(6): t.put(C, 1 + p, C, TT("eldritch_obelisk"), {"part": str(p), "sealed": "false"})
    for x, z in ((C - 2, C - 2), (C + 2, C - 2), (C - 2, C + 2), (C + 2, C + 2)):
        t.put(x, 1, z, TT("stone_ancient_pillar"), {"axis": "y"})
        candle(t, x, 2, z, "red")
    # candle ring on the rim
    for a in range(0, 360, 30):
        x = round(C + 8.2 * math.cos(math.radians(a))); z = round(C + 8.2 * math.sin(math.radians(a)))
        if t.name(x, G - 1, z) not in ("", M("air")): candle(t, x, G, z, "red" if a % 60 else "black")
    # banners at the four quarters
    for (x, z, rot) in ((C, 1, 0), (C, S - 2, 8), (1, C, 12), (S - 2, C, 4)):
        t.put(x, G - 1, z, M("coarse_dirt")); t.put(x, G, z, M("red_banner"), {"rotation": str(rot)})
    # A-frame tent of red wool (north-east corner), lectern and the chest inside
    tx, tz = 14, 2
    for z in range(tz, tz + 4):
        for x in range(tx, tx + 5):
            t.put(x, G - 1, z, M("spruce_planks"))
            h = 2 - abs(x - (tx + 2))
            for y in range(G, G + 3):
                if y - G == h: t.put(x, y, z, M("red_wool"))
                elif y - G < h: t.put(x, y, z, M("air"))
    t.put(tx + 2, G + 2, tz - 1, M("red_wool")); t.put(tx + 2, G + 2, tz + 4, M("red_wool"))
    t.put(tx + 2, G, tz + 1, M("chest"), {"facing": "south", "type": "single", "waterlogged": "false"},
          {"id": M("chest"), "LootTable": LOOT})
    t.put(tx + 3, G, tz + 1, M("lectern"), {"facing": "south", "has_book": "false", "powered": "false"})
    t.put(tx + 2, G, tz + 3, M("red_carpet"))
    # dead soul campfire, skulls, a ladder down the north wall of the pit
    t.put(5, G, 15, M("soul_campfire"), {"facing": "north", "lit": "false", "signal_fire": "false", "waterlogged": "false"})
    for (sx_, sz_, rot) in ((6, 16, 6), (4, 14, 10)):                       # skulls only where there is ground under them
        if t.name(sx_, G - 1, sz_) not in ("", M("air")): skull(t, sx_, G, sz_, rot)
    skull(t, C + 1, 1, C - 1, 4)
    for y in range(1, G):
        t.put(C, y, C - 5, M("ladder"), {"facing": "south", "waterlogged": "false"})
        t.put(C, y, C - 6, M("dirt"))
    t.put(C, G - 1, C - 6, M("coarse_dirt"))
    finalize(t)
    return t


def loot():
    def it(n, wt, lo=1, hi=1):
        e = {"type": "minecraft:item", "name": n, "weight": wt}
        if hi > 1: e["functions"] = [{"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": lo, "max": hi}}]
        return e
    w(RI / "loot_table/chests/cult_dig.json", {"type": "minecraft:chest", "pools": [
        {"rolls": 1, "entries": [it(TT("curio_rites"), 6), {"type": "minecraft:empty", "weight": 4}]},
        {"rolls": {"type": "minecraft:uniform", "min": 3, "max": 6}, "entries": [
            it(TT("candle_red"), 6, 1, 4), it(M("paper"), 5, 2, 6), it(TT("salis_mundus"), 4, 1, 3), it(TT("amber"), 3, 1, 3),
            it(M("bone"), 5, 2, 5), it(M("rotten_flesh"), 4, 1, 4), it(TT("fabric"), 2, 1, 2), it(TT("crimson_robe_helm"), 1),
            it(TT("crimson_robe_chest"), 1), it(TT("crimson_robe_legs"), 1), it(TT("crimson_boots"), 1), it(M("gold_nugget"), 3, 2, 6),
            it(M("red_dye"), 3, 1, 3), it(NV("sulfur"), 2, 1, 3)]}]})


def main():
    NBT.mkdir(parents=True, exist_ok=True)
    (NBT / "site.nbt").write_bytes(site().bytes())
    w(RI / "worldgen/template_pool/cult_dig/start.json", {"fallback": "minecraft:empty", "elements": [{"weight": 1, "element": {
        "element_type": "minecraft:single_pool_element", "location": "reality_incursions:cult_dig/site",
        "processors": "minecraft:empty", "projection": "rigid"}}]})
    w(RI / "tags/worldgen/biome/has_structure/cult_dig.json", {"replace": False, "values": ["#reality_incursions:has_structure/mound"]})
    cult = lambda n, wt, lo, hi: {"type": TT(n), "weight": wt, "minCount": lo, "maxCount": hi}
    w(RI / "worldgen/structure/cult_dig.json", {
        "type": "minecraft:jigsaw", "biomes": "#reality_incursions:has_structure/cult_dig", "step": "surface_structures",
        "terrain_adaptation": "beard_box", "start_pool": "reality_incursions:cult_dig/start", "size": 1,
        "start_height": {"absolute": -G}, "project_start_to_heightmap": "WORLD_SURFACE_WG", "max_distance_from_center": 16,
        "use_expansion_hack": False,
        "spawn_overrides": {"monster": {"bounding_box": "full", "spawns": [
            cult("cultist_knight", 6, 1, 2), cult("cultist_cleric", 4, 1, 2), cult("cultist_ranger", 1, 1, 1)]}}})
    w(RI / "worldgen/structure_set/cult_digs.json", {
        "structures": [{"structure": "reality_incursions:cult_dig", "weight": 1}],
        "placement": {"type": "minecraft:random_spread", "salt": 771240913, "spacing": 52, "separation": 20}})
    loot()
    print("I-77: reality_incursions:cult_dig (1 piece, set cult_digs 52/20)")


if __name__ == "__main__":
    main()
