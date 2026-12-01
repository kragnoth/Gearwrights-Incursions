#!/usr/bin/env python3
"""gen_i51.py - Incursions pass I-51: quests for the new content.

Two new FTB Quests chapters (written straight into pack/overrides/config/ftbquests/quests, like ce_chapter_i17.py):
  Thin Places (Foundations, after Into the Depths): the scholar, minehead, chapel, survey camps, the research gates and
    the four researchers' sites (Gale / Marsh / the Penitent / Brandt), the Nether foundry, the piglin hold, the End
    station, then 'The Convergence' and the four exclusive choices (completed by taking that faction's keystone).
  Salt and Vis (Arcana): a Thaumaturge chapter, salis mundus to the primordial pearl.
Datapack (worldgen/datapack): hidden advancements reality_incursions:faction/<side> (granted while the player carries
the faction_<side> tag the keystone sets) for the choice quests; structure tags reality_incursions:{fortified_holds,
scouting_sites,research_gates} for quests (fortified_holds: the I-49 hold milestone).
Run after gen_i49 (regen order); safe to re-run (fixed ids, replaces its own chapters and lang lines).
Facts checked: Thaumaturge recipes from datapack_workbench (dust triggers: bookshelf -> Thaumonomicon, crafting table ->
arcane workbench, cauldron -> crucible, infusion altar multiblock -> matrix; thaumium = iron catalyst + praecantatio +
terra; smelter = crucible + furnace + brass plates; wand = 2 iron caps + stick); items in the server registry; structure
ids in the built datapack; FTB Quests 2101.1.39 structure tasks take '#tags'.
"""
import json, re, sys, zlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent / "quests"))
from gen_pass4_2a import w, OUT
import snbt
from snbt import Num

ROOT = Path(__file__).resolve().parents[2]
Q = ROOT / "pack/overrides/config/ftbquests/quests"
RI = OUT.parent / "reality_incursions"

def hexid(*parts):
    # top bit clear: FTB Quests parses ids with Long.parseLong(hex, 16), so an id starting 8-F breaks (I-55)
    return f"{zlib.crc32(('|'.join(parts)).encode()) & 0x7FFFFFFF:08X}{zlib.crc32(('#'.join(parts)).encode()):08X}"

# cross-chapter anchors
LAY_OF_LAND = "7541C864FF992537"   # Wilds & Ruins root
THROUGH_GATE = "070E24F3E92D4B6F"  # entering the Nether
THE_END = "244DF6AF8B1FC0A4"       # entering the End
IRON = "2341219980923606"          # Iron Resolve (Awakening)

def xp(n): return ("xp", n)
def pts(tree, n): return ("pts", tree, n)
def item(i, n=1): return ("item", i, n)
def give(i, n=1, comp=None): return ("give", i, n, comp)
def potion(p, n=1): return ("give", "minecraft:potion", n, {"minecraft:potion_contents": {"potion": p}})
def struct(s): return ("structure", s)
def adv(a): return ("advancement", a)
def check(): return ("checkmark",)

