#!/usr/bin/env python3
"""gen_i66.py - Incursions pass I-66: register the Blight Residue loot modifier.

The modifier itself (gearwrights:blight_residue), its table and damage-type tag are hand data in worldgen/kubejs_base.
NeoForge's list data/neoforge/loot_modifiers/global_loot_modifiers.json is generator output (gen_pass9_10, gen_i14,
gen_i39, gen_i43 write it), so the entry is appended here instead of shipping a second copy of the list.
Safe to re-run. Regen order: after gen_i43 (any generator that rewrites the list), before build.py data.
"""
import json
from pathlib import Path

P = Path(__file__).resolve().parents[1] / "datapack/data/neoforge/loot_modifiers/global_loot_modifiers.json"
ENTRY = "gearwrights:blight_residue"

j = json.loads(P.read_text()) if P.exists() else {"replace": False, "entries": []}
if ENTRY not in j["entries"]:
    j["entries"].append(ENTRY)
    P.parent.mkdir(parents=True, exist_ok=True)
    P.write_text(json.dumps(j, indent=2) + "\n")
print(f"I-66: {ENTRY} in global_loot_modifiers ({len(j['entries'])} entries)")
