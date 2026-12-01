#!/usr/bin/env python3
"""gen_i41.py - Incursions pass I-41: the chapel (reality_incursions:chapel) replaces the ruined_chapel stub.
Run after gen_i39, before `build.py data`. Safe to re-run.

One jigsaw structure, cross plan, built from script-written pieces (all rigid, one floor level; beard_box):
  crossing (start, 15x15)  tower over the crossing: belfry + bell, slate spire, inlay ring, hanging candle crown
    N -> nave      (2 variants, 15x21: pews / tomb-slab front with side altars) -> narthex (21 wide: facade,
                   rose window, two bell turrets, holy-water fonts)
    S -> apse      (polygonal end, raised sanctuary, altar, end rods, choir stall; stair down to the crypt)
                   -> crypt (NeoVitae dungeon brick): corridors, ossuaries, tombs, caps; Thaumaturge loot urns
    W -> blood transept   (Blood Altar on bloodstone, red glass, blood lanterns)
    E -> thaumic transept (arcane stone, inlay ring, arcane pedestal, crystal clusters, stone tables)
Arm templates are built canonical (attached side = south, far end = north); jigsaw rotation turns them.
Walls Thaumaturge arcane brick, NeoVitae dungeon brick/tile inside, vanilla deepslate-tile roofs; Thaumaturge
candles/candle holders, NeoVitae blood lanterns, end rods. Two clerics (crossing, apse), no hostiles placed.
Placement: dying_world landmarks set, weight 5 (the old ruined_chapel slot); biomes = the old chapel's
(#gearwrights:has_structure/ruined_chapel: plains, forests, meadow). The dying_world ruined_chapel stub is deleted.
"""
import json, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nbtw import Tpl, S as NS, I as NI, B as NB
from gen_pass4_2a import w, OUT

DP = OUT.parent
RI = DP / "reality_incursions"
NBT = RI / "structure/chapel"
POOL = RI / "worldgen/template_pool/chapel"
M = lambda n: "minecraft:" + n
TT = lambda n: "thaumaturge:" + n
NV = lambda n: "neovitae:" + n
WH = 12                                    # wall height above the floor
H4 = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}
OPP = {"north": "south", "south": "north", "east": "west", "west": "east"}
ARM_IN, NARTHEX_IN, CRYPT_IN = "reality_incursions:chapel_arm", "reality_incursions:chapel_narthex", "reality_incursions:chapel_crypt"
CRYPT_POOL = "reality_incursions:chapel/crypt"
LOOT, LOOT_RARE = "reality_incursions:chests/chapel_crypt", "reality_incursions:chests/chapel_tomb"


class P(Tpl):
    def __init__(self, sx, sy, sz, seed):
        super().__init__(sx, sy, sz); self.r = random.Random(seed)

    def put(self, x, y, z, name, props=None, nbt=None):
        if 0 <= x < self.sx and 0 <= y < self.sy and 0 <= z < self.sz: self.set(x, y, z, name, props, nbt)

    def fill(self, x0, y0, z0, x1, y1, z1, name, props=None):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1): self.put(x, y, z, name, props)

    def name(self, x, y, z): return self.b.get((x, y, z), ("",))[0]

    def jig(self, x, y, z, facing, name, target="minecraft:empty", pool="minecraft:empty", final=M("air")):
        self.set(x, y, z, M("jigsaw"), {"orientation": facing + "_up"},
                 {"id": M("jigsaw"), "name": name, "target": target, "pool": pool, "final_state": final, "joint": "aligned"})


# ---------------------------------------------------------------- materials
def wall_block(r):
    p = r.random()
    return TT("stone_arcane_brick") if p < .78 else TT("stone_arcane") if p < .95 else NV("dungeon_brick_assorted")

def crypt_block(r):
    p = r.random()
    return NV("dungeon_brick1") if p < .6 else NV("dungeon_brick_assorted") if p < .85 else NV("dungeon_smallbrick")

def stairs(t, x, y, z, mat, facing, half="bottom"):
    t.put(x, y, z, mat, {"facing": facing, "half": half, "shape": "straight", "waterlogged": "false"})

def pillar(t, x, y, z, name=TT("stone_arcane_pillar"), axis="y"): t.put(x, y, z, name, {"axis": axis})
def candle(t, x, y, z, color="white"): t.put(x, y, z, TT(f"candle_{color}"))
def holder(t, x, y, z, metal="brass", color="white"): t.put(x, y, z, TT(f"candle_holder_{metal}"), {"candle": color})
def end_rod(t, x, y, z, facing="up"): t.put(x, y, z, M("end_rod"), {"facing": facing})
def blood_lantern(t, x, y, z, hanging=True): t.put(x, y, z, NV("blood_lantern"), {"hanging": "true" if hanging else "false", "waterlogged": "false"})
def chain(t, x, y0, y1, z):
    for y in range(y0, y1 + 1): t.put(x, y, z, M("chain"), {"axis": "y", "waterlogged": "false"})
def skull(t, x, y, z, rot=8): t.put(x, y, z, M("skeleton_skull"), {"rotation": str(rot), "powered": "false"})
def chest(t, x, y, z, facing, table):
    t.put(x, y, z, M("chest"), {"facing": facing, "type": "single", "waterlogged": "false"}, {"id": M("chest"), "LootTable": table})