# quest = dict(key, title, sub, desc[], icon, deps[keys or raw ids], tasks[], rewards[], x, y, extra{})
THIN = "thin_places"
THIN_Q = [
    dict(key="root", title="The Thinning", sub="Leaning grass. Warm stone.", icon="minecraft:ender_eye", deps=[LAY_OF_LAND],
         tasks=[check()], rewards=[xp(50)], x=0, y=0, extra={"shape": "hexagon", "size": 1.5},
         desc=["Out here people talk about places where the world &egives&r a little: grass that leans with no wind, stone "
               "that stays warm at night, voices in the boiler rooms.",
               "The Gearwright's Guild calls what it is building toward &6the Convergence&r. Its research gates are opening "
               "doors to the Nether and the End, and every one that opens thins the world a little more.",
               "{@pagebreak}",
               "Find the places where it shows. Each one you enter is a &6Tinkerer's Ledger&r entry and points in the "
               "&eConvergence&r skill tree, which ends in a choice between the four researchers behind the gates."]),
    dict(key="scholar", title="Index of Thin Places", sub="The scholar's house", icon="minecraft:lectern", deps=["root"],
         tasks=[struct("dying_world:scholar_house")], rewards=[xp(100)], x=2, y=-2,
         desc=["E. Hesketh was a Guild archivist until the gates. Resigned, moved out here, and started keeping an index of "
               "every place a compass points wrong.",
               "Find the Reclusive Scholar's house. The scholar trades, and the shelves are worth reading."]),
    dict(key="minehead", title="The Minehead", sub="Survey shafts at the soft spots", icon="minecraft:iron_pickaxe",
         deps=["scholar"], tasks=[struct("reality_incursions:minehead")], rewards=[xp(100)], x=4, y=-2.875,
         desc=["The Guild sank survey mines at every soft spot on Marsh's map. Most of them are honest ore mines, and the "
               "miners are glad of company.",
               "A few dug into things that were there before the hills: an obsidian shape with no tool marks, a geode that "
               "rings, bones nobody can name. Those excavations were logged and sealed. Mostly."]),
    dict(key="camp", title="Survey Camp", sub="A Guild scouting site", icon="minecraft:spyglass", deps=["scholar"],
         tasks=[struct("#reality_incursions:scouting_sites")], rewards=[xp(75)], x=4, y=-1.125,
         desc=["Tents, stakes and a surveyor's table. The Guild's scouts are mapping the thin ground faster than anyone can "
               "explain it."]),
    dict(key="chapel", title="The Chapel", sub="Two transepts, one roof", icon="minecraft:bell", deps=["minehead"],
         tasks=[struct("reality_incursions:chapel")], rewards=[xp(150)], x=6, y=-2,
         desc=["The station crews' parish chapel. Sexton Ivo keeps it, and keeps out of the argument.",
               "The west transept is the Penitent's vigil. The east is Marsh's survey office. The crypt holds the station "
               "dead, and there are more of them every year."]),
    dict(key="gate", title="Gate One", sub="A research gate", icon="minecraft:obsidian", deps=["root"],
         tasks=[struct("#reality_incursions:research_gates")], rewards=[xp(150)], x=2, y=1.75,
         desc=["A Guild research gate: forty tons of steel around a hole in the world, staffed and running.",
               "Foundation-Master Gale broke ground on the first of them nine years ago. The ground under every one of "
               "them hums."]),
    dict(key="gale", title="Foundation-Master Gale", sub="The proving grounds", icon="create:cogwheel", deps=["gate"],
         tasks=[struct("dying_world:proving_grounds")], rewards=[xp(150), pts("convergence", 1)], x=5, y=0,
         desc=["Gale dug the gate foundations and trusts nothing that isn't bolted down.",
               "His answer to the thinning: finish the work properly. Brace the gates with machinery and order, and the "
               "Convergence can be controlled.",
               "Find him at the proving grounds. He trades, bluntly."]),
    dict(key="marsh", title="Surveyor Marsh", sub="The sculk research site", icon="thaumaturge:salis_mundus",
         deps=["gate"], tasks=[struct("dying_world:sculk_research_site")], rewards=[xp(150), pts("convergence", 1)],
         x=5, y=1.75,
         desc=["Marsh's vis counts found the soft ground in the first place, twelve years ago.",
               "Marsh's answer: understand the thinning and channel it. Taint is only power that nobody understands yet.",
               "Find the surveyor at the sculk research site, uneasy and still curious."]),
    dict(key="penitent", title="The Penitent", sub="The Nether station", icon="neovitae:blood_orb_weak",
         deps=["gate", THROUGH_GATE], tasks=[struct("dying_world:research_nether")],
         rewards=[xp(200), pts("convergence", 1)], x=5, y=3.5,
         desc=["Chaplain and physician to the Nether station crew since Gate Two.",
               "The Penitent's answer: atonement. What the gates took must be paid back in life; bind the breach with "
               "sacrifice and ritual.",
               "Find the station on a Nether cavern floor. Bring something to give."]),
    dict(key="brandt", title="Chandler Brandt", sub="The sunken lab", icon="tarbound:tar_bucket", deps=["gate"],
         tasks=[struct("dying_world:sunken_research_lab")], rewards=[xp(200), pts("convergence", 1)], x=5, y=5.25,
         desc=["Brandt supplied the wax, tar and candles for the End gate, and stayed on at the sunken lab where the "
               "specimens float.",
               "Brandt's answer: the machine spirits already live between worlds. Bargain with them.",
               "Find the lab under the sea. Answer politely."]),
    dict(key="foundry", title="The Nether Foundry", sub="A contained specimen", icon="minecraft:blast_furnace",
         deps=["root", THROUGH_GATE], tasks=[struct("dying_world:nether_foundry")], rewards=[xp(150)], x=2, y=4.375,
         desc=["The Guild's research foundry in the Nether, staffed and working. The blaze spawner in the middle is not a "
               "mistake: it is a specimen, and they would like it back in one piece."]),
    dict(key="hold", title="The Piglin Hold", sub="Older than the Guild", icon="minecraft:gilded_blackstone",
         deps=["root", THROUGH_GATE], tasks=[struct("reality_incursions:piglin_hold")], rewards=[xp(250)], x=2, y=6.125,
         desc=["A native piglin hold built into a nether fortress far older than any gate. The Guild gives it a wide berth.",
               "Wither skeletons walk the outer decks, blazes nest in the towers, and the piglins in the bastion guard a "
               "vault of smithing templates. Blaze rods for your boilers start here."]),
    dict(key="end", title="The End Station", sub="Gate Three", icon="minecraft:purpur_block", deps=["gate", THE_END],
         tasks=[struct("dying_world:research_end")], rewards=[xp(250)], x=8, y=5.25,
         desc=["The furthest the Guild has gone: a staffed station out on the End islands, cages and all.",
               "Whatever comes through Gate Three is studied here first."]),
    dict(key="convergence", title="The Convergence", sub="Scheduled within the year", icon="minecraft:nether_star",
         deps=["gale", "marsh", "penitent", "brandt"], tasks=[check()], rewards=[xp(300)], x=8, y=2.625,
         extra={"shape": "gear", "size": 1.6},
         desc=["You have met all four of them. They used to be one research team. They stopped agreeing a year ago.",
               "The Convergence is coming either way. What is still open is whose answer the world gets.",
               "{@pagebreak}",
               "In the &eConvergence&r skill tree, each branch ends in one researcher's keystone. You may take &conly "
               "one&r: it grants that side's reward and its researcher's own unique, and the others close for good.",
               "Take a keystone to complete one of the four quests that follow."]),
]
SIDES = [  # side, keystone, researcher, icon, y, answer line, blame line (hindsight; lore_incursions.md drafts)
    ("guild", "Gale's Bracing", "Gale", "create:cogwheel", 0,
     "You side with the engineers. Brace the gates, hold the worlds apart, and let the Guild finish what it started.",
     "The Guild built a door and called it a window."),
    ("thaumic", "Marsh's Survey", "Marsh", "thaumaturge:salis_mundus", 1.75,
     "You side with the survey. Understand the thinning first; then use it.",
     "Marsh's survey found every crack, and the Board pried them open."),
    ("blood", "the Penitent's Vigil", "the Penitent", "neovitae:blood_orb_weak", 3.5,
     "You side with the vigil. What the gates took will be paid back, in life, and gladly.",
     "The Penitent paid, and the payment was accepted. That was the breach."),
    ("spirits", "Brandt's Bargain", "Brandt", "tarbound:tar_bucket", 5.25,
     "You side with the bargain. The spirits were always between; someone has to answer them.",
     "Brandt let them in to haggle, and they never left the table."),
]
for side, key, who, icon, y, ans, blame in SIDES:
    THIN_Q.append(dict(key=side, title=key.replace("the P", "The P"), sub=f"Follow {who}", icon=icon, deps=["convergence"],
                       tasks=[adv(f"reality_incursions:faction/{side}")], rewards=[xp(500)], x=10.5, y=y,
                       extra={"optional": True},
                       desc=[ans, f"Take the &6{key}&r keystone in the Convergence tree.",
                             "{@pagebreak}", f"&7&oWritten afterwards, by people who lived through it:",
                             f"&7&o\"{blame}\""]))

