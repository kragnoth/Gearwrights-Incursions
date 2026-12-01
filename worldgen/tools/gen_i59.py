#!/usr/bin/env python3
"""gen_i59.py - Incursions pass I-59: our chest loot responds to Luck.

Vanilla loot weight is `weight + quality * luck` (floored at 0), and only entries that set "quality" care; a chest
opened by a player rolls with that player's Luck. None of our chest tables set quality, so Luck from the skill trees
did nothing in our structures. Kragnoth: add quality to our own chest tables.

Rule, per pool with two or more entries (nested alternatives/groups included):
  rarity r = heaviest entry's weight / this entry's weight
  r < 2 -> 0, r < 4 -> +1, r < 8 -> +2, r >= 8 -> +3       (the rare stuff gets likelier with Luck)
  junk (rotten flesh, bones, string, sticks, dirt, gravel, ...) and "empty" entries -> -1 (less filler with Luck)
An entry that already has a quality is left alone. With +2 Luck a +3 entry gains 6 weight, a junk entry loses 2.
Runs on every chest table of ours: worldgen/datapack (generator output), worldgen/kubejs_base, and Kragnoth's hand
edits in worldgen/user_overrides (quality only is added there; nothing else in those files changes).
Run after every generator that writes chest tables (regen order: after gen_i56); safe to re-run.
"""
import json
from pathlib import Path

W = Path(__file__).resolve().parents[1]
ROOTS = [W / "datapack/data", W / "kubejs_base/data", W / "user_overrides/data"]
OWN = ("dying_world", "reality_incursions")
JUNK = {f"minecraft:{i}" for i in ("rotten_flesh", "bone", "string", "stick", "dirt", "gravel", "cobblestone", "wheat_seeds",
                                   "poisonous_potato", "spider_eye", "cobweb", "dead_bush", "flint", "paper", "bowl",
                                   "leather", "feather", "coal", "charcoal", "clay_ball")}


def entries_of(pool):
    """the pool's choosable entries; alternatives/groups/sequences contribute their children too"""
    out = []
    for e in pool.get("entries", []):
        out.append(e)
        if e.get("children"):
            out += entries_of({"entries": e["children"]})
    return out


def quality(e, maxw):
    t = e.get("type", "minecraft:item").split(":")[-1]
    if t == "empty" or (t == "item" and e.get("name") in JUNK):
        return -1
    r = maxw / max(1, e.get("weight", 1))
    return 0 if r < 2 else 1 if r < 4 else 2 if r < 8 else 3


def main():
    tables = changed = entries = 0
    for root in ROOTS:
        for ns in OWN:
            for f in sorted((root / ns / "loot_table/chests").rglob("*.json")):
                d = json.loads(f.read_text())
                tables += 1; dirty = False
                for pool in d.get("pools", []):
                    es = entries_of(pool)
                    choosable = [e for e in es if e.get("type", "minecraft:item").split(":")[-1] in ("item", "tag", "loot_table", "empty")]
                    if len(choosable) < 2:
                        continue
                    maxw = max(e.get("weight", 1) for e in choosable)
                    for e in choosable:
                        if "quality" in e:
                            continue
                        q = quality(e, maxw)
                        if q:
                            e["quality"] = q; dirty = True; entries += 1
                if dirty:
                    f.write_text(json.dumps(d, indent=2) + "\n"); changed += 1
    print(f"chest tables: {tables}, given quality: {changed} tables / {entries} entries")


if __name__ == "__main__":
    main()
