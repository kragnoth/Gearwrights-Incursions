#!/usr/bin/env python3
"""check_templates.py - lint structure templates for the weirdness earlier passes shipped (run with -I).

usage: python3 -I worldgen/tools/check_templates.py [--summary] <nbt dir or file>...   (default: reality_incursions/structure)
Rules (rule names in [brackets] in the output):
  [ids] [props]   block id has a blockstate; property names/values exist (builtin-model blocks are skipped)
  [leak]          water/lava source next to air, a structure-void gap or the template edge (sideways or below): it
                  flows on the first block update; also into cobweb/carpet/torch-type blocks a flow would wash away
  [float]         block that needs a floor has none (candles, skulls, crates, drums, cylinders, toolboxes, jars...),
                  railings not on a floor or level with a catwalk, or anything standing on a 2px catwalk plate
  [hang]          ceiling-hung block with nothing above it; hanging lights lower than floor + 3
  [wall]          ladder / wall banner / R&R sign / valve handle / crank / floodlight missing its mount
  [kinetic]       Create: shaft ends into air; large cog / water wheel with a solid block in its swept plane or no
                  shaft; water wheel with no water in reach; water wheels side by side (in-line runs are fine); steam engine not on a fluid
                  tank (it breaks off); fluid valve whose pipe axis doesn't meet pipes; pump with no pipe either end
  [pipe]          fluid pipe / R&R pipe side open into air, void, water or a non-fluid block
  [chest]         chest with a solid block on top (won't open)
  [light]         real light within 8 blocks of a spawner using vanilla spawn rules
  [jigsaw]        horizontal connector not on its boundary face; solid block above it (no doorway); pool missing
  [crystal]       Thaumaturge crystal with no solid neighbour
Exit status 1 if anything is reported.
"""
import glob, json, os, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nbtrw

W = Path(__file__).resolve().parents[1]
REF = W / "reference/workbench/extracted_by_origin"
EXTRA = [Path("/home/claude/kragnoth/blightworks/src/main/resources/assets")]
DP = W / "datapack/data"
D6 = {"north": (0, 0, -1), "south": (0, 0, 1), "west": (-1, 0, 0), "east": (1, 0, 0), "up": (0, 1, 0), "down": (0, -1, 0)}
OPP = {"north": "south", "south": "north", "east": "west", "west": "east", "up": "down", "down": "up"}
AX = {"x": ("east", "west"), "y": ("up", "down"), "z": ("south", "north")}
FAX = {"east": "x", "west": "x", "north": "z", "south": "z", "up": "y", "down": "y"}
LIGHT = {"lantern", "soul_lantern", "torch", "wall_torch", "soul_torch", "glowstone", "sea_lantern", "shroomlight", "lava",
         "magma_block", "jack_o_lantern", "end_rod", "campfire", "soul_campfire", "redstone_lamp", "fire", "beacon", "conduit",
         "crying_obsidian", "glow_lichen", "ochre_froglight", "verdant_froglight", "pearlescent_froglight", "candle"}
RENAMED = {"minecraft:grass"}                                                     # -> short_grass in 1.20.3 (datafixed)
LIGHTLESS = {"minecraft:magma_cube", "minecraft:blaze"}                         # spawn rules ignore light
NOT_SOLID = ("air", "water", "lava", "cobweb", "ladder", "torch", "lantern", "candle", "carpet", "pane", "bars", "rail", "button",
             "lever", "chain", "sign", "banner", "skull", "head", "flower", "sapling", "fence", "wall", "door", "trapdoor", "pipe",
             "scaffolding", "crystal", "spawner", "bulb", "lamp", "nixie", "clipboard", "toolbox", "puddle",
             "barbed_wire", "jigsaw", "catwalk", "railing", "guardrail", "grass", "fern", "vine", "bush", "roots",
             "shaft", "cogwheel", "water_wheel", "sail", "hook", "floodlight", "batten", "rope", "cylinders", "pallet",
             "display_board", "clock", "tube", "handle", "crank", "engine", "jar", "alembic", "stand", "lectern", "anvil",
             "grindstone", "sack", "pile", "urn", "campfire", "pot", "snow", "mushroom", "bed", "pedestal", "dead_bush")