T = "thaumaturge:"
SALT = "salt_and_vis"
SALT_Q = [
    dict(key="salis", title="Salis Mundus", sub="The salt of the world", icon=T + "salis_mundus", deps=[IRON],
         tasks=[item(T + "salis_mundus")], rewards=[xp(50)], x=0, y=0, extra={"shape": "hexagon", "size": 1.5},
         desc=["Marsh's field notes start with a pinch of grey salt that will not lie still in the palm.",
               "Make some &eSalis Mundus&r (look its recipe up in JEI). Almost everything in thaumaturgy starts with it."]),
    dict(key="amber", title="Amber", icon=T + "amber", deps=["salis"], tasks=[item(T + "amber", 4)], rewards=[xp(40)],
         x=0, y=-1.75, extra={"optional": True}, desc=["Amber ore shows up in stone like old honey. Mine some."]),
    dict(key="quicksilver", title="Quicksilver", icon=T + "quicksilver", deps=["salis"], tasks=[item(T + "quicksilver", 4)],
         rewards=[xp(40)], x=0, y=1.75, extra={"optional": True},
         desc=["Cinnabar ore gives up quicksilver. Thaumaturgy goes through a lot of it."]),
    dict(key="book", title="The Thaumonomicon", sub="Read the margins too", icon=T + "thaumonomicon", deps=["salis"],
         tasks=[item(T + "thaumonomicon")], rewards=[xp(100), pts("arcana", 1)], x=2, y=0,
         desc=["Right-click a bookshelf with Salis Mundus and it binds itself into the &eThaumonomicon&r. The salts only "
               "take once you're ready for them.",
               "From here on the book is your guide: research unlocks each step of this chapter."]),
    dict(key="greatwood", title="Greatwood", icon=T + "log_greatwood", deps=["book"], tasks=[item(T + "log_greatwood", 8)],
         rewards=[xp(40)], x=2, y=-1.75, extra={"optional": True},
         desc=["Greatwood trees grow tall and dark in old forests. Their timber holds vis better than oak."]),
    dict(key="silverwood", title="Silverwood", icon=T + "log_silverwood", deps=["book"],
         tasks=[item(T + "log_silverwood", 8)], rewards=[xp(60)], x=2, y=1.75, extra={"optional": True},
         desc=["Silverwood is rarer and paler. Some of the trees grow around a knot of raw vis."]),
    dict(key="workbench", title="Arcane Workbench", icon=T + "arcane_workbench", deps=["book"],
         tasks=[item(T + "arcane_workbench")], rewards=[xp(75)], x=4, y=-0.875,
         desc=["Once the book has taught you the first steps, Salis Mundus on a crafting table turns it into an "
               "&eArcane Workbench&r. It crafts with vis drawn from the aura around it."]),
    dict(key="wand", title="A Simple Wand", icon=T + "wand", deps=["book"], tasks=[item(T + "wand")], rewards=[xp(75)],
         x=4, y=0.875, desc=["Two iron caps (five iron nuggets each) and a stick. Not much of a wand, but it holds vis."]),
    dict(key="goggles", title="Goggles of Revealing", icon=T + "goggles_revealing", deps=["workbench"],
         tasks=[item(T + "goggles_revealing")], rewards=[xp(75)], x=6, y=-2.625,
         desc=["See the aspects in things, and the aura in the air. Marsh never took them off."]),
    dict(key="crucible", title="The Crucible", icon=T + "crucible", deps=["wand"], tasks=[item(T + "crucible")],
         rewards=[xp(75)], x=6, y=0.875,
         desc=["Research alchemy, then sprinkle Salis Mundus on a cauldron: it becomes a &eCrucible&r. Fill it with water, "
               "heat it from below, and it boils whatever you throw in down to essentia."]),
    dict(key="gold_caps", title="Gold Caps", icon=T + "wand_cap_gold", deps=["wand"], tasks=[item(T + "wand_cap_gold", 2)],
         rewards=[xp(75)], x=6, y=2.625, desc=["Better conductors. A wand with gold caps wastes less of what it draws."]),
    dict(key="thaumium", title="Thaumium", sub="Metal that remembers", icon=T + "ingot_thaumium", deps=["crucible"],
         tasks=[item(T + "ingot_thaumium", 4)], rewards=[xp(150), pts("arcana", 1)], x=8, y=0.875,
         desc=["Drop an iron ingot into a crucible holding &ePraecantatio&r and &eTerra&r essentia and it comes out "
               "thaumium. Tools, armour and the better caps are all made of it."]),
    dict(key="jars", title="Essentia Jars", icon=T + "jar_normal", deps=["workbench", "crucible"],
         tasks=[item(T + "jar_normal", 4)], rewards=[xp(75)], x=8, y=-0.875,
         desc=["Essentia has to be kept somewhere. Warded jars hold one aspect each; label them."]),
    dict(key="smelter", title="Essentia Smelter", icon=T + "smelter_basic", deps=["jars"], tasks=[item(T + "smelter_basic")],
         rewards=[xp(100)], x=10, y=-0.875,
         desc=["A crucible, a furnace and brass plates at the arcane workbench. The smelter burns items down to essentia "
               "without the mess, and leaks a little flux doing it."]),
    dict(key="alembic", title="Alembic", icon=T + "alembic", deps=["smelter"], tasks=[item(T + "alembic", 2)],
         rewards=[xp(100)], x=12, y=-0.875, desc=["Alembics on top of a smelter catch the essentia and pass it on. Distil it down."]),
    dict(key="infusion", title="Infusion", sub="Hold it all in balance", icon=T + "infusion_matrix", deps=["thaumium"],
         tasks=[item(T + "infusion_matrix")], rewards=[xp(200), pts("arcana", 1)], x=10, y=0.875,
         desc=["Build the infusion altar the book describes, then sprinkle Salis Mundus on it to wake the &eInfusion "
               "Matrix&r. Items on the pedestals around it are infused into the one in the middle.",
               "Keep the altar symmetrical and the room tidy, or the instability will tidy it for you."]),
    dict(key="thaumium_caps", title="Thaumium Caps", icon=T + "wand_cap_thaumium", deps=["infusion"],
         tasks=[item(T + "wand_cap_thaumium", 2)], rewards=[xp(150)], x=12, y=0.875,
         desc=["Thaumium caps are infused, not just cast. Marsh's own wand had them."]),
    dict(key="golems", title="Golemancy", icon=T + "golem_bell", deps=["infusion"], tasks=[item(T + "golem_bell")],
         rewards=[xp(150)], x=12, y=2.625,
         desc=["Golems do the hauling and the harvesting. The bell tells them what to do and where."]),
    dict(key="void", title="Void Metal", icon=T + "ingot_void", deps=["thaumium_caps", "alembic"],
         tasks=[item(T + "ingot_void", 4)], rewards=[xp(250)], x=14, y=0,
         desc=["A metal made partly of nothing. It mends itself, and it is cold to the touch even in the Nether."]),
    dict(key="pearl", title="Primordial Pearl", sub="Salt and Vis, complete", icon=T + "primordial_pearl", deps=["void"],
         tasks=[item(T + "primordial_pearl")], rewards=[xp(500), pts("arcana", 2)], x=16, y=0,
         extra={"shape": "gear", "size": 1.6},
         desc=["Something left over from before the world set hard. Marsh wrote that the thinning tastes the same as these "
               "do, and then stopped writing for a month."]),
]

