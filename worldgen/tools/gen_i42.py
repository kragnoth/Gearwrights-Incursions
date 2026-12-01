#!/usr/bin/env python3
"""gen_i42.py - Incursions pass I-42: the minehead (reality_incursions:minehead) replaces the collapsed_minehead stub.
Run after gen_i41, before `build.py data`. Safe to re-run.

A working frontier mine, mostly a plain ore mine; some dig down to something buried. One jigsaw structure:
  head (start, surface)   timber headframe with a sheave wheel over a ladder shaft, winding house, tool shed, spoil
                          heap, ore-cart line; two miners (toolsmith, mason) at the entrance
  shaft (16 deep)         timbered ladder shaft -> one of three bottoms:
    seam_hub   (6)        working seam: rail drifts (straights, bends, tees, stopes, ore-face ends), ore in the walls;
                          one miner at the hub, one in a stope variant
    probe_hub  (2)        survey probes: narrow branching drifts, core-sample ends, one breach into a void; a surveyor
    excavation (2)        a cut chamber with a ladder tower and scaffolds around a buried find; surveyor + miner
  finds (excavation centre): neutral obsidian obelisk 3, amethyst geode 2, fossil 2; faction-themed 1 each:
    thaumic (Thaumaturge eldritch obelisk on glyphed ancient stone), blood (NeoVitae ritual stone ring),
    spirits (Tarbound tar seep, votive racks), guild (impossibly fine Create cogwork set in basalt)
Vertical joints are 'aligned' (children keep the head's rotation, so the ladders line up through every piece).
Placement: dying_world landmarks set weight 9 (the old collapsed_minehead slot); biomes = the old minehead's
(#gearwrights:has_structure/collapsed_minehead). The dying_world collapsed_minehead stub is deleted.
"""
import json, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nbtw import S as NS, I as NI, B as NB
from gen_pass4_2a import w, OUT
from gen_i41 import P, M, TT, NV, H4, OPP, stairs, pillar, candle, chain, skull, finalize

DP = OUT.parent
RI = DP / "reality_incursions"
NBT = RI / "structure/minehead"
POOL = RI / "worldgen/template_pool/minehead"
C = lambda n: "create:" + n
TB = lambda n: "tarbound:" + n
NS_ = "reality_incursions:minehead"
OUTN = "reality_incursions:minehead_out"
SHAFT_IN, BOTTOM_IN, DRIFT_IN, PROBE_IN, FIND_IN = (f"{NS_}_{k}" for k in ("shaft", "bottom", "drift", "probe", "find"))
STORE, CACHE, DIG = (f"reality_incursions:chests/minehead_{k}" for k in ("store", "cache", "dig"))
DEPTH = 16


# ---------------------------------------------------------------- helpers
def rock(r, ore=0.0):
    p = r.random()
    if p < ore:
        q = r.random()
        return M("coal_ore") if q < .38 else M("iron_ore") if q < .66 else M("copper_ore") if q < .84 else C("zinc_ore") if q < .95 else M("gold_ore")
    p = r.random()
    return M("stone") if p < .62 else M("andesite") if p < .78 else M("tuff") if p < .88 else M("cobblestone") if p < .95 else M("gravel")

def log(t, x, y, z, axis="y", wood="spruce"): t.put(x, y, z, M(f"{wood}_log"), {"axis": axis})
def ladder(t, x, y, z, facing="south"): t.put(x, y, z, M("ladder"), {"facing": facing, "waterlogged": "false"})
def lantern(t, x, y, z, hanging=True): t.put(x, y, z, M("lantern"), {"hanging": "true" if hanging else "false", "waterlogged": "false"})
def barrel(t, x, y, z, table=CACHE): t.put(x, y, z, M("barrel"), {"facing": "up", "open": "false"}, {"id": M("barrel"), "LootTable": table})
def chest(t, x, y, z, facing, table):
    t.put(x, y, z, M("chest"), {"facing": facing, "type": "single", "waterlogged": "false"}, {"id": M("chest"), "LootTable": table})
def rail(t, x, y, z, shape="north_south"): t.put(x, y, z, M("rail"), {"shape": shape, "waterlogged": "false"})
def villager(t, x, y, z, prof):
    t.entity(x + .5, y, z + .5, {"id": NS(M("villager")), "PersistenceRequired": NB(1), "Xp": NI(1),
                                 "VillagerData": (10, {"profession": NS(M(prof)), "level": NI(2), "type": NS(M("plains"))})})

def vjig(t, x, y, z, up, name, target="minecraft:empty", pool="minecraft:empty", final=M("air")):
    t.set(x, y, z, M("jigsaw"), {"orientation": ("up" if up else "down") + "_north"},
          {"id": M("jigsaw"), "name": name, "target": target, "pool": pool, "final_state": final, "joint": "aligned"})

