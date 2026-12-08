#!/usr/bin/env python3
"""sim_jigsaw.py - assemble a jigsaw structure from our datapack the way vanilla does, many times (run with -I).

usage: python3 -I worldgen/tools/sim_jigsaw.py <namespace:structure> [runs=200]
Follows JigsawPlacement: breadth-first to `size`, for each connector the target pool's elements shuffled by weight then the
fallback pool, the four rotations shuffled, child connector name == parent target, fronts opposite (vertical: up/down
and, for 'aligned', the same top direction); the child box must lie inside the free shape - the parent's own box when
the connector points into it, otherwise the max_distance box minus every placed piece. Heights: rigid (no terrain).
Reports per run pieces placed, open connectors that got nothing, and over all runs how often each piece and each
spawner mob appears. Catches overlaps, unreachable rooms, dead connectors and rotation mismatches before the game does.
"""
import json, random, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nbtrw

DP = Path(__file__).resolve().parents[1] / "datapack/data"
REF = Path(__file__).resolve().parents[1] / "reference/workbench/extracted_by_origin"


def find(ns, rel):
    """our datapack first (it overrides), then the mod/vanilla originals in the committed workbench reference"""
    f = DP / ns / rel
    if f.exists(): return f
    for c in sorted(REF.glob(f"*/data/{ns}/{rel}"), key=lambda q: "minecraft-1.21.1-client" not in str(q)):
        return c
    raise FileNotFoundError(f"{ns}:{rel}")
DIRS = {"north": (0, 0, -1), "south": (0, 0, 1), "west": (-1, 0, 0), "east": (1, 0, 0), "up": (0, 1, 0), "down": (0, -1, 0)}
OPP = {"north": "south", "south": "north", "east": "west", "west": "east", "up": "down", "down": "up"}
CW = {"north": "east", "east": "south", "south": "west", "west": "north", "up": "up", "down": "down"}
_T = {}


def tpl(loc):
    if loc not in _T:
        ns, p = loc.split(":"); _, r = nbtrw.read(find(ns, f"structure/{p}.nbt").read_bytes())
        pal = r["palette"][1][1]; size = tuple(r["size"][1][1]); jigs, mobs = [], []
        for b in r["blocks"][1][1]:
            st = pal[b["state"][1]]; pos = tuple(b["pos"][1][1]); nbt = b.get("nbt", (10, {}))[1]
            if st["Name"][1] == "minecraft:jigsaw":
                o = st["Properties"][1]["orientation"][1]; front, top = o.split("_")
                jigs.append({"pos": pos, "front": front, "top": top, "name": nbt["name"][1], "target": nbt["target"][1],
                             "pool": nbt["pool"][1], "joint": nbt.get("joint", (8, "aligned"))[1]})
            if st["Name"][1] == "minecraft:spawner":
                mobs.append(nbt["SpawnData"][1]["entity"][1]["id"][1])
        _T[loc] = (size, jigs, mobs)
    return _T[loc]


def pool(loc):
    ns, p = loc.split(":"); return json.loads(find(ns, f"worldgen/template_pool/{p}.json").read_text())


def rot_dir(d, k):
    for _ in range(k): d = CW[d]
    return d


def rot_pos(p, k, size):
    x, y, z = p
    for _ in range(k): x, z = -z, x                                       # vanilla CLOCKWISE_90 about the origin
    return (x, y, z)


def box_of(size, k, off):
    pts = [rot_pos((x, 0, z), k, size) for x in (0, size[0] - 1) for z in (0, size[2] - 1)]
    xs = [p[0] for p in pts]; zs = [p[2] for p in pts]
    return (min(xs) + off[0], off[1], min(zs) + off[2], max(xs) + off[0], off[1] + size[1] - 1, max(zs) + off[2])


def inside(a, b): return b[0] <= a[0] and b[1] <= a[1] and b[2] <= a[2] and a[3] <= b[3] and a[4] <= b[4] and a[5] <= b[5]
def hits(a, b): return not (a[3] < b[0] or b[3] < a[0] or a[4] < b[1] or b[4] < a[1] or a[5] < b[2] or b[5] < a[2])
def contains(b, p): return b[0] <= p[0] <= b[3] and b[1] <= p[1] <= b[4] and b[2] <= p[2] <= b[5]


def loc_of(el):
    """single/legacy element -> its template; list element -> its first member (they share connectors in practice);
    empty/feature elements -> None (an empty pick or a 1-block feature: nothing to attach)"""
    t = el.get("element_type", "")
    if "list_pool_element" in t: return loc_of(el["elements"][0])
    return el.get("location") if isinstance(el.get("location"), str) else None