THIN = ("catwalk", "rebar_floor")                                                 # 2px floor plates
NEEDS_FLOOR = ("candle", "skull", "head", "toolbox", "cylinders", "rusted_drum", "crate", "pallet", "barbed_wire", "jar_", "alembic",
               "crucible", "brewing_stand", "cauldron", "lectern", "anvil", "grindstone", "composter", "sack", "book_pile", "urn",
               "flower_pot", "potted_", "carpet", "rail", "pressure_plate", "item_vault", "millstone", "hand_crank",
               "railing", "guardrail", "nixie_tube", "clipboard", "fluid_tank", "burning_barrel", "rebar_cage",
               "tar_leaking_drum", "smoker", "crafting_table")
FLUID_LEAK_PRONE = ("cobweb", "carpet", "torch", "rail", "pressure_plate", "flower", "sapling", "short_grass", "fern", "snow")
PIPEY = ("pipe", "fluid_tank", "mechanical_pump", "fluid_valve", "basin", "tank", "drum", "spout", "hose", "pump",
         "item_drain", "valve", "steam_engine", "boiler", "cistern", "casing", "concrete", "plating", "brick", "stone")


def blockstates():
    out = {}
    for root in [REF] + EXTRA:
        for f in glob.glob(str(root / "**/blockstates/*.json"), recursive=True):
            p = Path(f); out.setdefault(f"{p.parent.parent.name}:{p.stem}", p)
    return out


def props_of(path):
    d = json.loads(path.read_text()); out = {}
    if "variants" in d:
        for k in d["variants"]:
            for kv in filter(None, k.split(",")):
                a, b = kv.split("="); out.setdefault(a, set()).add(b)
    else:
        def walk(c):
            if isinstance(c, dict):
                for a, b in c.items():
                    if a in ("OR", "AND"): [walk(x) for x in b]
                    else: out.setdefault(a, set()).update(str(b).lower().split("|"))
        for part in d.get("multipart", []): walk(part.get("when", {}))
    return out


def short(n): return n.split(":")[-1] if n else ""
def solid(n): return bool(n) and n not in ("VOID", "EDGE") and not any(k in short(n) for k in NOT_SOLID)
def has(n, keys): s = short(n); return any(k in s for k in keys)
FLOOR_EXACT = {"chest", "trapped_chest", "barrel", "cauldron", "skeleton_skull", "wither_skeleton_skull", "zombie_head"}
def opened(n): return n in ("minecraft:air", "minecraft:cave_air", "VOID", "EDGE")