def hjig(t, x, y, z, facing, name, target="minecraft:empty", pool="minecraft:empty", final=M("air")):
    t.set(x, y, z, M("jigsaw"), {"orientation": facing + "_up"},
          {"id": M("jigsaw"), "name": name, "target": target, "pool": pool, "final_state": final, "joint": "aligned"})

def landing(t, cx, top, cz, floor=1):
    """shaft arrives over (cx, top, cz): 3x3 hole in the ceiling, post + ladder down to the floor, up-jigsaw."""
    for x in range(cx - 1, cx + 2):
        for z in range(cz - 1, cz + 2): t.put(x, top, z, M("air"))
    for y in range(floor, top + 1): log(t, cx, y, cz - 2); ladder(t, cx, y, cz - 1)
    vjig(t, cx, top, cz, True, BOTTOM_IN)


# ---------------------------------------------------------------- surface
def head():
    t = P(25, 17, 25, 4201); r = t.r; cx = cz = 12
    for x in range(25):                                   # worked ground: path, gravel, coarse dirt patches
        for z in range(25):
            d = math.hypot(x - cx, z - cz)
            if d < 10.5 and r.random() < .75:
                t.put(x, 0, z, M("dirt_path") if abs(x - cx) <= 1 and z < cz else M("gravel") if r.random() < .35 else M("coarse_dirt"))
    for x in range(cx - 2, cx + 3):                       # collar
        for z in range(cz - 2, cz + 3):
            edge = abs(x - cx) == 2 or abs(z - cz) == 2
            t.put(x, 0, z, M("cobblestone") if edge else M("air"))
            if edge and (x - cx, z - cz) != (0, -2): t.put(x, 1, z, M("spruce_fence"))
    t.put(cx, 1, cz - 2, M("air"))                        # gap in the rail at the ladder side
    ladder(t, cx, 0, cz - 1); ladder(t, cx, 1, cz - 1); log(t, cx, 1, cz - 2)
    t.put(cx, 1, cz - 2, M("spruce_fence_gate"), {"facing": "north", "in_wall": "false", "open": "false", "powered": "false"})
    vjig(t, cx, 0, cz, False, OUTN, SHAFT_IN, f"{NS_}/shaft")
    # headframe: four legs, braces, platform, sheave
    for lx, lz in ((cx - 2, cz - 2), (cx + 2, cz - 2), (cx - 2, cz + 2), (cx + 2, cz + 2)):
        for y in range(1, 13): log(t, lx, y, lz)
    for y in (5, 9):
        for i in range(cx - 1, cx + 2):
            log(t, i, y, cz - 2, "x"); log(t, i, y, cz + 2, "x"); log(t, cx - 2, y, i, "z"); log(t, cx + 2, y, i, "z")
    t.fill(cx - 2, 13, cz - 2, cx + 2, 13, cz + 2, M("spruce_planks"))
    for x in (cx - 2, cx + 2):
        for z in (cz - 2, cz + 2): t.put(x, 14, z, M("spruce_fence"))
    t.put(cx, 14, cz, C("large_cogwheel"), {"axis": "x"})
    t.put(cx - 1, 14, cz, M("spruce_log"), {"axis": "x"}); t.put(cx + 1, 14, cz, M("spruce_log"), {"axis": "x"})
    for y in range(2, 13): t.put(cx, y, cz, M("chain"), {"axis": "y", "waterlogged": "false"})
    for lx, lz in ((cx - 3, cz - 2), (cx + 3, cz + 2)): t.put(lx, 1, lz, M("spruce_fence")); t.put(lx, 2, lz, M("spruce_fence")); lantern(t, lx, 3, lz, False)
    # winding house (east): cobble walls, plank roof, drum + rope to the sheave
    x0, x1, z0, z1 = 17, 23, 9, 15
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            t.put(x, 0, z, M("spruce_planks"))
            edge = x in (x0, x1) or z in (z0, z1)
            for y in range(1, 5):
                if edge: t.put(x, y, z, M("spruce_log") if x in (x0, x1) and z in (z0, z1) else M("cobblestone"),
                               {"axis": "y"} if x in (x0, x1) and z in (z0, z1) else None)
                else: t.put(x, y, z, M("air"))
            t.put(x, 5, z, M("spruce_planks") if edge else M("spruce_slab"), None if edge else {"type": "top", "waterlogged": "false"})
    for z in range(z0, z1 + 1): stairs(t, x0, 6, z, M("spruce_stairs"), "east"); stairs(t, x1, 6, z, M("spruce_stairs"), "west")
    for z in range(z0, z1 + 1):
        for x in range(x0 + 1, x1): t.put(x, 6, z, M("spruce_slab"), {"type": "bottom", "waterlogged": "false"})
    t.put(x0, 1, cz, M("air")); t.put(x0, 2, cz, M("air"))
    t.put(x0, 1, cz, M("spruce_door"), {"facing": "west", "half": "lower", "hinge": "left", "open": "false", "powered": "false"})
    t.put(x0, 2, cz, M("spruce_door"), {"facing": "west", "half": "upper", "hinge": "left", "open": "false", "powered": "false"})
    for z in (z0 + 2, z1 - 2): t.put(x1, 2, z, M("glass_pane"))
    t.put(20, 2, 12, C("large_cogwheel"), {"axis": "z"}); t.put(20, 1, 12, M("spruce_planks"))
    barrel(t, 22, 1, 14, STORE); t.put(22, 1, 10, M("crafting_table")); lantern(t, 20, 4, 10)
    # tool shed (west): lean-to with racks, the miners' workstations, the stores chest
    for x in range(2, 8):                                 # lean-to: plank back wall (z=4), fence posts, slab roof
        for z in range(4, 9):
            t.put(x, 0, z, M("spruce_planks"))
            for y in (1, 2, 3):
                if z == 4: t.put(x, y, z, M("spruce_planks"))
                elif x in (2, 7) and z == 8: t.put(x, y, z, M("spruce_fence"))
            t.put(x, 4, z, M("spruce_slab"), {"type": "bottom", "waterlogged": "false"})
    for x in range(3, 7):
        for z in range(5, 8):
            for y in (1, 2): t.put(x, y, z, M("air"))
    chest(t, 3, 1, 5, "south", STORE); t.put(4, 1, 5, M("smithing_table")); t.put(5, 1, 5, M("stonecutter"), {"facing": "south"})
    t.put(6, 1, 5, M("grindstone"), {"face": "floor", "facing": "south"}); lantern(t, 4, 3, 6)
    # spoil heap (south-west) and cart line from the collar
    for x in range(1, 9):
        for z in range(15, 24):
            h = 3 - math.hypot((x - 4.5) / 1.4, (z - 19.5) / 1.8)
            for y in range(1, max(0, int(h)) + 1): t.put(x, y, z, M("gravel") if r.random() < .5 else M("cobblestone") if r.random() < .5 else M("andesite"))
    for z in range(cz + 3, 19): rail(t, cx, 1, z)
    for x in range(8, cx): rail(t, x, 1, 19, "east_west")
    t.put(cx, 1, 19, M("rail"), {"shape": "north_west", "waterlogged": "false"})
    barrel(t, 9, 1, 20, CACHE); barrel(t, 10, 1, 20, CACHE)
    villager(t, 5, 1, 9, "toolsmith"); villager(t, 15, 1, 8, "mason")
    return t