def cleric(t, x, y, z):
    t.entity(x + .5, y, z + .5, {"id": NS(M("villager")), "PersistenceRequired": NB(1), "Xp": NI(1),
                                 "VillagerData": (10, {"profession": NS(M("cleric")), "level": NI(2), "type": NS(M("plains"))})})


CONNECT = ("_pane", "iron_bars", "_fence", "_wall")
NOT_FULL = ("air", "stairs", "slab", "fence", "pane", "bars", "wall", "door", "torch", "lantern", "chain", "carpet", "candle", "rod",
            "skull", "bell", "inlay", "jigsaw", "pedestal", "crystal", "cauldron", "lectern", "brewing", "chest", "urn", "table_stone",
            "ara_vitae", "incense", "cobweb", "amethyst", "banner")
def full(n): return bool(n) and not any(s in n.split(":")[1] for s in NOT_FULL)

def finalize(t):
    """neighbour-dependent states (templates don't recompute them): panes, bars, fences, walls, inlay lines."""
    for (x, y, z), (name, props, nbt) in list(t.b.items()):
        if name == TT("inlay"):
            p = {d: "true" if t.name(x + dx, y, z + dz) in (TT("inlay"), TT("pedestal_arcane")) else "false" for d, (dx, dz) in H4.items()}
            p["charge"] = "0"; t.set(x, y, z, name, p, nbt); continue
        if not any(name.endswith(c) for c in CONNECT) or name.endswith("fence_gate"): continue
        wall = name.endswith("_wall") or ":wall_" in name
        p = {}
        for d, (dx, dz) in H4.items():
            nb = t.name(x + dx, y, z + dz)
            con = full(nb) or any(nb.endswith(c) for c in CONNECT) or ":wall_" in nb
            p[d] = ("low" if con else "none") if wall else ("true" if con else "false")
        p["waterlogged"] = "false"
        if wall: p["up"] = "true" if sum(v != "none" for k, v in p.items() if k in H4) != 2 else "false"
        t.set(x, y, z, name, p, nbt)


# ---------------------------------------------------------------- roofs
def roof(t, mask, base, open_sides=(), gable_sides=(), mat=M("deepslate_tile"), wall_r=None):
    """stepped hip/gable roof over the footprint `mask` {(x,z)} whose walls top out at base+WH.
    open_sides: sides that continue into a neighbour piece (roof runs straight on); gable_sides: closed ends finished
    as a gable wall (roof runs straight on and the triangle under it is walled)."""
    straight = set(open_sides) | set(gable_sides)
    def inside(x, z, d):
        if (x, z) in mask: return True
        if d in straight:          # extend past the open/gable edge
            dx, dz = H4[d]; return (x - dx, z - dz) in mask
        return False
    dist = {(x, z): edge_dist(x, z, mask, straight) for (x, z) in mask}
    top = base + WH
    for (x, z), d in dist.items():
        y = top + d
        lower = []
        for dd, (dx, dz) in H4.items():
            n = (x + dx, z + dz)
            nd = dist[n] if n in dist else d if dd in straight else 0
            if nd < d: lower.append(dd)
        if len(lower) == 1: stairs(t, x, y, z, mat + "_stairs", OPP[lower[0]])
        else: t.put(x, y, z, mat + "s")
        gable = any((x + H4[g][0], z + H4[g][1]) not in mask for g in gable_sides)
        for yy in range(top + 1, y):                      # under the roof: interior air or gable wall
            t.put(x, yy, z, wall_block(wall_r or t.r) if gable else M("air"))
    return dist

def edge_dist(x, z, mask, straight):
    """steps to the nearest roof edge (4-neighbour), ignoring edges on straight-through sides."""
    best = 99
    for d, (dx, dz) in H4.items():
        if d in straight: continue
        k = 0
        while (x + dx * k, z + dz * k) in mask: k += 1
        best = min(best, k)
    return best


# ---------------------------------------------------------------- shared arm shell
def arm_shell(t, x0, base, L, far="closed", buttress_z=(), window_z=(), glass=M("gray_stained_glass_pane"), floor=True):
    """canonical arm: walls at x0+1 / x0+13, interior x0+2..x0+12, z 0..L-1 (south end open), floor at y=base."""
    r = t.r
    xa, xb = x0 + 1, x0 + 13
    mask = {(x, z) for x in range(xa, xb + 1) for z in range(L)}
    if floor:
        for x in range(xa, xb + 1):
            for z in range(L):
                t.put(x, base, z, NV("dungeon_polished") if x in (xa, xb) else
                      NV("dungeon_tilespecial") if x == x0 + 7 and z % 3 == 1 else
                      NV("dungeon_polished") if x0 + 6 <= x <= x0 + 8 else NV("dungeon_tile"))
    for z in range(L):
        for x in (xa, xb):
            for y in range(base + 1, base + WH + 1):
                t.put(x, y, z, NV("dungeon_polished") if y == base + 1 else TT("stone_arcane_pillar") if y == base + WH else wall_block(r),
                      {"axis": "z"} if y == base + WH else None)
        for x in range(xa + 1, xb):
            for y in range(base + 1, base + WH + 1): t.put(x, y, z, M("air"))
    if far == "closed":
        for x in range(xa, xb + 1):
            for y in range(base + 1, base + WH + 1):
                t.put(x, y, 0, NV("dungeon_polished") if y == base + 1 else wall_block(r))
    for z in window_z:                                    # lancets: 2 wide, base+3..base+8, pointed head
        for x in (xa, xb):
            for y in range(base + 3, base + 9): t.put(x, y, z, glass)
    for z in buttress_z:
        for x, f in ((x0, "east"), (x0 + 14, "west")):
            for y in range(base, base + 9): pillar(t, x, y, z)
            stairs(t, x, base + 9, z, TT("stairs_arcane_brick"), f)
    roof(t, mask, base, open_sides=("south",) + (("north",) if far == "open" else ()),
         gable_sides=("north",) if far == "closed" else ())
    return mask


