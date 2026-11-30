#!/usr/bin/env python3
"""gen_i2.py - Incursions pass I-2: the reality_incursions namespace, first structure. Run after the Hollow chain (see PROGRESS.md regen order); safe to re-run.

`reality_incursions` is the namespace for new structure work in Gearwright's Incursions (the sequel/prequel pack);
`dying_world` stays as it is. First member: Cog & Cultivar's Derelict Conservatory, pulled in as-is (templates, decay
processor, pool, biome tag, chest loot copied from the cultivar repo, ids moved into our namespace) so it can be
modified here later. Cultivar's own set stays disabled (empty override), so it never spawns twice.

Source: kragnoth/cog-and-cultivar src/main/resources/data/cultivar (path below).
"""
import json, re, shutil, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/r_cog-and-cultivar/src/main/resources/data/cultivar")
OUT = ROOT / "datapack/data/reality_incursions"
NS_OLD, NS = "cultivar", "reality_incursions"
sys.path.insert(0, str(Path(__file__).parent))
from nbtrw import Struct

# id map: cultivar:<x> -> reality_incursions:<x> for the pieces this structure owns (items/blocks stay cultivar:)
OWN = ["derelict_conservatory", "derelict_decay", "chests/derelict_conservatory", "has_structure/derelict_conservatory",
       "derelict_conservatory/start", "derelict_conservatory/greenhouse", "derelict_conservatory/lean_to"]


def remap(text):
    for p in sorted(OWN, key=len, reverse=True):
        text = re.sub(rf'"(#?){NS_OLD}:{re.escape(p)}"', rf'"\g<1>{NS}:{p}"', text)
    return text


def copy_json(rel, dst_rel=None):
    s = (SRC / rel).read_text()
    d = OUT / (dst_rel or rel); d.parent.mkdir(parents=True, exist_ok=True)
    d.write_text(remap(s))


def main():
    for rel in ["worldgen/structure/derelict_conservatory.json", "worldgen/processor_list/derelict_decay.json",
                "worldgen/template_pool/derelict_conservatory/start.json", "loot_table/chests/derelict_conservatory.json",
                "tags/worldgen/biome/has_structure/derelict_conservatory.json"]:
        copy_json(rel)
    sset = json.loads((SRC / "worldgen/structure_set/derelict_conservatories.json").read_text())
    sset["structures"] = [{"structure": f"{NS}:derelict_conservatory", "weight": 1}]
    sset["placement"]["salt"] = 520271698                                 # own salt: no lock-step with cultivar's grid
    d = OUT / "worldgen/structure_set/derelict_conservatories.json"; d.parent.mkdir(parents=True, exist_ok=True)
    d.write_text(json.dumps(sset, indent=2) + "\n")
    n = 0
    for f in sorted((SRC / "structure/derelict_conservatory").glob("*.nbt")):
        s = Struct(f.read_bytes())
        for p, v in s.b.items():                                           # chest loot -> our copy
            if v[2] and "LootTable" in v[2][1] and v[2][1]["LootTable"][1] == f"{NS_OLD}:chests/derelict_conservatory":
                v[2][1]["LootTable"] = (8, f"{NS}:chests/derelict_conservatory"); n += 1
        d = OUT / "structure/derelict_conservatory" / f.name; d.parent.mkdir(parents=True, exist_ok=True)
        d.write_bytes(s.bytes())
    print(f"I-2: reality_incursions:derelict_conservatory registered ({n} chests re-pointed)")


if __name__ == "__main__":
    main()
