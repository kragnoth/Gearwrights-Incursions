#!/usr/bin/env python3
"""gen_i43.py - Incursions pass I-43: found notes for the chapel, the minehead and the scholar's house
(lore: docs/lore_incursions.md, Timeline + Place lore). Run after gen_i42, before `build.py data`. Safe to re-run.

- Written books like I-39's, but on our own chest tables: global loot modifiers reality_incursions:lore_<id>
  (prefix lore_ so gen_i39's note_ cleanup leaves them alone), 35% per chest unless marked sure.
- Minehead finds: gen_i42 puts a barrel beside each find; its table minehead_find_<kind> = that find's note (always)
  + a cache roll.
- Scholar's house (plague_house.nbt): its chest moves from minecraft:chests/village/village_plains_house to
  reality_incursions:chests/scholar_house (same village loot + his notes), so village houses stay untouched.
Pre-event words only (the Convergence, the thinning, soft ground); never Incursion/Hollow.
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nbtrw
from gen_pass4_2a import w, OUT

DP = OUT.parent
RI = DP / "reality_incursions"
CH = lambda n: f"reality_incursions:chests/{n}"

NOTES = {  # id: (title, author, pages, chest tables, chance)
    # chapel
    "chapel_order_of_service": ("Order of Service, Eve of the Gate", "Sexton Ivo", [
        "West side: the Penitent's vigil, lamps lit, no bell.\nEast side: Surveyor Marsh asks that the congregation not "
        "touch the brass instruments on the altar rail.",
        "Hymn 40 is struck from the book until further notice. The station men say the organ answers it from the crypt."],
        [CH("chapel_crypt")], .35),
    "chapel_complaint": ("A Complaint to the Parish", "a parishioner", [
        "I do not mind the surveyor's stakes in the east aisle. I do not mind the Penitent's basin in the west.\n\nI mind "
        "that they no longer sit on the same side, and that the children have started choosing.",
        "Which side is the Guild's, Sexton? Asking for the children."],
        [CH("chapel_crypt")], .35),
    "chapel_burial_register": ("Burial Register, Station Crews", "Sexton Ivo", [
        "Tobin, riveter, Gate One. Fell.\nAlder, stoker, Gate Two. Heat-sick.\nMerrow, diver, the lab. Drowned dry - no water "
        "in him at all.\nUnnamed, Gate Three. The Guild sent the coffin already sealed.",
        "I have stopped asking the Guild what happened. I have started asking the dead, and the Penitent says that is "
        "worse."],
        [CH("chapel_crypt"), CH("chapel_tomb")], .35),
    "chapel_epitaph": ("Epitaph (copied from the north tomb)", "Sexton Ivo", [
        "HERE LIES ONE WHO OPENED NOTHING.\n\nThe stone was here before the chapel. We built the crypt around it. Nobody "
        "remembers whose it is, and the Guild has asked us not to find out."],
        [CH("chapel_tomb")], .5),
    # minehead
    "mine_foreman_daybook": ("Foreman's Daybook", "Foreman Pike", [
        "Seam's good. Iron in the east drift, copper where the stakes said. Guild pays on time, which is new.",
        "Men won't take the night shift at the survey probes. Say the rock is warm at the face and there's a draught where "
        "there's no way for air to come from. Told them that's the Guild's business. It is. I just don't like it."],
        [CH("minehead_store")], .35),
    "mine_survey_order": ("Survey Order No. 41", "the Gearwright's Guild", [
        "Drive the probe toward the stake marked in red. Do not widen it.\n\nReport anything that is not rock, ore, water "
        "or gas. If you are not sure whether it is rock, it is not rock.",
        "Finds are Guild property and are to be logged, sealed and not discussed. Bonus paid on sealing."],
        [CH("minehead_cache"), CH("minehead_dig")], .35),
    "mine_excavation_report": ("Excavation Report, Bench 3", "Surveyor's clerk", [
        "Cleared to the shape at forty feet. It sits in the rock the way a seed sits in an apple - the hill grew around it, "
        "not over it.",
        "No tool marks. No date we can give it. Marsh's notes call this a soft spot. I would call it a place somebody "
        "already dug, a very long time ago, and filled back in."],
        [CH("minehead_dig")], .5),
    # minehead finds (barrel beside each find, always)
    "find_obelisk": ("Sketch: The Black Shape", "Surveyor's clerk", [
        "Obsidian, but warm to the hand. Weeps at the edges like the crying kind.\n\nIt points straight up. Every compass "
        "in the camp points at it, which compasses should not do."], ["minehead_find_obelisk"], 1),
    "find_geode": ("Note Left on the Geode", "Foreman Pike", [
        "It rings when the winding engine runs. The men hum back without meaning to. Told them to stop. They don't know "
        "they're doing it."], ["minehead_find_geode"], 1),
    "find_fossil": ("Bones", "Surveyor's clerk", [
        "Not a beast anyone here knows. The ribs open toward the north stake, as if it died reaching for the same place "
        "the Guild is digging toward."], ["minehead_find_fossil"], 1),
    "find_thaumic": ("Stake 9", "Marsh", [
        "So this is where the vis goes when the counts drop. Not out. Down. Into this.\n\nThe stone is carved, and older "
        "than the hill. Somebody surveyed this place before me. They used better instruments."], ["minehead_find_thaumic"], 1),
    "find_blood": ("At the Ring", "the Penitent", [
        "Someone paid here before us. The stones still remember the weight of it.\n\nI will not ask the Guild whose debt this "
        "was. I already know whose it will be."], ["minehead_find_blood"], 1),
    "find_spirits": ("Scrawled on a Cask", "Brandt", [
        "They've been bargaining down here longer than we've been digging. The tar is the table. I left a candle. It was "
        "taken. Fair trade."], ["minehead_find_spirits"], 1),
    "find_guild": ("Pencilled on a Gauge Card", "Gale", [
        "These are our tolerances. Our cut, our pitch, our brass. Nobody in the Guild made this - it was in the rock "
        "before the Guild had a charter.\n\nBurn this card."], ["minehead_find_guild"], 1),
    # the scholar (plague house)
    "scholar_resignation": ("Resignation, Third Draft", "E. Hesketh", [
        "To the Convergence Board.\n\nI have kept the Guild's archive for twenty-two years. I have filed every report you "
        "asked me to file and not discuss. I can no longer tell which of them I am filing and which I am hiding.",
        "Please accept my resignation. Please do not send anyone to collect the archive. It is safer with me."],
        [CH("scholar_house")], .6),
    "scholar_index": ("An Index of Thin Places", "E. Hesketh", [
        "Gate One, the stake field (Marsh's).\nThe chapel crypt, under the north tomb.\nThe mine benches at forty feet.\n"
        "Every place a compass points wrong.",
        "They are not new. The Board thinks it is making the Convergence. I think it is finding where the last one was."],
        [CH("scholar_house")], .6),
}


def page(t): return json.dumps({"text": t})


def main():
    mods = RI / "loot_modifiers"
    for f in mods.glob("lore_*.json") if mods.exists() else (): f.unlink()
    ids = []
    for nid, (title, author, pages, tables, chance) in NOTES.items():
        entry = {"rolls": 1, "entries": [{"type": "minecraft:item", "name": "minecraft:written_book", "functions": [
            {"function": "minecraft:set_components", "components": {"minecraft:written_book_content": {
                "title": {"raw": title}, "author": author, "resolved": True, "pages": [page(t) for t in pages]}}}]}]}
        if chance < 1: entry["conditions"] = [{"condition": "minecraft:random_chance", "chance": chance}]
        w(RI / f"loot_table/notes/{nid}.json", {"type": "minecraft:chest", "pools": [entry]})
        if nid.startswith("find_"):                       # barrel table beside the find: the note + a cache roll
            w(RI / f"loot_table/chests/{tables[0]}.json", {"type": "minecraft:chest", "pools": [
                {"rolls": 1, "entries": [{"type": "minecraft:loot_table", "value": f"reality_incursions:notes/{nid}"}]},
                {"rolls": 1, "entries": [{"type": "minecraft:loot_table", "value": CH("minehead_cache")}]}]})
            continue
        w(mods / f"lore_{nid}.json", {"type": "neoforge:add_table", "conditions": [{"condition": "minecraft:any_of", "terms": [
            {"condition": "neoforge:loot_table_id", "loot_table_id": t} for t in tables]}], "table": f"reality_incursions:notes/{nid}"})
        ids.append(f"reality_incursions:lore_{nid}")
    g = DP / "neoforge/loot_modifiers/global_loot_modifiers.json"
    j = json.loads(g.read_text())
    j["entries"] = [e for e in j["entries"] if not e.startswith("reality_incursions:lore_")] + ids
    w(g, j)
    # the scholar's chest gets its own table (village loot + his notes via the modifiers above)
    w(RI / "loot_table/chests/scholar_house.json", {"type": "minecraft:chest", "pools": [
        {"rolls": 1, "entries": [{"type": "minecraft:loot_table", "value": "minecraft:chests/village/village_plains_house"}]}]})
    p = OUT / "structure/landmarks/plague_house.nbt"
    s = nbtrw.Struct(p.read_bytes()); n = 0
    for pos, (name, props, nbt) in list(s.b.items()):
        if nbt and "LootTable" in nbt[1]:
            d = dict(nbt[1]); d["LootTable"] = (8, CH("scholar_house")); s.b[pos] = (name, props, (10, d)); n += 1
    p.write_bytes(s.bytes())
    print(f"I-43: {len(NOTES)} notes ({len(ids)} via loot modifiers, {len(NOTES) - len(ids)} find barrels); scholar chests retargeted: {n}")


if __name__ == "__main__":
    main()
