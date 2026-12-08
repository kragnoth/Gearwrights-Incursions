#!/usr/bin/env python3
"""gen_i80.py - Incursions pass I-80: underground spawner rooms (replacing the removed dungeons, mineshaft/stronghold
spawners, trial chambers and Realm RPG skeleton chambers).

Kragnoth picked all eight. Every piece has two templates in its pool: plain (weight 3) and a Blightworks variant
(weight 2) dressed with loam, Gloom Lanterns, lapis lamps, blackout glass and bits from other pack mods (Rust & Rebar,
Thaumaturge, Create). The loam is decoration; the spawners are ordinary vanilla spawners.
Small rooms - set reality_incursions:spawner_rooms (spacing 5 / separation 2, one of four per attempt):
  ossuary        skeleton    y -40..40  bone niches, skulls, candles, urn chest
  gallery        cave spider y -30..50  collapsed timber mine stub, rails, cobwebs, gravel fall
  pump_room      drowned     y -30..30  flooded concrete cistern, rusted pipes/drums, grate catwalk
  survey_cache   zombie      y -20..50  steel-plated cache, KEEP-OUT bars with a pried gap
Set pieces - set reality_incursions:spawner_lairs (spacing 24 / separation 8):
  specimen_lab   witch + zombie villager + husk in cells (one broken open)   y -20..30
  flux_pocket    2x brainy zombie, flux crystals, amber, Thaumaturge urns     y   0..40
  brood_warren   spider + cave spider + silverfish, infested bricks, webs    y -30..20
  slag_sump      slime + magma cube, magma/basalt pocket, lava sump          y -56..-24
Slime and drowned spawners carry custom_spawn_rules (light only), since their vanilla spawn rules (slime chunk / water)
would leave the spawner idle. Walls carry structure-void gaps (and the gallery an open end), so a cave running past
opens into the room the way vanilla dungeons are found; elsewhere the rock stays solid. terrain_adaptation none.
Biomes: #minecraft:is_overworld. Chest tables reality_incursions:chests/spawner_room and /<set piece>.
Safe to re-run. Regen order: after gen_i77, before gen_i59 (Luck quality on the new chest tables).
"""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from nbtw import S as NS, I as NI
from gen_pass4_2a import w, OUT
from gen_i41 import P, M, TT, finalize, skull, candle

DP = OUT.parent
RI = DP / "reality_incursions"
BW = lambda n: "blightworks:" + n
RR = lambda n: "rustandrebar:" + n
CR = lambda n: "create:" + n
ROOM = "reality_incursions:chests/spawner_room"


def spawner(t, x, y, z, mob, rules=None):
    """rules = max block light: light-only custom_spawn_rules, skipping the mob's own placement rules (slime chunks,
    water, glowing crystals nearby). None = vanilla rules (monsters need block light 0)."""
    data = {"entity": (10, {"id": NS(mob)})}
    if rules is not None:
        rng = lambda hi: (10, {"min_inclusive": NI(0), "max_inclusive": NI(hi)})
        data["custom_spawn_rules"] = (10, {"block_light_limit": rng(rules), "sky_light_limit": rng(15)})
    t.put(x, y, z, M("spawner"), None, {"id": M("mob_spawner"), "SpawnData": (10, data)})


def chest(t, x, y, z, facing, table):
    t.put(x, y, z, M("chest"), {"facing": facing, "type": "single", "waterlogged": "false"}, {"id": M("chest"), "LootTable": table})


def box(t, x0, y0, z0, x1, y1, z1, shell, inner=M("air"), holes=.1):
    """hollow box: shell(r) -> block for the walls/floor/ceiling, inner fill air. A share of the side-wall blocks is left
    out of the template (= structure void): where a cave runs past, the room opens into it, otherwise the rock stays."""
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                edge = x in (x0, x1) or y in (y0, y1) or z in (z0, z1)
                side = (x in (x0, x1) or z in (z0, z1)) and y0 < y < y1
                if edge and side and t.r.random() < holes: t.b.pop((x, y, z), None); continue
                t.put(x, y, z, shell(t.r) if edge else inner)


def mix(*pairs):
    def f(r):
        p = r.random()
        for b, c in pairs:
            if p < c: return b
        return pairs[-1][0]
    return f