def check(f, BS, cache):
    _, r = nbtrw.read(open(f, "rb").read())
    pal = r["palette"][1][1]; size = r["size"][1][1]; dv = r.get("DataVersion", (3, 9999))[1]
    at, iss = {}, []
    for b in r["blocks"][1][1]:
        st = pal[b["state"][1]]
        props = {k: v[1] for k, v in st["Properties"][1].items()} if "Properties" in st else {}
        at[tuple(b["pos"][1][1])] = (st["Name"][1], props, b.get("nbt", (10, {}))[1])

    def nm(x, y, z):
        if not (0 <= x < size[0] and 0 <= y < size[1] and 0 <= z < size[2]): return "EDGE"
        return at.get((x, y, z), ("VOID",))[0]

    def step(p, d, k=1): dx, dy, dz = D6[d]; return (p[0] + dx * k, p[1] + dy * k, p[2] + dz * k)
    def add(rule, p, msg): iss.append(f"[{rule}] {p[0]},{p[1]},{p[2]} {msg}")

    for name, pj in {(v[0], json.dumps(v[1], sort_keys=True)) for v in at.values()}:
        props = json.loads(pj)
        if name in RENAMED and dv < 3698: continue
        if name not in BS: iss.append(f"[ids] {name} has no blockstate"); continue
        if name not in cache: cache[name] = props_of(BS[name])
        known = cache[name]
        if not known: continue
        for k, v in props.items():
            if k in ("waterlogged", "powered", "has_book", "distance", "signal_fire", "charge", "persistent", "power", "shrieking", "can_summon", "sculk_sensor_phase", "level") or \
               k not in known and k in ("facing", "half", "type", "rotation", "axis"): continue
            if k not in known: iss.append(f"[props] {name} has no '{k}'")
            elif v not in known[k] and not (v == "none" and {"low", "tall"} & known[k]) and not (v in ("true", "false") and {"true", "false"} & known[k]):
                iss.append(f"[props] {name} {k}={v} not in {sorted(known[k])}")

    for p, (n, P, nbt) in at.items():
        s = short(n); x, y, z = p
        below, above = nm(*step(p, "down")), nm(*step(p, "up"))
        # fluids
        if n in ("minecraft:water", "minecraft:lava") and P.get("level", "0") == "0":
            for d in ("north", "south", "east", "west", "down"):
                q = nm(*step(p, d))
                if q == "EDGE" and d == "down": continue                          # sits on the ground below the template
                if opened(q) or has(q, FLUID_LEAK_PRONE):
                    add("leak", p, f"{s} flows {d} into {short(q) or q}"); break
        # floor support
        hanging = P.get("hanging") == "true" or P.get("face") in ("ceiling", "wall") or P.get("double_face") in ("ceiling", "wall", "wall_reversed")
        if (has(n, NEEDS_FLOOR) or s in FLOOR_EXACT) and not hanging and "wall_" not in s and not s.endswith("wall_banner") and y > 0:
            if s in ("rusted_railing", "rusted_guardrail"):
                fac = P.get("facing", "north")
                if not (solid(below) or has(below, THIN) or has(nm(*step(p, fac)), THIN) or has(nm(*step(p, OPP[fac])), THIN)):
                    add("float", p, f"{s} ({fac}) not on a floor nor level with a catwalk")
                elif has(below, THIN): add("float", p, f"{s} on top of a {short(below)} plate (14px gap) - put it level with the catwalk")
            elif below in ("minecraft:air", "minecraft:cave_air", "minecraft:water", "minecraft:cobweb") or has(below, THIN):
                add("float", p, f"{s} has {short(below)} under it")
        elif y > 0 and has(below, THIN) and not opened(n) and n not in ("minecraft:water", "minecraft:jigsaw") and not has(n, THIN):
            add("float", p, f"{s} stands on a {short(below)} plate (floats)")
        # hanging
        if (s in ("lantern", "soul_lantern", "gloom_lantern") and P.get("hanging") == "true") or s in ("hanging_bulb", "crane_hook") \
           or (s == "caged_lamp" and P.get("facing") == "down"):
            if not (solid(above) or has(above, ("chain", "rope", "pulley", "girder", "beam", "purlin", "truss", "fence", "wall", "bars"))):
                add("hang", p, f"{s} hangs from {short(above) or above}")
            fy = next((yy for yy in range(y - 1, -1, -1) if solid(nm(x, yy, z)) or has(nm(x, yy, z), THIN)), None)
            if s != "crane_hook" and not (s == "caged_lamp" and P.get("facing") != "down") and fy is not None and y - fy < 3: add("hang", p, f"{s} at floor + {y - fy} (>= 3)")
        if s == "chain" and P.get("axis") == "y" and opened(above) and opened(below): add("hang", p, "chain touching nothing")
        # wall mounts: facing = out from the support
        fac = P.get("facing")
        if fac in D6:
            back = nm(*step(p, OPP[fac]))
            if "ladder" in s or s.endswith("wall_banner") or s.endswith("wall_sign"):
                if not solid(back): add("wall", p, f"{s} facing {fac} has {short(back) or back} behind it")
            if s.startswith("sign_") and back in ("minecraft:air", "VOID"): add("wall", p, f"{s} facing {fac} has nothing behind it")   # R&R plates hang on fences/bars fine
            if "valve_handle" in s and not has(back, ("valve", "shaft", "pipe", "pump")) and not solid(back):
                add("wall", p, f"{s} facing {fac} on {short(back) or back}")
            if s == "hand_crank" and not (solid(back) or has(back, ("shaft", "cog", "millstone", "gearbox", "press", "fan"))):
                add("wall", p, f"hand_crank facing {fac} on {short(back) or back}")
            if s == "sodium_floodlight" and opened(back): add("wall", p, f"{s} facing {fac} mounted on {short(back) or back}")
        if s == "steam_engine":
            face, f2 = P.get("face"), P.get("facing", "north")
            mount = "down" if face == "floor" else "up" if face == "ceiling" else OPP[f2]
            if "fluid_tank" not in nm(*step(p, mount)): add("kinetic", p, f"steam_engine mounted on {short(nm(*step(p, mount)))} (needs a fluid tank; it breaks off)")
        # kinetics
        if s == "shaft" or s.endswith("_encased_shaft"):
            a = P.get("axis", "y")
            for d in AX[a]:
                q = nm(*step(p, d))
                if q in ("minecraft:air", "minecraft:water", "VOID"): add("kinetic", p, f"{s} ({a}) ends in {short(q) or q} to the {d}")
        if s in ("large_cogwheel", "water_wheel"):
            a = P.get("axis") or FAX[P.get("facing", "east")]
            plane = [d for d in D6 if d not in AX[a]]
            ring = {step(p, d1) for d1 in plane} | {step(step(p, d1), d2) for d1 in plane for d2 in plane if FAX[d1] != FAX[d2]}
            blocked = [q for q in ring if solid(nm(*q))]                         # only the large cog is 3x3; a water wheel is 1 block
            if blocked and s == "large_cogwheel": add("kinetic", p, f"{s} sweeps through {len(blocked)} solid block(s), e.g. {short(nm(*blocked[0]))} at {blocked[0]}")
            if not any(has(nm(*step(p, d)), ("shaft", "gearbox", "encased", "cogwheel", "water_wheel", "_log", "_wood")) for d in AX[a]) \
               and not (a == "y" and solid(below)):                                  # a spare cog lying flat on a floor is fine
                add("kinetic", p, f"{s} has nothing on its axis ({a})")
            if s == "water_wheel":
                if not any(nm(*q) == "minecraft:water" for q in ring): add("kinetic", p, "water_wheel with no water in its plane (never turns)")
                # WaterWheelBlock.canSurvive: a neighbouring wheel is fine only in line along the shared axis (runs of wheels on
                # one axis are normal); a wheel beside it in its plane, or on another axis, breaks it
                for d in D6:
                    q = at.get(step(p, d))
                    if q and short(q[0]) == "water_wheel" and (FAX[q[1].get("facing", "east")] != a or FAX[d] != a):
                        add("kinetic", p, f"water_wheel has a wheel beside it to the {d} (only in-line runs on the same axis survive)")
        if s == "fluid_valve":
            f2 = P.get("facing", "up"); others = [a for a in ("x", "y", "z") if a != FAX[f2]]
            pax = others[0] if P.get("axis_along_first") == "true" else others[1]
            ends = [nm(*step(p, d)) for d in AX[pax]]
            if not all(has(e, ("pipe", "tank", "pump", "valve")) for e in ends): add("kinetic", p, f"fluid_valve pipe axis {pax} meets {[short(e) for e in ends]} (handle side {f2})")
        if s == "mechanical_pump":
            f2 = P.get("facing", "up"); ends = [nm(*step(p, f2)), nm(*step(p, OPP[f2]))]
            if not any(has(e, ("pipe", "tank", "valve")) for e in ends): add("kinetic", p, f"mechanical_pump ({f2}) has no pipe on either end")
        # pipes
        if s in ("fluid_pipe", "rusted_pipe", "rusted_pipe_valve"):
            for d in D6:
                if P.get(d) == "true":
                    q = nm(*step(p, d))
                    if opened(q) or q in ("minecraft:water", "minecraft:cobweb") or not (has(q, PIPEY) or solid(q)):
                        add("pipe", p, f"{s} open to the {d} into {short(q) or q}")
        if s in ("chest", "trapped_chest") and solid(above) and "slab" not in short(above) and "stairs" not in short(above):
            add("chest", p, f"chest under {short(above)} (won't open)")
        if s.startswith("crystal_") and n.startswith("thaumaturge:") and not any(solid(nm(*step(p, d))) for d in D6):
            add("crystal", p, f"{s} touching nothing")
        if n == "minecraft:spawner":
            sd = nbt.get("SpawnData", (10, {}))[1]; mob = sd.get("entity", (10, {}))[1].get("id", (8, ""))[1]
            if not ("custom_spawn_rules" in sd or mob in LIGHTLESS):
                for q, (m, mp, _) in at.items():
                    ms = short(m)
                    lit = ms in LIGHT and mp.get("lit", "true") == "true" or (mp.get("lit") == "true" and m.split(":")[0] != "blightworks")
                    if lit and sum(abs(a - b) for a, b in zip(q, p)) <= 8: add("light", p, f"spawner sees {m} lit at {q}"); break
        if n == "minecraft:jigsaw":
            o = P.get("orientation", ""); face = o.split("_")[0]
            if face in ("north", "south", "east", "west"):
                edge = {"north": z == 0, "south": z == size[2] - 1, "west": x == 0, "east": x == size[0] - 1}[face]
                if not edge and solid(nm(*step(p, face))): add("jigsaw", p, f"faces {face} into {short(nm(*step(p, face)))}")
                fin = nbt.get("final_state", (8, "minecraft:air"))[1]
                if "air" in fin and solid(above): add("jigsaw", p, f"no doorway: {short(above)} above the connector")
            pool = nbt.get("pool", (8, "minecraft:empty"))[1]
            if pool != "minecraft:empty":
                ns, path = pool.split(":")
                if not (DP / ns / "worldgen/template_pool" / f"{path}.json").exists(): add("jigsaw", p, f"pool {pool} missing")
    return iss


