#!/usr/bin/env python3
"""gen_i44.py - Incursions pass I-44: Hollow-era leftovers made living + internal ids renamed.
Run LAST of the generators (after gen_i43), before `build.py data`. Safe to re-run only on a fresh regen (it renames).

Kragnoth (2026-12-01): zombies stay (still a feature); rusty stations as is.
1. industrial mineshaft = an active mining community: flooded_* / tarred_* tunnels out of the pool (files deleted), tar
   drums -> plain drums, every lamp lit (no flicker), cobwebs out, rotting crates/broken windows replaced; miners in the
   head, hubs, workshops and offices. Spawner rooms stay but are half walled off: bars + boards across the room with a
   pried gap, a KEEP OUT sign, a lever left ON with redstone run through the gap to the spawner, glass casing half
   removed (somebody experimented and woke it). The spawner side stays dark so it still works.
2. lighthouse: a keeper (fisherman), stonework mostly repaired.
3. nether foundry = Guild research foundry: cracked bricks mostly repaired, staffed (armorer, toolsmith, weaponsmith in
   the hall, mason in the barracks, cleric at the wart terrace) + a golem; natural hostile spawns off like the Nether
   station. The kiln's blaze spawner stays (a contained specimen; Create's blaze source). Wither skeletons now have no
   spawn until the fortress replacement (next pass).
4. concrete pads -> scouting sites (active, small): fresh concrete, no cobwebs/moss, a scout (cartographer), a lit
   campfire, lantern posts, survey stakes, a cartography table.
5. derelict conservatory -> conservatory: decay processor off, a gardener (farmer).
6. fortified holds: keeps and barricades repaired (moss/cracks mostly out), floodlights lit.
7. internal ids renamed (structures, sets, tags, pools, templates; NOT loot tables - LootJS scripts use those):
   dying_world abandoned_cabin -> frontier_cabin, abandoned_smithy -> frontier_smithy, plague_house -> scholar_house,
   scavenger_stronghold -> fortified_hold, concrete_pad -> scouting_site;
   reality_incursions derelict_conservatory/ies -> conservatory/ies (derelict_decay processor deleted).
"""
import json, random, re, shutil, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nbtrw
import gen_i14 as I14
from gen_pass4_2a import w, OUT

DP = OUT.parent
DW, RI = DP / "dying_world", DP / "reality_incursions"
ST = DW / "structure"
M = lambda n: "minecraft:" + n
RR = lambda n: "rustandrebar:" + n
NS, NI, NB, NL = (lambda v: (8, v)), (lambda v: (3, v)), (lambda v: (1, v)), (lambda t, v: (9, (t, v)))


def edit(path, fn):
    s = nbtrw.Struct(path.read_bytes()); fn(s); path.write_bytes(s.bytes())

def swap(s, table, r, keep=0.0):
    """replace names by table (name -> new name or (new, props_update)); keep = fraction left as is"""
    for p, (n, props, nbt) in list(s.b.items()):
        if n in table and r.random() >= keep:
            new = table[n]
            if isinstance(new, tuple): s.b[p] = (new[0], dict(props, **new[1]), nbt)
            else: s.b[p] = (new, props if new not in (M("air"), M("cobblestone"), M("nether_bricks")) else {}, nbt)

def relight(s):
    for p, (n, props, nbt) in list(s.b.items()):
        if n in (RR("caged_lamp"), RR("hanging_bulb"), RR("sodium_floodlight"), RR("fluorescent_batten")) and "lit" in props:
            q = dict(props, lit="true")
            if "flickering" in q: q["flickering"] = "false"
            if "dark" in q: q["dark"] = "false"
            s.b[p] = (n, q, nbt)

def villager(s, p, prof, vtype="plains"):
    I14.villager(s, p, prof, f"minecraft:{vtype}")

