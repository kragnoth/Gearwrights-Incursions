#!/usr/bin/env python3
"""gen_i71.py - Incursions pass I-71: Thaumaturge loot crates and urns roll from our tables.

Kragnoth: pull the crates/urns into our namespace with our loot modifiers, keeping their loot pools the same.
Source: Thaumaturge 1.1.1's six block loot tables, vendored in worldgen/reference/thaumaturge_loot/ (the workbench skips
block loot tables as noise). Each has a silk-touch pool (drops the block) and an item pool (uniform 1-3 / 2-4 / 3-5 rolls,
30-41 entries) behind an inverted silk-touch condition.
- reality_incursions:chests/thaumaturge/<crate|urn>_<common|uncommon|rare>: the item pool, unchanged, rolls 1
  (gen_i59 then gives it Luck quality, like every chest table of ours).
- thaumaturge:blocks/loot_<crate|urn>_<tier> overridden: the same silk-touch pool, and the item pool's rolls and condition
  rolling our table once per roll - the same distribution as before.
LootJS (server_scripts/lootjs/structure_tiers.js) adds our tier pools and Luck bonus rolls on the block tables (LootJS
only sees top-level tables, and block breaks carry no luck, so Luck is read from the player there).
Safe to re-run. Regen order: after gen_i70, before gen_i59.
"""
import json
from pathlib import Path

W = Path(__file__).resolve().parents[1]
SRC = W / "reference/thaumaturge_loot"
D = W / "datapack/data"


def w(p, j):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(j, indent=2) + "\n")


n = 0
for f in sorted(SRC.glob("loot_*.json")):
    j = json.loads(f.read_text())
    silk, items = j["pools"]
    name = f.stem[len("loot_"):]                      # crate_common, urn_rare, ...
    ours = f"reality_incursions:chests/thaumaturge/{name}"
    pool = {k: v for k, v in items.items() if k != "conditions"}
    pool["rolls"] = 1.0
    w(D / f"reality_incursions/loot_table/chests/thaumaturge/{name}.json",
      {"type": "minecraft:chest", "pools": [pool], "random_sequence": ours})
    outer = {k: v for k, v in items.items() if k != "entries"}
    outer["entries"] = [{"type": "minecraft:loot_table", "value": ours}]
    w(D / f"thaumaturge/loot_table/blocks/{f.stem}.json",
      {"type": "minecraft:block", "pools": [silk, outer], "random_sequence": f"thaumaturge:blocks/{f.stem}"})
    n += 1
print(f"I-71: {n} Thaumaturge crate/urn tables now roll reality_incursions:chests/thaumaturge/*")