# ---------------------------------------------------------------- crossing (start)
def crossing():
    t = P(15, 37, 15, 4101); r = t.r
    for x in range(15):
        for z in range(15):
            t.put(x, 0, z, NV("dungeon_tile"))
            edge = x in (0, 14) or z in (0, 14)
            for y in range(1, 26):
                if edge: t.put(x, y, z, NV("dungeon_polished") if y == 1 else wall_block(r))
                elif y < 20: t.put(x, y, z, M("air"))
    for c in ((1, 1), (13, 1), (1, 13), (13, 13), (0, 0), (14, 0), (0, 14), (14, 14)):     # piers
        for y in range(1, 26): pillar(t, c[0], y, c[1])
    def arch(face):                                       # opening along a face: positions 2..12, pointed head
        for i in range(2, 13):
            top = 9 if i in (2, 12) else 10 if i in (3, 11) else 11
            for y in range(1, top + 1):
                x, z = {"N": (i, 0), "S": (i, 14), "W": (0, i), "E": (14, i)}[face]
                t.put(x, y, z, M("air"))
    for f in "NSWE": arch(f)
    t.jig(7, 1, 0, "north", "reality_incursions:chapel_out", ARM_IN, "reality_incursions:chapel/nave")
    t.jig(7, 1, 14, "south", "reality_incursions:chapel_out", ARM_IN, "reality_incursions:chapel/apse")
    t.jig(14, 1, 7, "east", "reality_incursions:chapel_out", ARM_IN, "reality_incursions:chapel/transept_thaumic")
    t.jig(0, 1, 7, "west", "reality_incursions:chapel_out", ARM_IN, "reality_incursions:chapel/transept_blood")
    # floor: inlay ring and a dungeon eye at the centre
    for x in range(2, 13):
        for z in range(2, 13):
            if round(math.hypot(x - 7, z - 7)) == 4: t.put(x, 1, z, TT("inlay"))
    t.put(7, 0, 7, NV("dungeon_eye"), {"axis": "y"})
    for x, z in ((7, 3), (7, 11), (3, 7), (11, 7)): t.put(x, 1, z, TT("pedestal_arcane"), {"charge": "0"})
    for x, z in ((2, 2), (12, 2), (2, 12), (12, 12)): holder(t, x, 1, z, "brass", "white")
    # belfry floor, bell, ceiling, louvres
    t.fill(1, 20, 1, 13, 20, 13, TT("plank_greatwood"))
    t.fill(1, 25, 1, 13, 25, 13, TT("plank_greatwood"))
    t.fill(1, 21, 1, 13, 24, 13, M("air"))
    for y in range(21, 24):
        for i in range(5, 10):
            for x, z in ((i, 0), (i, 14), (0, i), (14, i)):
                t.put(x, y, z, M("iron_bars") if y == 21 else M("air"))
    for x in range(1, 14): t.put(x, 24, 7, TT("log_greatwood"), {"axis": "x"})
    t.put(7, 23, 7, M("bell"), {"attachment": "ceiling", "facing": "north", "powered": "false"})
    # candle crown hanging over the crossing
    chain(t, 7, 13, 19, 7)
    t.put(7, 12, 7, NV("dungeon_metal"))
    for d, (dx, dz) in H4.items():
        for k in (1, 2):
            t.put(7 + dx * k, 12, 7 + dz * k, M("chain"), {"axis": "x" if dx else "z", "waterlogged": "false"})
        x, z = 7 + dx * 3, 7 + dz * 3
        t.put(x, 12, z, NV("dungeon_metal")); holder(t, x, 13, z, "thaumium", "red"); blood_lantern(t, x, 11, z)
    # spire + corner pinnacles
    for k in range(7):
        y = 26 + k
        for x in range(k, 15 - k):
            for z in range(k, 15 - k):
                ring = x in (k, 14 - k) or z in (k, 14 - k)
                if not ring: t.put(x, y, z, M("air")); continue
                sides = [d for d, c in (("west", x == k), ("east", x == 14 - k), ("north", z == k), ("south", z == 14 - k)) if c]
                if len(sides) == 1: stairs(t, x, y, z, M("deepslate_tile_stairs"), OPP[sides[0]])
                else: t.put(x, y, z, M("deepslate_tiles"))
    t.put(7, 33, 7, M("deepslate_tiles")); end_rod(t, 7, 34, 7); end_rod(t, 7, 35, 7); t.put(7, 36, 7, M("lightning_rod"), {"facing": "up", "powered": "false", "waterlogged": "false"})
    for x, z in ((0, 0), (14, 0), (0, 14), (14, 14)):
        t.put(x, 26, z, TT("wall_arcane_brick")); t.put(x, 27, z, TT("wall_arcane_brick")); end_rod(t, x, 28, z)
    cleric(t, 4, 1, 10)
    return t