def shaft():
    t = P(5, DEPTH, 5, 4210); r = t.r
    for y in range(DEPTH):
        timber = y % 4 == 0
        for x in range(5):
            for z in range(5):
                edge = x in (0, 4) or z in (0, 4)
                if not edge: t.put(x, y, z, M("air")); continue
                t.put(x, y, z, M("spruce_planks") if timber and (x in (0, 4)) != (z in (0, 4)) else
                      M("spruce_log") if x in (0, 4) and z in (0, 4) else rock(r, .05), {"axis": "y"} if x in (0, 4) and z in (0, 4) else None)
        ladder(t, 2, y, 1); t.put(2, y, 0, M("spruce_planks"))
    vjig(t, 2, DEPTH - 1, 2, True, SHAFT_IN)
    vjig(t, 2, 0, 2, False, OUTN, BOTTOM_IN, f"{NS_}/bottom")
    return t


# ---------------------------------------------------------------- seam (working mine)
def drift_shell(t, sx, L, ore=.09):
    """rail drift 7 wide (interior x 2..4, y 1..3); timber sets every 4 blocks; ore in the walls."""
    r = t.r
    for z in range(L):
        for x in range(sx):
            t.put(x, 0, z, rock(r)); t.put(x, 4, z, rock(r, ore))
            for y in range(1, 4): t.put(x, y, z, M("air") if 2 <= x <= 4 else rock(r, ore))
        if z % 4 == 2:
            for y in range(1, 4): log(t, 1, y, z); log(t, 5, y, z)
            for x in range(1, 6): log(t, x, 4, z, "x")

def end_opening(t, z, cx=3, h=3):
    for x in (cx - 1, cx, cx + 1):
        for y in range(1, h + 1): t.put(x, y, z, M("air"))

