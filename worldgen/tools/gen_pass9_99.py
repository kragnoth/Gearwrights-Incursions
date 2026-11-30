#!/usr/bin/env python3
"""gen_pass9_99.py - pass 9-99: Windswept's weathered houses pulled into reality_incursions. Run after 9_98; re-runnable.

windswept:chestnut_weathered_house and windswept:grove_weathered_house stay disabled (empty overrides); their template,
pool, biome tag, chest + archaeology loot are copied into reality_incursions with our own ids and salts (spacing,
separation, beard_thin and spawn overrides as Windswept ships them), so our own rules can change them. Each pool element
runs our own processor list `reality_incursions:<name>` (empty for now): that is where palette / decay rules go.
Windswept's Blueprint repaletters (holly/chestnut ladder + bookshelf, only with Woodworks or Quark) target Windswept's
ids and don't follow; ladders/bookshelves stay vanilla unless a rule here swaps them.

usage: gen_pass9_99.py [windswept jar]   (default /tmp/srvtest/mods/windswept-1.21.1-4.0.4.jar)
"""
import json, re, sys, zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from nbtrw import Struct
ROOT = Path(__file__).resolve().parent.parent
JAR = sys.argv[1] if len(sys.argv) > 1 else "/tmp/srvtest/mods/windswept-1.21.1-4.0.4.jar"
OUT = ROOT / "datapack/data/reality_incursions"
NS = "reality_incursions"
HOUSES = {"chestnut_weathered_house": 820431157, "grove_weathered_house": 820431163}   # our salts


def w(rel, obj):
    d = OUT / rel; d.parent.mkdir(parents=True, exist_ok=True)
    d.write_text(json.dumps(obj, indent=2) + "\n")


def main():
    z = zipfile.ZipFile(JAR)
    J = lambda p: json.loads(z.read(f"data/windswept/{p}"))
    for name, salt in HOUSES.items():
        loot = {f"windswept:chests/{name}": f"{NS}:chests/{name}", f"windswept:archaeology/{name}": f"{NS}:archaeology/{name}"}
        st = J(f"worldgen/structure/{name}.json")
        st["start_pool"] = f"{NS}:{name}"
        st["biomes"] = f"#{NS}:has_structure/{name}"
        w(f"worldgen/structure/{name}.json", st)
        pool = J(f"worldgen/template_pool/{name}.json")
        pool["name"] = f"{NS}:{name}"
        for e in pool["elements"]:
            e["element"]["location"] = f"{NS}:{name}"
            e["element"]["processors"] = f"{NS}:{name}"
        w(f"worldgen/template_pool/{name}.json", pool)
        if not (OUT / f"worldgen/processor_list/{name}.json").exists():        # keep rules once someone has written them
            w(f"worldgen/processor_list/{name}.json", {"processors": []})
        w(f"tags/worldgen/biome/has_structure/{name}.json", J(f"tags/worldgen/biome/has_structure/{name}.json"))
        sset = J(f"worldgen/structure_set/{name}.json")
        sset["structures"] = [{"structure": f"{NS}:{name}", "weight": 1}]
        sset["placement"]["salt"] = salt
        w(f"worldgen/structure_set/{name}.json", sset)
        for src, dst in loot.items():
            p = src.split(":")[1]
            if f"data/windswept/loot_table/{p}.json" in z.namelist():
                lt = J(f"loot_table/{p}.json")
                if "random_sequence" in lt: lt["random_sequence"] = dst
                w(f"loot_table/{dst.split(':')[1]}.json", lt)
        s = Struct(z.read(f"data/windswept/structure/{name}.nbt")); n = 0
        for v in s.b.values():
            if v[2] and "LootTable" in v[2][1] and v[2][1]["LootTable"][1] in loot:
                v[2][1]["LootTable"] = (8, loot[v[2][1]["LootTable"][1]]); n += 1
        d = OUT / f"structure/{name}.nbt"; d.parent.mkdir(parents=True, exist_ok=True); d.write_bytes(s.bytes())
        print(f"9-99: {NS}:{name} ({n} loot containers re-pointed)")


if __name__ == "__main__":
    main()
