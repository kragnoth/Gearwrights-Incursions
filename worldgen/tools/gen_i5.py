#!/usr/bin/env python3
"""gen_i5.py - Incursions pass I-5: Incision is out of the pack; scrub every trace from the generated datapack.
Run after the Hollow chain and gen_i2/gen_i3 (any order among those), before `build.py data`. Safe to re-run.

- deletes Incision overrides (data/incision/...) and the Hollow 9-96 flesh pockets (dying_world placed features under
  incision/, dying_world biome modifiers incision_*) - gen_pass9_96.py is retired;
- drops `incision:*` entries from every tag (a tag left empty with replace=false is deleted);
- mob ids: incision:skeletoncultist -> minecraft:wither_skeleton (interim stand-in for the Foundry Revenant / Hollow
  summons / foundry haunting until Thaumaturge's cultists come in).
"""
import json, shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "datapack/data"
MOB = ("incision:skeletoncultist", "minecraft:wither_skeleton")


def main():
    gone = 0
    for p in [D / "incision", D / "dying_world/worldgen/placed_feature/incision"]:
        if p.exists(): gone += sum(1 for _ in p.rglob("*.json")); shutil.rmtree(p)
    for f in (D / "dying_world/neoforge/biome_modifier").glob("incision_*.json"):
        f.unlink(); gone += 1
    tags = 0
    for f in D.glob("*/tags/**/*.json"):
        j = json.loads(f.read_text())
        vals = j.get("values", [])
        keep = [v for v in vals if not (v if isinstance(v, str) else v.get("id", "")).lstrip("#").startswith("incision:")]
        if len(keep) != len(vals):
            tags += 1
            if not keep and not j.get("replace"): f.unlink(); continue
            j["values"] = keep; f.write_text(json.dumps(j, indent=2) + "\n")
    mobs = 0
    for f in D.rglob("*.json"):
        s = f.read_text()
        if MOB[0] in s:
            f.write_text(s.replace(*MOB)); mobs += 1
    left = [str(f.relative_to(D)) for f in D.rglob("*.json") if "incision" in f.read_text()]
    print(f"I-5: {gone} Incision files removed, {tags} tags cleaned, {mobs} files re-pointed to {MOB[1]}; leftovers: {left}")


if __name__ == "__main__":
    main()