def floor_cells(s):
    """fallback when a template leaves its air unset: solid cell with nothing set above it for 2 blocks"""
    sx, sy, sz = s.size
    return sorted((x, y + 1, z) for (x, y, z), (n, _, _) in s.b.items() if y + 2 < sy and 0 < x < sx - 1 and 0 < z < sz - 1
                  and n != M("air") and "jigsaw" not in n and not any(k in n for k in I14.BAD_FLOOR)
                  and all((x, y + k, z) not in s.b or s.b[(x, y + k, z)][0] == M("air") for k in (1, 2)))

def staff(s, profs, r, golem=False):
    cells = I14.spots(s) or floor_cells(s)
    if not cells: return 0
    picks = r.sample(cells, min(len(cells), len(profs) + golem))
    for c, prof in zip(picks, profs): villager(s, c, prof)
    if golem and len(picks) > len(profs): I14.golem(s, picks[-1])
    return len(profs)

def sign_nbt(lines):
    msgs = [json.dumps(l) for l in (lines + [""] * 4)[:4]]
    side = lambda m: (10, {"messages": NL(8, m), "color": NS("black"), "has_glowing_text": NB(0)})
    return (10, {"id": NS(M("sign")), "front_text": side(msgs), "back_text": side([json.dumps("")] * 4), "is_waxed": NB(1)})


# ---------------------------------------------------------------- 1. industrial mineshaft
WORN_MINE = {M("cobweb"): M("air"), M("mossy_cobblestone"): M("cobblestone"), RR("rotting_wooden_crate"): RR("weathered_wooden_crate"),
             RR("broken_factory_window"): RR("steel_factory_window"), RR("tar_leaking_drum"): RR("rusted_drum")}
MINERS = {"shaft_head_1": ("mason", "toolsmith"), "shaft_head_2": ("mason", "toolsmith"), "hub_1": ("toolsmith",), "hub_2": ("armorer",),
          "workshop_1": ("toolsmith",), "workshop_2": ("weaponsmith",), "office_1": ("cartographer",), "office_2": ("librarian",)}

def tampered(s):
    """spawner room (11x6x9, door z=0, spawner (5,2,5)): barricade across z=3, pried gap at x=7, sign, lever ON, redstone in."""
    for x in range(1, 10):
        for y in range(1, 5):
            if x == 7 and y <= 2: s.set(x, y, 3, M("air")); continue
            s.set(x, y, 3, M("spruce_planks") if x == 4 or y == 2 else M("iron_bars"))
    s.set(4, 2, 2, M("oak_wall_sign"), {"facing": "north", "waterlogged": "false"},
          sign_nbt(["KEEP OUT", "by order of the", "Survey Office", "DO NOT TOUCH"]))
    s.set(7, 1, 1, M("lever"), {"face": "floor", "facing": "south", "powered": "true"})
    path = [(7, 1, 2), (7, 1, 3), (7, 1, 4), (6, 1, 4)]
    for i, (x, y, z) in enumerate(path):
        con = {d: "none" for d in ("north", "south", "east", "west")}
        for (ax, ay, az) in path[max(0, i - 1):i] + path[i + 1:i + 2]:
            d = "north" if az < z else "south" if az > z else "west" if ax < x else "east"; con[d] = "side"
        if i == len(path) - 1: con["south"] = "side"
        s.set(x, y, z, M("redstone_wire"), dict(con, power="0"))
    s.set(6, 1, 5, M("redstone_block"))                   # no light: the spawner side must stay dark to work
    for q, (n, props, nbt) in list(s.b.items()):          # the room's floodlight is smashed / off
        if n == RR("sodium_floodlight") and "lit" in props: s.b[q] = (n, dict(props, lit="false"), nbt)
    for p in ((4, 2, 5), (5, 3, 5), (5, 2, 6)): s.set(*p, M("tinted_glass"))     # casing: 3 of 6 sides left
    for p in ((2, 1, 1), (8, 1, 2)): s.set(*p, M("barrel"), {"facing": "up", "open": "true"})

