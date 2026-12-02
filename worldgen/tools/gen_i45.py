#!/usr/bin/env python3
"""gen_i45.py - Incursions pass I-45: the piglin hold (reality_incursions:piglin_hold), the pack's fortress replacement.
Run after gen_i44, before `build.py data`. Safe to re-run.

A native piglin hold built in and around an older nether-brick fortress (lore: the piglins took the old fortress; the
Guild avoids it). One jigsaw structure, everything on one deck level F over tall support pillars (like the old fortress):
  bastion (start, 37x37 set piece): blackstone curtain wall with slab rampart walk + battlements, four gates, a central
      keep with the VAULT (guaranteed chest: netherite upgrade template + trim chance), two side chests, gold piles,
      basalt columns, soul lanterns; a placed garrison of 8 piglins + 3 brutes (finalized by the jigsaw -> they get gear).
      Every walkable surface in the bastion is a bottom slab or other no-spawn block, so the structure's natural spawns
      (wither skeletons) cannot appear inside it - only on the fortress side.
  blaze towers x3 (dedicated connectors, placement priority 10, pool holds only towers -> 3 per hold barring overlap,
      at least 2): nether-brick towers, ladder to a top chamber with a blaze spawner behind fence windows.
  fortress ring (from the four gates): 5-wide nether-brick bridges (long/short), crossings, tees, enclosed corridors and
      turns, nether wart rooms (soul sand + wart), chest corridors (minecraft:chests/nether_bridge); caps as fallback.
Pillars run 40 blocks down to the template base (I-47; base y 14-30, below the lava sea).
Natural spawns (spawn_overrides, piece boxes): wither skeleton 10, skeleton 2, blaze 3, magma cube 3.
Placement: own set reality_incursions:piglin_holds (random_spread 27/6), all Nether biomes, y 40-56 start.
"""
import json, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nbtw import S as NS, I as NI, B as NB
from gen_pass4_2a import w, OUT
from gen_i41 import P, M, finalize

DP = OUT.parent
RI = DP / "reality_incursions"
NBT = RI / "structure/piglin_hold"
POOL = RI / "worldgen/template_pool/piglin_hold"
NSP = "reality_incursions:piglin_hold"
F = 40                                    # deck level above the template base: pillars run down to the base (I-47: long enough to reach the lava sea)
OUTN, FORT_IN, TOWER_IN = f"{NSP}_out", f"{NSP}_fort", f"{NSP}_tower"
VAULT = "reality_incursions:chests/piglin_hold_vault"


def jig(t, x, y, z, facing, name, target="minecraft:empty", pool="minecraft:empty", final=M("air"), prio=0):
    nbt = {"id": M("jigsaw"), "name": name, "target": target, "pool": pool, "final_state": final, "joint": "aligned"}
    if prio: nbt["placement_priority"] = NI(prio); nbt["selection_priority"] = NI(prio)
    t.set(x, y, z, M("jigsaw"), {"orientation": facing + "_up"}, nbt)

def stairs(t, x, y, z, mat, facing, half="bottom"):
    t.put(x, y, z, mat, {"facing": facing, "half": half, "shape": "straight", "waterlogged": "false"})
def slab(t, x, y, z, mat, typ="bottom"): t.put(x, y, z, mat, {"type": typ, "waterlogged": "false"})
def chest(t, x, y, z, facing, table):
    t.put(x, y, z, M("chest"), {"facing": facing, "type": "single", "waterlogged": "false"}, {"id": M("chest"), "LootTable": table})
def soul_lantern(t, x, y, z, hanging=True): t.put(x, y, z, M("soul_lantern"), {"hanging": "true" if hanging else "false", "waterlogged": "false"})
def mob(t, x, y, z, eid): t.entity(x + .5, y, z + .5, {"id": NS(eid), "PersistenceRequired": NB(1)})

def bb(r):
    p = r.random()
    return M("polished_blackstone_bricks") if p < .78 else M("cracked_polished_blackstone_bricks") if p < .93 else M("gilded_blackstone") if p < .96 else M("blackstone")

def nb(r):
    p = r.random()
    return M("nether_bricks") if p < .86 else M("cracked_nether_bricks") if p < .95 else M("red_nether_bricks")