def shuffled_elements(pl, r):
    out = []
    for e in pl["elements"]:
        loc = loc_of(e["element"])
        if loc: out += [loc] * e["weight"]
    r.shuffle(out); return out


def run(struct, r):
    s = json.loads(find(struct.split(":")[0], f"worldgen/structure/{struct.split(':')[1]}.json").read_text())
    start = r.choice(shuffled_elements(pool(s["start_pool"]), r)); k0 = r.randrange(4)
    size, _, _ = tpl(start)
    pieces = [{"loc": start, "k": k0, "off": (0, 0, 0), "box": box_of(size, k0, (0, 0, 0)), "depth": 0}]
    c = pieces[0]["box"]; cx, cz = (c[0] + c[3]) // 2, (c[2] + c[5]) // 2; md = s.get("max_distance_from_center", 80)
    world = (cx - md, -999, cz - md, cx + md, 999, cz + md)
    queue, dead = [pieces[0]], 0
    while queue:
        par = queue.pop(0)
        if par["depth"] >= s["size"]: continue
        psize, pjigs, _ = tpl(par["loc"])
        for j in pjigs:
            if j["pool"] == "minecraft:empty": continue
            front = rot_dir(j["front"], par["k"]); top = rot_dir(j["top"], par["k"])
            jp = rot_pos(j["pos"], par["k"], psize); jp = (jp[0] + par["off"][0], jp[1] + par["off"][1], jp[2] + par["off"][2])
            d = DIRS[front]; tgt = (jp[0] + d[0], jp[1] + d[1], jp[2] + d[2])
            into = contains(par["box"], tgt)
            pl = pool(j["pool"]); cands = shuffled_elements(pl, r)
            fb = pl.get("fallback", "minecraft:empty")
            if fb != "minecraft:empty": cands += shuffled_elements(pool(fb), r)
            placed = False
            for loc in cands:
                csize, cjigs, _ = tpl(loc)
                for k in r.sample(range(4), 4):
                    for cj in r.sample(cjigs, len(cjigs)):
                        if cj["name"] != j["target"]: continue
                        cf = rot_dir(cj["front"], k)
                        if cf != OPP[front]: continue
                        if front in ("up", "down") and j["joint"] == "aligned" and rot_dir(cj["top"], k) != top: continue
                        cp = rot_pos(cj["pos"], k, csize); off = (tgt[0] - cp[0], tgt[1] - cp[1], tgt[2] - cp[2])
                        b = box_of(csize, k, off)
                        if into:
                            if not inside(b, par["box"]) or any(hits(b, q["box"]) for q in pieces if q is not par): continue
                        elif not inside(b, world) or any(hits(b, q["box"]) for q in pieces): continue
                        child = {"loc": loc, "k": k, "off": off, "box": b, "depth": par["depth"] + 1}
                        pieces.append(child); queue.append(child); placed = True; break
                    if placed: break
                if placed: break
            if not placed: dead += 1
    return pieces, dead


def main():
    struct = sys.argv[1]; runs = int(sys.argv[2]) if len(sys.argv) > 2 else 200
    use, mobs, sizes, deads, spans = Counter(), Counter(), [], [], []
    for i in range(runs):
        ps, dead = run(struct, random.Random(i))
        sizes.append(len(ps)); deads.append(dead)
        xs = [p["box"][0] for p in ps] + [p["box"][3] for p in ps]; zs = [p["box"][2] for p in ps] + [p["box"][5] for p in ps]
        spans.append(max(max(xs) - min(xs), max(zs) - min(zs)) + 1)
        for p in ps:
            use[p["loc"].split("/")[-1]] += 1
            for m in tpl(p["loc"])[2]: mobs[m] += 1
    print(f"{struct}: {runs} runs  pieces min/avg/max {min(sizes)}/{sum(sizes) / runs:.1f}/{max(sizes)}  "
          f"span avg/max {sum(spans) / runs:.0f}/{max(spans)}  unfilled connectors avg {sum(deads) / runs:.1f}")
    print("  pieces per run:", ", ".join(f"{k} {v / runs:.2f}" for k, v in use.most_common()))
    print("  spawners per run:", ", ".join(f"{k.split(':')[1]} {v / runs:.2f}" for k, v in mobs.most_common()))


if __name__ == "__main__":
    main()