def seam_hub():
    t = P(13, 7, 13, 4220); r = t.r
    for x in range(13):
        for z in range(13):
            t.put(x, 0, z, rock(r)); t.put(x, 6, z, rock(r, .06))
            edge = x in (0, 12) or z in (0, 12)
            for y in range(1, 6): t.put(x, y, z, rock(r, .1) if edge else M("air"))
    for x, z in ((2, 2), (10, 2), (2, 10), (10, 10)):
        for y in range(1, 6): log(t, x, y, z)
    for i in range(2, 11):
        log(t, i, 5, 2, "x"); log(t, i, 5, 10, "x")
    landing(t, 6, 6, 6)
    for f, (x, z) in (("north", (6, 0)), ("east", (12, 6)), ("west", (0, 6))):
        for k in (-1, 0, 1):
            for y in (1, 2, 3):
                t.put(x + (k if f == "north" else 0), y, z + (k if f != "north" else 0), M("air"))
        hjig(t, x, 1, z, f, OUTN, DRIFT_IN, f"{NS_}/drift", final=M("stone"))
    for z in range(1, 6): rail(t, 6, 1, z)
    for x in range(1, 6): rail(t, x, 1, 6, "east_west")
    for x in range(7, 12): rail(t, x, 1, 6, "east_west")
    barrel(t, 10, 1, 11); barrel(t, 11, 1, 11); barrel(t, 11, 1, 10)
    t.put(1, 1, 11, M("crafting_table")); t.put(2, 1, 11, M("chest"), {"facing": "north", "type": "single", "waterlogged": "false"}, {"id": M("chest"), "LootTable": CACHE})
    lantern(t, 4, 4, 2); lantern(t, 8, 4, 10); lantern(t, 4, 4, 10)
    t.put(8, 1, 3, M("raw_iron_block")); t.put(9, 1, 3, M("coal_block"))
    villager(t, 3, 1, 8, "toolsmith")
    return t

def drift_straight(v):
    L = 12; t = P(7, 5, L, 4230 + v); drift_shell(t, 7, L)
    for z in range(L): rail(t, 3, 1, z)
    lantern(t, 3, 3, 6) if v == 1 else lantern(t, 3, 3, 10)
    if v == 2: barrel(t, 2, 1, 5)
    hjig(t, 3, 1, L - 1, "south", DRIFT_IN); hjig(t, 3, 1, 0, "north", OUTN, DRIFT_IN, f"{NS_}/drift", final=M("stone"))
    return t

def drift_bend():
    t = P(7, 5, 7, 4240); r = t.r
    for x in range(7):
        for z in range(7):
            t.put(x, 0, z, rock(r)); t.put(x, 4, z, rock(r, .09))
            for y in range(1, 4): t.put(x, y, z, M("air") if (2 <= x <= 4 and z >= 2) or (2 <= z <= 4 and x >= 2) else rock(r, .09))
    for y in range(1, 4): log(t, 1, y, 1)
    for z in range(4, 7): rail(t, 3, 1, z)
    t.put(3, 1, 3, M("rail"), {"shape": "south_east", "waterlogged": "false"})
    for x in range(4, 7): rail(t, x, 1, 3, "east_west")
    lantern(t, 3, 3, 3)
    hjig(t, 3, 1, 6, "south", DRIFT_IN); hjig(t, 6, 1, 3, "east", OUTN, DRIFT_IN, f"{NS_}/drift", final=M("stone"))
    return t

def drift_tee():
    t = P(7, 5, 7, 4245); r = t.r
    for x in range(7):
        for z in range(7):
            t.put(x, 0, z, rock(r)); t.put(x, 4, z, rock(r, .09))
            for y in range(1, 4): t.put(x, y, z, M("air") if 2 <= x <= 4 or (2 <= z <= 4 and x >= 2) else rock(r, .09))
    for z in range(7): rail(t, 3, 1, z)
    for x in range(4, 7): rail(t, x, 1, 3, "east_west")
    t.put(3, 1, 3, M("rail"), {"shape": "south_east", "waterlogged": "false"})
    lantern(t, 3, 3, 3)
    hjig(t, 3, 1, 6, "south", DRIFT_IN)
    hjig(t, 3, 1, 0, "north", OUTN, DRIFT_IN, f"{NS_}/drift", final=M("stone"))
    hjig(t, 6, 1, 3, "east", OUTN, DRIFT_IN, f"{NS_}/drift", final=M("stone"))
    return t

def stope(v):
    """worked ore chamber: rich walls, scaffold to the face, ore carts, one miner in variant 1"""
    t = P(11, 7, 11, 4250 + v); r = t.r
    for x in range(11):
        for z in range(11):
            t.put(x, 0, z, rock(r)); t.put(x, 6, z, rock(r, .2))
            d = math.hypot(x - 5, (z - 4.5) * .9)
            for y in range(1, 6):
                inside = d < 4.6 - (y == 5) * .9 and not (x in (0, 10) or z in (0, 10))
                t.put(x, y, z, M("air") if inside else rock(r, .28))
    end_opening(t, 10, 5)
    for y in (1, 2, 3): t.put(5, y, 9, M("air"))
    for z in range(5, 11): rail(t, 5, 1, z)
    for y in range(1, 4): t.put(3, y, 2, M("scaffolding"), {"bottom": "false", "distance": "0", "waterlogged": "false"})
    for y in range(1, 5): log(t, 2, y, 7); log(t, 8, y, 7)
    lantern(t, 5, 4, 5) if v == 1 else lantern(t, 7, 4, 4)
    barrel(t, 7, 1, 8)
    if v == 2: barrel(t, 8, 1, 8)
    if v == 1: villager(t, 6, 1, 4, "toolsmith")
    else: t.put(6, 1, 3, M("iron_ore")); t.put(7, 1, 3, M("raw_iron_block"))
    hjig(t, 5, 1, 10, "south", DRIFT_IN)
    return t

