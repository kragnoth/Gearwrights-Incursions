#!/usr/bin/env python3
"""gen_i39.py - Incursions pass I-39: the four gate researchers and their found notes (lore: docs/lore_incursions.md).
Run after gen_i37, before `build.py data`. Safe to re-run.

1. Researchers - named master villagers (Xp 250, level 5, persistent) with fixed side-themed trades, one per research
   structure's start piece (placed on a covered floor cell, like gen_i14's staff):
     Foundation-Master Gale   toolsmith     proving grounds headframe   Guild    (Create, Creative Engineering)
     Surveyor Marsh           cartographer  sculk research site pit     Thaumic  (Thaumaturge)
     the Penitent             cleric        Nether station hall         Blood    (NeoVitae)
     Chandler Brandt          leatherworker sunken lab hub              Spirits  (Tarbound)
2. Found notes - written books in station chests via global loot modifiers (reality_incursions namespace):
   two per researcher in their own station's archive/quarters/lab chests, one Guild circular in the gate archives.
   35% per chest. Words used are pre-event: "the Convergence", "the thinning" (never Incursion/Hollow).
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nbtrw
import gen_i14 as I14
from gen_pass4_2a import w, OUT
from gen_pass9_29 import item, offer, EM
from nbtw import S as NS, I as NI, B as NB, L as NL

ST = OUT / "structure"
DP = OUT.parent                       # worldgen/datapack/data
RI = DP / "reality_incursions"

RESEARCHERS = {
    "gale": ("Foundation-Master Gale", "toolsmith", "station/proving/headframe", "plains", [
        offer(EM(18), item("create:precision_mechanism"), 3), offer(EM(6), item("create:electron_tube", 4), 6),
        offer(EM(8), item("creativeengineering:steel_ingot", 4), 8), offer(EM(10), item("create:schematic_and_quill"), 2),
        offer(EM(4), item("create:goggles"), 2)]),
    "marsh": ("Surveyor Marsh", "cartographer", "sculk_camp/pit", "plains", [
        offer(EM(6), item("thaumaturge:salis_mundus", 4), 8), offer(EM(5), item("thaumaturge:amber", 4), 8),
        offer(EM(8), item("thaumaturge:quicksilver", 2), 6), offer(EM(6), item("thaumaturge:scribing_tools"), 2),
        offer(EM(40), item("thaumaturge:primordial_pearl"), 1, item("minecraft:ender_pearl"))]),
    "penitent": ("the Penitent", "cleric", "station/nether/hall", "plains", [
        offer(EM(10), item("neovitae:blood_orb_weak"), 1), offer(EM(16), item("neovitae:activation_crystal_weak"), 1),
        offer(EM(12), item("neovitae:spiritus_gem_petty"), 2), offer(EM(2), item("neovitae:guide_book"), 1),
        offer(EM(3), item("minecraft:candle", 4), 6)]),
    "brandt": ("Chandler Brandt", "leatherworker", "station/sunken/hub", "swamp", [
        offer(EM(6), item("tarbound:blank_contract", 2), 6), offer(EM(4), item("tarbound:plant_wax", 8), 8),
        offer(EM(4), item("tarbound:tallow", 8), 8), offer(EM(8), item("tarbound:tar_bucket"), 3, item("minecraft:bucket")),
        offer(EM(3), item("minecraft:candle", 4), 6)]),
}


def researcher(name, prof, vtype, trades):
    return {"id": NS("minecraft:villager"), "PersistenceRequired": NB(1), "Xp": NI(250), "CustomName": NS(json.dumps(name)),
            "VillagerData": (10, {"type": NS(f"minecraft:{vtype}"), "profession": NS(f"minecraft:{prof}"), "level": NI(5)}),
            "Offers": (10, {"Recipes": NL(10, trades)})}


def place_researchers():
    names = {v[0] for v in RESEARCHERS.values()}
    for key, (name, prof, tpl, vtype, trades) in RESEARCHERS.items():
        p = ST / f"{tpl}.nbt"
        s = nbtrw.Struct(p.read_bytes())
        s.ents = [e for e in s.ents if json.loads(e["nbt"][1].get("CustomName", (8, '""'))[1] or '""') not in names]
        cells = I14.spots(s)
        if not cells: raise SystemExit(f"no floor cell for {name} in {tpl}")
        x, y, z = cells[-1]
        s.entity(x + .5, y, z + .5, researcher(name, prof, vtype, trades))
        p.write_bytes(s.bytes())


def page(t): return json.dumps({"text": t})


NOTES = {  # id: (title, author, pages, chest tables)
    "gale_foundation_log": ("Foundation Log, Gate Three", "Gale", [
        "Poured the last ring of footings today. Forty tons of steel and not a hair out of true. The masters walked the rim "
        "and called it the finest work since the old aqueducts.\n\nThe ground under it hums. The surveyors say that's normal.",
        "Note to self: ask Marsh what 'normal' means to a surveyor.\n\nOrder more bracing. Order a lot more bracing."],
        ["research_proving_archive", "research_proving_quarters"]),
    "gale_bracing_memo": ("Memorandum on Bracing", "Gale", [
        "To the Convergence Board.\n\nA gate is a hole, and a hole is only as safe as its frame. Give me steel, coke and a "
        "decent foundry and I will hold the worlds apart while we look through them.",
        "Give me committees and I will give you a hole."],
        ["research_proving_archive", "research_proving_lab"]),
    "marsh_vis_survey": ("Field Survey: Vis Counts", "Marsh", [
        "Readings at the eastern stake have doubled since the gate's first test. The grass has started leaning toward it, "
        "all of it, like a field in a wind that isn't blowing.\n\nI have taken to sleeping with my boots on.",
        "The salts tell the truth even when the instruments argue. Something is pooling here. Not leaking out. Pooling in."],
        ["research_sculk_archive", "research_sculk_lab"]),
    "marsh_unsent_letter": ("Letter, Unsent", "Marsh", [
        "Gale thinks it can be bolted shut. The Penitent thinks it must be paid for. Brandt won't say what he thinks, only "
        "who he's been talking to.",
        "I think it can be learned, and anything learned can be used. That frightens me less than it should."],
        ["research_sculk_archive", "research_sculk_quarters"]),
    "penitent_vigil": ("Vigil Notes", "the Penitent", [
        "We took the heat of this place to warm our engines. Every pound of it was owed to someone.",
        "I keep the lamp lit for the crew. The Guild calls it superstition. The lamp has not gone out since the second gate "
        "opened, and I have not refilled it."],
        ["research_nether_archive", "research_nether_quarters"]),
    "penitent_payment": ("On Payment", "the Penitent", [
        "Nothing crosses for free. Not heat, not ore, not knowledge.\n\nIf the Convergence comes, it will come to collect, "
        "and it will take whatever we have not already given.",
        "Better we choose what to give."],
        ["research_nether_archive", "research_nether_lab"]),
    "brandt_ledger": ("Chandler's Ledger", "Brandt", [
        "Wax for the seals: 40 lb.\nTar for the hull joins: 6 barrels.\nCandles for the specimen room: as many as they'll "
        "burn, which is more every week.",
        "The things in the tanks prefer candlelight. They go still in it.\n\nListening."],
        ["research_sunken_archive", "research_sunken_store"]),
    "brandt_torn_page": ("Torn Page", "Brandt", [
        "The machine spirits aren't coming through the gates. They were always between. The gates only made the walls thin "
        "enough to hear them bargaining.",
        "I've started answering."],
        ["research_sunken_archive", "research_sunken_quarters"]),
    "guild_circular_7": ("Convergence Board, Circular No. 7", "the Gearwright's Guild", [
        "All stations: progress toward the Convergence is ahead of schedule.\n\nReports of 'thinning', leaning grass, warm "
        "stone and voices in the boiler rooms are to be logged and filed, not discussed.",
        "Morale is a structural material."],
        ["research_gate_nether_archive", "research_gate_end_archive"]),
}


def notes():
    mod_dir = RI / "loot_modifiers"
    if mod_dir.exists():
        for f in mod_dir.glob("note_*.json"): f.unlink()
    ids = []
    for nid, (title, author, pages, tables) in NOTES.items():
        w(RI / f"loot_table/notes/{nid}.json", {"type": "minecraft:chest", "pools": [{"rolls": 1, "entries": [{
            "type": "minecraft:item", "name": "minecraft:written_book", "functions": [{"function": "minecraft:set_components",
            "components": {"minecraft:written_book_content": {"title": {"raw": title}, "author": author, "resolved": True,
                                                              "pages": [page(t) for t in pages]}}}]}],
            "conditions": [{"condition": "minecraft:random_chance", "chance": 0.35}]}]})
        w(mod_dir / f"note_{nid}.json", {"type": "neoforge:add_table", "conditions": [{"condition": "minecraft:any_of", "terms": [
            {"condition": "neoforge:loot_table_id", "loot_table_id": f"dying_world:chests/{t}"} for t in tables]}],
            "table": f"reality_incursions:notes/{nid}"})
        ids.append(f"reality_incursions:note_{nid}")
    g = DP / "neoforge/loot_modifiers/global_loot_modifiers.json"
    j = json.loads(g.read_text())
    j["entries"] = [e for e in j["entries"] if not e.startswith("reality_incursions:note_")] + ids
    w(g, j)
    return len(ids)


def main():
    place_researchers()
    n = notes()
    print(f"I-39: 4 researchers placed (Gale, Marsh, the Penitent, Brandt); {n} found notes in station chests")


if __name__ == "__main__":
    main()