def cave(t, cx, cy, cz, rx, ry, rz, rock, floor_y=None):
    """irregular blob cavity in a rock shell filling the template"""
    for x in range(t.sx):
        for y in range(t.sy):
            for z in range(t.sz):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + ((z - cz) / rz) ** 2
                d += t.r.uniform(-.12, .12)
                if d < 1 and (floor_y is None or y > floor_y): t.put(x, y, z, M("air"))
                elif d < 1.35 and (y <= (floor_y or 0) + 1 or t.r.random() < .8): t.put(x, y, z, rock(t.r))   # gaps open into caves


def seal_water(t, wall):
    """water must not touch a structure-void gap (the wall holes) or the template edge sideways/below: fill those with
    wall so nothing flows on the first block update (Kragnoth, 0.2.16 review)."""
    for (x, y, z), v in list(t.b.items()):
        if v[0] != M("water"): continue
        for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)):
            q = (x + dx, y + dy, z + dz)
            if 0 <= q[0] < t.sx and 0 <= q[1] < t.sy and 0 <= q[2] < t.sz and q not in t.b: t.put(*q, wall(t.r))


def lit_lamp(t, x, y, z): t.put(x, y, z, BW("lapis_lamp"), {"lit": "true"})
def gloom(t, x, y, z, hanging=True): t.put(x, y, z, BW("gloom_lantern"), {"hanging": "true" if hanging else "false"})


# ------------------------------------------------------------------ small rooms
def ossuary(bw, seed=8001):
    t = P(9, 6, 9, seed); r = t.r
    box(t, 0, 0, 0, 8, 5, 8, mix((M("mossy_stone_bricks"), .35), (M("cracked_stone_bricks"), .6), (M("tuff_bricks"), .85), (M("stone_bricks"), 1)))
    for x in range(1, 8):
        for z in range(1, 8):
            t.put(x, 0, z, BW("grave_loam") if bw and abs(x - 4) <= 1 and abs(z - 4) <= 1 else
                  (M("coarse_dirt") if r.random() < .5 else M("soul_soil") if r.random() < .3 else M("packed_mud")))
    for x, z in ((1, 1), (7, 1), (1, 7), (7, 7)):
        for y in range(1, 5): t.put(x, y, z, M("bone_block"), {"axis": "y"})
    for (x, z, f) in ((0, 3, "east"), (0, 5, "east"), (8, 3, "west"), (8, 5, "west"), (3, 0, "south"), (5, 8, "north")):
        t.put(x, 2, z, M("air")); t.put(x, 1, z, M("bone_block"), {"axis": "y"})          # niche with a skull
        t.put(x, 2, z, M("skeleton_skull") if r.random() < .7 else M("air"), {"rotation": {"east": "4", "west": "12", "south": "0", "north": "8"}[f], "powered": "false"})
    spawner(t, 4, 1, 4, M("skeleton"))
    for x, z in ((2, 2), (6, 2), (2, 6), (6, 6)):
        if r.random() < .7: t.put(x, 1, z, M("candle"), {"candles": str(r.randint(1, 3)), "lit": "false", "waterlogged": "false"})
    chest(t, 4, 1, 7, "north", ROOM)
    t.put(6, 1, 7, "supplementaries:urn") if not bw else gloom(t, 4, 4, 4)
    if bw:
        t.put(2, 1, 7, TT("loot_urn_common")); t.put(1, 1, 4, M("cobweb")); t.put(7, 3, 4, M("cobweb"))
    finalize(t); return t