def drift_end():
    t = P(7, 5, 5, 4260); r = t.r
    for x in range(7):
        for z in range(5):
            t.put(x, 0, z, rock(r)); t.put(x, 4, z, rock(r, .25))
            for y in range(1, 4): t.put(x, y, z, M("air") if 2 <= x <= 4 and z >= 1 else rock(r, .3))
    for z in range(1, 5): rail(t, 3, 1, z)
    lantern(t, 3, 3, 2)
    hjig(t, 3, 1, 4, "south", DRIFT_IN)
    return t


# ---------------------------------------------------------------- probes (survey)
def probe_shell(t, L, ore=.06):
    r = t.r
    for z in range(L):
        for x in range(3):
            t.put(x, 0, z, rock(r)); t.put(x, 3, z, rock(r, ore))
            for y in (1, 2): t.put(x, y, z, M("air") if x == 1 else rock(r, ore))

def probe_hub():
    t = P(9, 6, 9, 4270); r = t.r
    for x in range(9):
        for z in range(9):
            t.put(x, 0, z, rock(r)); t.put(x, 5, z, rock(r, .05))
            edge = x in (0, 8) or z in (0, 8)
            for y in range(1, 5): t.put(x, y, z, rock(r, .08) if edge else M("air"))
    landing(t, 4, 5, 4)
    for f, (x, z) in (("north", (4, 0)), ("east", (8, 4)), ("west", (0, 4))):
        t.put(x, 2, z, M("air")); hjig(t, x, 1, z, f, OUTN, PROBE_IN, f"{NS_}/probe", final=M("stone"))
    t.put(1, 1, 7, M("cartography_table")); barrel(t, 1, 1, 6, CACHE); barrel(t, 2, 1, 7, CACHE)
    for x in (6, 7): t.put(x, 1, 7, M("barrel"), {"facing": "up", "open": "false"})
    lantern(t, 2, 4, 2); lantern(t, 6, 4, 6)
    villager(t, 6, 1, 3, "cartographer")
    return t

def probe_straight():
    L = 9; t = P(3, 4, L, 4280); probe_shell(t, L)
    for z in (2, 6):
        for y in (1, 2): log(t, 0, y, z); log(t, 2, y, z)
        log(t, 1, 3, z, "x")
    hjig(t, 1, 1, L - 1, "south", PROBE_IN); hjig(t, 1, 1, 0, "north", OUTN, PROBE_IN, f"{NS_}/probe", final=M("stone"))
    return t

def probe_fork():
    t = P(5, 4, 5, 4285); r = t.r
    for x in range(5):
        for z in range(5):
            t.put(x, 0, z, rock(r)); t.put(x, 3, z, rock(r, .06))
            for y in (1, 2): t.put(x, y, z, M("air") if x == 2 or (z == 2 and x >= 2) or (z == 2 and x <= 2) else rock(r, .06))
    t.put(2, 3, 2, M("air"))
    t.put(1, 0, 1, M("stone"))
    hjig(t, 2, 1, 4, "south", PROBE_IN)
    hjig(t, 4, 1, 2, "east", OUTN, PROBE_IN, f"{NS_}/probe", final=M("stone"))
    hjig(t, 0, 1, 2, "west", OUTN, PROBE_IN, f"{NS_}/probe", final=M("stone"))
    return t

def probe_end():
    t = P(3, 4, 5, 4290); probe_shell(t, 5, .12)
    t.put(1, 1, 0, M("spruce_fence")); t.put(1, 2, 0, M("lantern"), {"hanging": "false", "waterlogged": "false"})
    barrel(t, 1, 1, 1, CACHE) if t.r.random() < .5 else t.put(1, 1, 1, M("tuff"))
    hjig(t, 1, 1, 4, "south", PROBE_IN)
    return t

def probe_breach():
    """the drift broke into a void: a rough natural pocket, fenced off"""
    t = P(9, 9, 9, 4295); r = t.r
    for x in range(9):
        for z in range(9):
            for y in range(9):
                d = math.hypot(x - 4, (y - 4) * 1.2, z - 3.5)
                t.put(x, y, z, M("air") if d < 3.6 + r.random() * .6 else rock(r, .04) if d < 5 else M("stone"))
    for z in range(6, 9):
        for y in (1, 2): t.put(4, y, z, M("air"))
        t.put(4, 0, z, rock(r))
    t.put(4, 1, 6, M("spruce_fence")); t.put(4, 2, 6, M("spruce_fence"))
    t.put(4, 1, 7, M("air"))
    t.put(4, 2, 7, M("air"))
    hjig(t, 4, 1, 8, "south", PROBE_IN)
    return t