# ---------------------------------------------------------------- nave
def nave(variant):
    L = 21; t = P(15, WH + 9, L, 4110 + variant)
    arm_shell(t, 0, 0, L, far="open", buttress_z=(1, 6, 11, 16), window_z=(3, 4, 8, 9, 13, 14, 18, 19),
              glass=NV("blood_stained_glass_pane") if variant == 1 else M("purple_stained_glass_pane"))
    for z in (1, 6, 11, 16):                              # inner piers with candle holders
        for x in (2, 12):
            for y in range(1, 10): pillar(t, x, y, z, NV("dungeon_pillar_center"))
            t.put(x, 10, z, NV("dungeon_pillar_cap"), {"facing": "up"}); holder(t, x, 11, z, "brass", "white")
    for z in (4, 10, 16):                                 # blood lanterns on chains from the ridge
        chain(t, 7, 15, WH + 6, z); blood_lantern(t, 7, 14, z)
    first = 3 if variant == 1 else 9
    for z in range(first, 19, 2):                         # pews face the crossing (south)
        for x in (3, 4, 5, 9, 10, 11): stairs(t, x, 1, z, TT("stairs_greatwood"), "north")
    if variant == 2:                                      # front half: tomb slabs, side altars, kneelers
        for z in (2, 4, 6):
            t.put(4, 0, z, NV("dungeon_tilespecial")); t.put(10, 0, z, NV("dungeon_tilespecial"))
        for x, f in ((2, "east"), (12, "west")):
            for z in (3, 4):
                t.put(x, 1, z, TT("table_stone")); candle(t, x, 2, z, "white" if z == 3 else "red")
            t.put(x + (1 if x == 2 else -1), 1, 3, M("red_carpet")); t.put(x + (1 if x == 2 else -1), 1, 4, M("red_carpet"))
        t.put(7, 1, 7, M("water_cauldron"), {"level": "3"})
    t.jig(7, 1, L - 1, "south", ARM_IN)
    t.jig(7, 1, 0, "north", "reality_incursions:chapel_out", NARTHEX_IN, "reality_incursions:chapel/narthex")
    return t


# ---------------------------------------------------------------- narthex (front)
def narthex():
    L = 10; t = P(21, 27, L, 4120); r = t.r
    arm_shell(t, 3, 0, L, far="closed", buttress_z=(), window_z=(), floor=True)
    # door: pointed arch x 9..11
    for x in range(9, 12):
        for y in range(1, 6): t.put(x, y, 0, M("air"))
    t.put(10, 6, 0, M("air"))
    for x in (9, 11): t.put(x, 6, 0, TT("stairs_arcane_brick"), {"facing": "east" if x == 9 else "west", "half": "top", "shape": "straight", "waterlogged": "false"})
    # rose window centred (10, 9) on the facade
    for x in range(7, 14):
        for y in range(6, 13):
            d = math.hypot(x - 10, y - 9)
            if d <= 1.2: t.put(x, y, 0, NV("blood_stained_glass_pane"))
            elif d <= 2.6: t.put(x, y, 0, M("purple_stained_glass_pane"))
            elif d <= 3.3 and y > 6: t.put(x, y, 0, TT("stone_arcane_pillar"), {"axis": "z"})
    # bell turrets at the front corners (x 0..4 / 16..20, z 0..4)
    for x0 in (0, 16):
        for x in range(x0, x0 + 5):
            for z in range(0, 5):
                edge = x in (x0, x0 + 4) or z in (0, 4)
                for y in range(0, 22):
                    if y == 0: t.put(x, y, z, NV("dungeon_polished"))
                    elif edge:
                        corner = x in (x0, x0 + 4) and z in (0, 4)
                        t.put(x, y, z, TT("stone_arcane_pillar") if corner else wall_block(r), {"axis": "y"} if corner else None)
                    else: t.put(x, y, z, M("air"))
        for y in range(5, 15, 4):                         # arrow-slit windows
            t.put(x0 + 2, y, 0, M("iron_bars")); t.put(x0 + 2, y + 1, 0, M("iron_bars"))
        for y in range(17, 20):                           # belfry openings
            for x, z in ((x0 + 2, 0), (x0 + 2, 4), (x0, 2), (x0 + 4, 2)): t.put(x, y, z, M("air"))
        t.fill(x0 + 1, 16, 1, x0 + 3, 16, 3, TT("plank_greatwood")); t.fill(x0 + 1, 21, 1, x0 + 3, 21, 3, TT("plank_greatwood"))
        t.put(x0 + 2, 20, 2, TT("log_greatwood"), {"axis": "x"})
        t.put(x0 + 2, 19, 2, M("bell"), {"attachment": "ceiling", "facing": "north", "powered": "false"})
        for k in range(2):                                # pyramid cap
            y = 22 + k
            for x in range(x0 + k, x0 + 5 - k):
                for z in range(k, 5 - k):
                    sides = [d for d, c in (("west", x == x0 + k), ("east", x == x0 + 4 - k), ("north", z == k), ("south", z == 4 - k)) if c]
                    if not sides: t.put(x, y, z, M("air"))
                    elif len(sides) == 1: stairs(t, x, y, z, M("deepslate_tile_stairs"), OPP[sides[0]])
                    else: t.put(x, y, z, M("deepslate_tiles"))
        t.put(x0 + 2, 24, 2, M("deepslate_tiles")); end_rod(t, x0 + 2, 25, 2)
        t.put(x0 + 2, 26, 2, M("lightning_rod"), {"facing": "up", "powered": "false", "waterlogged": "false"})
    # crimson banners beside the door, fonts, candle stands, lectern, the cleric's brewing stand
    for x in (7, 13): t.put(x, 4, 1, TT("wall_banner_crimson_cult"), {"facing": "south"})
    for x, z in ((6, 2), (14, 2)): t.put(x, 1, z, M("water_cauldron"), {"level": "3"})
    for x, z in ((5, 8), (15, 8)): holder(t, x, 1, z, "thaumium", "purple")
    t.put(6, 1, 7, M("lectern"), {"facing": "south", "has_book": "false", "powered": "false"})
    t.put(14, 1, 7, M("brewing_stand"), {"has_bottle_0": "false", "has_bottle_1": "false", "has_bottle_2": "false"})
    t.jig(10, 1, L - 1, "south", NARTHEX_IN)
    return t