def gallery(bw, seed=8002):
    t = P(7, 6, 17, seed); r = t.r
    box(t, 0, 0, 0, 6, 5, 16, mix((M("stone"), .7), (M("andesite"), .85), (M("tuff"), 1)))
    for z in range(1, 16):
        for x in range(2, 5): t.put(x, 0, z, M("gravel") if r.random() < .3 else M("stone"))
        if r.random() < .8 and z != 9: t.put(3, 1, z, M("rail"), {"shape": "north_south", "waterlogged": "false"})
        for x in (1, 5):
            for y in range(1, 5): t.put(x, y, z, M("air"))
    for z in range(2, 16, 4):                                   # timber (or girder) frames
        post = RR("rusted_girder") if bw else M("spruce_log")
        for x in (1, 5):
            for y in range(1, 4): t.put(x, y, z, post, {"axis": "y", "turned": "false"} if bw else {"axis": "y"})
        for x in range(1, 6): t.put(x, 4, z, RR("rusted_beam") if bw else M("spruce_planks"), {"axis": "x", "low": "false"} if bw else None)
    for x in range(1, 6):                                       # the near end runs on into the rock / any cave
        for y in range(1, 5): t.b.pop((x, y, 0), None)
    for z in range(13, 16):                                     # collapse
        for x in range(1, 6):
            for y in range(1, 2 + (z - 12) + (1 if x in (2, 3, 4) else 0)): t.put(x, y, z, M("gravel"))
    for _ in range(14):
        x, y, z = r.randint(1, 5), r.randint(1, 4), r.randint(1, 12)
        if t.name(x, y, z) == M("air"): t.put(x, y, z, M("cobweb"))
    for x in range(5, 7):                                       # spawner alcove (east side)
        for y in range(1, 3):
            for z in range(7, 10): t.put(x, y, z, M("air"))
    t.put(6, 0, 8, BW("grave_loam") if bw else M("stone"))
    spawner(t, 6, 1, 8, M("cave_spider"))
    for z in (7, 9): t.put(6, 1, z, M("cobweb"))
    chest(t, 1, 1, 11, "east", ROOM)                           # clear of the z=10 frame post
    if bw: t.put(3, 4, 6, RR("caged_lamp"), {"facing": "down", "lit": "false"}); gloom(t, 3, 4, 10)
    else: t.put(3, 4, 6, RR("hanging_bulb"), {"lit": "false"})
    t.put(4, 1, 12, M("barrel"), {"facing": "up", "open": "false"})
    finalize(t); return t


def pump_room(bw, seed=8003):
    t = P(11, 7, 11, seed); r = t.r
    box(t, 0, 0, 0, 10, 6, 10, mix((RR("rebar_concrete"), .55), (RR("weathered_concrete"), .9), (M("cracked_stone_bricks"), 1)))
    for x in range(1, 10):
        for z in range(1, 10):
            t.put(x, 0, z, BW("drowned_loam") if bw and r.random() < .5 else RR("tread_plate") if r.random() < .5 else M("mud_bricks"))
            if z > 2: t.put(x, 1, z, M("water"), {"level": "0"})
    for x in range(1, 10):                                     # grate catwalk along the north wall
        t.put(x, 1, 1, RR("rusted_grate")); t.put(x, 1, 2, RR("rusted_grate"))
    for x in (2, 8):
        for y in range(1, 6): t.put(x, y, 9, RR("rusted_pipe"), {"up": "true", "down": "true"})
        t.put(x, 3, 9, RR("rusted_pipe_valve"), {"up": "true", "down": "true"})
    for x in range(3, 8): t.put(x, 5, 9, RR("rusted_pipe"), {"east": "true", "west": "true"})
    t.put(2, 5, 9, RR("rusted_pipe"), {"down": "true", "east": "true"}); t.put(8, 5, 9, RR("rusted_pipe"), {"down": "true", "west": "true"})
    for (x, z) in ((1, 9), (9, 9), (9, 4)): t.put(x, 1, z, RR("rusted_drum"), {"axis": "y"}); t.put(x, 2, z, RR("rusted_drum"), {"axis": "y"}) if r.random() < .5 else None
    t.put(5, 1, 6, RR("rebar_concrete")); spawner(t, 5, 2, 6, M("drowned"), rules=7)
    chest(t, 9, 2, 1, "south", ROOM); t.put(1, 2, 1, RR("rusted_steel_crate") if bw else M("barrel"), None if bw else {"facing": "up", "open": "false"})
    if bw: lit_lamp(t, 5, 6, 3); gloom(t, 2, 5, 2)
    else: t.put(5, 5, 2, RR("hanging_bulb"), {"lit": "false"})
    seal_water(t, mix((RR("rebar_concrete"), 1),))
    finalize(t); return t