# ---------------------------------------------------------------- excavation + finds
def excavation():
    t = P(19, 16, 19, 4300); r = t.r; c = 9
    for x in range(19):
        for z in range(19):
            t.put(x, 0, z, M("cobbled_deepslate") if math.hypot(x - c, z - c) < 4 else rock(r))
            for y in range(1, 16):
                d = math.hypot(x - c, z - c) + max(0, y - 11) * 1.3
                t.put(x, y, z, M("air") if d < 8.3 and y < 15 else rock(r, .05))
    for x in range(3, 6):                                 # the shaft opens down into the dome
        for z in range(2, 6):
            for y in range(1, 15): t.put(x, y, z, M("air"))
    landing(t, 4, 15, 4)
    for lx, lz in ((3, 14), (14, 14), (15, 6), (8, 2)):   # props to the roof
        for y in range(1, 13): log(t, lx, y, lz)
        t.put(lx + (1 if lx < 9 else -1), 6, lz, M("lantern"), {"hanging": "false", "waterlogged": "false"})
        t.put(lx + (1 if lx < 9 else -1), 5, lz, M("spruce_planks"))
    for y in range(1, 6): t.put(13, y, 8, M("scaffolding"), {"bottom": "false", "distance": "0", "waterlogged": "false"})
    t.put(2, 1, 9, M("cartography_table")); t.put(2, 1, 10, M("crafting_table"))
    chest(t, 2, 1, 11, "east", DIG); barrel(t, 3, 1, 12, CACHE)
    for x, z in ((6, 15), (12, 15), (15, 12)): t.put(x, 1, z, M("gravel"))
    t.put(12, 2, 15, M("gravel"))
    vjig(t, c, 0, c, True, OUTN, FIND_IN, f"{NS_}/finds", final=M("cobbled_deepslate"))
    villager(t, 3, 1, 7, "cartographer"); villager(t, 14, 1, 13, "mason")
    return t

FIND = (7, 12, 7)
def find_base(seed):
    t = P(*FIND, seed); vjig(t, 3, 0, 3, False, FIND_IN, final=M("cobbled_deepslate")); return t

def find_obelisk():
    t = find_base(4310); r = t.r
    for x in range(1, 6):
        for z in range(1, 6):
            if (x, z) != (3, 3): t.put(x, 0, z, M("polished_blackstone") if x in (1, 5) or z in (1, 5) else M("obsidian"))
    for y in range(1, 7):
        for x in range(2, 5):
            for z in range(2, 5):
                t.put(x, y, z, M("crying_obsidian") if r.random() < .12 else M("obsidian"))
    for y in (7, 8): t.put(3, y, 3, M("obsidian"))
    t.put(3, 9, 3, M("crying_obsidian"))
    return t

def find_geode():
    t = find_base(4320); r = t.r
    for x in range(7):
        for y in range(0, 7):
            for z in range(7):
                d = math.hypot(x - 3, y - 3, z - 3)
                if d < 1.8: t.put(x, y, z, M("air"))
                elif d < 2.6: t.put(x, y, z, M("budding_amethyst") if r.random() < .08 else M("amethyst_block"))
                elif d < 3.3: t.put(x, y, z, M("calcite"))
                elif d < 3.6 and y > 0: t.put(x, y, z, M("smooth_basalt"))
    for x in range(1, 6):                                 # cracked open on the north face
        for y in range(2, 5): t.put(x, y, 0, M("air")); t.put(x, y, 1, M("air"))
    t.put(3, 1, 3, M("amethyst_cluster"), {"facing": "up", "waterlogged": "false"})
    t.put(3, 5, 3, M("amethyst_cluster"), {"facing": "down", "waterlogged": "false"})
    return t

def find_fossil():
    t = find_base(4330)
    for z in range(7): t.put(3, 1, z, M("bone_block"), {"axis": "z"})
    for z in (1, 3, 5):
        for x, y in ((2, 2), (1, 3), (1, 4), (4, 2), (5, 3), (5, 4)): t.put(x, y, z, M("bone_block"), {"axis": "y"})
        t.put(2, 5, z, M("bone_block"), {"axis": "x"}); t.put(4, 5, z, M("bone_block"), {"axis": "x"})
    skull(t, 3, 2, 0, 8)
    for x in (0, 6):
        for z in (0, 6): t.put(x, 0, z, M("suspicious_gravel"), {"dusted": "0"}, {"id": M("brushable_block"), "LootTable": "minecraft:archaeology/trail_ruins_common"})
    return t

