#!/usr/bin/env python3
"""gen_i81.py - Incursions pass I-81: large themed spawner sites (the I-80 rooms stay as common filler).

Kragnoth: bigger sites with their own feel - a research lab gone awry, a skeleton-infested hermitage, a sunken castle
keep with zombies and strays, a drowned pumping station - with as much Create / Rust & Rebar / Blightworks dressing as
the pack allows. Mixed placement: cottage and keep on the surface with spawner cellars/crypts below; lab and pumping
station fully underground. Castle 60-80 blocks across, jigsaw-assembled.

reality_incursions:research_lab   underground y -30..5, jigsaw size 6: lobby -> halls -> rooms (blast-door caps)
    containment (witch + zombie villager, one cell breached), server room (flooded, drowned), flux wing (2 brainy
    zombies), director's office (best chest), generator hall (Create kinetics, zombie), infirmary (husk)
reality_incursions:pump_station   underground y -20..15, jigsaw size 5: turbine hall -> flooded tunnels -> rooms
    turbine hall (water wheels, large cogs, catwalks, tanks, drowned), valve chamber (drowned), sump (2 drowned),
    maintenance bay (murk), control room (best chest)
reality_incursions:hermitage      surface, one template: cottage over a root cellar (skeleton) over an ossuary
    (skeleton + stray)
reality_incursions:castle_keep    surface, sunk 3 below grade, jigsaw size 5: great hall (2 zombies) + curtain walls +
    towers (stray / zombie) + gatehouse (zombie + stray), crypt below (zombies, strays, best chest). Scavengers
    fortified it with salvaged steel (floodlights, barbed wire, crates, gas cylinders) before it fell.

Lessons from earlier passes, applied here:
- no floating: wall/tower/gate pieces carry a 10-deep foundation under every column (foundry fix, I-61); the hall is
  sunk 3 with beard_box.
- templates don't recompute neighbour states: finalize() sets panes/bars/fences/walls, pipes get explicit sides.
- every ladder has a block behind it, doors both halves on a floor, candles/skulls on a floor.
- spawners stay dark: no real light reaches them (lamps/bulbs/floodlights unlit; Blightworks lapis lamps light the
  client only); hanging lights >= floor + 3. Drowned / crystal-lit spawners use light-only custom_spawn_rules.
- liquid_settings ignore_waterlogging (aquifers don't waterlog our blocks); underground walls keep structure-void gaps
  so passing caves open into them; exclusion zone vs our settlements for the surface sites.
Safe to re-run. Regen order: after gen_i80, before gen_i59.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_pass4_2a import w, OUT
from gen_i41 import P, M, TT, finalize, skull, candle
from gen_i80 import spawner, chest, box, mix, gloom, lit_lamp, seal_water, BW, RR, CR, ROOM

DP = OUT.parent
RI = DP / "reality_incursions"
FACE = {"N": "north", "S": "south", "W": "west", "E": "east"}


# ------------------------------------------------------------------ kit
def jig(t, x, y, z, orient, name, target="minecraft:empty", pool="minecraft:empty", final=M("air")):
    t.set(x, y, z, M("jigsaw"), {"orientation": orient},
          {"id": M("jigsaw"), "name": name, "target": target, "pool": pool, "final_state": final, "joint": "aligned"})


def wpos(t, face, c, y):
    return {"N": (c, y, 0), "S": (c, y, t.sz - 1), "W": (0, y, c), "E": (t.sx - 1, y, c)}[face]


def door(t, face, c, wd=3, h=3, y=1):
    for i in range(c - wd // 2, c - wd // 2 + wd):
        for yy in range(y, y + h):
            x, _, z = wpos(t, face, i, yy); t.put(x, yy, z, M("air"))


def jin(t, site, face, c, y=1):
    x, y, z = wpos(t, face, c, y); jig(t, x, y, z, FACE[face] + "_up", f"reality_incursions:{site}_in")


def jout(t, site, face, c, pool, y=1):
    x, y, z = wpos(t, face, c, y)
    jig(t, x, y, z, FACE[face] + "_up", f"reality_incursions:{site}_out", f"reality_incursions:{site}_in", f"reality_incursions:{site}/{pool}")


def elems(names, site):
    return [{"weight": wt, "element": {"element_type": "minecraft:single_pool_element", "location": f"reality_incursions:{site}/{n}",
             "processors": "minecraft:empty", "projection": "rigid"}} for n, wt in names]


def solid(n): return n not in ("", M("air"), M("water"), M("cobweb"))


def scatter(t, n, block, x0, x1, y0, y1, z0, z1, props=None, need_floor=False):
    for _ in range(n):
        x, y, z = t.r.randint(x0, x1), t.r.randint(y0, y1), t.r.randint(z0, z1)
        if t.name(x, y, z) == M("air") and (not need_floor or solid(t.name(x, y - 1, z))):
            t.put(x, y, z, block, props)


def founded(t, F, fill):
    """copy t onto a template F taller; every column that has a block at y=0 gets a foundation down to the bottom."""
    n = P(t.sx, t.sy + F, t.sz, 0); n.r = t.r
    for (x, y, z), v in t.b.items(): n.b[(x, y + F, z)] = v
    for x in range(t.sx):
        for z in range(t.sz):
            if solid(t.name(x, 0, z)):
                for y in range(F): n.put(x, y, z, fill(t.r))
    return n


def seal(t, wall):
    """a wall gap (structure void) must not sit where a pipe or shaft ends or beside water: wall it up."""
    D = {"north": (0, 0, -1), "south": (0, 0, 1), "west": (-1, 0, 0), "east": (1, 0, 0), "up": (0, 1, 0), "down": (0, -1, 0)}
    A = {"x": ("east", "west"), "y": ("up", "down"), "z": ("north", "south")}
    for (x, y, z), (n, pr, _) in list(t.b.items()):
        pr = dict(pr)
        sides = [d for d in D if (pr or {}).get(d) == "true"] if n.endswith("pipe") else list(A[pr["axis"]]) if n == CR("shaft") else []
        for d in sides:
            q = (x + D[d][0], y + D[d][1], z + D[d][2])
            if 0 <= q[0] < t.sx and 0 <= q[1] < t.sy and 0 <= q[2] < t.sz and q not in t.b: t.put(*q, wall(t.r))
    seal_water(t, wall)


def unlit_bulb(t, x, y, z): t.put(x, y, z, RR("hanging_bulb"), {"lit": "false"})
def flood(t, x, y, z, facing="down"): t.put(x, y, z, RR("sodium_floodlight"), {"facing": facing, "lit": "false"})
def batten(t, x, y, z): t.put(x, y, z, RR("fluorescent_batten"), {"axis": "x", "dark": "true", "facing": "down", "flickering": "false", "lit": "false"})
def pipe(t, x, y, z, *dirs): t.put(x, y, z, CR("fluid_pipe"), {d: "true" if d in dirs else "false" for d in ("north", "south", "east", "west", "up", "down")})
def shaft(t, x, y, z, axis): t.put(x, y, z, CR("shaft"), {"axis": axis})
def ladder(t, x, y, z, facing, block=RR("rusted_rung_ladder")): t.put(x, y, z, block, {"facing": facing, "waterlogged": "false"})
def tank(t, x, y0, y1, z):
    for y in range(y0, y1 + 1):
        t.put(x, y, z, CR("fluid_tank"), {"bottom": str(y == y0).lower(), "top": str(y == y1).lower(), "shape": "window"})
def nixie(t, x, y, z, facing): t.put(x, y, z, CR("nixie_tube"), {"double_face": "floor", "facing": facing, "waterlogged": "false"})
def board(t, x, y, z, facing): t.put(x, y, z, CR("display_board"), {"facing": facing, "up": "false", "down": "false", "waterlogged": "false"})
def clip(t, x, y, z, facing): t.put(x, y, z, CR("clipboard"), {"face": "floor", "facing": facing, "waterlogged": "false", "written": "true"})
def toolbox(t, x, y, z, facing): t.put(x, y, z, CR("brown_toolbox"), {"facing": facing, "waterlogged": "false"})
def barrel(t, x, y, z, table=ROOM): t.put(x, y, z, M("barrel"), {"facing": "up", "open": "false"}, {"id": M("barrel"), "LootTable": table})
def stair(t, x, y, z, name, facing, half="bottom"): t.put(x, y, z, name, {"facing": facing, "half": half, "shape": "straight", "waterlogged": "false"})
def sdoor(t, x, y, z, facing, block=RR("rusted_steel_door"), open_="false"):
    t.put(x, y, z, block, {"facing": facing, "half": "lower", "hinge": "left", "open": open_})
    t.put(x, y + 1, z, block, {"facing": facing, "half": "upper", "hinge": "left", "open": open_})
def water(t, x, y, z): t.put(x, y, z, M("water"), {"level": "0"})


# ------------------------------------------------------------------ research lab
LAB = "research_lab"
lab_wall = mix((RR("rebar_concrete"), .55), (RR("weathered_concrete"), .85), (RR("rust_through_plating"), .95), (CR("industrial_iron_block"), 1))


def lab_floor(t, a=RR("tread_plate"), b=RR("industrial_blue_plating")):
    for x in range(1, t.sx - 1):
        for z in range(1, t.sz - 1): t.put(x, 0, z, a if (x // 2 + z // 2) % 2 else b)


def lab_room(sx, sy, sz, seed):
    t = P(sx, sy, sz, seed); box(t, 0, 0, 0, sx - 1, sy - 1, sz - 1, lab_wall, holes=.03); lab_floor(t)
    door(t, "S", sx // 2); jin(t, LAB, "S", sx // 2); return t


def lab_lobby():
    t = P(17, 9, 17, 8201); box(t, 0, 0, 0, 16, 8, 16, lab_wall, holes=.02); lab_floor(t)
    for f in "NEW":
        door(t, f, 8); jout(t, LAB, f, 8, "halls")
    for x in range(5, 12): t.put(x, 1, 11, RR("salvaged_steel_planks"))          # reception desk
    nixie(t, 6, 2, 11, "south"); nixie(t, 10, 2, 11, "south"); clip(t, 8, 2, 11, "south")
    for x in (3, 13): board(t, x, 4, 15, "north")
    t.put(8, 4, 15, RR("sign_danger"), {"facing": "north"})
    for y in range(1, 8):                                                          # dead lift shaft, SE corner
        for (x, z) in ((12, 13), (14, 13), (12, 14), (13, 14), (14, 14)): t.put(x, y, z, CR("andesite_casing"))
    t.put(13, 7, 13, CR("rope_pulley"), {"axis": "x"})
    for y in range(2, 7): t.put(13, y, 13, CR("rope"))
    t.put(13, 1, 13, CR("andesite_casing"))
    for x in (4, 12):
        for z in (4, 12): batten(t, x, 7, z)
    t.put(2, 1, 2, RR("gas_cylinders"), {"count": "2", "facing": "east"}); t.put(14, 1, 2, RR("rotting_wooden_crate"))
    chest(t, 2, 1, 14, "east", f"reality_incursions:chests/{LAB}")
    scatter(t, 6, RR("oil_puddle"), 1, 15, 1, 1, 1, 15, need_floor=True)
    lit_lamp(t, 8, 7, 8)
    return t


def lab_hall(kind, seed):
    t = P(7, 6, 13, seed); box(t, 0, 0, 0, 6, 5, 12, lab_wall, holes=.04); lab_floor(t, RR("rusted_grate"), RR("tread_plate"))
    door(t, "S", 3); jin(t, LAB, "S", 3)
    door(t, "N", 3); jout(t, LAB, "N", 3, "rooms")
    if kind in ("t", "x"): door(t, "E", 6); jout(t, LAB, "E", 6, "rooms")
    if kind == "x": door(t, "W", 6); jout(t, LAB, "W", 6, "rooms")
    for z in range(1, 12):                                                         # pipe runs under the ceiling
        for x in (1, 5): pipe(t, x, 4, z, "north", "south")
    for z in range(2, 11, 4): unlit_bulb(t, 3, 4, z)
    scatter(t, 3, RR("rotting_wooden_crate"), 1, 5, 1, 1, 1, 11, need_floor=True)
    if kind == "s": t.put(1, 1, 6, RR("rusted_drum"), {"axis": "y"}); t.put(5, 1, 7, RR("gas_cylinders"), {"count": "1", "facing": "west"})
    return t


def lab_containment():
    t = lab_room(17, 7, 13, 8211)
    broken = t.r.randrange(3)
    for i, cx in enumerate((3, 8, 13)):                                            # three cells along the back
        for x in (cx - 2, cx + 2):
            for y in range(1, 6):
                for z in range(1, 6): t.put(x, y, z, RR("rebar_concrete"))
        for x in range(cx - 1, cx + 2):
            for y in range(1, 6):
                b = BW("blackout_glass_pane") if y >= 3 else M("iron_bars")
                if i == broken and y <= 3 and x != cx + 1: b = M("air")
                t.put(x, y, 5, b)
        t.put(cx, 0, 2, BW("grave_loam"))
        if i == 0: spawner(t, cx, 1, 2, M("witch"))
        elif i == 1: spawner(t, cx, 1, 2, M("zombie_villager"))
        else: t.put(cx, 1, 2, TT("jar_brain")); t.put(cx - 1, 1, 3, M("cobweb"))
        t.put(cx, 5, 3, RR("caged_lamp"), {"facing": "down", "lit": "false"})
        t.put(cx + 2, 3, 6, RR("sign_no_entry" if i < 2 else "sign_danger"), {"facing": "south"})   # on the cell pillar
    for x in (2, 14): toolbox(t, x, 1, 10, "north")
    clip(t, 8, 1, 9, "south"); lit_lamp(t, 8, 6, 9)
    return t


def lab_server_room():
    # solid base y0, floor y1, connector y2: the flood is a pool sunk into the floor with a dry strip at the door
    t = P(13, 8, 13, 8212); box(t, 0, 0, 0, 12, 7, 12, lab_wall, holes=.02)
    for x in range(1, 12):
        for z in range(1, 12):
            if z <= 10: water(t, x, 1, z)
            else: t.put(x, 1, z, RR("tread_plate"))
    door(t, "S", 6, y=2); jin(t, LAB, "S", 6, y=2)
    for x in (2, 4, 8, 10):                                                        # cabinet rows standing in the flood
        for z in range(2, 9):
            for y in (1, 2, 3): t.put(x, y, z, CR("brass_casing") if (z + y) % 3 == 0 else CR("andesite_casing"))
        for z in (2, 5, 8): nixie(t, x, 4, z, "east")
    t.put(6, 1, 9, RR("rebar_concrete")); spawner(t, 6, 2, 9, M("drowned"), rules=7)
    for x in (3, 9): t.put(x, 6, 6, RR("caged_lamp"), {"facing": "down", "lit": "false"})
    t.put(11, 2, 11, RR("rusted_drum"), {"axis": "y"}); t.put(1, 2, 11, RR("rusted_steel_crate"))
    return t


def lab_flux_wing():
    t = lab_room(15, 8, 13, 8213)
    for x in range(1, 14):
        for z in range(1, 12):
            p = t.r.random()
            if p < .12: t.put(x, 0, z, TT("flux_goo") if p < .04 else TT("flesh_block"))
    for (x, z) in ((4, 4), (10, 4)):
        t.put(x, 0, z, TT("stone_ancient_glyphed")); spawner(t, x, 1, z, TT("brainy_zombie"), rules=11)   # crystals glow
    t.put(7, 1, 3, TT("crucible")); t.put(7, 1, 2, TT("jar_normal")); t.put(6, 1, 2, TT("jar_brain")); t.put(8, 1, 2, TT("jar_normal"))
    for x in range(2, 13, 2):
        t.put(x, 1, 10, RR("salvaged_steel_planks")); t.put(x, 2, 10, TT("alembic") if x % 4 == 0 else TT("jar_normal"))
    scatter(t, 16, TT("crystal_vitium"), 1, 13, 1, 1, 1, 11, need_floor=True)
    scatter(t, 8, TT("crystal_perditio"), 1, 13, 1, 1, 1, 11, need_floor=True)
    chest(t, 13, 1, 6, "west", f"reality_incursions:chests/{LAB}")
    return t


def lab_director():
    t = lab_room(11, 6, 11, 8214)
    for x in range(1, 10):
        for z in range(1, 10): t.put(x, 0, z, M("dark_oak_planks"))
    for x in range(3, 8): t.put(x, 1, 6, M("spruce_planks"))                      # desk
    t.put(5, 1, 8, M("lectern"), {"facing": "north", "has_book": "false", "powered": "false"})
    t.put(5, 2, 6, "supplementaries:book_pile"); t.put(3, 2, 6, CR("cuckoo_clock"), {"facing": "south"}); clip(t, 7, 2, 6, "south")
    for z in range(1, 10, 2): t.put(1, 1, z, M("bookshelf")); t.put(1, 2, z, M("bookshelf"))
    t.put(9, 1, 9, CR("item_vault"), {"axis": "x", "large": "false"})
    chest(t, 9, 1, 7, "west", f"reality_incursions:chests/{LAB}_director")
    skull(t, 6, 1, 3, 0); t.put(4, 1, 3, M("cobweb")); lit_lamp(t, 5, 5, 5)
    return t


def lab_generator():
    t = lab_room(17, 10, 15, 8215)
    for x in range(1, 16): shaft(t, x, 4, 7, "x")                                 # drive shaft through the hall
    for x in (4, 12): t.put(x, 4, 7, CR("large_cogwheel"), {"axis": "x"})
    t.put(8, 4, 7, CR("gearbox"), {"axis": "x"})
    for x in (4, 8, 12):                                                           # bearing plinths under the cogs
        for y in range(1, 3 if x != 8 else 4): t.put(x, y, 7, CR("andesite_casing"))
    for (x, z) in ((3, 2), (13, 2), (3, 12), (13, 12)): tank(t, x, 1, 4, z)
    tank(t, 8, 1, 3, 2)                                                            # boiler; the engine sits on it and drives
    t.put(8, 4, 2, CR("steam_engine"), {"face": "floor", "facing": "north", "waterlogged": "false"})   # the shaft 2 above
    for x in range(1, 16): shaft(t, x, 6, 2, "x")
    for x in range(1, 16):
        for z in (4, 10): t.put(x, 6, z, RR("rusted_catwalk"))
    for y in range(1, 6): ladder(t, 15, y, 5, "west")                             # wall behind at x=16
    for x in (2, 14): t.put(x, 1, 9, RR("rusted_mechanical_pump"), {"facing": "up"})
    t.put(8, 0, 12, BW("grave_loam")); spawner(t, 8, 1, 12, M("zombie"))
    t.put(1, 7, 7, RR("sign_high_voltage"), {"facing": "east"}); t.put(15, 1, 13, CR("hand_crank"), {"facing": "up", "waterlogged": "false"})
    barrel(t, 2, 1, 12); flood(t, 8, 8, 10)
    return t


def lab_infirmary():
    t = lab_room(13, 6, 11, 8216)
    for x in (2, 5, 8, 11):                                                        # cots
        t.put(x, 1, 2, M("white_wool")); t.put(x, 1, 3, M("white_wool"))
    for x in (1, 11): t.put(x, 1, 8, M("cauldron"))
    t.put(2, 1, 8, M("brewing_stand")); t.put(10, 1, 8, M("brewing_stand"))
    t.put(6, 0, 6, BW("grave_loam")); spawner(t, 6, 1, 6, M("husk"))
    t.put(6, 4, 4, RR("caged_lamp"), {"facing": "down", "lit": "false"}); toolbox(t, 3, 1, 7, "north")
    chest(t, 11, 1, 5, "west", ROOM)
    return t


def lab_cap():
    t = P(7, 6, 3, 8219); box(t, 0, 0, 0, 6, 5, 2, lab_wall, holes=0)
    door(t, "S", 3); jin(t, LAB, "S", 3)
    for y in range(1, 5):
        for x in range(1, 6): t.put(x, y, 1, RR("hazard_plating") if (x + y) % 2 else RR("rusted_plating"))
    sdoor(t, 3, 1, 1, "south"); t.put(3, 3, 1, RR("sign_no_entry"), {"facing": "south"})
    return t


# ------------------------------------------------------------------ pumping station
# Layout rules (Kragnoth's 0.2.16 review): every piece has a solid base at y0 and its floor at y1 (connectors at y2), so
# water sits in pools/gutters sunk into the floor with solid on every side and below - nothing flows on a block update.
# Wheels run in line on one shaft over the channel (that's how Create wheel runs are built); shafts end in walls or
# gearboxes; railings stand on full blocks at the channel edge; valves sit in their pipe line with the handle on the side.
PS = "pump_station"
ps_wall = mix((RR("weathered_concrete"), .45), (RR("sooty_brick"), .7), (RR("rebar_concrete"), .9), (M("mossy_stone_bricks"), 1))


def ps_shell(sx, sy, sz, seed, holes=.03):
    t = P(sx, sy, sz, seed); box(t, 0, 0, 0, sx - 1, sy - 1, sz - 1, ps_wall, holes=holes)
    for x in range(1, sx - 1):
        for z in range(1, sz - 1): t.put(x, 1, z, RR("tread_plate") if (x + z) % 3 else M("mud_bricks"))
    return t


def ps_turbine():
    t = ps_shell(25, 13, 19, 8301, holes=.02)
    for x in range(1, 24):                                                         # channel z7-11, water 1 deep at y1
        for z in range(7, 12): t.put(x, 0, z, M("mud_bricks")); water(t, x, 1, z)
    for x in range(1, 24): shaft(t, x, 2, 9, "x")                                 # wheel shaft just over the water
    for x in list(range(4, 10)) + list(range(15, 21)): t.put(x, 2, 9, CR("water_wheel"), {"facing": "east"})   # two in-line runs
    t.put(12, 2, 9, CR("gearbox"), {"axis": "x"})                                  # power goes up from the middle
    for y in range(3, 7): shaft(t, 12, y, 9, "y")
    t.put(12, 7, 9, CR("large_cogwheel"), {"axis": "y"})
    for y in range(8, 12): shaft(t, 12, y, 9, "y")                                 # ... into the ceiling (machinery above)
    for x in range(1, 24):                                                         # railings on the walkway edges
        t.put(x, 2, 6, RR("rusted_railing"), {"facing": "south"}); t.put(x, 2, 12, RR("rusted_railing"), {"facing": "north"})
    for (x, z) in ((3, 3), (21, 3), (3, 15), (21, 15)): tank(t, x, 2, 6, z)        # header tanks, linked over the ceiling run
    for z in (3, 15):
        pipe(t, 3, 7, z, "down", "east"); pipe(t, 21, 7, z, "down", "west")
        for x in range(4, 21): pipe(t, x, 7, z, "east", "west")
    for (x, z, dz) in ((8, 3, 1), (16, 3, 1), (8, 15, -1), (16, 15, -1)):         # intakes: pump on a riser from the channel wall
        t.put(x, 2, z, RR("rusted_inline_pump"), {"facing": "up", "shaft": "x"})
        for y in range(3, 7): pipe(t, x, y, z, "up", "down")
        t.put(x, 7, z, CR("fluid_pipe"), {"north": "false", "south": "false", "east": "true", "west": "true", "up": "false", "down": "true"})
    t.put(21, 1, 10, M("mud_bricks")); t.put(21, 1, 11, M("mud_bricks")); spawner(t, 21, 2, 11, M("drowned"), rules=7)
    t.put(6, 12, 9, RR("pulley_block"), {"facing": "north"})                       # crane over the west run
    for y in range(5, 12): t.put(6, y, 9, M("chain"), {"axis": "y", "waterlogged": "false"})
    t.put(6, 4, 9, RR("crane_hook"), {"facing": "north"})
    for x in (6, 18): flood(t, x, 11, 4); flood(t, x, 11, 14)
    door(t, "W", 3, y=2); jout(t, PS, "W", 3, "tunnels", y=2)
    door(t, "E", 15, y=2); jout(t, PS, "E", 15, "tunnels", y=2)
    door(t, "N", 12, y=2); jout(t, PS, "N", 12, "rooms", y=2)
    chest(t, 22, 2, 4, "west", f"reality_incursions:chests/{PS}")
    gloom(t, 12, 11, 4)
    return t


def ps_tunnel(kind, seed):
    t = ps_shell(7, 8, 15, seed, holes=.05)
    for z in range(2, 13):                                                         # sunk gutter, solid all round
        for x in range(2, 5): t.put(x, 0, z, BW("drowned_loam") if t.r.random() < .2 else M("mud_bricks")); water(t, x, 1, z)
    door(t, "S", 3, y=2); jin(t, PS, "S", 3, y=2)
    door(t, "N", 3, y=2); jout(t, PS, "N", 3, "rooms", y=2)
    if kind == "t": door(t, "E", 7, y=2); jout(t, PS, "E", 7, "rooms", y=2)
    for z in range(1, 14):                                                         # pipe runs under the ceiling (y7)
        pipe(t, 1, 6, z, "north", "south")
        if kind == "t" and 6 <= z <= 8: continue
        pipe(t, 5, 6, z, "north", "south")
    if kind == "t": pipe(t, 5, 6, 5, "north", "up"); pipe(t, 5, 6, 9, "south", "up")   # dives into the ceiling round the side door
    for z in range(3, 14, 4): t.put(3, 6, z, RR("caged_lamp"), {"facing": "down", "lit": "false"})
    for z in (4, 10): t.put(5, 2, z, RR("rusted_drum"), {"axis": "y"})
    return t


def ps_room(sx, sy, sz, seed):
    t = ps_shell(sx, sy, sz, seed); door(t, "S", sx // 2, y=2); jin(t, PS, "S", sx // 2, y=2); return t


def ps_valves():
    t = ps_room(13, 9, 11, 8311)
    for x in range(3, 10):                                                         # sunk settling pool
        for z in range(4, 9): t.put(x, 0, z, M("mud")); water(t, x, 1, z)
    t.put(6, 1, 6, M("mud_bricks")); spawner(t, 6, 2, 6, M("drowned"), rules=7)
    for x in (2, 4, 6, 8, 10):                                                     # valve bank on the north wall
        for y in range(2, 7):
            if y == 4: t.put(x, y, 1, CR("fluid_valve"), {"axis_along_first": "false", "enabled": "false", "facing": "south", "waterlogged": "false"})
            else: pipe(t, x, y, 1, "up", "down")
        t.put(x, 4, 2, CR("copper_valve_handle"), {"facing": "south", "waterlogged": "false"})
    for x in range(1, 12):                                                         # header under the ceiling (y8)
        pipe(t, x, 7, 1, *(("east", "west", "down") if x in (2, 4, 6, 8, 10) else ("east", "west")))
    t.put(10, 2, 9, RR("rusted_steel_crate")); unlit_bulb(t, 6, 7, 5)
    return t


def ps_sump():
    t = ps_shell(13, 10, 13, 8312, holes=.02)
    for x in range(1, 12):                                                         # ledge y1-4 round a 4-deep sump
        for z in range(1, 12):
            pit = 2 <= x <= 10 and 2 <= z <= 10
            for y in range(1, 5):
                if pit: water(t, x, y, z)
                else: t.put(x, y, z, RR("weathered_concrete") if y < 4 else RR("tread_plate"))
            if pit: t.put(x, 0, z, BW("drowned_loam") if t.r.random() < .3 else M("mud"))
    for x in range(2, 11):                                                         # railings on the ledge, facing the pit
        t.put(x, 5, 1, RR("rusted_railing"), {"facing": "south"})
        if x not in (5, 6, 7): t.put(x, 5, 11, RR("rusted_railing"), {"facing": "north"})
    for z in range(2, 11): t.put(1, 5, z, RR("rusted_railing"), {"facing": "east"}); t.put(11, 5, z, RR("rusted_railing"), {"facing": "west"})
    for y in range(1, 5): t.put(6, y, 10, M("ladder"), {"facing": "north", "waterlogged": "true"})   # ledge behind at z=11
    for (x, z) in ((4, 6), (8, 6)): spawner(t, x, 1, z, M("drowned"), rules=7)
    t.put(6, 9, 6, RR("pulley_block"), {"facing": "north"})
    for y in range(6, 9): t.put(6, y, 6, M("chain"), {"axis": "y", "waterlogged": "false"})
    t.put(6, 5, 6, RR("crane_hook"), {"facing": "north"})
    door(t, "S", 6, y=5); jin(t, PS, "S", 6, y=5)
    chest(t, 11, 5, 11, "west", ROOM)
    return t


def ps_maintenance():
    t = ps_room(13, 8, 11, 8313)
    for x in range(2, 11, 3): t.put(x, 2, 8, RR("salvaged_steel_planks")); toolbox(t, x, 3, 8, "south")
    t.put(1, 2, 2, RR("gas_cylinders"), {"count": "3", "facing": "east"})
    t.put(11, 2, 2, RR("wooden_pallet"), {"count": "3", "facing": "north", "turned": "false", "upright": "false"})
    t.put(6, 2, 5, M("anvil"), {"facing": "east"}); t.put(9, 2, 5, M("grindstone"), {"face": "floor", "facing": "north"})
    t.put(3, 1, 5, BW("drowned_loam")); spawner(t, 3, 2, 5, "variantsandventures:murk")
    barrel(t, 10, 2, 1); unlit_bulb(t, 6, 6, 5)
    return t


def ps_control():
    t = ps_room(11, 8, 9, 8314)
    for x in range(1, 10):
        for z in range(1, 8): t.put(x, 1, z, CR("copper_casing") if (x + z) % 2 else RR("tread_plate"))
    for x in range(2, 9):
        t.put(x, 2, 6, CR("brass_casing")); nixie(t, x, 3, 6, "south"); board(t, x, 5, 7, "south")
    t.put(5, 2, 3, M("lectern"), {"facing": "north", "has_book": "false", "powered": "false"})
    chest(t, 1, 2, 3, "east", f"reality_incursions:chests/{PS}_control"); skull(t, 4, 2, 2, 0)
    lit_lamp(t, 5, 6, 4)
    return t


def ps_cap():
    t = ps_shell(7, 8, 3, 8319, holes=0)
    door(t, "S", 3, y=2); jin(t, PS, "S", 3, y=2)
    for x in range(1, 6):
        for y in range(2, 7): t.put(x, y, 1, M("gravel") if y < 5 else RR("rusted_grate"))
    return t


# ------------------------------------------------------------------ hermitage
def hermitage():
    """y0 ossuary floor .. y5, y6 cellar floor, y7-10 cellar, y11 = G-1 cottage floor, G.. cottage. Start sunk by G-1."""
    G = 12
    t = P(19, G + 10, 19, 8401); r = t.r
    stone = mix((M("stone"), .7), (M("tuff"), .85), (M("andesite"), 1))
    oss = mix((M("mossy_cobblestone"), .4), (M("cobblestone"), .7), (M("bone_block"), .85), (M("tuff_bricks"), 1))
    for x in range(1, 18):                                                         # rock body (keeps the dig sealed)
        for z in range(1, 18):
            for y in range(0, G - 1): t.put(x, y, z, stone(r))
    for x in range(2, 17):                                                         # ossuary y1-5
        for z in range(2, 17):
            t.put(x, 0, z, M("soul_soil") if r.random() < .3 else M("coarse_dirt"))
            edge = x in (2, 16) or z in (2, 16)
            pil = x % 4 == 0 and z % 4 == 0
            for y in range(1, 6): t.put(x, y, z, oss(r) if edge or pil else M("air"))
    for x in range(3, 16, 4):
        for z in (3, 15):
            t.put(x, 1, z, M("bone_block"), {"axis": "y"}); skull(t, x, 2, z, 0 if z == 3 else 8)
    t.put(6, 0, 12, BW("grave_loam")); spawner(t, 6, 1, 12, M("skeleton"))
    t.put(11, 0, 5, BW("frozen_loam")); spawner(t, 11, 1, 5, M("stray"))
    chest(t, 15, 1, 15, "west", "reality_incursions:chests/hermitage_ossuary")
    scatter(t, 18, M("cobweb"), 3, 15, 1, 5, 3, 15)
    for x in range(5, 14):                                                         # root cellar y7-10
        for z in range(5, 14):
            t.put(x, 6, z, M("packed_mud"))
            edge = x in (5, 13) or z in (5, 13)
            for y in range(7, 11): t.put(x, y, z, M("mossy_cobblestone") if edge else M("air"))
    for x in (6, 10, 12): t.put(x, 7, 12, M("barrel"), {"facing": "up", "open": "false"})
    barrel(t, 8, 7, 12, "reality_incursions:chests/hermitage")
    t.put(6, 7, 6, M("hay_block"), {"axis": "y"}); t.put(7, 7, 6, M("hay_block"), {"axis": "y"})
    t.put(12, 7, 6, M("composter"), {"level": "3"}); t.put(11, 7, 6, "supplementaries:sack", {"open": "false"})
    t.put(7, 6, 9, BW("grave_loam")); spawner(t, 7, 7, 9, M("skeleton"), rules=0)   # block light only: windows/door let sky light in
    # cottage floor hatch -> cellar: ladder on a pillar at z=10
    for y in range(7, 11): t.put(9, y, 10, M("mossy_cobblestone")); ladder(t, 9, y, 9, "north", M("ladder"))
    # cellar -> ossuary: hole in the cellar floor at (12,6,9), caged ladder on a pillar at x=13
    for y in range(1, 7): ladder(t, 12, y, 9, "west", RR("caged_rusted_ladder")); t.put(13, y, 9, oss(r))
    # ground and cottage (floor at G-1, rooms G..G+3)
    for x in range(19):
        for z in range(19): t.put(x, G - 1, z, M("grass_block") if r.random() < .7 else M("coarse_dirt"))
    wood = mix((M("spruce_planks"), .55), (M("stripped_spruce_log"), .7), (M("cobblestone"), .9), (RR("corrugated_rusted_metal"), 1))
    for x in range(4, 15):
        for z in range(5, 14):
            edge = x in (4, 14) or z in (5, 13)
            t.put(x, G - 1, z, M("cobblestone") if (6 <= x <= 12 and 7 <= z <= 11) else M("spruce_planks"))
            for y in range(G, G + 4): t.put(x, y, z, wood(r) if edge else M("air"))
    for x in (4, 14):
        for z in (5, 13):
            for y in range(G, G + 4): t.put(x, y, z, M("spruce_log"), {"axis": "y"})
    for i in range(5):                                                             # gable roof along x, ridge z=9
        y = G + 4 + i
        for x in range(3, 16):
            stair(t, x, y, 4 + i, M("spruce_stairs"), "south"); stair(t, x, y, 14 - i, M("spruce_stairs"), "north")
        for x in (4, 14):
            for z in range(5 + i, 14 - i): t.put(x, y, z, M("spruce_planks"))
    for x in range(3, 16): t.put(x, G + 9, 9, M("spruce_slab"), {"type": "bottom", "waterlogged": "false"})
    for (x, z) in ((5, 4), (9, 4), (12, 14), (7, 14)): t.put(x, G + 4, z, RR("corrugated_rusted_metal"))   # patched roof
    sdoor(t, 9, G, 13, "south", M("spruce_door"))
    for (x, z) in ((4, 9), (14, 9), (7, 13), (11, 13), (7, 5), (11, 5)): t.put(x, G + 1, z, M("glass_pane"))
    t.put(9, G - 1, 9, M("spruce_trapdoor"), {"facing": "south", "half": "top", "open": "false", "waterlogged": "false"})
    t.put(5, G, 6, M("smoker"), {"facing": "south", "lit": "false"}); t.put(6, G, 6, M("crafting_table"))
    t.put(13, G, 6, M("chiseled_bookshelf"), {"facing": "west"}); t.put(13, G, 7, M("bookshelf")); t.put(13, G + 1, 7, M("bookshelf"))
    t.put(12, G, 11, CR("millstone")); t.put(12, G + 1, 11, CR("hand_crank"), {"facing": "up", "waterlogged": "false"})
    t.put(5, G + 2, 9, CR("cuckoo_clock"), {"facing": "east"})
    t.put(6, G, 12, M("chest"), {"facing": "north", "type": "single", "waterlogged": "false"}, {"id": M("chest"), "LootTable": "reality_incursions:chests/hermitage"})
    t.put(6, G, 7, M("candle"), {"candles": "2", "lit": "false", "waterlogged": "false"})
    skull(t, 8, G, 7, 4); t.put(10, G, 7, M("cobweb")); t.put(13, G + 3, 12, M("cobweb")); t.put(5, G + 3, 6, M("cobweb"))
    # yard: dead barrel fire, fence stubs, barbed wire, a skull in a rebar cage
    t.put(2, G, 2, RR("burning_barrel"), {"lit": "false"})
    for (x, z) in ((16, 3), (2, 16), (3, 16)): t.put(x, G, z, M("spruce_fence"))
    for x in range(15, 18): t.put(x, G, 15, RR("barbed_wire"))
    t.put(17, G, 9, RR("rebar_cage")); t.put(17, G + 1, 9, M("skeleton_skull"), {"rotation": "4", "powered": "false"})
    finalize(t); return t


# ------------------------------------------------------------------ castle keep
KEEP = "castle_keep"
F = 10                                                                             # foundation depth under wall/tower/gate pieces
kwall = mix((M("stone_bricks"), .4), (M("cracked_stone_bricks"), .62), (M("mossy_stone_bricks"), .82), (M("cobblestone"), .92), (M("andesite"), 1))
kfloor = mix((M("cobblestone"), .3), (M("stone_bricks"), .6), (M("gravel"), .7), (M("coarse_dirt"), .85), (M("mossy_cobblestone"), 1))
kfound = mix((M("cobblestone"), .5), (M("stone"), .8), (M("mossy_cobblestone"), 1))


def keep_hall():
    t = P(25, 17, 21, 8501); r = t.r
    box(t, 0, 0, 0, 24, 15, 20, kwall, holes=0)
    for x in range(1, 24):
        for z in range(1, 20): t.put(x, 0, z, kfloor(r))
    for x in range(1, 24):                                                         # collapsed roof over the east half
        for z in range(1, 20):
            if (x - 16) ** 2 / 25 + (z - 10) ** 2 / 20 < 1: t.put(x, 15, z, M("air"))
    for x in (4, 20):                                                              # pillars
        for z in (5, 10, 15):
            for y in range(1, 15): t.put(x, y, z, M("chiseled_stone_bricks") if y % 4 == 0 else M("polished_andesite"))
    scatter(t, 25, M("cobblestone"), 12, 21, 1, 1, 4, 16, need_floor=True)
    for x in range(7, 15): t.put(x, 1, 10, M("dark_oak_planks"))                   # long table (broken at the rubble)
    for x in (8, 11, 14): t.put(x, 2, 10, M("candle"), {"candles": "3", "lit": "false", "waterlogged": "false"})
    for z in (4, 8, 12, 16):
        t.put(1, 7, z, M("red_wall_banner"), {"facing": "east"}); t.put(23, 7, z, M("red_wall_banner"), {"facing": "west"})
    for x in range(9, 16): stair(t, x, 1, 18, M("stone_brick_stairs"), "south")   # dais
    for x in range(9, 16): t.put(x, 1, 19, M("stone_bricks"))
    t.put(12, 2, 19, M("chiseled_stone_bricks")); chest(t, 13, 2, 19, "north", f"reality_incursions:chests/{KEEP}")
    spawner(t, 10, 1, 16, M("zombie")); spawner(t, 8, 1, 4, M("zombie"))          # under the intact (west) roof
    for (x, z) in ((2, 2), (22, 2)): flood(t, x, 14, z)                 # under the intact roof
    for x in range(2, 7): t.put(x, 1, 1, RR("weathered_wooden_crate") if x % 2 else RR("rotting_wooden_crate"))
    t.put(22, 1, 18, RR("gas_cylinders"), {"count": "3", "facing": "west"}); t.put(2, 1, 18, RR("burning_barrel"), {"lit": "false"})
    door(t, "N", 12, 5, 6); jout(t, KEEP, "N", 12, "gate")
    door(t, "W", 10, 3, 4); jout(t, KEEP, "W", 10, "walls")
    door(t, "E", 10, 3, 4); jout(t, KEEP, "E", 10, "walls")
    # crypt stair hole + rail of bars. Kept 2+ blocks in from the west wall: the crypt (9 wide, centred on the
    # connector) must stay out from under the west curtain wall's foundation or one of them is dropped (overlap).
    for x in range(5, 8):
        for z in range(14, 17): t.put(x, 0, z, M("air"))
    for x in range(5, 9): t.put(x, 1, 13, M("iron_bars"))
    for z in range(13, 18): t.put(8, 1, z, M("iron_bars"))
    t.put(6, 1, 13, M("air"))
    jig(t, 6, 0, 15, "down_south", f"reality_incursions:{KEEP}_out", f"reality_incursions:{KEEP}_down", f"reality_incursions:{KEEP}/crypt_entry")
    finalize(t); return t


def keep_wall_section(seed, spawn):
    t = P(17, 14, 9, seed); r = t.r                                               # runs along x: entry W, tower E
    for x in range(17):
        for z in range(9):
            t.put(x, 0, z, kfloor(r))
            if z in (0, 1, 7, 8):
                for y in range(1, 9): t.put(x, y, z, kwall(r))
            else:
                for y in range(1, 9): t.put(x, y, z, M("air"))
            t.put(x, 9, z, kwall(r) if z in (0, 8) else (M("spruce_planks") if r.random() < .85 else M("air")))   # wall walk, rotten in places
            t.put(x, 10, z, kwall(r) if z in (0, 8) else M("air"))
        for z in (0, 8):
            if x % 2: t.put(x, 11, z, kwall(r))
            elif x % 4 == 0: t.put(x, 11, z, RR("barbed_wire_topper"), {"arm": "false", "facing": "north" if z == 0 else "south"})
    for x in (5, 11):
        for y in (3, 6): t.put(x, y, 0, M("air")); t.put(x, y, 1, M("air")); t.put(x, y, 7, M("air")); t.put(x, y, 8, M("air"))   # arrow slits
    for y in range(1, 9): ladder(t, 1, y, 2, "south", M("ladder"))               # up to the wall walk; wall behind at z=1
    t.put(1, 9, 2, M("air"))
    door(t, "W", 4, 3, 4); jin(t, KEEP, "W", 4)
    door(t, "E", 4, 3, 4); jout(t, KEEP, "E", 4, "towers")
    for x in (4, 12): t.put(x, 9, 4, M("spruce_planks")); unlit_bulb(t, x, 8, 4)
    t.put(8, 1, 3, RR("wooden_pallet"), {"count": "2", "facing": "east", "turned": "false", "upright": "false"}); t.put(9, 1, 5, RR("rusted_drum"), {"axis": "y"})
    if spawn: spawner(t, 8, 1, 5, M("zombie"))
    finalize(t); return founded(t, F, kfound)


def keep_tower(kind, seed):
    t = P(11, 24, 11, seed); r = t.r
    inside = lambda x, z: ((x - 5) ** 2 + (z - 5) ** 2) ** .5
    for x in range(11):
        for z in range(11):
            d = inside(x, z)
            if d > 5.4: continue
            top = 21 if kind == "watch" else 11 + (x * 7 + z * 3) % 5
            for y in range(0, top + 1):
                ring = d > 4.2
                t.put(x, y, z, kwall(r) if ring or y in (0, 8, 15) else M("air"))
            if kind == "watch":
                t.put(x, 21, z, kwall(r) if d > 4.2 else M("spruce_planks"))       # roof deck
                if d > 4.2 and (x + z) % 2: t.put(x, 22, z, kwall(r))
    for y in range(1, 22 if kind == "watch" else 12):                                # ladder on the east wall (x=10 is ring)
        ladder(t, 9, y, 5, "west")
    for y in ((8, 15) if kind == "watch" else (8,)): ladder(t, 9, y, 5, "west")
    door(t, "W", 5, 3, 4); jin(t, KEEP, "W", 5)
    for y in (4, 11, 18):                                                          # arrow slits
        for (x, z) in ((5, 0), (5, 10), (0, 5)):
            if t.name(x, y, z) and not (x == 0 and y == 4): t.put(x, y, z, M("air"))
    if kind == "watch":
        t.put(3, 15, 5, BW("frozen_loam")); spawner(t, 3, 16, 5, M("stray"))
        t.put(6, 8, 3, BW("grave_loam")); skull(t, 6, 9, 3, 0)
        for y in range(22, 24): t.put(5, y, 5, RR("rusted_lattice_mast"))          # scavenger mast on the deck
        flood(t, 5, 20, 5, "down")
        chest(t, 7, 16, 3, "south", f"reality_incursions:chests/{KEEP}_armory")
    else:
        spawner(t, 5, 1, 3, M("zombie"))
        scatter(t, 20, M("cobblestone"), 1, 9, 1, 1, 1, 9, need_floor=True); scatter(t, 10, M("cobweb"), 1, 9, 1, 14, 1, 9)
        barrel(t, 6, 9, 7, f"reality_incursions:chests/{KEEP}_armory")
    finalize(t); return founded(t, F, kfound)


def keep_gate():
    t = P(15, 16, 11, 8521); r = t.r
    for x in range(15):
        for z in range(11):
            t.put(x, 0, z, kfloor(r))
            wallcol = x in (0, 4, 10, 14) or z in (0, 10)
            for y in range(1, 13): t.put(x, y, z, kwall(r) if wallcol else M("air"))
            t.put(x, 13, z, kwall(r))
            if (x + z) % 2 and (x in (0, 14) or z in (0, 10)): t.put(x, 14, z, kwall(r))
    for z in range(11):                                                            # gate passage 5 wide, 6 high
        for x in range(5, 10):
            for y in range(1, 7): t.put(x, y, z, M("air"))
    for x in range(5, 10):                                                         # portcullis half down + scavenger barricade
        for y in range(4, 7): t.put(x, y, 2, M("iron_bars"))
        t.put(x, 1, 6, RR("barbed_wire"))
    t.put(7, 1, 6, M("air"))                                                       # a gap in the wire
    for x in (5, 9): t.put(x, 1, 7, RR("weathered_wooden_crate")); t.put(x, 2, 7, RR("rotting_wooden_crate"))
    t.put(6, 1, 8, RR("rusted_steel_crate")); t.put(8, 1, 3, RR("gas_cylinders"), {"count": "2", "facing": "east"})
    for x in range(5, 10): t.put(x, 6, 5, M("spruce_planks"))                      # bridge between the guard-room floors
    door(t, "S", 7, 5, 6); jin(t, KEEP, "S", 7)
    for y in range(1, 13):                                                         # side guard rooms (towers of the gate)
        for (x0, x1) in ((1, 3), (11, 13)):
            for x in range(x0, x1 + 1):
                for z in range(1, 10): t.put(x, y, z, M("air") if y not in (6, 12) else M("spruce_planks"))
    for (x0, x1) in ((1, 3), (11, 13)):
        for y in range(1, 13): ladder(t, x0, y, 5, "east", M("ladder"))
        for y in (6, 12): t.put(x0, y, 5, M("ladder"), {"facing": "east", "waterlogged": "false"})
    for (x, z) in ((4, 7), (10, 7)):                                               # guard rooms open onto the passage (clear of the ladders)
        for y in (1, 2): t.put(x, y, z, M("air"))
    spawner(t, 12, 7, 8, M("stray")); barrel(t, 2, 1, 8, f"reality_incursions:chests/{KEEP}")
    flood(t, 7, 12, 1, "down")
    finalize(t); return founded(t, F, kfound)


def crypt_piece(kind, seed):
    sz = 15 if kind == "tomb" else 13
    t = P(9, 7, sz, seed); r = t.r
    brick = mix((M("deepslate_bricks"), .45), (M("cracked_deepslate_bricks"), .7), (M("deepslate_tiles"), .85), (M("cobbled_deepslate"), 1))
    box(t, 0, 0, 0, 8, 6, sz - 1, brick, holes=0)
    if kind == "entry":                                                            # stairwell from the hall floor
        for x in range(3, 6): t.put(x, 6, 1, M("air"))
        jig(t, 4, 6, 1, "up_south", f"reality_incursions:{KEEP}_down")
        for i in range(5):
            for x in range(3, 6):
                stair(t, x, 5 - i, 1 + i, M("deepslate_brick_stairs"), "north")
                for y in range(6 - i, 6): t.put(x, y, 1 + i, M("air"))
        door(t, "S", 4); jout(t, KEEP, "S", 4, "crypt")
    else:
        door(t, "N", 4); jin(t, KEEP, "N", 4)
    if kind == "hall":
        for z in range(2, sz - 1, 3):
            for x, rot in ((1, 4), (7, 12)):
                t.put(x, 2, z, M("air")); t.put(x, 1, z, M("bone_block"), {"axis": "y"}); skull(t, x, 2, z, rot)
        door(t, "S", 4); jout(t, KEEP, "S", 4, "crypt")
        spawner(t, 4, 1, sz // 2, M("zombie") if seed % 2 else M("stray"))
    if kind == "tomb":
        for z in (4, 8, 11):
            for x in (2, 6):
                t.put(x, 1, z, M("polished_deepslate")); t.put(x, 2, z, M("deepslate_brick_slab"), {"type": "bottom", "waterlogged": "false"})
        t.put(4, 0, 6, BW("frozen_loam")); spawner(t, 4, 1, 6, M("stray"))
        t.put(4, 0, 10, BW("grave_loam")); spawner(t, 4, 1, 10, M("zombie"))
        chest(t, 4, 1, 13, "north", f"reality_incursions:chests/{KEEP}_crypt")
        for x in (1, 7): candle(t, x, 1, 13, "white")
    scatter(t, 8, M("cobweb"), 1, 7, 1, 5, 2, sz - 2)
    finalize(t); return t


def crypt_cap():
    t = P(9, 7, 3, 8549); box(t, 0, 0, 0, 8, 6, 2, mix((M("cobbled_deepslate"), .6), (M("gravel"), 1)), holes=0)
    door(t, "N", 4); jin(t, KEEP, "N", 4)
    for x in range(1, 8):
        for y in range(1, 6): t.put(x, y, 1, M("gravel") if y < 4 else M("cobbled_deepslate"))
    return t


# ------------------------------------------------------------------ loot
def it(n, wt, lo=1, hi=1):
    e = {"type": "minecraft:item", "name": n, "weight": wt}
    if hi > 1: e["functions"] = [{"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": lo, "max": hi}}]
    return e
ENCH = {"type": "minecraft:item", "name": M("book"), "weight": 3, "functions": [{"function": "minecraft:enchant_randomly"}]}
EMPTY = lambda wt: {"type": "minecraft:empty", "weight": wt}


def table(name, rolls, entries, bonus=None):
    pools = [{"rolls": {"type": "minecraft:uniform", "min": rolls[0], "max": rolls[1]}, "entries": entries}]
    if bonus: pools.append({"rolls": 1, "entries": bonus})
    w(RI / f"loot_table/chests/{name}.json", {"type": "minecraft:chest", "pools": pools})


def loot():
    table(LAB, (4, 8), [it(M("paper"), 8, 3, 9), it(M("redstone"), 6, 2, 8), it(CR("brass_ingot"), 5, 1, 4), it(CR("electron_tube"), 4, 1, 3),
          it(CR("andesite_alloy"), 5, 2, 8), it(M("glass_bottle"), 4, 1, 4), it(M("glowstone_dust"), 4, 2, 6), it(TT("salis_mundus"), 3, 1, 4),
          it(M("experience_bottle"), 3, 1, 4), it(CR("precision_mechanism"), 1), ENCH],
          [it(M("diamond"), 2), it(M("golden_apple"), 1), EMPTY(5)])
    table(f"{LAB}_director", (5, 9), [it(M("paper"), 6, 3, 9), it(M("book"), 5, 1, 3), it(M("writable_book"), 3), it(CR("precision_mechanism"), 4, 1, 2),
          it(CR("brass_ingot"), 5, 2, 6), it(M("gold_ingot"), 4, 2, 5), it(M("emerald"), 4, 1, 4), it(M("experience_bottle"), 4, 2, 6),
          it(TT("salis_mundus"), 3, 2, 6), it(M("ender_pearl"), 2, 1, 2), ENCH],
          [it(M("diamond"), 3, 1, 3), it(M("enchanted_golden_apple"), 1), it(M("music_disc_otherside"), 1), EMPTY(3)])
    table(PS, (4, 8), [it(CR("copper_sheet"), 6, 2, 6), it(M("copper_ingot"), 6, 2, 8), it(CR("fluid_pipe"), 5, 2, 8), it(CR("andesite_alloy"), 5, 2, 8),
          it(M("bucket"), 3), it(M("prismarine_shard"), 4, 1, 5), it(M("nautilus_shell"), 1), it(M("iron_ingot"), 5, 1, 4), it(M("experience_bottle"), 2, 1, 3)],
          [it(M("trident"), 1), it(M("heart_of_the_sea"), 1), EMPTY(8)])
    table(f"{PS}_control", (5, 9), [it(CR("precision_mechanism"), 3, 1, 2), it(CR("electron_tube"), 5, 1, 4), it(CR("brass_ingot"), 5, 2, 6),
          it(M("redstone"), 6, 2, 8), it(M("copper_ingot"), 5, 3, 9), it(M("paper"), 4, 2, 6), it(M("experience_bottle"), 3, 2, 5),
          it(M("gold_ingot"), 3, 1, 4), ENCH], [it(M("diamond"), 2, 1, 2), it(M("trident"), 1), EMPTY(5)])
    table("hermitage", (4, 7), [it(M("bread"), 6, 1, 4), it(M("potato"), 6, 2, 6), it(M("carrot"), 5, 2, 6), it(M("candle"), 4, 1, 3),
          it(M("paper"), 4, 1, 5), it(M("book"), 3, 1, 2), it(M("bone"), 5, 2, 6), it(M("arrow"), 4, 4, 12), it(M("bow"), 2),
          it(M("emerald"), 2, 1, 3), it(CR("andesite_alloy"), 3, 1, 4)], [it(M("name_tag"), 2), it(M("golden_apple"), 1), EMPTY(5)])
    table("hermitage_ossuary", (4, 8), [it(M("bone"), 10, 3, 9), it(M("arrow"), 7, 4, 16), it(M("bow"), 3), it(M("iron_ingot"), 4, 1, 4),
          it(M("gold_ingot"), 3, 1, 3), it(M("tipped_arrow"), 2, 1, 4), it(M("experience_bottle"), 3, 1, 3), ENCH],
          [it(M("diamond"), 2), it(M("skeleton_skull"), 2), EMPTY(5)])
    table(KEEP, (4, 8), [it(M("bread"), 5, 1, 4), it(M("iron_ingot"), 6, 2, 6), it(M("gold_ingot"), 4, 1, 4), it(M("leather"), 4, 2, 6),
          it(M("arrow"), 5, 4, 12), it(M("torch"), 4, 4, 12), it(M("iron_nugget"), 4, 4, 12),
          it(M("emerald"), 3, 1, 4), ENCH], [it(M("diamond"), 2), it(M("golden_apple"), 1), EMPTY(5)])
    table(f"{KEEP}_armory", (4, 8), [it(M("iron_sword"), 3), it(M("iron_helmet"), 2), it(M("iron_chestplate"), 2), it(M("iron_leggings"), 2),
          it(M("iron_boots"), 2), it(M("shield"), 3), it(M("crossbow"), 2), it(M("arrow"), 6, 6, 18), it(M("iron_ingot"), 5, 2, 6), ENCH],
          [it(M("diamond_sword"), 1), it(M("diamond"), 2), EMPTY(6)])
    table(f"{KEEP}_crypt", (5, 9), [it(M("bone"), 8, 3, 9), it(M("gold_ingot"), 6, 2, 6), it(M("gold_nugget"), 6, 4, 12), it(M("emerald"), 4, 1, 4),
          it(M("rotten_flesh"), 6, 2, 6), it(M("experience_bottle"), 4, 2, 5), it(M("golden_helmet"), 2), it(M("golden_sword"), 2), ENCH],
          [it(M("diamond"), 3, 1, 3), it(M("enchanted_golden_apple"), 1), it(M("totem_of_undying"), 1), EMPTY(4)])


# ------------------------------------------------------------------ assembly
def structure(name, pool, size, heights=None, surface=False, biomes="#minecraft:is_overworld", dist=80):
    s = {"type": "minecraft:jigsaw", "biomes": biomes, "step": "surface_structures" if surface else "underground_structures",
         "start_pool": pool, "size": size, "max_distance_from_center": dist, "use_expansion_hack": False, "spawn_overrides": {},
         "liquid_settings": "ignore_waterlogging"}
    if surface:
        s.update({"terrain_adaptation": "beard_box", "start_height": {"absolute": heights}, "project_start_to_heightmap": "WORLD_SURFACE_WG"})
    else:
        s.update({"terrain_adaptation": "none", "start_height": {"type": "minecraft:uniform", "min_inclusive": {"absolute": heights[0]},
                                                                   "max_inclusive": {"absolute": heights[1]}}})
    w(RI / f"worldgen/structure/{name}.json", s)


WALLS = {}


def write(site, pieces, pools):
    d = RI / "structure" / site; d.mkdir(parents=True, exist_ok=True)
    for n, t in pieces.items():
        seal(t, WALLS[site])
        (d / f"{n}.nbt").write_bytes(t.bytes())
    for p, (els, fb) in pools.items():
        w(RI / f"worldgen/template_pool/{site}/{p}.json", {"fallback": f"reality_incursions:{site}/{fb}" if fb else "minecraft:empty", "elements": elems(els, site)})


def main():
    WALLS.update({LAB: lab_wall, PS: ps_wall, "hermitage": mix((M("stone"), 1),), KEEP: kwall})
    lab = {"lobby": lab_lobby(), "hall_s": lab_hall("s", 8202), "hall_t": lab_hall("t", 8203), "hall_x": lab_hall("x", 8204),
           "containment": lab_containment(), "server_room": lab_server_room(), "flux_wing": lab_flux_wing(),
           "director": lab_director(), "generator": lab_generator(), "infirmary": lab_infirmary(), "cap": lab_cap()}
    for t in lab.values(): finalize(t)
    write(LAB, lab, {"start": ([("lobby", 1)], None), "halls": ([("hall_s", 3), ("hall_t", 3), ("hall_x", 1)], "caps"),
                     "rooms": ([("hall_s", 2), ("hall_t", 1), ("containment", 3), ("server_room", 2), ("flux_wing", 2), ("director", 2),
                                ("generator", 2), ("infirmary", 2), ("cap", 1)], "caps"), "caps": ([("cap", 1)], None)})
    structure(LAB, f"reality_incursions:{LAB}/start", 6, (-30, 5))
    ps = {"turbine_hall": ps_turbine(), "tunnel": ps_tunnel("s", 8302), "tunnel_t": ps_tunnel("t", 8303), "valves": ps_valves(),
          "sump": ps_sump(), "maintenance": ps_maintenance(), "control": ps_control(), "cap": ps_cap()}
    for t in ps.values(): finalize(t)
    write(PS, ps, {"start": ([("turbine_hall", 1)], None), "tunnels": ([("tunnel", 3), ("tunnel_t", 2)], "caps"),
                   "rooms": ([("tunnel", 1), ("valves", 3), ("sump", 2), ("maintenance", 2), ("control", 3), ("cap", 1)], "caps"),
                   "caps": ([("cap", 1)], None)})
    structure(PS, f"reality_incursions:{PS}/start", 5, (-20, 15))
    write("hermitage", {"cottage": hermitage()}, {"start": ([("cottage", 1)], None)})
    structure("hermitage", "reality_incursions:hermitage/start", 1, -12, surface=True, biomes="#reality_incursions:has_structure/hermitage", dist=24)
    keep = {"hall": keep_hall(), "wall_a": keep_wall_section(8511, True), "wall_b": keep_wall_section(8512, False), "tower_watch": keep_tower("watch", 8531),
            "tower_ruin": keep_tower("ruin", 8532), "gate": keep_gate(), "crypt_entry": crypt_piece("entry", 8541),
            "crypt_hall": crypt_piece("hall", 8542), "crypt_hall_b": crypt_piece("hall", 8543), "crypt_tomb": crypt_piece("tomb", 8544), "crypt_cap": crypt_cap()}
    write(KEEP, keep, {"start": ([("hall", 1)], None), "walls": ([("wall_a", 1), ("wall_b", 1)], None),
                       "towers": ([("tower_watch", 1), ("tower_ruin", 1)], None), "gate": ([("gate", 1)], None),
                       "crypt_entry": ([("crypt_entry", 1)], None), "crypt": ([("crypt_hall", 2), ("crypt_hall_b", 2), ("crypt_tomb", 3)], "crypt_caps"),
                       "crypt_caps": ([("crypt_cap", 1)], None)})
    structure(KEEP, f"reality_incursions:{KEEP}/start", 5, -3, surface=True, biomes="#reality_incursions:has_structure/castle_keep", dist=80)
    w(RI / "tags/worldgen/biome/has_structure/hermitage.json", {"replace": False, "values": [
        "#minecraft:is_forest", "#minecraft:is_taiga", {"id": "minecraft:meadow", "required": False}, {"id": "minecraft:snowy_plains", "required": False},
        {"id": "minecraft:windswept_hills", "required": False}, {"id": "minecraft:windswept_forest", "required": False}]})
    w(RI / "tags/worldgen/biome/has_structure/castle_keep.json", {"replace": False, "values": [
        {"id": "minecraft:plains", "required": False}, {"id": "minecraft:sunflower_plains", "required": False}, {"id": "minecraft:meadow", "required": False},
        {"id": "minecraft:snowy_plains", "required": False}, "#minecraft:is_savanna", "#minecraft:is_forest", "#minecraft:is_taiga",
        {"id": "minecraft:windswept_hills", "required": False}]})
    sets = {"research_labs": (LAB, 40, 14, 812004417), "pump_stations": (PS, 40, 14, 813118803),
            "hermitages": ("hermitage", 30, 10, 814220517), "castle_keeps": (KEEP, 56, 20, 815330129)}
    for sname, (st, sp, sep, salt) in sets.items():
        pl = {"type": "minecraft:random_spread", "salt": salt, "spacing": sp, "separation": sep}
        if st in ("hermitage", KEEP): pl["exclusion_zone"] = {"other_set": "dying_world:settlements", "chunk_count": 8}   # surface: keep clear of settlements
        w(RI / f"worldgen/structure_set/{sname}.json", {"structures": [{"structure": f"reality_incursions:{st}", "weight": 1}], "placement": pl})
    loot()
    n = sum(len(x) for x in (lab, ps, keep)) + 1
    print(f"I-81: research_lab, pump_station, hermitage, castle_keep - {n} templates")


if __name__ == "__main__":
    main()