def survey_cache(bw, seed=8004):
    t = P(9, 6, 9, seed); r = t.r
    box(t, 0, 0, 0, 8, 5, 8, mix((RR("olive_drab_plating"), .6), (RR("riveted_rusted_plating"), .85), (RR("rust_through_plating"), 1)))
    for x in range(1, 8):
        for z in range(1, 8): t.put(x, 0, z, RR("tread_plate"))
    for x in range(1, 8):                                       # KEEP OUT bars across z=5, pried gap at x=4
        for y in range(1, 5):
            if not (x == 4 and y <= 2): t.put(x, y, 5, BW("blackout_glass_pane") if bw and y >= 3 else M("iron_bars"))
    t.put(3, 3, 5, RR("rusted_plating")); t.put(3, 3, 4, RR("sign_no_entry"), {"facing": "north"})   # sign on a plate welded to the bars
    spawner(t, 4, 1, 7, M("zombie"))
    t.put(4, 0, 7, BW("grave_loam") if bw else RR("tread_plate"))
    chest(t, 1, 1, 1, "south", ROOM)
    t.put(2, 1, 1, RR("wire_mesh_crate")); t.put(7, 1, 1, RR("weathered_wooden_crate")); t.put(7, 2, 1, RR("weathered_wooden_crate"))
    t.put(6, 1, 2, M("lever"), {"face": "floor", "facing": "south", "powered": "true"})
    t.put(1, 1, 7, RR("gas_cylinders"), {"count": "3", "facing": "east"})
    if bw: lit_lamp(t, 4, 5, 2); gloom(t, 4, 4, 7)
    else: t.put(4, 4, 2, RR("hanging_bulb"), {"lit": "false"})
    finalize(t); return t


# ------------------------------------------------------------------ set pieces
def specimen_lab(bw, seed=8101):
    t = P(17, 7, 13, seed); r = t.r
    box(t, 0, 0, 0, 16, 6, 12, mix((RR("rebar_concrete"), .6), (RR("weathered_concrete"), .9), (RR("rust_through_plating"), 1)))
    for x in range(1, 16):
        for z in range(1, 12): t.put(x, 0, z, RR("industrial_blue_plating") if (x + z) % 2 else RR("tread_plate"))
    cells = ((3, M("witch")), (8, M("zombie_villager")), (13, M("husk")))
    broken = r.choice([0, 1, 2])
    for i, (cx, mob) in enumerate(cells):                       # cells along the back (z 8..11)
        for x in (cx - 2, cx + 2):
            for y in range(1, 6):
                for z in range(8, 12): t.put(x, y, z, RR("rebar_concrete"))
        for x in range(cx - 1, cx + 2):
            for y in range(1, 6):
                front = BW("blackout_glass_pane") if bw else M("iron_bars")
                if i == broken and y <= 3 and x != cx + 1: front = M("air")
                t.put(x, y, 8, front)
        t.put(cx, 0, 10, BW("grave_loam") if bw else RR("rusted_grate"))
        spawner(t, cx, 1, 10, mob)
        t.put(cx, 5, 10, RR("caged_lamp"), {"facing": "down", "lit": "false"})
    for x in range(2, 15, 3):                                   # benches
        t.put(x, 1, 3, RR("salvaged_steel_planks")); t.put(x, 2, 3, TT("jar_normal") if r.random() < .5 else M("brewing_stand"))
    t.put(1, 1, 1, CR("andesite_casing")); t.put(1, 2, 1, CR("andesite_casing"))
    chest(t, 15, 1, 1, "south", "reality_incursions:chests/specimen_lab"); chest(t, 8, 1, 1, "south", ROOM)
    t.put(15, 1, 4, M("lectern"), {"facing": "west", "has_book": "false", "powered": "false"})
    for x in (4, 12):
        if bw: lit_lamp(t, x, 6, 4)
        else: t.put(x, 6, 4, RR("fluorescent_batten"), {"axis": "x", "dark": "true", "facing": "down", "flickering": "false", "lit": "false"})
    finalize(t); return t


