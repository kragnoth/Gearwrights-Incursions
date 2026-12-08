#!/usr/bin/env python3
"""gen_i82.py - Incursions pass I-82: fix-ups for older templates the structure lint flagged (Kragnoth: deep dive of all
structures for weirdness). Edits generator OUTPUT in worldgen/datapack in place, idempotently, so it must run AFTER
every generator that writes these templates (regen order: last, before gen_i59). I-80/I-81/I-77 were fixed in their
own generators instead.

Fixers (each only touches what check_templates.py would report):
  tuff_tiles       minecraft:tuff_tiles doesn't exist (placed as air) -> minecraft:tuff_bricks   (proving station, 24)
  ladder backing   ladder on a glass pane / fence / gate / air (pops off on a block update) -> a solid block in the
                   same material (pane -> glass, fence/gate -> planks or nether bricks, air -> the commonest wall
                   block next to it)                                       (barns, stations, mine heads, piglin hold)
  floor support    crate / chest / barrel / barbed wire standing on air -> the commonest floor block around it under it
  hanging lights   lantern hanging from air -> chain up to the ceiling (<= 6 blocks)
  head height      hanging light at floor + 1/2 under a slab (walk into it) -> stands on the floor instead
  edge water       water source on the template's side edge (flows out into the world) -> the neighbouring block
                   (windmill irrigation rows end in farmland + wheat)
  minehead         the headframe sheave gets a slot cut in the deck under it; the spare large cog on the floor lies flat
Prints what it changed per file. Safe to re-run.
"""
import sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nbtrw
from check_templates import solid, short, D6, OPP

DP = Path(__file__).resolve().parents[1] / "datapack/data"
ROOTS = ["dying_world/structure", "reality_incursions/structure", "gearwrights/structure"]
SKIP = ("reality_incursions/structure/research_lab", "reality_incursions/structure/pump_station", "reality_incursions/structure/hermitage",
        "reality_incursions/structure/castle_keep", "reality_incursions/structure/spawner_", "reality_incursions/structure/cult_dig",
        "gearwrights/structure/village/desert/watermill")
FLOOR_ITEMS = ("crate", "barbed_wire", "rusted_drum", "gas_cylinders")
FLOOR_EXACT = ("minecraft:chest", "minecraft:trapped_chest", "minecraft:barrel")


def step(p, d, k=1): dx, dy, dz = D6[d]; return (p[0] + dx * k, p[1] + dy * k, p[2] + dz * k)


def commonest(s, around, default):
    c = Counter(s.b[q][0] for q in around if q in s.b and solid(s.b[q][0]) and "log" not in s.b[q][0] and not s.b[q][0].endswith("_ore"))
    return c.most_common(1)[0][0] if c else default


def material_for(n, s, q):
    sn = short(n)
    if sn.endswith("glass_pane"): return n.replace("_pane", "") if sn != "glass_pane" else "minecraft:glass"
    if sn == "nether_brick_fence": return "minecraft:nether_bricks"
    if sn.endswith("_fence") or sn.endswith("_fence_gate"):
        return n.replace("_fence_gate", "_planks").replace("_fence", "_planks")
    return commonest(s, [step(q, d) for d in ("north", "south", "east", "west", "up", "down")], "minecraft:stone_bricks")