# ---------------------------------------------------------------- bastion (start)
# Spawn-proofing by height (Kragnoth): wither skeletons are 2.4 tall and need 3 clear blocks; piglins/brutes (1.95) and
# players (1.8) fit in 2. Inside the bastion every floor has a solid block 3 up (arcade roof / 2-high storeys / 2-high
# doors), slab floors upstairs, lava in the open light wells. check_bastion() caps anything left over with a lantern.
FULLISH = ("slab", "stairs", "wall", "fence", "lantern", "chain", "plate", "ladder", "lava", "bars", "chest", "jigsaw", "air")

def three_high(t, x, y, z):
    """floor block at (x,y,z) with 3 clear cells above (unset counts as clear)"""
    n = t.name(x, y, z)
    if not n or any(k in n for k in FULLISH): return False
    return all(t.name(x, y + k, z) in ("", M("air")) for k in (1, 2, 3))

def check_bastion(t):
    fixed = 0
    for (x, y, z), (n, props, nbt) in list(t.b.items()):
        if y >= F and three_high(t, x, y, z):
            soul_lantern(t, x, y + 1, z, False); fixed += 1
    return fixed

def bastion():
    S = 37; t = P(S, F + 26, S, 4501); r = t.r; c = 18
    WELLS = [(4, 4), (28, 4), (4, 28), (28, 28)]          # 5x5 open light wells (lava)
    in_well = lambda x, z: any(wx <= x < wx + 5 and wz <= z < wz + 5 for wx, wz in WELLS)
    k0, k1 = 11, 25
    in_keep = lambda x, z: k0 <= x <= k1 and k0 <= z <= k1
    for x in range(S):                                    # foundation + full-block floor
        for z in range(S):
            for y in range(F): t.put(x, y, z, M("basalt") if (x + z + y) % 7 == 0 else M("blackstone"), {"axis": "y"} if (x + z + y) % 7 == 0 else None)
            t.put(x, F, z, M("polished_blackstone_bricks") if (x + z) % 5 else M("chiseled_polished_blackstone"))
    for x in range(S):                                    # curtain wall: 2 thick, 12 high, slab walk, battlements
        for z in range(S):
            if not (x < 2 or x > S - 3 or z < 2 or z > S - 3): continue
            for y in range(F + 1, F + 12): t.put(x, y, z, bb(r))
            if (x in (0, S - 1) or z in (0, S - 1)) and (x + z) % 2 == 0:   # battlement: full block under the wall (I-61)
                t.put(x, F + 12, z, M("polished_blackstone_bricks")); t.put(x, F + 13, z, M("polished_blackstone_brick_wall"))
            else: slab(t, x, F + 12, z, M("polished_blackstone_brick_slab"))
    for x in range(2, S - 2):
        for z in range(2, S - 2):
            for y in range(F + 1, F + 26): t.put(x, y, z, M("air"))
            if in_keep(x, z): continue
            if in_well(x, z):
                edge = x in (WELLS[0][0], WELLS[0][0] + 4, 28, 32) or z in (4, 8, 28, 32)
                t.put(x, F, z, M("polished_blackstone_bricks") if edge else M("lava"))
                if edge: t.put(x, F + 1, z, M("polished_blackstone_wall"))
                continue
            t.put(x, F + 3, z, M("crimson_slab") if (x + z) % 4 < 2 else M("polished_blackstone_brick_slab"), {"type": "bottom", "waterlogged": "false"})
            if (x - 2) % 4 == 0 and (z - 2) % 4 == 0:      # arcade posts; every other one is a lantern post
                if (x + z) % 8 == 4: t.put(x, F + 1, z, M("polished_basalt"), {"axis": "y"}); soul_lantern(t, x, F + 2, z, False)
                else: t.put(x, F + 1, z, M("polished_basalt"), {"axis": "y"}); t.put(x, F + 2, z, M("polished_basalt"), {"axis": "y"})
    for k in (0, S - 1):                                  # corner turrets, lantern-capped
        for kk in (0, S - 1):
            for y in range(F + 1, F + 16): t.put(k, y, kk, M("polished_basalt"), {"axis": "y"})
            t.put(k, F + 16, kk, M("chiseled_polished_blackstone")); soul_lantern(t, k, F + 17, kk, False)
    def gate(face):                                       # 5 wide, 2 high (piglin-sized), lintel at the third block
        for i in range(c - 2, c + 3):
            for y in (F + 1, F + 2):
                for d in (0, 1):
                    x, z = {"N": (i, d), "S": (i, S - 1 - d), "W": (d, i), "E": (S - 1 - d, i)}[face]
                    t.put(x, y, z, M("air"))
    for f, (x, z, facing) in (("N", (c, 0, "north")), ("S", (c, S - 1, "south")), ("W", (0, c, "west")), ("E", (S - 1, c, "east"))):
        gate(f); jig(t, x, F + 1, z, facing, OUTN, FORT_IN, f"{NSP}/fortress", final=M("air"))
    for (x, z, facing) in ((8, 0, "north"), (28, S - 1, "south"), (S - 1, 8, "east")):   # tower doors (2 high)
        for y in (F + 1, F + 2):
            for d in (0, 1):
                xx, zz = {"north": (x, d), "south": (x, S - 1 - d), "east": (S - 1 - d, z)}[facing]
                t.put(xx, y, zz, M("air"))
        jig(t, x, F + 1, z, facing, OUTN, TOWER_IN, f"{NSP}/tower", final=M("polished_blackstone_bricks"), prio=10)
    # keep: ground storey 2 high (ceiling slab at F+3), slab-floored storeys at F+7 and F+11, roof F+15
    for x in range(k0, k1 + 1):
        for z in range(k0, k1 + 1):
            edge = x in (k0, k1) or z in (k0, k1)
            corner = x in (k0, k1) and z in (k0, k1)
            for y in range(F + 1, F + 15):
                if edge: t.put(x, y, z, M("polished_basalt") if corner else bb(r), {"axis": "y"} if corner else None)
            if not edge:
                for y in (F + 3, F + 7, F + 11): slab(t, x, y, z, M("polished_blackstone_brick_slab"))
            slab(t, x, F + 15, z, M("polished_blackstone_brick_slab"))
    for f in "NSWE":                                      # keep doors: 3 wide, 2 high
        for i in range(c - 1, c + 2):
            for y in (F + 1, F + 2):
                x, z = {"N": (i, k0), "S": (i, k1), "W": (k0, i), "E": (k1, i)}[f]
                t.put(x, y, z, M("air"))
    for x in range(k0 + 1, k1):                           # keep windows (upper storeys)
        if x % 3 == 0:
            for z in (k0, k1):
                for y in (F + 8, F + 9, F + 12, F + 13): t.put(x, y, z, M("iron_bars"))
    for y in range(F + 1, F + 12): t.put(k0 + 1, y, c, M("ladder"), {"facing": "east", "waterlogged": "false"})
    # vault: gold dais (gold plates), the template chest, side chests, lanterns
    for x in range(c - 1, c + 2):
        for z in range(c - 1, c + 2):
            if (x, z) == (c, c): t.put(x, F, z, M("chiseled_polished_blackstone")); continue
            t.put(x, F, z, M("gold_block")); t.put(x, F + 1, z, M("light_weighted_pressure_plate"), {"power": "0"})
    chest(t, c, F + 1, c, "north", VAULT)
    chest(t, k0 + 2, F + 1, k1 - 2, "east", "minecraft:chests/bastion_other"); chest(t, k1 - 2, F + 1, k0 + 2, "west", "minecraft:chests/bastion_other")
    chest(t, k1 - 2, F + 8, k1 - 2, "north", "minecraft:chests/bastion_other")
    for x, z in ((k0 + 2, k0 + 2), (k1 - 2, k1 - 2), (k0 + 2, k1 - 2), (k1 - 2, k0 + 2)): soul_lantern(t, x, F + 2, z)
    for x, z in ((4, 22), (32, 12), (22, 32)):            # gold piles under the arcades
        t.put(x, F + 1, z, M("gold_block")); t.put(x, F + 2, z, M("light_weighted_pressure_plate"), {"power": "0"})
    for x in range(0, S, 2):                              # soul lanterns on the battlement posts
        for z in (0, S - 1):
            if x % 6 == 0 and t.name(x, F + 13, z) == M("polished_blackstone_brick_wall"): soul_lantern(t, x, F + 14, z, False)
    # garrison (placed; the jigsaw finalizes them -> gear)
    for x, z in ((5, 11), (11, 5), (27, 9), (31, 23), (9, 31), (23, 29), (15, 15), (21, 21)): mob(t, x, F + 1, z, M("piglin"))
    for x, z in ((c, c - 2), (c - 2, c + 1), (c + 2, c + 1)): mob(t, x, F + 1, z, M("piglin_brute"))
    return t