# ---------------------------------------------------------------- transepts
def transept(kind):
    L = 11; t = P(15, WH + 9, L, 4130 + (kind == "thaumic"))
    glass = NV("blood_stained_glass_pane") if kind == "blood" else M("magenta_stained_glass_pane")
    arm_shell(t, 0, 0, L, far="closed", buttress_z=(1, 6), window_z=(3, 4, 8, 9), glass=glass)
    for x in range(5, 10):                                # great end window with a mullion
        for y in range(3, 11): t.put(x, y, 0, TT("stone_arcane_pillar") if x == 7 else glass, {"axis": "y"} if x == 7 else None)
    if kind == "blood":
        for x in range(4, 11):
            for z in range(1, 8): t.put(x, 0, z, NV("bloodstone_brick"))
        t.put(7, 1, 4, NV("ara_vitae"), {"facing": "south"})
        for x, z in ((5, 2), (9, 2), (5, 6), (9, 6)):
            for y in range(1, 4): pillar(t, x, y, z, NV("dungeon_pillar_center"))
            t.put(x, 4, z, NV("dungeon_pillar_cap"), {"facing": "up"}); blood_lantern(t, x, 5, z, hanging=False)
        for x, z in ((6, 3), (8, 3), (6, 5), (8, 5)): candle(t, x, 1, z, "red")
        t.put(7, 1, 1, NV("incense_altar"))
        for z in (3, 8): t.put(3, 1, z, M("red_carpet")); t.put(11, 1, z, M("red_carpet"))
        for x in (2, 12):
            t.put(x, 1, 5, NV("dungeon_polished")); candle(t, x, 2, 5, "red")
        chain(t, 7, 13, WH + 6, 6); blood_lantern(t, 7, 12, 6)
    else:
        for x in range(3, 12):
            for z in range(1, 9): t.put(x, 0, z, TT("stone_arcane"))
        for x in range(3, 12):
            for z in range(1, 9):
                if round(math.hypot(x - 7, z - 4.5)) == 3: t.put(x, 1, z, TT("inlay"))
        t.put(7, 1, 4, TT("pedestal_arcane"), {"charge": "0"})
        for x, z in ((3, 1), (11, 1), (3, 8), (11, 8), (2, 5), (12, 5)):   # amber plinths (TT crystals drift to flux)
            t.put(x, 1, z, TT("amber_block")); t.put(x, 2, z, M("amethyst_cluster"), {"facing": "up", "waterlogged": "false"})
        for x in (2, 12):
            for z in (2, 3):
                t.put(x, 1, z, TT("table_stone")); holder(t, x, 2, z, "thaumium", "purple" if z == 2 else "white")
            for z in (7, 8): t.put(x, 1, z, M("bookshelf")); t.put(x, 2, z, M("bookshelf"))
        t.put(7, 1, 1, TT("lamp_arcane"))
        for z in (3, 7): chain(t, 7, 14, WH + 6, z); t.put(7, 13, z, M("soul_lantern"), {"hanging": "true", "waterlogged": "false"})
    t.jig(7, 1, L - 1, "south", ARM_IN)
    return t