def flux_pocket(bw, seed=8102):
    t = P(15, 10, 15, seed); r = t.r
    rock = mix((M("stone"), .55), (M("tuff"), .75), (TT("stone_ancient"), .82), (M("deepslate"), 1))
    cave(t, 7, 5, 7, 6.2, 4.2, 6.2, rock, floor_y=1)
    for x in range(t.sx):
        for z in range(t.sz):
            if t.name(x, 2, z) == M("air") and t.name(x, 1, z) not in ("", M("air")):
                p = r.random()
                t.put(x, 1, z, BW("grave_loam") if bw and p < .25 else TT("flesh_block") if bw and p < .3 else
                      TT("flux_goo") if p < .08 else M("tuff") if p < .5 else M("stone"))
    crystals = (TT("crystal_vitium"), TT("crystal_perditio"), TT("crystal_vitium"), TT("crystal_aqua"))
    for _ in range(26):                                         # crystals and amber on the walls
        x, y, z = r.randint(1, 13), r.randint(2, 8), r.randint(1, 13)
        if t.name(x, y, z) == M("air") and any(t.name(x + dx, y + dy, z + dz) not in ("", M("air"))
                                              for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))):
            t.put(x, y, z, r.choice(crystals) if r.random() < .8 else TT("amber_block"))
    for (x, z, mob) in ((4, 7, TT("brainy_zombie")), (10, 7, TT("brainy_zombie"))):
        t.put(x, 1, z, TT("stone_ancient_glyphed")); spawner(t, x, 2, z, mob, rules=11)   # crystals glow
    t.put(7, 1, 4, TT("stone_ancient_tile")); chest(t, 7, 2, 4, "south", "reality_incursions:chests/flux_pocket")
    for (x, z, b) in ((5, 10, TT("loot_urn_common")), (9, 10, TT("loot_urn_uncommon")), (7, 11, TT("jar_normal"))):
        t.put(x, 1, z, TT("stone_ancient_tile")); t.put(x, 2, z, b)
    if bw: gloom(t, 7, 2, 7, hanging=False)
    finalize(t); return t


def brood_warren(bw, seed=8103):
    t = P(13, 7, 23, seed); r = t.r
    brick = mix((M("cracked_stone_bricks"), .35), (M("mossy_stone_bricks"), .55), (M("infested_stone_bricks"), .7),
                (M("infested_cracked_stone_bricks"), .82), (M("stone_bricks"), 1))
    box(t, 4, 0, 0, 8, 5, 12, brick)                            # corridor z 0..12
    box(t, 1, 0, 11, 11, 6, 22, brick)                          # brood chamber
    for z in range(11, 13):
        for x in range(5, 8):
            for y in range(1, 4): t.put(x, y, z, M("air"))
    for x in range(2, 11):
        for z in range(12, 22): t.put(x, 0, z, M("coarse_dirt") if r.random() < .5 else M("rooted_dirt"))
    for _ in range(60):
        x, y, z = r.randint(1, 11), r.randint(1, 5), r.randint(1, 21)
        if t.name(x, y, z) == M("air") and r.random() < .7: t.put(x, y, z, M("cobweb"))
    for (x, y, z) in ((3, 1, 14), (9, 1, 19), (8, 4, 13), (3, 3, 20)):  # egg sacs
        t.put(x, y, z, M("slime_block") if r.random() < .5 else M("cobweb"))
    t.put(6, 0, 17, BW("grave_loam") if bw else M("coarse_dirt"))
    for pos in ((6, 1, 17), (6, 1, 6), (6, 1, 2)):
        for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0)):
            if t.name(pos[0] + d[0], pos[1] + d[1], pos[2] + d[2]) == M("cobweb"): t.put(pos[0] + d[0], pos[1] + d[1], pos[2] + d[2], M("air"))
    spawner(t, 6, 1, 17, M("spider")); spawner(t, 6, 1, 6, M("cave_spider")); spawner(t, 6, 1, 2, M("silverfish"))
    chest(t, 10, 1, 21, "west", "reality_incursions:chests/brood_warren"); chest(t, 2, 1, 21, "east", ROOM)
    skull(t, 4, 1, 15, 2); t.put(9, 1, 15, "supplementaries:spider_head") if not bw else gloom(t, 6, 5, 17)
    finalize(t); return t