CHAPTERS = [  # file id, group, order, title, subtitle, icon, quests
    (THIN, "09EDFE5080C9B796", 6, "Thin Places", "Following the thinning", "minecraft:ender_eye", THIN_Q),
    (SALT, "1C6C41D6798C3267", 4, "Salt and Vis", "Thaumaturge", T + "salis_mundus", SALT_Q),
]


def build_chapter(cname, group, order, icon, qs):
    cid = hexid("chapter", cname)
    ids = {q["key"]: hexid(cname, q["key"]) for q in qs}
    quests = []
    for q in qs:
        qid = ids[q["key"]]
        tasks = []
        for t in q["tasks"]:
            tid = hexid(qid, *map(str, t))
            if t[0] == "item":
                d = {"id": tid, "item": {"count": 1, "id": t[1]}, "type": "item"}
                if t[2] > 1: d["count"] = Num(t[2], "L")
            elif t[0] == "structure": d = {"id": tid, "structure": t[1], "type": "structure"}
            elif t[0] == "advancement": d = {"advancement": t[1], "criterion": "", "id": tid, "type": "advancement"}
            else: d = {"id": tid, "type": "checkmark"}
            tasks.append(d)
        rewards = []
        for r in q["rewards"]:
            rid = hexid(qid, *map(str, r))
            if r[0] == "xp": rewards.append({"id": rid, "type": "xp", "xp": r[1]})
            elif r[0] == "give":   # ("give", item, count[, components]) - I-53
                it = {"count": 1, "id": r[1]}
                if len(r) > 3 and r[3]: it["components"] = r[3]
                d = {"id": rid, "item": it, "type": "item"}
                if r[2] > 1: d["count"] = r[2]
                rewards.append(d)
            else: rewards.append({"command": f"/puffish_skills points add {{p}} kskills:{r[1]} {r[2]}", "id": rid,
                                  "permission_level": 2, "silent": True, "type": "command"})
        d = {"dependencies": [ids.get(x, x) for x in q["deps"]], "icon": {"id": q["icon"]}, "id": qid,
             "rewards": rewards, "tasks": tasks, "x": Num(float(q["x"]), "d"), "y": Num(float(q["y"]), "d")}
        ex = q.get("extra", {})
        if "shape" in ex: d["shape"] = ex["shape"]; d["size"] = Num(float(ex["size"]), "d")
        if ex.get("optional"): d["optional"] = True
        quests.append(d)
    ch = {"default_hide_dependency_lines": False, "default_quest_shape": "", "filename": cid.lower(), "group": group,
          "icon": {"id": icon}, "id": cid, "images": [], "order_index": order, "quest_links": [], "quests": quests}
    return cid, ids, ch