# ---------------------------------------------------------------- apse (+ crypt stair)
def apse():
    L, B = 13, 8; t = P(15, B + WH + 9, L, 4140); r = t.r
    rows = {0: (4, 10), 1: (3, 11), 2: (2, 12)}
    mask = {(x, z) for z in range(L) for x in range(*[(a, b + 1) for a, b in [rows.get(z, (1, 13))]][0])}
    def is_wall(x, z):
        return any((x + dx, z + dz) not in mask and not (d == "south" and z == L - 1) for d, (dx, dz) in H4.items())
    # foundation, lower vestibule, stairwell
    vest = {(x, z) for (x, z) in mask if 1 <= z <= 3 and not is_wall(x, z)}
    well = {(x, z) for x in (11, 12) for z in range(4, 11)}
    for (x, z) in mask:
        for y in range(0, B + 1):
            t.put(x, y, z, crypt_block(r) if y > 0 else NV("dungeon_tile"))
    for (x, z) in vest:
        for y in range(1, 5): t.put(x, y, z, M("air"))
        t.put(x, 5, z, NV("dungeon_smallbrick"))
    for k in range(1, 8):                                 # down northwards from the sanctuary floor
        z, y = 11 - k, B - k
        for x in (11, 12):
            stairs(t, x, y, z, NV("dungeon_brick_stairs"), "south")
            for yy in range(y + 1, min(y + 4, B + WH)): t.put(x, yy, z, M("air"))
    for x in range(6, 9):
        for y in range(1, 4): t.put(x, y, 0, M("air"))
    t.jig(7, 1, 0, "north", "reality_incursions:chapel_out", CRYPT_IN, "reality_incursions:chapel/crypt_entry", final=NV("dungeon_brick1"))
    for x, z in ((4, 2), (10, 2)): candle(t, x, 1, z, "white")
    skull(t, 3, 1, 3, 4); skull(t, 9, 1, 1, 0)
    t.put(5, 4, 3, M("cobweb")); t.put(9, 4, 1, M("cobweb"))
    blood_lantern(t, 7, 4, 2)
    # upper church: floor, walls, interior
    for (x, z) in mask:
        if (x, z) in well and z >= 8: continue           # stair opening
        t.put(x, B, z, NV("dungeon_polished") if is_wall(x, z) else NV("dungeon_tile"))
        for y in range(B + 1, B + WH + 1):
            if is_wall(x, z): t.put(x, y, z, NV("dungeon_polished") if y == B + 1 else wall_block(r))
            else: t.put(x, y, z, M("air"))
    for x in (11, 12):                                    # open stairwell up through the sanctuary floor
        for z in (8, 9, 10):
            for y in range(B - 11 + z + 1, B + WH + 1): t.put(x, y, z, M("air"))
    for z in (8, 9, 10): t.put(10, B + 1, z, TT("fence_greatwood"))
    for x in (10, 11, 12): t.put(x, B + 1, 7, TT("fence_greatwood"))
    # sanctuary dais z 1..6, step at z 7 (west half; the stairwell rail closes the east)
    for (x, z) in mask:
        if is_wall(x, z): continue
        if 1 <= z <= 6: t.put(x, B + 1, z, NV("dungeon_polished"))
        elif z == 7 and x <= 9: stairs(t, x, B + 1, z, NV("dungeon_polished_stairs"), "north")
    for x in range(6, 9): t.put(x, B + 2, 3, TT("table_stone"))
    holder(t, 6, B + 3, 3, "brass", "white"); holder(t, 8, B + 3, 3, "brass", "white"); skull(t, 7, B + 3, 3, 8)
    for x in (5, 9):
        for y in range(B + 2, B + 5): end_rod(t, x, y, 3)
    for x in (4, 10): candle(t, x, B + 2, 5, "red"); candle(t, x, B + 2, 1, "white")
    for z in (8, 9, 10): stairs(t, 2, B + 1, z, TT("stairs_silverwood"), "west")
    # great window at the far end, side lancets, roof
    for x in range(6, 9):
        for y in range(B + 3, B + 11): t.put(x, y, 0, NV("blood_stained_glass_pane"))
    for x, z in ((3, 1), (11, 1)):
        for y in range(B + 4, B + 9): t.put(x, y, z, M("purple_stained_glass_pane"))
    for z in (5, 6):
        for x in (1, 13):
            for y in range(B + 3, B + 9): t.put(x, y, z, M("purple_stained_glass_pane"))
    roof(t, mask, B, open_sides=("south",))
    chain(t, 7, B + WH + 1, B + WH + 5, 5); blood_lantern(t, 7, B + WH, 5)
    t.jig(7, B + 1, L - 1, "south", ARM_IN)
    cleric(t, 5, B + 1, 9)
    return t


# ---------------------------------------------------------------- crypt
def crypt_shell(t, sx, sy, sz, ceil):
    for x in range(sx):
        for z in range(sz):
            t.put(x, 0, z, NV("dungeon_tile")); t.put(x, ceil, z, NV("dungeon_smallbrick"))
            edge = x in (0, sx - 1) or z in (0, sz - 1)
            for y in range(1, ceil): t.put(x, y, z, crypt_block(t.r) if edge else M("air"))

def opening(t, face, c, sx, sz, h=3):
    for i in (c - 1, c, c + 1):
        for y in range(1, h + 1):
            x, z = {"N": (i, 0), "S": (i, sz - 1), "W": (0, i), "E": (sx - 1, i)}[face]
            t.put(x, y, z, M("air"))

def crypt_out(t, x, z, facing):
    t.jig(x, 1, z, facing, "reality_incursions:chapel_out", CRYPT_IN, CRYPT_POOL, final=NV("dungeon_brick1"))