def find_thaumic():
    t = find_base(4340)
    for x in range(1, 6):
        for z in range(1, 6):
            if (x, z) != (3, 3): t.put(x, 0, z, TT("stone_ancient_glyphed") if (x + z) % 2 else TT("stone_ancient_tile"))
    for p in range(6): t.put(3, 1 + p, 3, TT("eldritch_obelisk"), {"part": str(p), "sealed": "false"})
    for x, z in ((1, 1), (5, 1), (1, 5), (5, 5)): t.put(x, 1, z, TT("stone_ancient_pillar"), {"axis": "y"})
    return t

def find_blood():
    t = find_base(4350)
    for x in range(7):
        for z in range(7):
            d = math.hypot(x - 3, z - 3)
            if (x, z) != (3, 3) and d < 3.4: t.put(x, 0, z, NV("dungeon_tile"))
            if 2.5 <= d < 3.4: t.put(x, 1, z, NV("ritual_stone"))
    t.put(3, 1, 3, NV("dungeon_pillar_special"), {"axis": "y"}); t.put(3, 2, 3, NV("dungeon_eye"), {"axis": "y"})
    t.put(3, 3, 3, NV("dungeon_pillar_cap"), {"facing": "up"})
    for x, z in ((2, 2), (4, 4), (2, 4), (4, 2)): candle(t, x, 1, z, "red")
    return t

def find_spirits():
    t = find_base(4360)
    for x in range(1, 6):
        for z in range(1, 6):
            if (x, z) == (3, 3): continue
            d = math.hypot(x - 3, z - 3)
            t.put(x, 0, z, TB("tar") if d < 1.6 else M("blackstone"))
    t.put(3, 1, 3, TB("weeping_seep"))
    for x, z, f in ((1, 1, "south"), (5, 5, "north"), (1, 5, "east"), (5, 1, "west")):
        log(t, x, 1, z, "y"); t.put(x, 1, z, TB("tar_soaked_log"), {"axis": "y"}); t.put(x, 2, z, TB("votive_skull"), {"lit": "true"})
    t.put(0, 1, 3, TB("pitch_cask")); t.put(6, 1, 3, TB("votive_rack"), {"facing": "west", "lit": "true", "skull": "true"})
    return t

def find_guild():
    t = find_base(4370)
    for x in range(1, 6):
        for y in range(0, 6):
            for z in range(2, 5):
                if (x, y, z) == (3, 0, 3): continue
                t.put(x, y, z, M("smooth_basalt"))
    for x in range(2, 5):                                 # the face is cut away: gears set in the rock
        for y in range(1, 5): t.put(x, y, 2, M("air"))
    t.put(3, 3, 3, C("large_cogwheel"), {"axis": "z"}); t.put(2, 1, 3, C("cogwheel"), {"axis": "z"}); t.put(4, 1, 3, C("cogwheel"), {"axis": "z"})
    t.put(3, 1, 3, C("brass_casing")); t.put(2, 4, 3, C("shaft"), {"axis": "z"}); t.put(4, 4, 3, C("brass_casing"))
    for x in (1, 5): t.put(x, 6, 3, C("brass_casing"))
    return t


# ---------------------------------------------------------------- data
def elem(name, wt): return {"weight": wt, "element": {"element_type": "minecraft:single_pool_element",
                            "location": f"{NS_}/{name}", "processors": "minecraft:empty", "projection": "rigid"}}
def it(name, wt, lo=1, hi=1):
    e = {"type": "minecraft:item", "name": name, "weight": wt}
    if hi > 1: e["functions"] = [{"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": lo, "max": hi}}]
    return e

def loot():
    def table(n, rolls, entries): w(RI / f"loot_table/chests/minehead_{n}.json", {"type": "minecraft:chest", "pools": [
        {"rolls": {"type": "minecraft:uniform", "min": rolls[0], "max": rolls[1]}, "entries": entries}]})
    table("store", (3, 6), [it(M("torch"), 8, 4, 16), it(M("rail"), 6, 4, 12), it(M("ladder"), 5, 3, 8), it(M("bread"), 6, 1, 4),
                            it(M("coal"), 6, 2, 8), it(M("iron_ingot"), 4, 1, 4), it(M("stick"), 4, 4, 12), it(M("spruce_planks"), 4, 4, 12),
                            it(M("iron_pickaxe"), 2), it(M("iron_shovel"), 1), it(M("lantern"), 2, 1, 2), it(C("andesite_alloy"), 3, 2, 6),
                            it(M("string"), 2, 2, 6)])
    table("cache", (2, 5), [it(M("raw_iron"), 6, 2, 6), it(M("raw_copper"), 6, 2, 8), it(M("coal"), 7, 3, 10), it(C("raw_zinc"), 4, 1, 4),
                            it(M("raw_gold"), 2, 1, 3), it(M("redstone"), 2, 2, 6), it(M("lapis_lazuli"), 1, 1, 4), it(M("flint"), 3, 1, 4),
                            it(M("torch"), 4, 2, 8), it(M("cobblestone"), 3, 8, 24)])
    table("dig", (3, 6), [it(M("brush"), 4), it(M("paper"), 5, 2, 6), it(M("map"), 2), it(M("compass"), 2), it(M("amethyst_shard"), 4, 1, 4),
                          it(M("obsidian"), 2, 1, 3), it(M("emerald"), 3, 1, 3), it(M("gold_ingot"), 2, 1, 2), it(M("candle"), 3, 1, 3),
                          it(TT("amber"), 2, 1, 2), it(NV("sulfur"), 2, 1, 3), it(M("bone"), 3, 2, 5)])