# ---------------------------------------------------------------- blaze tower
def tower():
    t = P(9, F + 25, 9, 4510); r = t.r; top = F + 16
    for x in range(9):
        for z in range(9):
            edge = x in (0, 8) or z in (0, 8)
            for y in range(F): t.put(x, y, z, nb(r) if edge or (x + z) % 3 == 0 else M("nether_bricks"))
            t.put(x, F, z, M("nether_bricks"))
            for y in range(F + 1, top + 8):
                if edge: t.put(x, y, z, nb(r))
                else: t.put(x, y, z, M("air"))
            t.put(x, top, z, M("nether_bricks")); t.put(x, top + 8, z, M("nether_brick_slab"), {"type": "bottom", "waterlogged": "false"})
    for y in (F + 1, F + 2): t.put(4, y, 8, M("air"))
    for y in range(F + 1, top + 1): t.put(4, y, 1, M("ladder"), {"facing": "south", "waterlogged": "false"})
    t.put(4, top, 1, M("ladder"), {"facing": "south", "waterlogged": "false"})
    for y in range(top + 2, top + 6):                     # chamber windows (fence grilles)
        for i in (2, 4, 6):
            for x, z in ((i, 0), (i, 8), (0, i), (8, i)): t.put(x, y, z, M("nether_brick_fence"))
    for y in (F + 5, F + 10):                             # arrow slits up the shaft
        for x, z in ((4, 0), (0, 4), (8, 4)): t.put(x, y, z, M("nether_brick_fence"))
    t.put(4, top + 3, 4, M("spawner"), None, {"id": M("mob_spawner"), "SpawnData": (10, {"entity": (10, {"id": NS(M("blaze"))})})})
    for x, z in ((1, 1), (7, 7)): t.put(x, top + 1, z, M("magma_block"))
    soul_lantern(t, 4, F + 8, 4); t.put(4, F + 9, 4, M("chain"), {"axis": "y", "waterlogged": "false"})
    for y in range(F + 10, top): t.put(4, y, 4, M("chain"), {"axis": "y", "waterlogged": "false"})
    jig(t, 4, F + 1, 8, "south", TOWER_IN)
    return t


