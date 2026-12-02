#!/usr/bin/env python3
"""gen_i61.py - Incursions pass I-61: the Nether foundry stands on the ground, its blaze kiln is a containment cell.

Kragnoth (0.1.36 playtest): the foundry spawns floating - fix it like the piglin hold (I-47); the kiln's free-range blaze
spawner -> contain it.
1. Every dying_world:foundry/* template is raised D blocks: each support column (whatever stands at the old template
   base, y 0) is continued down D more blocks with its own base block; the rest of the new space is structure void.
   Start height y 36-60 -> 8-30, so every column foot is at or below the lava sea (y 31); decks stay at y 48-70.
2. Kiln: the 5x5 plinth round the spawner gets an iron-bar cage (3 high) and a nether-brick lid.
Safe to re-run: skips templates already raised and a kiln that already has its cage. Regen order: after gen_i56,
before gen_i59.
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nbtrw

DW = Path(__file__).resolve().parents[1] / "datapack/data/dying_world"
ST = DW / "structure/foundry"
D = 28                       # template base 19 -> 47 high (hall 22 -> 50); deck at start + 40
ORIG_H = {"hall": 22}        # every other piece is 19 high before the raise


def state(root, name, props=None):
    pal = root["palette"][1][1]
    want = {k: (8, v) for k, v in (props or {}).items()}
    for i, p in enumerate(pal):
        if p["Name"][1] == name and {k: v for k, v in p.get("Properties", (10, {}))[1].items()} == want:
            return i
    e = {"Name": (8, name)}
    if want: e["Properties"] = (10, want)
    pal.append(e); return len(pal) - 1


def put(root, at, pos, s):
    if pos in at: at[pos]["state"] = (3, s)
    else:
        b = {"pos": (9, (3, list(pos))), "state": (3, s)}; root["blocks"][1][1].append(b); at[pos] = b


def cage_kiln(root):
    pal = root["palette"][1][1]
    if any(p["Name"][1] == "minecraft:iron_bars" for p in pal): return False
    at = {tuple(b["pos"][1][1]): b for b in root["blocks"][1][1]}
    air = state(root, "minecraft:air"); lid = state(root, "minecraft:nether_bricks")
    ring = [(x, z) for x in range(3, 8) for z in range(3, 8) if x in (3, 7) or z in (3, 7)]
    rs = set(ring)
    for x in range(3, 8):                    # clear the old fence posts inside the plinth
        for z in range(3, 8):
            for y in (14, 15, 16):
                p = (x, y, z)
                if p in at and pal[at[p]["state"][1]]["Name"][1] == "minecraft:nether_brick_fence": put(root, at, p, air)
    for x, z in ring:
        con = {d: "true" if n in rs else "false" for d, n in
               (("north", (x, z - 1)), ("south", (x, z + 1)), ("west", (x - 1, z)), ("east", (x + 1, z)))}
        bars = state(root, "minecraft:iron_bars", {**con, "waterlogged": "false"})
        for y in (14, 15, 16): put(root, at, (x, y, z), bars)
    for x in range(4, 7):                    # cell interior is air (no terrain left inside), spawner kept
        for z in range(4, 7):
            for y in (14, 15, 16):
                if (x, y, z) not in at or pal[at[(x, y, z)]["state"][1]]["Name"][1] != "minecraft:spawner": put(root, at, (x, y, z), air)
    for x in range(3, 8):
        for z in range(3, 8): put(root, at, (x, 17, z), lid)
    return True


def raise_piece(root, stem):
    size = root["size"][1][1]
    if size[1] != ORIG_H.get(stem, 19): return False
    blocks = root["blocks"][1][1]
    feet = [b for b in blocks if b["pos"][1][1][1] == 0]
    for b in blocks: b["pos"][1][1][1] += D
    for e in root["entities"][1][1]:
        e["pos"][1][1][1] += D; e["blockPos"][1][1][1] += D
        if "Pos" in e["nbt"][1]: e["nbt"][1]["Pos"][1][1][1] += D
    for b in feet:
        x, _, z = b["pos"][1][1]
        for y in range(D): blocks.append({"pos": (9, (3, [x, y, z])), "state": (3, b["state"][1])})
    size[1] += D
    return True


def main():
    raised, caged = [], False
    for f in sorted(ST.glob("*.nbt")):
        t, root = nbtrw.read(f.read_bytes()); ch = False
        if f.stem == "kiln": caged = ch = cage_kiln(root)
        if raise_piece(root, f.stem): raised.append(f.stem); ch = True
        if ch: f.write_bytes(nbtrw.write((t, root)))
    p = DW / "worldgen/structure/nether_foundry.json"; j = json.loads(p.read_text())
    j["start_height"] = {"type": "minecraft:uniform", "min_inclusive": {"absolute": 8}, "max_inclusive": {"absolute": 30}}
    p.write_text(json.dumps(j, indent=2) + "\n")
    print(f"I-61: raised {len(raised)} foundry pieces by {D}: {raised}; kiln caged: {caged}")


if __name__ == "__main__":
    main()