def esc(s):
    """SNBT string escape; a lone % becomes %% (FTB Quests formats lang text: a bare % is a 'Format error'), and a
    literal & becomes \\& (FTB Library's TextComponentParser treats & as a format code; I-57)."""
    import re as _re
    s = _re.sub(r"%(?!%)", "%%", s.replace("%%", "\0")).replace("\0", "%%")
    s = _re.sub(r"&(?![0-9a-fk-orA-FK-OR#])", r"\\&", s)   # literal & -> \& (FTB's escape; &x stays a format code)
    return s.replace("\\", "\\\\").replace('"', '\\"')


def main():
    lang_p = Q / "lang/en_us.snbt"
    lines = lang_p.read_text().rstrip("\n").split("\n")
    assert lines[-1] == "}"
    new_lang = []
    all_ids = set()
    for cname, group, order, title, sub, icon, qs in CHAPTERS:
        cid, ids, ch = build_chapter(cname, group, order, icon, qs)
        (Q / "chapters" / f"{cid.lower()}.snbt").write_text(snbt.dump(ch) + "\n")
        all_ids |= set(ids.values()) | {cid}
        new_lang += [f'\tchapter.{cid}.title: "{esc(title)}"', f'\tchapter.{cid}.chapter_subtitle: ["{esc(sub)}"]']
        for q in qs:
            qid = ids[q["key"]]
            new_lang.append(f'\tquest.{qid}.title: "{esc(q["title"])}"')
            if q.get("sub"): new_lang.append(f'\tquest.{qid}.quest_subtitle: "{esc(q["sub"])}"')
            new_lang.append(f'\tquest.{qid}.quest_desc: [' + ", ".join(f'"{esc(x)}"' for x in q["desc"]) + "]")
        print(f"{title}: {len(qs)} quests -> chapters/{cid.lower()}.snbt")
    keep = [l for l in lines[:-1] if not any(f".{i}." in l for i in all_ids)]
    lang_p.write_text("\n".join(keep + new_lang + ["}"]) + "\n")

    # datapack: faction detection advancements (no display = hidden) + structure tags
    F = RI / "advancement/faction"
    for side, *_ in SIDES:
        w(F / f"{side}.json", {"criteria": {"tag": {"trigger": "minecraft:tick", "conditions": {"player": [
            {"condition": "minecraft:entity_properties", "entity": "this",
             "predicate": {"nbt": "{Tags:[\"faction_%s\"]}" % side}}]}}}})
    TG = RI / "tags/worldgen/structure"
    w(TG / "fortified_holds.json", {"values": ["dying_world:fortified_hold"] + [f"dying_world:fortified_hold_{b}" for b in
                                              ("plains", "taiga", "savanna", "desert", "snowy")]})
    w(TG / "scouting_sites.json", {"values": [f"dying_world:scouting_site_{b}" for b in ("temperate", "cold", "arid", "wild")]})
    w(TG / "research_gates.json", {"values": ["dying_world:research_gate_nether", "dying_world:research_gate_end"]})


if __name__ == "__main__":
    main()