# deliberate: find_guild is cogwork set into basalt; the desert watermill's flume pours flowing water onto its wheel
EXEMPT = {"reality_incursions/structure/minehead/find_guild.nbt": ("[kinetic]",),
          "gearwrights/structure/village/desert/watermill.nbt": ("[leak]", "[kinetic]"),
          "gearwrights/structure/village/desert/watermill_abandoned.nbt": ("[leak]", "[kinetic]")}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]; summary = "--summary" in sys.argv
    args = args or [str(DP / "reality_incursions/structure")]
    files = []
    for a in args: files += [a] if a.endswith(".nbt") else sorted(glob.glob(f"{a}/**/*.nbt", recursive=True))
    BS, cache, bad, tally = blockstates(), {}, 0, Counter()
    for f in files:
        rel = os.path.relpath(f, DP)
        iss = sorted(i for i in set(check(f, BS, cache)) if not i.startswith(EXEMPT.get(rel, ("~",))))
        if iss:
            bad += 1
            for i in iss: tally[i.split("]")[0] + "]"] += 1
            if summary:
                print(f"{len(iss):5d}  {os.path.relpath(f, DP)}  " + " ".join(f"{k}{v}" for k, v in Counter(i.split(']')[0] + ']' for i in iss).most_common()))
            else:
                print(os.path.relpath(f, DP)); [print("   ", i) for i in iss[:30]]
                if len(iss) > 30: print(f"    ... {len(iss) - 30} more")
    print(f"{len(files)} templates, {bad} with issues  " + " ".join(f"{k}{v}" for k, v in tally.most_common()))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