def mineshaft():
    D = ST / "mineshaft"; r = random.Random(4401); gone = []
    for f in sorted(D.glob("*.nbt")):
        if f.stem.startswith(("flooded_", "tarred_")): f.unlink(); gone.append(f"structure/mineshaft/{f.name}"); continue
        def fn(s, stem=f.stem):
            swap(s, WORN_MINE, r); relight(s)
            if stem in MINERS: staff(s, MINERS[stem], r)
            if stem.startswith("spawner_"): tampered(s)
        edit(f, fn)
    p = DW / "worldgen/template_pool/mineshaft/tunnels.json"; j = json.loads(p.read_text())
    j["elements"] = [e for e in j["elements"] if not any(k in e["element"].get("location", "") for k in ("flooded_", "tarred_"))]; w(p, j)
    return gone


# ---------------------------------------------------------------- 2-6
def lighthouse():
    r = random.Random(4402)
    for f in sorted((ST / "lighthouse").glob("*.nbt")):
        def fn(s):
            swap(s, {M("mossy_stone_bricks"): M("stone_bricks"), M("cracked_stone_bricks"): M("stone_bricks"),
                     M("mossy_cobblestone"): M("cobblestone"), M("cobweb"): M("air")}, r, keep=.15)
            relight(s)
            low = [c for c in I14.spots(s) if c[1] <= 3]
            if low: villager(s, low[len(low) // 2], "fisherman")
        edit(f, fn)

def foundry():
    r = random.Random(4403)
    who = {"hall": (("armorer", "toolsmith", "weaponsmith"), True), "barracks": (("mason",), False), "terrace": (("cleric",), False)}
    for f in sorted((ST / "foundry").glob("*.nbt")):
        def fn(s, stem=f.stem):
            swap(s, {M("cracked_nether_bricks"): M("nether_bricks")}, r, keep=.12)
            if stem in who: staff(s, who[stem][0], r, golem=who[stem][1])
        edit(f, fn)
    p = DW / "worldgen/structure/nether_foundry.json"; j = json.loads(p.read_text()); j["spawn_overrides"] = {}; w(p, j)

def scouting_sites():
    r = random.Random(4404)
    for f in sorted((ST / "concrete_pad").glob("*.nbt")):
        def fn(s):
            swap(s, {M("cobweb"): M("air"), M("mossy_cobblestone"): M("cobblestone"), RR("rotting_wooden_crate"): RR("weathered_wooden_crate")}, r)
            swap(s, {RR("weathered_concrete"): RR("rebar_concrete"), RR("weathered_concrete_slab"): RR("rebar_concrete_slab")}, r, keep=.35)
            sx, sy, sz = s.size
            free = [(x, 1, z) for x in range(1, sx - 1) for z in range(1, sz - 1)
                    if (x, 0, z) in s.b and s.b[(x, 0, z)][0] != M("air") and all(((x, y, z) not in s.b or s.b[(x, y, z)][0] == M("air")) for y in (1, 2, 3))]
            r.shuffle(free)
            def take(): return free.pop() if free else None
            c = take()
            if c: s.set(*c, M("campfire"), {"facing": "north", "lit": "true", "signal_fire": "false", "waterlogged": "false"})
            c = take()
            if c: s.set(*c, M("cartography_table"))
            for _ in range(2):                            # lantern posts
                c = take()
                if c: x, y, z = c; s.set(x, 1, z, M("spruce_fence")); s.set(x, 2, z, M("lantern"), {"hanging": "false", "waterlogged": "false"})
            for _ in range(2):                            # survey stakes with a red flag
                c = take()
                if c: x, y, z = c; s.set(x, 1, z, M("spruce_fence")); s.set(x, 2, z, M("red_wool"))
            c = take()
            if c: villager(s, c, "cartographer")
        edit(f, fn)

def conservatory():
    r = random.Random(4405)
    f = RI / "structure/derelict_conservatory/greenhouse.nbt"
    edit(f, lambda s: staff(s, ("farmer",), r))
    p = RI / "worldgen/template_pool/derelict_conservatory/start.json"; j = json.loads(p.read_text())
    for e in j["elements"]: e["element"]["processors"] = "minecraft:empty"
    w(p, j)
    pl = RI / "worldgen/processor_list/derelict_decay.json"
    if pl.exists(): pl.unlink(); return ["reality_incursions/worldgen/processor_list/derelict_decay.json"]
    return []

def holds():
    r = random.Random(4406)
    for f in sorted((ST / "scavenger_stronghold").rglob("*.nbt")):
        if not (f.stem.startswith(("keep", "barricade"))): continue
        def fn(s):
            swap(s, {M("mossy_stone_bricks"): M("stone_bricks"), M("cracked_stone_bricks"): M("stone_bricks"), M("mossy_cobblestone"): M("cobblestone"),
                     M("cobweb"): M("air"), RR("rotting_wooden_crate"): RR("weathered_wooden_crate")}, r, keep=.15)
            relight(s)
        edit(f, fn)


# ---------------------------------------------------------------- 7. rename internal ids
RENAMES = {"dying_world": [("abandoned_cabin", "frontier_cabin"), ("abandoned_smithy", "frontier_smithy"), ("plague_house", "scholar_house"),
                           ("scavenger_stronghold", "fortified_hold"), ("concrete_pad", "scouting_site")],
           "reality_incursions": [("derelict_conservator", "conservator")]}

def rename_str(v):
    """rename inside ids/paths of our namespaces only; loot tables (':chests/' / 'loot_table') keep their names"""
    if not isinstance(v, str) or ":chests/" in v or "loot_table" in v: return v
    for ns, pairs in RENAMES.items():
        m = re.match(rf"^(#?{ns}:)(.*)$", v)
        if m:
            body = m.group(2)
            for a, b in pairs: body = body.replace(a, b)
            return m.group(1) + body
    return v

def walk(o):
    if isinstance(o, dict): return {k: walk(v) for k, v in o.items()}
    if isinstance(o, list): return [walk(v) for v in o]
    return rename_str(o)

def walk_nbt(t):
    tag, v = t
    if tag == 8: return (8, rename_str(v))
    if tag == 9: it, items = v; return (9, (it, [walk_nbt((it, x))[1] for x in items]))
    if tag == 10: return (10, {k: walk_nbt(x) for k, x in v.items()})
    return t

def rename_ids():
    moved, changed = [], 0
    for jf in DP.rglob("*.json"):                         # references anywhere in the datapack
        t = jf.read_text(); j = json.loads(t); n = walk(j)
        if n != j: w(jf, n); changed += 1
    for nf in list(DP.rglob("*.nbt")):
        s = nbtrw.read(nf.read_bytes()); n = walk_nbt(s)
        if n != s: nf.write_bytes(nbtrw.write(n)); changed += 1
    for ns, pairs in RENAMES.items():                     # file paths (not loot tables)
        base = DP / ns
        for f in sorted(base.rglob("*"), key=lambda p: -len(p.parts)):
            if not f.is_file() or "loot_table" in f.parts: continue
            rel = f.relative_to(base).as_posix(); new = rel
            for a, b in pairs: new = new.replace(a, b)
            if new != rel:
                dst = base / new; dst.parent.mkdir(parents=True, exist_ok=True); shutil.move(str(f), dst); moved.append(f"{ns}/{rel}")
        for d in sorted((p for p in base.rglob("*") if p.is_dir()), key=lambda p: -len(p.parts)):
            if not any(d.iterdir()): d.rmdir()
    return moved, changed


def quest_fix():
    root = Path(__file__).resolve().parents[2] / "pack/overrides/config/ftbquests/quests/chapters"
    n = 0
    for f in root.glob("*.snbt"):
        t = f.read_text()
        if "reality_incursions:derelict_conservatory" in t:
            f.write_text(t.replace("reality_incursions:derelict_conservatory", "reality_incursions:conservatory")); n += 1
    return n


def main():
    gone = mineshaft()
    lighthouse(); foundry(); scouting_sites(); gone += conservatory(); holds()
    moved, changed = rename_ids()
    q = quest_fix()
    print(f"I-44: mineshaft/lighthouse/foundry/scouting sites/conservatory/holds done; deleted {len(gone)}: {gone}")
    print(f"      renamed {len(moved)} files, rewrote references in {changed} files; quests updated: {q}")


if __name__ == "__main__":
    main()
