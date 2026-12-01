"""Pass I-36: the Hollow system leaves Gearwright's Incursions (prequel - the Hollow hasn't happened yet).

  python3 -I worldgen/tools/gen_i36.py      (regen order: after gen_i14; idempotent)

Deletes the Hollow-era outputs that earlier generators (gen_pass9_44..9_53 and friends) write into worldgen/datapack, and
drops the three Hollow nodes from the skill tree in kubejs_base:
  structure the_hollow (boss arena): structure, structure_set, map tag, template pools + templates station/hollow/*
  Mob Rules: the_hollow + the_hollow_echo (boss summons), hollow_taken, foundry_haunting
  Hallmarked: set 'hollowed' (Vestments of the Hollowed), uniques revenants_shroud, kiln_hook, hollow_bell
  skill tree: hollowed_1 (Hollowed capstone), hollow_sight_1, lens_sight_1 (no connections lead to them)
Kept: the Nether foundry (it replaces the fortress; not Hollow-specific), dying_world:map/* tags (unused, harmless).
"""
import json, shutil
from pathlib import Path

W = Path(__file__).resolve().parents[1]
DP = W / "datapack/data/dying_world"
GONE = [
    "worldgen/structure/the_hollow.json", "worldgen/structure_set/the_hollow.json", "tags/worldgen/structure/the_hollow.json",
    "worldgen/template_pool/station/hollow", "structure/station/hollow",
    "mobrules/the_hollow.json", "mobrules/the_hollow_echo.json", "mobrules/hollow_taken.json", "mobrules/foundry_haunting.json",
    "sets/hollowed.json", "uniques/revenants_shroud.json", "uniques/kiln_hook.json", "uniques/hollow_bell.json",
]
n = 0
for rel in GONE:
    p = DP / rel
    if p.is_dir():
        n += sum(1 for _ in p.rglob("*") if _.is_file()); shutil.rmtree(p)
    elif p.exists():
        p.unlink(); n += 1
print(f"datapack: removed {n} files")

T = W / "kubejs_base/data/kskills/puffish_skills/categories/skill_tree"
DEFS, SKILLS = {"x_hollowed", "x_hollow_sight", "x_lens_sight"}, {"hollowed_1", "hollow_sight_1", "lens_sight_1"}
d = json.loads((T / "definitions.json").read_text())
s = json.loads((T / "skills.json").read_text())
c = json.loads((T / "connections.json").read_text())
before = (len(d), len(s))
d = {k: v for k, v in d.items() if k not in DEFS}
s = {k: v for k, v in s.items() if k not in SKILLS and v.get("definition") not in DEFS}
def keep(e): return not (isinstance(e, list) and any(x in SKILLS for x in e))
for kind in ("normal", "exclusive"):
    if isinstance(c.get(kind), dict):
        for k in ("bidirectional", "unidirectional"):
            if k in c[kind]: c[kind][k] = [e for e in c[kind][k] if keep(e)]
for name, obj in (("definitions.json", d), ("skills.json", s), ("connections.json", c)):
    (T / name).write_text(json.dumps(obj, indent="\t", ensure_ascii=False) + "\n")
print(f"skill tree: definitions {before[0]} -> {len(d)}, skills {before[1]} -> {len(s)}")