def corridor(v):
    t = P(7, 6, 9, 4150 + v); crypt_shell(t, 7, 6, 9, 5); r = t.r
    for z in range(9):                                    # 3-wide aisle x 2..4, thick walls with burial niches
        for y in range(1, 5):
            for x in (1, 5): t.put(x, y, z, crypt_block(r))
    for z in (2, 4, 6):
        for x, rot in ((1, 4), (5, 12)):
            t.put(x, 2, z, M("air")); p = r.random()
            if p < .35: t.put(x, 1, z, TT("loot_urn_common"))
            elif p < .7: t.put(x, 1, z, M("bone_block"), {"axis": "y"}); skull(t, x, 2, z, rot)
            else: t.put(x, 1, z, M("bone_block"), {"axis": "y"}); candle(t, x, 2, z, "white")
    if v == 1: blood_lantern(t, 3, 4, 4)
    else:
        t.put(3, 4, 4, M("soul_lantern"), {"hanging": "true", "waterlogged": "false"})
        t.put(2, 4, 1, M("cobweb")); t.put(4, 4, 7, M("cobweb"))
    opening(t, "S", 3, 7, 9); opening(t, "N", 3, 7, 9)
    t.jig(3, 1, 8, "south", CRYPT_IN); crypt_out(t, 3, 0, "north")
    return t

def ossuary(v):
    t = P(11, 7, 11, 4160 + v); crypt_shell(t, 11, 7, 11, 6); r = t.r
    for y in range(1, 6): pillar(t, 5, y, 5, NV("dungeon_pillar_center"))
    t.put(5, 3, 5, NV("dungeon_eye"), {"axis": "y"})
    chest(t, 1, 1, 1, "south", LOOT); t.put(9, 1, 9, TT("loot_urn_uncommon"))
    for x, z in ((9, 1), (1, 9), (3, 1), (7, 9)): t.put(x, 1, z, TT("loot_urn_common"))
    for x, z in ((1, 3), (1, 7), (9, 3), (9, 7)):          # bone heaps with skulls
        t.put(x, 1, z, M("bone_block"), {"axis": "y"}); skull(t, x, 2, z, r.choice((0, 4, 8, 12)))
    for x, z in ((2, 2), (8, 2), (2, 8), (8, 8)): candle(t, x, 1, z, r.choice(("white", "red", "black")))
    for x, z in ((2, 1), (8, 9), (1, 8)): t.put(x, 5, z, M("cobweb"))
    for x, z in ((3, 3), (7, 7)): chain(t, x, 5, 5, z); blood_lantern(t, x, 4, z)
    opening(t, "S", 5, 11, 11); t.jig(5, 1, 10, "south", CRYPT_IN)
    for f, (x, z, facing) in (("N", (5, 0, "north")), ("E", (10, 5, "east")), ("W", (0, 5, "west"))):
        if v == 2 and f == "N": continue                  # variant 2: L-shaped turn
        opening(t, f, 5, 11, 11); crypt_out(t, x, z, facing)
    return t

def tomb():
    t = P(9, 7, 11, 4170); crypt_shell(t, 9, 7, 11, 6)
    for x in range(3, 6):
        for z in range(3, 7):
            t.put(x, 1, z, NV("dungeon_polished")); t.put(x, 2, z, NV("dungeon_polished_slab"), {"type": "bottom", "waterlogged": "false"})
    skull(t, 4, 3, 4, 8); candle(t, 3, 3, 6, "black"); candle(t, 5, 3, 6, "black")
    for x, z in ((2, 2), (6, 2), (2, 8), (6, 8)):
        for y in range(1, 6): pillar(t, x, y, z, NV("dungeon_pillar_center"))
        end_rod(t, x + (1 if x == 2 else -1), 5, z, "down")
    chest(t, 4, 1, 1, "south", LOOT_RARE)
    for x in (1, 7): t.put(x, 1, 1, TT("loot_urn_rare"))
    for x in (1, 7): holder(t, x, 1, 5, "void", "purple")
    t.put(1, 5, 9, M("cobweb")); t.put(7, 5, 1, M("cobweb"))
    opening(t, "S", 4, 9, 11); t.jig(4, 1, 10, "south", CRYPT_IN)
    return t

def cap():
    t = P(7, 6, 4, 4180); crypt_shell(t, 7, 6, 4, 5)
    t.put(3, 1, 1, NV("dungeon_polished")); skull(t, 3, 2, 1, 8)
    for x in (2, 4): candle(t, x, 1, 1, "white")
    t.put(3, 3, 0, NV("dungeon_eye"), {"axis": "z"})
    opening(t, "S", 3, 7, 4); t.jig(3, 1, 3, "south", CRYPT_IN)
    return t


# ---------------------------------------------------------------- data
def elem(name, wt): return {"weight": wt, "element": {"element_type": "minecraft:single_pool_element",
                            "location": f"reality_incursions:chapel/{name}", "processors": "minecraft:empty", "projection": "rigid"}}

def it(name, wt, lo=1, hi=1):
    e = {"type": "minecraft:item", "name": name, "weight": wt}
    if hi > 1: e["functions"] = [{"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": lo, "max": hi}}]
    return e