# ---------------------------------------------------------------- fortress ring
def pillars(t, sx, sz, cols):
    r = t.r
    for (x0, z0) in cols:
        for x in range(x0, x0 + 3):
            for z in range(z0, z0 + 2):
                for y in range(F): t.put(x, y, z, nb(r))
        for y in range(F - 3, F):                         # arch shoulders under the deck
            for z in range(z0 - 1, z0 + 3):
                if 0 <= z < sz: t.put(x0 + 1, y, z, M("nether_bricks"))

def deck(t, x0, x1, z0, z1, fence=True):
    r = t.r
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            t.put(x, F, z, nb(r)); t.put(x, F - 1, z, M("nether_bricks"))
            for y in range(F + 1, F + 5): t.put(x, y, z, M("air"))
            if fence and x in (x0, x1): t.put(x, F + 1, z, M("nether_brick_fence"))

def ends(t, sx, sz, outs):
    """receive at south centre; outs = list of (face) for onward connectors"""
    cx = sx // 2
    jig(t, cx, F + 1, sz - 1, "south", FORT_IN)
    for f in outs:
        x, z, facing = {"N": (cx, 0, "north"), "E": (sx - 1, sz // 2, "east"), "W": (0, sz // 2, "west")}[f]
        if f in "EW":
            for y in range(F + 1, F + 4): t.put(x, y, z, M("air")) if t.name(x, y, z) == M("nether_brick_fence") else None
        jig(t, x, F + 1, z, facing, OUTN, FORT_IN, f"{NSP}/fortress", final=M("nether_brick_fence"))

def bridge(L, seed):
    t = P(5, F + 5, L, seed); deck(t, 0, 4, 0, L - 1)
    pillars(t, 5, L, [(1, z) for z in range(2, L - 2, 7)])
    for z in range(3, L - 2, 6): t.put(4, F + 2, z, M("nether_brick_fence")); t.put(0, F + 2, z, M("nether_brick_fence"))
    ends(t, 5, L, "N"); return t

def crossing(tee=False):
    t = P(9, F + 5, 9, 4530 + tee); deck(t, 0, 8, 0, 8, fence=False)
    for x in range(9):
        for z in range(9):
            if (x in (0, 8) or z in (0, 8)) and not (3 <= x <= 5 or 3 <= z <= 5): t.put(x, F + 1, z, M("nether_brick_fence"))
    if tee:
        for x in range(3, 6): t.put(x, F + 1, 0, M("nether_brick_fence"))
    pillars(t, 9, 9, [(3, 3)])
    for x, z in ((1, 1), (7, 7)): t.put(x, F + 1, z, M("nether_bricks")); t.put(x, F + 2, z, M("soul_lantern"), {"hanging": "false", "waterlogged": "false"})
    # narrow the side mouths to the 5-wide bridges
    t.put(4, F + 1, 8, M("air"))
    jig(t, 4, F + 1, 8, "south", FORT_IN)
    for f, (x, z, facing) in (("E", (8, 4, "east")), ("W", (0, 4, "west")), ("N", (4, 0, "north"))):
        if tee and f == "N": continue
        jig(t, x, F + 1, z, facing, OUTN, FORT_IN, f"{NSP}/fortress", final=M("nether_brick_fence"))
    return t

def corridor_shell(t, sx, sz):
    r = t.r
    for x in range(sx):
        for z in range(sz):
            t.put(x, F, z, nb(r)); t.put(x, F + 5, z, M("nether_bricks"))
            for y in range(F + 1, F + 5): t.put(x, y, z, nb(r) if x in (0, sx - 1) else M("air"))
            for y in range(F - 2, F): t.put(x, y, z, M("nether_bricks"))

def corridor(L=9, chest_room=False):
    t = P(5, F + 6, L, 4540 + chest_room); corridor_shell(t, 5, L)
    for z in range(1, L - 1, 3):
        for x in (0, 4): t.put(x, F + 2, z, M("nether_brick_fence")); t.put(x, F + 3, z, M("nether_brick_fence"))
    pillars(t, 5, L, [(1, L // 2)])
    if chest_room:
        chest(t, 3, F + 1, L // 2 - 2, "west", "minecraft:chests/nether_bridge")
        soul_lantern(t, 2, F + 4, L // 2)
    ends(t, 5, L, "N"); return t

def corridor_turn():
    t = P(5, F + 6, 5, 4550); corridor_shell(t, 5, 5)
    for z in range(1, 4): t.put(4, F + 1, z, M("air")); t.put(4, F + 2, z, M("air")); t.put(4, F + 3, z, M("air"))
    for x in range(1, 4):
        for y in range(F + 1, F + 5): t.put(x, y, 0, M("nether_bricks"))
    for z in range(1, 4):
        for y in (F + 4,): t.put(4, y, z, M("nether_bricks"))
    t.put(2, F + 4, 2, M("soul_lantern"), {"hanging": "true", "waterlogged": "false"})
    jig(t, 2, F + 1, 4, "south", FORT_IN)
    jig(t, 4, F + 1, 2, "east", OUTN, FORT_IN, f"{NSP}/fortress", final=M("nether_bricks"))
    return t

def wart_room():
    t = P(13, F + 8, 13, 4560); r = t.r
    for x in range(13):
        for z in range(13):
            edge = x in (0, 12) or z in (0, 12)
            t.put(x, F, z, nb(r)); t.put(x, F + 7, z, M("nether_bricks"))
            for y in range(F - 2, F): t.put(x, y, z, M("nether_bricks"))
            for y in range(F + 1, F + 7): t.put(x, y, z, nb(r) if edge else M("air"))
    for x in range(2, 11):
        for z in (2, 3, 9, 10):
            t.put(x, F, z, M("soul_sand")); t.put(x, F + 1, z, M("nether_wart"), {"age": str(r.choice((1, 2, 3)))})
    for x in (1, 11):
        for z in range(2, 11): stairs(t, x, F + 1, z, M("nether_brick_stairs"), "east" if x == 1 else "west")
    for x in range(4, 9, 2):
        for y in (F + 3, F + 4): t.put(x, y, 0, M("nether_brick_fence")); t.put(x, y, 12, M("nether_brick_fence"))
    pillars(t, 13, 13, [(1, 5), (9, 5)])
    for y in range(F + 1, F + 4):
        for x in (5, 6, 7): t.put(x, y, 12, M("air")); t.put(x, y, 0, M("air"))
    soul_lantern(t, 6, F + 6, 6)
    jig(t, 6, F + 1, 12, "south", FORT_IN)
    jig(t, 6, F + 1, 0, "north", OUTN, FORT_IN, f"{NSP}/fortress", final=M("nether_bricks"))
    return t

def cap():
    t = P(5, F + 3, 2, 4570); deck(t, 0, 4, 0, 1)
    for x in range(5): t.put(x, F + 1, 0, M("nether_brick_fence"))
    t.put(2, F + 1, 0, M("nether_bricks")); t.put(2, F + 2, 0, M("soul_lantern"), {"hanging": "false", "waterlogged": "false"})
    jig(t, 2, F + 1, 1, "south", FORT_IN); return t


# ---------------------------------------------------------------- data
def elem(n, wt): return {"weight": wt, "element": {"element_type": "minecraft:single_pool_element", "location": f"{NSP}/{n}",
                         "processors": "minecraft:empty", "projection": "rigid"}}
def it(name, wt, lo=1, hi=1):
    e = {"type": "minecraft:item", "name": name, "weight": wt}
    if hi > 1: e["functions"] = [{"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": lo, "max": hi}}]
    return e

def main():
    NBT.mkdir(parents=True, exist_ok=True)
    b = bastion(); n = check_bastion(b)
    pieces = {"bastion": b, "tower": tower(), "bridge_long": bridge(19, 4520), "bridge_short": bridge(9, 4521),
              "crossing": crossing(), "tee": crossing(True), "corridor": corridor(), "chest_corridor": corridor(9, True),
              "corridor_turn": corridor_turn(), "wart_room": wart_room(), "cap": cap()}
    for k, t in pieces.items(): finalize(t); (NBT / f"{k}.nbt").write_bytes(t.bytes())
    pools = {"bastion": ([("bastion", 1)], None), "tower": ([("tower", 1)], None),
             "fortress": ([("bridge_long", 4), ("bridge_short", 3), ("crossing", 2), ("tee", 2), ("corridor", 3), ("chest_corridor", 2),
                           ("corridor_turn", 2), ("wart_room", 1)], "caps"), "caps": ([("cap", 1)], None)}
    for p, (els, fb) in pools.items():
        w(POOL / f"{p}.json", {"fallback": f"{NSP}/{fb}" if fb else "minecraft:empty", "elements": [elem(e, wt) for e, wt in els]})
    sp = lambda t_, wt, lo, hi: {"type": M(t_), "weight": wt, "minCount": lo, "maxCount": hi}
    w(RI / "worldgen/structure/piglin_hold.json", {
        "type": "minecraft:jigsaw", "biomes": "#minecraft:is_nether", "step": "underground_decoration",
        "spawn_overrides": {"monster": {"bounding_box": "piece", "spawns": [sp("wither_skeleton", 10, 2, 4), sp("skeleton", 2, 2, 3),
                                                                           sp("blaze", 3, 1, 2), sp("magma_cube", 3, 2, 3)]}},
        "terrain_adaptation": "none", "start_pool": f"{NSP}/bastion", "size": 7,
        "start_height": {"type": "minecraft:uniform", "min_inclusive": {"absolute": 14}, "max_inclusive": {"absolute": 30}},
        "max_distance_from_center": 112, "use_expansion_hack": False})
    w(RI / "worldgen/structure_set/piglin_holds.json", {"structures": [{"structure": f"{NSP}", "weight": 1}],
        "placement": {"type": "minecraft:random_spread", "spacing": 27, "separation": 6, "salt": 1452089877,
                      "exclusion_zone": {"other_set": "dying_world:nether_foundries", "chunk_count": 10}}})   # I-61: not beside a foundry
    w(RI / "loot_table/chests/piglin_hold_vault.json", {"type": "minecraft:chest", "pools": [
        {"rolls": 1, "entries": [it(M("netherite_upgrade_smithing_template"), 1)]},
        {"rolls": 1, "entries": [it(M("snout_armor_trim_smithing_template"), 3), it(M("rib_armor_trim_smithing_template"), 3),
                                 {"type": "minecraft:empty", "weight": 4}]},
        {"rolls": {"type": "minecraft:uniform", "min": 3, "max": 5}, "entries": [
            it(M("gold_block"), 3, 1, 3), it(M("gold_ingot"), 6, 4, 9), it(M("ancient_debris"), 2, 1, 2), it(M("golden_apple"), 2),
            it(M("crying_obsidian"), 3, 2, 5), it(M("magma_cream"), 3, 2, 5), it(M("netherite_scrap"), 1),
            {"type": "minecraft:item", "name": M("golden_sword"), "weight": 2, "functions": [{"function": "minecraft:enchant_randomly"}]}]}]})
    print(f"I-45: piglin hold, {len(pieces)} pieces; leftover 3-high spots capped in the bastion: {n}")


if __name__ == "__main__":
    main()
