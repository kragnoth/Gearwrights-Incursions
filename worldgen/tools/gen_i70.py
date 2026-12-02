#!/usr/bin/env python3
"""gen_i70.py - Incursions pass I-70: Thaumaturge's overworld structures brought under the pack's rules.

Kragnoth: the free-standing Eldritch Obelisks go (the minehead's thaumic dig-site find already places one, I-42); the
mound (a barrow: mob spawners, Thaumaturge loot crates/urns, a chest and a Lesser Cultist Portal) becomes ours.
- thaumaturge:eldritch_obelisks and thaumaturge:mounds structure sets emptied (the pack's way of switching a mod set off).
- reality_incursions:mound = the same code-built structure type (thaumaturge:mound has no templates), with our own biome
  tag (the mod's list) and set reality_incursions:mounds, spacing 36 / separation 12 (the mod's 20/10 was as common as
  villages' neighbours).
Safe to re-run. Regen order: after gen_i66, before gen_i59.
"""
import json
from pathlib import Path

D = Path(__file__).resolve().parents[1] / "datapack/data"
EMPTY = {"structures": [], "placement": {"type": "minecraft:random_spread", "spacing": 34, "separation": 8, "salt": 0}}


def w(p, j):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(j, indent=2) + "\n")


for s in ("eldritch_obelisks", "mounds"):
    w(D / f"thaumaturge/worldgen/structure_set/{s}.json", EMPTY)

RI = D / "reality_incursions"
w(RI / "worldgen/structure/mound.json", {
    "type": "thaumaturge:mound", "biomes": "#reality_incursions:has_structure/mound",
    "spawn_overrides": {}, "step": "surface_structures"})
w(RI / "tags/worldgen/biome/has_structure/mound.json", {
    "remove": ["minecraft:grove"],
    "values": ["minecraft:plains", "minecraft:sunflower_plains", "minecraft:forest", "minecraft:flower_forest",
               "minecraft:birch_forest", "minecraft:old_growth_birch_forest", "minecraft:dark_forest", "minecraft:taiga",
               "minecraft:savanna", "minecraft:meadow", "thaumaturge:magical_forest",
               {"id": "#minecraft:is_forest", "required": False}, {"id": "#c:is_plains", "required": False},
               {"id": "#minecraft:is_taiga", "required": False}, {"id": "#minecraft:is_savanna", "required": False}]})
w(RI / "worldgen/structure_set/mounds.json", {
    "structures": [{"structure": "reality_incursions:mound", "weight": 1}],
    "placement": {"type": "minecraft:random_spread", "salt": 707013317, "spacing": 36, "separation": 12}})
print("I-70: eldritch obelisks + Thaumaturge mounds off; reality_incursions:mound (36/12)")