def slag_sump(bw, seed=8104):
    t = P(15, 9, 15, seed); r = t.r
    rock = mix((M("basalt"), .3), (M("blackstone"), .55), (M("deepslate"), .8), (M("magma_block"), .9), (M("smooth_basalt"), 1))
    cave(t, 7, 4, 7, 6.3, 3.8, 6.3, rock, floor_y=1)
    for x in range(t.sx):
        for z in range(t.sz):
            if t.name(x, 2, z) == M("air") and t.name(x, 1, z) not in ("", M("air")):
                d = math.hypot(x - 7, z - 7); p = r.random()
                if d < 1.6: t.put(x, 1, z, M("lava"), {"level": "0"}); t.put(x, 0, z, M("magma_block"))
                elif d < 2.8: t.put(x, 1, z, M("magma_block"))
                else: t.put(x, 1, z, (BW("slime_loam") if p < .2 else BW("magma_loam") if p < .35 else M("blackstone")) if bw
                            else (M("blackstone") if p < .5 else M("basalt") if p < .8 else M("raw_iron_block") if p < .82 else M("smooth_basalt")))
    for (x, z, mob, rules) in ((3, 7, M("slime"), 15), (11, 7, M("magma_cube"), None)):   # slime: the lava sump lights the pocket
        t.put(x, 1, z, M("polished_blackstone")); spawner(t, x, 2, z, mob, rules)
    t.put(7, 1, 11, M("polished_blackstone")); chest(t, 7, 2, 11, "north", "reality_incursions:chests/slag_sump")
    t.put(7, 1, 3, M("polished_blackstone")); t.put(7, 2, 3, RR("tar_leaking_drum") if bw else M("cauldron"), {"facing": "south"} if bw else None)
    finalize(t); return t


SMALL = {"ossuary": (ossuary, M("skeleton"), (-40, 40)), "gallery": (gallery, M("cave_spider"), (-30, 50)),
         "pump_room": (pump_room, M("drowned"), (-30, 30)), "survey_cache": (survey_cache, M("zombie"), (-20, 50))}
LAIRS = {"specimen_lab": (specimen_lab, (-20, 30)), "flux_pocket": (flux_pocket, (0, 40)),
         "brood_warren": (brood_warren, (-30, 20)), "slag_sump": (slag_sump, (-56, -24))}


def it(n, wt, lo=1, hi=1):
    e = {"type": "minecraft:item", "name": n, "weight": wt}
    if hi > 1: e["functions"] = [{"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": lo, "max": hi}}]
    return e


def table(name, rolls, entries, bonus=None):
    pools = [{"rolls": {"type": "minecraft:uniform", "min": rolls[0], "max": rolls[1]}, "entries": entries}]
    if bonus: pools.append({"rolls": 1, "entries": bonus})
    w(RI / f"loot_table/chests/{name}.json", {"type": "minecraft:chest", "pools": pools})


