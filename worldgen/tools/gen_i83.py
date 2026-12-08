#!/usr/bin/env python3
"""gen_i83.py - Incursions pass I-83: Hallmarked wealth bands for our own chests (Hallmarked 1.21 workmanship/charms).

Kragnoth: Asheron's Call-style treasure in Hallmarked, fitted to Gearwright's Incursions. Hallmarked's loot_odds play
AC's "wealth rating": per-table luck that tips grade odds AND skews workmanship rolls inside each grade's band; a
cap_shift lets crude materials found there exceed their tier cap (AC: special chests break the usual brackets).
The pack's LuckFactor is 0.3, so +1 luck ~ x1.3 Journeyman / x1.6 Masterwork / x1.9 Gearwrought weight.

Bands (non-overlapping: every matching entry ADDS, so each table appears once). Nether/End tables also get Hallmarked's
dimension regions (+1 / +2) on top.
  remnants  -1    tier-A scraps: abandoned houses/camps, log cabins, outposts, weathered houses, concrete-pad scraps
  (0)             landmarks, spawner rooms, mineshaft rooms, minehead store/dig/cache, Tarbound cabins (no file)
  delves    +0.5  dig finds, crypts, lairs, cult dig, themed sites, scavenger strongholds, research stations
  hoards    +1    ossuary, keep armory, stronghold treasure, piglin hold vault, foundry, sculk lab / archive
  vaults    +1.5, cap_shift 1   lab director's office, pump control room, keep crypt, proving breeze vault, End elytra
Writes reality_incursions/loot_odds/*.json (Hallmarked loads loot_odds from every namespace). Safe to re-run.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_pass4_2a import w, OUT

RI = OUT.parent / "reality_incursions"
DW, R = "dying_world:chests/", "reality_incursions:chests/"

BANDS = {
    "remnants": (-1.0, 0, [
        "gearwrights:chests/abandoned/*", "environmental:chests/log_cabin", "minecraft:chests/abandoned_camp_*",
        "minecraft:chests/pillager_outpost", "kaisyn:outpost/*", R + "chestnut_weathered_house", R + "grove_weathered_house",
        R + "scholar_house", R + "derelict_conservatory", DW + "concrete_pad_scraps", DW + "scavenger_scraps", DW + "cabin"]),
    "delves": (0.5, 0, [
        R + "minehead_find_*", R + "chapel_crypt", R + "chapel_tomb", R + "specimen_lab", R + "flux_pocket", R + "brood_warren",
        R + "slag_sump", R + "cult_dig", R + "hermitage", R + "castle_keep", R + "research_lab", R + "pump_station",
        R + "thaumaturge/*_rare", DW + "mineshaft_dungeon", DW + "lighthouse", DW + "smithy", DW + "digsite_finds_*",
        DW + "scavenger_outpost", DW + "scavenger_stronghold_other", DW + "scavenger_stronghold_bridge",
        DW + "scavenger_stronghold_stable", DW + "research_sunken_*", DW + "research_proving_lab", DW + "research_proving_archive",
        DW + "research_proving_engine", DW + "research_proving_store", DW + "research_proving_supply", DW + "research_proving_quarters",
        DW + "research_sculk_quarters", DW + "research_sculk_engine", DW + "research_sculk_store",
        DW + "research_nether_*", DW + "research_gate_nether_*", DW + "research_gate_end_*",
        DW + "research_end_lab", DW + "research_end_archive", DW + "research_end_engine", DW + "research_end_store",
        DW + "research_end_quarters", "gearwrights:chests/landmark/crypt"]),
    "hoards": (1.0, 0, [
        R + "hermitage_ossuary", R + "castle_keep_armory", R + "piglin_hold_vault", DW + "scavenger_stronghold_treasure",
        DW + "foundry", DW + "research_sculk_lab", DW + "research_sculk_archive"]),
    "vaults": (1.5, 1, [
        R + "research_lab_director", R + "pump_station_control", R + "castle_keep_crypt", DW + "research_proving_breeze",
        DW + "research_end_elytra"]),
}


def main():
    seen = {}
    for name, (luck, shift, tables) in BANDS.items():
        for t in tables:
            assert t not in seen, f"{t} in {seen[t]} and {name}"
            seen[t] = name
        w(RI / f"loot_odds/{name}.json", {"name": f"reality_incursions:{name}", "tables": tables, "luck": luck, "cap_shift": shift})
    # catch wildcard overlaps between bands (every match adds)
    exact = [t for t in seen if not t.endswith("*")]
    for t in exact:
        hits = [b for b, (_, _, ts) in BANDS.items() for p in ts if p.endswith("*") and t.startswith(p[:-1])]
        assert not hits or hits == [seen[t]], f"{t} also matched by wildcard in {hits}"
    print("I-83: loot_odds " + ", ".join(f"{n} {l:+} ({len(ts)})" for n, (l, _, ts) in BANDS.items()))


if __name__ == "__main__":
    main()