def main():
    NBT.mkdir(parents=True, exist_ok=True)
    pieces = {"head": head(), "shaft": shaft(), "seam_hub": seam_hub(), "probe_hub": probe_hub(), "excavation": excavation(),
              "drift_straight_1": drift_straight(1), "drift_straight_2": drift_straight(2), "drift_bend": drift_bend(),
              "drift_tee": drift_tee(), "stope_1": stope(1), "stope_2": stope(2), "drift_end": drift_end(),
              "probe_straight": probe_straight(), "probe_fork": probe_fork(), "probe_end": probe_end(), "probe_breach": probe_breach(),
              "find_obelisk": find_obelisk(), "find_geode": find_geode(), "find_fossil": find_fossil(), "find_thaumic": find_thaumic(),
              "find_blood": find_blood(), "find_spirits": find_spirits(), "find_guild": find_guild()}
    for n, t in pieces.items():
        if n.startswith("find_"):                         # I-43: a barrel beside each find; its table (gen_i43) holds the find's note
            x, z = next(c for c in ((6, 6), (0, 6), (6, 0), (0, 0), (6, 3), (0, 3), (3, 6)) if not t.name(c[0], 0, c[1]) or t.name(c[0], 0, c[1]) == M("air"))
            barrel(t, x, 0, z, f"reality_incursions:chests/minehead_{n}")
        finalize(t); (NBT / f"{n}.nbt").write_bytes(t.bytes())
    pools = {"head": ([("head", 1)], None), "shaft": ([("shaft", 1)], None),
             "bottom": ([("seam_hub", 6), ("probe_hub", 2), ("excavation", 2)], None),
             "drift": ([("drift_straight_1", 3), ("drift_straight_2", 2), ("drift_bend", 2), ("drift_tee", 1), ("stope_1", 1), ("stope_2", 1)], "drift_ends"),
             "drift_ends": ([("drift_end", 1)], None),
             "probe": ([("probe_straight", 4), ("probe_fork", 2), ("probe_end", 1), ("probe_breach", 1)], "probe_ends"),
             "probe_ends": ([("probe_end", 3), ("probe_breach", 1)], None),
             "finds": ([("find_obelisk", 3), ("find_geode", 2), ("find_fossil", 2), ("find_thaumic", 1), ("find_blood", 1),
                        ("find_spirits", 1), ("find_guild", 1)], None)}
    for p, (els, fb) in pools.items():
        w(POOL / f"{p}.json", {"fallback": f"{NS_}/{fb}" if fb else "minecraft:empty", "elements": [elem(n, wt) for n, wt in els]})
    w(RI / "tags/worldgen/biome/has_structure/minehead.json", {"replace": False, "values": ["#gearwrights:has_structure/collapsed_minehead"]})
    w(RI / "worldgen/structure/minehead.json", {
        "type": "minecraft:jigsaw", "biomes": "#reality_incursions:has_structure/minehead", "step": "surface_structures",
        "spawn_overrides": {}, "terrain_adaptation": "beard_box", "start_pool": f"{NS_}/head", "size": 6,
        "start_height": {"absolute": 0}, "project_start_to_heightmap": "WORLD_SURFACE_WG", "max_distance_from_center": 80,
        "use_expansion_hack": False, "liquid_settings": "ignore_waterlogging"})
    loot()
    sp = OUT / "worldgen/structure_set/landmarks.json"; j = json.loads(sp.read_text())
    j["structures"] = [e for e in j["structures"] if e["structure"] not in ("reality_incursions:minehead", "dying_world:collapsed_minehead")]
    j["structures"].append({"structure": "reality_incursions:minehead", "weight": 9}); w(sp, j)
    tp = OUT / "tags/worldgen/structure/landmarks.json"; j = json.loads(tp.read_text())
    j["values"] = [v for v in j["values"] if v not in ("dying_world:collapsed_minehead", "reality_incursions:minehead")] + ["reality_incursions:minehead"]; w(tp, j)
    gone = []
    for f in ("worldgen/structure/collapsed_minehead.json", "worldgen/template_pool/landmarks/collapsed_minehead.json",
              "tags/worldgen/biome/has_structure/collapsed_minehead.json"):
        if (OUT / f).exists(): (OUT / f).unlink(); gone.append(f)
    print(f"I-42: minehead, {len(pieces)} pieces; stub files removed: {gone or 'none'}")


if __name__ == "__main__":
    main()