def loot():
    common = [it(M("candle"), 6, 1, 4), it(M("bone"), 8, 2, 6), it(M("paper"), 4, 1, 4), it(M("ink_sac"), 2, 1, 2),
              it(M("gold_nugget"), 5, 2, 7), it(M("emerald"), 3, 1, 3), it(M("amethyst_shard"), 3, 1, 4), it(M("book"), 3),
              it(TT("tallow"), 5, 1, 4), it(TT("amber"), 3, 1, 2), it(TT("salis_mundus"), 3, 1, 3), it(TT("quicksilver"), 2, 1, 2),
              it(NV("sulfur"), 3, 1, 3), it(NV("saltpeter"), 3, 1, 3)]
    w(RI / "loot_table/chests/chapel_crypt.json", {"type": "minecraft:chest", "pools": [
        {"rolls": {"type": "minecraft:uniform", "min": 3, "max": 6}, "entries": common}]})
    rare = [it(M("gold_ingot"), 5, 1, 3), it(M("emerald"), 5, 2, 5), it(M("diamond"), 1), it(TT("curio_rites"), 3), it(TT("curio_ancient"), 2),
            it(TT("nugget_thaumium"), 3, 2, 5), it(NV("blood_orb_weak"), 1), it(NV("spiritus_gem_petty"), 2),
            {"type": "minecraft:item", "name": M("book"), "weight": 4, "functions": [{"function": "minecraft:enchant_randomly"}]}]
    w(RI / "loot_table/chests/chapel_tomb.json", {"type": "minecraft:chest", "pools": [
        {"rolls": {"type": "minecraft:uniform", "min": 2, "max": 4}, "entries": rare},
        {"rolls": {"type": "minecraft:uniform", "min": 2, "max": 4}, "entries": common}]})


def main():
    NBT.mkdir(parents=True, exist_ok=True)
    pieces = {"crossing": crossing(), "nave_1": nave(1), "nave_2": nave(2), "narthex": narthex(),
              "transept_blood": transept("blood"), "transept_thaumic": transept("thaumic"), "apse": apse(),
              "crypt_corridor_1": corridor(1), "crypt_corridor_2": corridor(2), "crypt_ossuary_1": ossuary(1),
              "crypt_ossuary_2": ossuary(2), "crypt_tomb": tomb(), "crypt_cap": cap()}
    for n, t in pieces.items(): finalize(t); (NBT / f"{n}.nbt").write_bytes(t.bytes())
    pools = {"crossing": [("crossing", 1)], "nave": [("nave_1", 2), ("nave_2", 1)], "narthex": [("narthex", 1)],
             "apse": [("apse", 1)], "transept_blood": [("transept_blood", 1)], "transept_thaumic": [("transept_thaumic", 1)],
             "crypt": [("crypt_corridor_1", 4), ("crypt_corridor_2", 3), ("crypt_ossuary_1", 1), ("crypt_ossuary_2", 2), ("crypt_tomb", 2)],
             "crypt_entry": [("crypt_corridor_1", 2), ("crypt_ossuary_1", 1), ("crypt_ossuary_2", 1)],
             "crypt_caps": [("crypt_cap", 3), ("crypt_tomb", 1)]}
    for p, els in pools.items():
        w(POOL / f"{p}.json", {"fallback": "reality_incursions:chapel/crypt_caps" if p in ("crypt", "crypt_entry") else "minecraft:empty",
                               "elements": [elem(n, wt) for n, wt in els]})
    w(RI / "tags/worldgen/biome/has_structure/chapel.json", {"replace": False, "values": ["#gearwrights:has_structure/ruined_chapel"]})
    w(RI / "worldgen/structure/chapel.json", {
        "type": "minecraft:jigsaw", "biomes": "#reality_incursions:has_structure/chapel", "step": "surface_structures",
        "spawn_overrides": {}, "terrain_adaptation": "beard_box", "start_pool": "reality_incursions:chapel/crossing", "size": 5,
        "start_height": {"absolute": 0}, "project_start_to_heightmap": "WORLD_SURFACE_WG", "max_distance_from_center": 80,
        "use_expansion_hack": False, "liquid_settings": "ignore_waterlogging"})
    loot()
    # landmarks: the chapel takes the ruined_chapel slot (weight 5); stub out
    sp = OUT / "worldgen/structure_set/landmarks.json"; j = json.loads(sp.read_text())
    j["structures"] = [e for e in j["structures"] if e["structure"] not in ("reality_incursions:chapel", "dying_world:ruined_chapel")]
    j["structures"].append({"structure": "reality_incursions:chapel", "weight": 5}); w(sp, j)
    tp = OUT / "tags/worldgen/structure/landmarks.json"; j = json.loads(tp.read_text())
    j["values"] = [v for v in j["values"] if v not in ("dying_world:ruined_chapel", "reality_incursions:chapel")] + ["reality_incursions:chapel"]; w(tp, j)
    gone = []
    for f in ("worldgen/structure/ruined_chapel.json", "worldgen/template_pool/landmarks/ruined_chapel.json",
              "tags/worldgen/biome/has_structure/ruined_chapel.json"):
        if (OUT / f).exists(): (OUT / f).unlink(); gone.append(f)
    print(f"I-41: chapel, {len(pieces)} pieces; stub files removed: {gone or 'none'}")


if __name__ == "__main__":
    main()
