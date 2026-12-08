#!/usr/bin/env python3
"""gen_i85.py - Incursions pass I-85: provenance materials for Hallmarked 1.23 (name only, no stats).

Kragnoth: Hallmarked cosmetic materials ("a teak bow would be teak in name only"). Hallmarked ships family materials
(Teak/Yew bows, Wrought/Hammered iron, Boiled leather...) and a few vanilla provenances (Drowned shipwrecks, Ashen Nether,
Pale End, Barrow ancient cities). These are ours: what a piece found in a Gearwright's Incursions structure is called,
so the name says where it came from. priority 20 (above Hallmarked's own 10 and the family 0); "chance" = how often the
place-name wins over the plain family material.

  drowned      pump station, sunken research lab                       0.7
  barrow       keep crypt, hermitage ossuary, chapel crypt/tomb, mineshaft dungeon   0.7
  brass_bound  research lab, specimen lab, research stations (sculk/proving/sunken quarters)          0.5
  flux_stained flux pocket, cult dig, thaumic minehead find, Thaumaturge crates/urns                  0.7
  scavenged    scavenger outposts/strongholds/scraps, concrete pads                                  0.6
  soot_black   Nether foundry, piglin hold vault                                                      0.7
Writes reality_incursions/materials/*.json + their lang lines into kubejs/assets (gearwrights lang file). Safe to re-run.
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_pass4_2a import w, OUT

RI = OUT.parent / "reality_incursions"
LANG = Path(__file__).resolve().parents[2] / "pack/overrides/kubejs/assets/reality_incursions/lang/en_us.json"
R, DW = "reality_incursions:chests/", "dying_world:chests/"
MATS = {
    "drowned": ("Drowned", 0.7, [R + "pump_station*", DW + "research_sunken_*"]),
    "barrow": ("Barrow", 0.7, [R + "castle_keep_crypt", R + "hermitage_ossuary", R + "chapel_crypt", R + "chapel_tomb",
                               DW + "mineshaft_dungeon"]),
    "brass_bound": ("Brass-bound", 0.5, [R + "research_lab*", R + "specimen_lab", DW + "research_sculk_*", DW + "research_proving_*"]),
    "flux_stained": ("Flux-stained", 0.7, [R + "flux_pocket", R + "cult_dig", R + "minehead_find_thaumic", R + "thaumaturge/*"]),
    "scavenged": ("Scavenged", 0.6, [DW + "scavenger_*", DW + "concrete_pad*"]),
    "soot_black": ("Soot-black", 0.7, [DW + "foundry", R + "piglin_hold_vault"]),
}


def main():
    lang = json.loads(LANG.read_text()) if LANG.exists() else {}
    for mid, (word, chance, tables) in MATS.items():
        key = f"reality_incursions.material.{mid}"
        w(RI / f"materials/{mid}.json", {"name": key, "tables": tables, "priority": 20, "chance": chance})
        lang[key] = word
    LANG.parent.mkdir(parents=True, exist_ok=True)
    LANG.write_text(json.dumps(lang, indent=2, ensure_ascii=False) + "\n")
    print(f"I-85: {len(MATS)} provenance materials")


if __name__ == "__main__":
    main()