def fix(rel, s):
    log = []
    size = s.size
    inb = lambda q: 0 <= q[0] < size[0] and 0 <= q[1] < size[1] and 0 <= q[2] < size[2]
    name = lambda q: s.b.get(q, ("VOID", {}, None))[0] if inb(q) else "EDGE"
    for p, (n, pr, nbt) in list(s.b.items()):
        sn = short(n)
        if n == "minecraft:tuff_tiles": s.b[p] = ("minecraft:tuff_bricks", pr, nbt); log.append("tuff_tiles")
        if "ladder" in sn and pr.get("facing") in D6:
            q = step(p, OPP[pr["facing"]]); b = name(q)
            if b not in ("EDGE",) and not solid(b) and inb(q):
                s.b[q] = (material_for(b, s, q), {}, None); log.append(f"ladder backing {short(b) or 'void'}")
        if (any(k in sn for k in FLOOR_ITEMS) or n in FLOOR_EXACT) and p[1] > 0:
            q = step(p, "down")
            if name(q) in ("minecraft:air", "minecraft:cave_air"):
                s.b[q] = (commonest(s, [step(q, d) for d in ("north", "south", "east", "west")] + [step(step(q, d), "down") for d in ("north", "south", "east", "west")], "minecraft:spruce_planks"), {}, None)
                log.append(f"support under {sn}")
        if sn in ("lantern", "soul_lantern") and pr.get("hanging") == "true":
            above = step(p, "up")
            if name(above) in ("minecraft:air", "VOID"):
                top = next((k for k in range(1, 7) if solid(name(step(p, "up", k)))), None)
                if top:
                    for k in range(1, top): s.b[step(p, "up", k)] = ("minecraft:chain", {"axis": "y", "waterlogged": "false"}, None)
                    log.append(f"chain over {sn}")
            fy = next((yy for yy in range(p[1] - 1, -1, -1) if solid(name((p[0], yy, p[2])))), None)
            if fy is not None and p[1] - fy < 3 and solid(name(step(p, "up"))):
                s.b.pop(p); s.b[(p[0], fy + 1, p[2])] = (n, {"hanging": "false", "waterlogged": "false"}, None)
                log.append(f"{sn} to the floor")
        if sn == "caged_lamp" and pr.get("facing") == "down":                         # 2-high room: wall-mount it instead
            fy = next((yy for yy in range(p[1] - 1, -1, -1) if solid(name((p[0], yy, p[2])))), None)
            if fy is not None and p[1] - fy < 3:
                wall = next((d for d in ("north", "south", "east", "west") if solid(name(step(p, d, 1)))), None)
                if wall: s.b[p] = (n, {"facing": OPP[wall], "lit": pr.get("lit", "false")}, nbt); log.append("caged_lamp onto the wall")
                else: s.b.pop(p); log.append("caged_lamp removed (head height)")
        if n == "minecraft:water" and pr.get("level", "0") == "0":
            for d in ("north", "south", "east", "west"):
                q = step(p, d)
                if not inb(q):
                    inner = step(p, OPP[d])
                    side = [step(p, e) for e in ("north", "south", "east", "west") if e not in (d, OPP[d])]
                    mat = commonest(s, side, "minecraft:dirt")
                    s.b[p] = (mat, s.b[side[0]][1] if side[0] in s.b and s.b[side[0]][0] == mat else {}, None)
                    up, sup = step(p, "up"), [step(q2, "up") for q2 in side if step(q2, "up") in s.b]
                    if sup and up not in s.b: s.b[up] = s.b[sup[0]]
                    log.append("edge water"); break
    if rel.endswith("minehead/head.nbt"):
        for p, (n, pr, nbt) in list(s.b.items()):
            if n == "create:large_cogwheel" and pr.get("axis") == "z" and solid(name(step(p, "down"))):
                s.b[p] = (n, {"axis": "y"}, nbt); log.append("spare cog lies flat")
            if n == "create:large_cogwheel" and pr.get("axis") == "x":
                for dz in (-1, 0, 1):
                    q = (p[0], p[1] - 1, p[2] + dz)
                    if solid(name(q)): s.b[q] = ("minecraft:air", {}, None); log.append("sheave slot")
    return log


def main():
    total = Counter()
    for root in ROOTS:
        for f in sorted((DP / root).rglob("*.nbt")):
            rel = f.relative_to(DP).as_posix()
            if rel.startswith(SKIP): continue
            s = nbtrw.Struct(f.read_bytes()); log = fix(rel, s)
            if log:
                f.write_bytes(s.bytes()); c = Counter(log); total.update(c)
                print(f"  {rel}: " + ", ".join(f"{k} x{v}" for k, v in c.items()))
    print("I-82: " + (", ".join(f"{k} x{v}" for k, v in total.most_common()) or "nothing to fix"))


if __name__ == "__main__":
    main()