def loot():
    common = [it(M("bone"), 8, 2, 6), it(M("rotten_flesh"), 8, 2, 5), it(M("string"), 6, 1, 4), it(M("coal"), 6, 2, 6),
              it(M("iron_ingot"), 5, 1, 4), it(M("gold_ingot"), 3, 1, 3), it(M("redstone"), 4, 2, 6), it(M("bread"), 5, 1, 3),
              it(M("gunpowder"), 4, 1, 4), it(M("name_tag"), 1), it(M("saddle"), 1), it(M("bucket"), 2), it(M("music_disc_13"), 1),
              it(CR("andesite_alloy"), 4, 2, 6), it(CR("zinc_nugget"), 3, 3, 9), it(M("experience_bottle"), 2, 1, 3),
              {"type": "minecraft:item", "name": M("book"), "weight": 2, "functions": [{"function": "minecraft:enchant_randomly"}]}]
    table("spawner_room", (3, 7), common)
    table("specimen_lab", (4, 8), [it(M("paper"), 8, 2, 8), it(M("glass_bottle"), 6, 1, 4), it(M("redstone"), 5, 2, 8),
          it(M("glowstone_dust"), 4, 2, 6), it(M("spider_eye"), 4, 1, 3), it(M("fermented_spider_eye"), 2, 1, 2),
          it(CR("brass_ingot"), 4, 1, 4), it(CR("electron_tube"), 3, 1, 3), it(CR("precision_mechanism"), 1),
          it(M("golden_apple"), 1), it(M("experience_bottle"), 3, 2, 5), it(TT("salis_mundus"), 3, 1, 4)],
          [it(M("diamond"), 2), it(M("emerald"), 3, 1, 3), {"type": "minecraft:empty", "weight": 6}])
    table("flux_pocket", (4, 7), [it(TT("amber"), 6, 1, 4), it(TT("salis_mundus"), 6, 2, 6), it(TT("quicksilver"), 4, 1, 3),
          it(TT("nugget_thaumium"), 3, 2, 6), it(M("rotten_flesh"), 6, 2, 6), it(TT("brain"), 3, 1, 2), it(M("bone"), 5, 2, 5),
          it(M("gold_nugget"), 5, 3, 9), it(M("experience_bottle"), 2, 1, 3)],
          [it(TT("ingot_thaumium"), 3, 1, 2), {"type": "minecraft:empty", "weight": 5}])
    table("brood_warren", (4, 8), [it(M("string"), 10, 3, 9), it(M("spider_eye"), 7, 1, 4), it(M("cobweb"), 5, 1, 3),
          it(M("bone"), 6, 2, 5), it(M("iron_ingot"), 5, 1, 4), it(M("gold_ingot"), 3, 1, 3), it(M("lead"), 2),
          it(M("ender_pearl"), 2, 1, 2), it(M("experience_bottle"), 2, 1, 3),
          {"type": "minecraft:item", "name": M("book"), "weight": 2, "functions": [{"function": "minecraft:enchant_randomly"}]}],
          [it(M("diamond"), 2), it(M("golden_apple"), 1), {"type": "minecraft:empty", "weight": 6}])
    table("slag_sump", (4, 7), [it(M("slime_ball"), 8, 2, 6), it(M("magma_cream"), 6, 1, 4), it(M("raw_iron"), 6, 2, 6),
          it(M("raw_gold"), 4, 1, 4), it(M("coal"), 6, 3, 8), it(CR("raw_zinc"), 5, 2, 5), it(M("obsidian"), 3, 1, 3),
          it(M("blaze_powder"), 2, 1, 3), it(M("experience_bottle"), 2, 1, 3)],
          [it(M("diamond"), 2, 1, 2), it(M("netherite_scrap"), 1), {"type": "minecraft:empty", "weight": 6}])


def structure(name, pool, heights, biomes="#minecraft:is_overworld"):
    w(RI / f"worldgen/structure/{name}.json", {
        "type": "minecraft:jigsaw", "biomes": biomes, "step": "underground_structures", "terrain_adaptation": "none",
        "start_pool": pool, "size": 1, "max_distance_from_center": 16, "use_expansion_hack": False, "spawn_overrides": {},
        "start_height": {"type": "minecraft:uniform", "min_inclusive": {"absolute": heights[0]}, "max_inclusive": {"absolute": heights[1]}}})


def main():
    for group, items in (("spawner_room", {k: (v[0], v[2]) for k, v in SMALL.items()}), ("spawner_lair", LAIRS)):
        for name, (fn, heights) in items.items():
            d = RI / "structure" / group; d.mkdir(parents=True, exist_ok=True)
            for bw in (False, True):
                t = fn(bw); (d / f"{name}{'_blightworks' if bw else ''}.nbt").write_bytes(t.bytes())
            el = lambda loc, wt: {"weight": wt, "element": {"element_type": "minecraft:single_pool_element", "location": loc,
                                                          "processors": "minecraft:empty", "projection": "rigid"}}
            w(RI / f"worldgen/template_pool/{group}/{name}.json", {"fallback": "minecraft:empty", "elements": [
                el(f"reality_incursions:{group}/{name}", 3), el(f"reality_incursions:{group}/{name}_blightworks", 2)]})
            structure(name, f"reality_incursions:{group}/{name}", heights)
    w(RI / "worldgen/structure_set/spawner_rooms.json", {
        "structures": [{"structure": f"reality_incursions:{n}", "weight": 1} for n in SMALL],
        "placement": {"type": "minecraft:random_spread", "salt": 803340117, "spacing": 5, "separation": 2}})
    w(RI / "worldgen/structure_set/spawner_lairs.json", {
        "structures": [{"structure": f"reality_incursions:{n}", "weight": 1} for n in LAIRS],
        "placement": {"type": "minecraft:random_spread", "salt": 801177203, "spacing": 24, "separation": 8}})
    loot()
    print("I-80: 4 spawner rooms (set spawner_rooms 5/2), 4 lairs (set spawner_lairs 24/8), 16 templates")


if __name__ == "__main__":
    main()
