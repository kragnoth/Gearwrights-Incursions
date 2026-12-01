#!/usr/bin/env python3
"""gen_i52.py - Incursions pass I-52: "Relearning the Old Ways: Thaumaturgy", a standalone quest chain that introduces
Thaumaturge from the very first crystal, stage by stage, following the Thaumonomicon's own order. Where a stage is hard
to picture, the quest nudges the player to ponder an item (kskills_perks 1.7.0 adds ponder scenes to those items).

Writes chapters/<id>.snbt + en_us lang lines straight into pack/overrides/config/ftbquests/quests (like gen_i51), no
cross-chapter dependencies. Run after gen_i51 (regen order); safe to re-run.
Facts from the Thaumaturge 1.1.1 jar (research_entry json, recipes, lang, ResearchProgressionEvents, SalisMundusRecipe):
crystals picked up -> 'tingle' message, then sleeping -> dream journal; salis = 3 crystals of different aspects +
redstone + bowl + flint; bookshelf/crafting table/cauldron dust triggers; thaumometer = gold + glass pane + 6 primal
crystals at the arcane workbench; scanning earns research points (first aspect +2; travelling deep/high/Nether/End
grants discoveries); research table = 2 wooden tables + scribing tools (phial, black dye, feather; tables = 3 slabs over
2 planks); notes from the book with paper + ink; nitor = unlock_alchemy stage 2; brass/thaumium = metallurgy; wand =
2 iron caps + stick (iron caps waste 10%, wood rod holds 25); focus = crucible + focal manipulator; infusion altar.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_i51 as base
from gen_i51 import xp, pts, item, check, Q, esc, build_chapter
import snbt

T = "thaumaturge:"
PONDER = "&d"  # ponder nudges are pink

QS = [
    dict(key="root", title="Relearning the Old Ways", sub="Thaumaturgy, from the first crystal", icon=T + "thaumonomicon",
         deps=[], tasks=[check()], rewards=[xp(25)], x=0, y=0, extra={"shape": "hexagon", "size": 1.5},
         desc=["Thaumaturgy is not new. The Guild's surveyors keep digging up the proof: stone with no tool marks, old "
               "circles, scrolls in hands nobody can name. Marsh relearned the craft from those scrolls. So can you.",
               "This chain walks the mod from the very first crystal. The &eThaumonomicon&r is the real teacher; these "
               "quests keep you pointed the right way.",
               "{@pagebreak}",
               PONDER + "When a step is hard to picture, the item can show you: hover over it in JEI or your inventory "
                        "and hold &e[W]&d to ponder it.&r"]),
    dict(key="crystals", title="Crystals in the Dark", icon=T + "essentia_crystal", deps=["root"],
         tasks=[item(T + "essentia_crystal", 3)], rewards=[xp(50)], x=2, y=0,
         desc=["Vis crystals grow in clusters in caves and other dark places, one colour for each primal aspect. Break "
               "a few and pick them up.",
               "Your fingers will tingle. That is the point.",
               "Collect at least three of &edifferent&r colours: the next steps need them."]),
    dict(key="dream", title="Strange Dreams", icon="minecraft:red_bed", deps=["crystals"], tasks=[check()],
         rewards=[xp(50)], x=4, y=0,
         desc=["Once the crystals have set your fingers tingling, sleep in a bed. You wake with a journal of a very "
               "strange dream.",
               "Read it. It is the recipe for everything that follows."]),
    dict(key="salis", title="Salis Mundus", sub="The salt of the world", icon=T + "salis_mundus", deps=["dream"],
         tasks=[item(T + "salis_mundus", 4)], rewards=[xp(75)], x=6, y=0,
         desc=["In a crafting grid: three vis crystals of &edifferent&r aspects, a redstone dust, a bowl and a piece of "
               "flint. The bowl and flint come back to you.",
               PONDER + "If a pinch of salt has you puzzled, ponder it: hold [W] over the Salis Mundus.&r"]),
    dict(key="book", title="The Thaumonomicon", icon=T + "thaumonomicon", deps=["salis"],
         tasks=[item(T + "thaumonomicon")], rewards=[xp(100)], x=8, y=0,
         desc=["Right-click a bookshelf with Salis Mundus. What you get is mostly blank pages, for now.",
               "Everything you learn fills it in. When a quest in this chain says &eresearch&r, it means an entry in "
               "this book: open it, read the entry, and do what its requirement page asks."]),
    dict(key="workbench", title="First Steps", sub="The Arcane Workbench", icon=T + "arcane_workbench", deps=["book"],
         tasks=[item(T + "arcane_workbench")], rewards=[xp(75)], x=10, y=0,
         desc=["The book's first entry, &eFirst Steps&r: sprinkle Salis Mundus on a crafting table to turn it into an "
               "Arcane Workbench.",
               "It crafts like a normal table, but arcane recipes also draw vis from the aura around it and use vis "
               "crystals as a focus.",
               PONDER + "The book draws you a picture. The ponder draws a better one: [W] over the Arcane Workbench.&r"]),
    dict(key="thaumometer", title="The Thaumometer", icon=T + "thaumometer", deps=["workbench"],
         tasks=[item(T + "thaumometer")], rewards=[xp(100)], x=12, y=0,
         desc=["Gold ingots around a glass pane, with one crystal of each of the six primal aspects, made at the Arcane "
               "Workbench.",
               "Without it you can't measure the vis around you."]),
    dict(key="scan", title="Look Closer", icon="minecraft:spyglass", deps=["thaumometer"], tasks=[check()],
         rewards=[xp(100)], x=14, y=0,
         desc=["Point the Thaumometer at blocks, items and creatures and hold right-click to examine them. Each scan "
               "shows their aspects and earns research points. The first time you find an aspect pays extra.",
               "You can only read things whose aspects you already know, so start simple: stone, dirt, wood, water, "
               "animals.",
               "Some scans unlock whole new lines of research. So does travel: go deep underground, climb high, and "
               "visit the Nether and the End."]),
    dict(key="scribing", title="Scribing Tools", icon=T + "scribing_tools", deps=["book"],
         tasks=[item(T + "scribing_tools")], rewards=[xp(50)], x=10, y=-2,
         desc=["An empty phial, black dye and a feather in the crafting grid. The ink runs out, so expect to refill it."]),
    dict(key="tables", title="Two Tables", icon=T + "table_wood", deps=["book"], tasks=[item(T + "table_wood", 2)],
         rewards=[xp(25)], x=12, y=-2, desc=["Wooden tables: three wooden slabs over two planks. You need two."]),
    dict(key="research_table", title="The Research Table", icon=T + "research_table", deps=["scribing", "tables"],
         tasks=[check()], rewards=[xp(100), pts("arcana", 1)], x=14, y=-2,
         desc=["Place the two wooden tables side by side and right-click one with the Scribing Tools.",
               PONDER + "Two tables and a quill shouldn't need a diagram, but there is one: [W] over the Scribing "
                        "Tools.&r"]),
    dict(key="theory", title="Theory into Practice", icon="minecraft:paper", deps=["research_table", "scan"],
         tasks=[check()], rewards=[xp(150)], x=16, y=-1,
         desc=["Research that has to be worked out on paper lists its theories in the book. Click one with &epaper&r and "
               "your Scribing Tools on you, and you get a research note.",
               "Put the note in the Research Table and link its aspects across the hex grid. Every aspect you place costs "
               "a research point, and mistakes aren't refunded.",
               "{@pagebreak}",
               "Finish the pattern and the note becomes a discovery. Use it to commit the knowledge to memory. The table "
               "also combines the aspects you know into new compound aspects.",
               PONDER + "The Research Table's ponder covers the whole routine: [W] over it.&r"]),
    dict(key="crucible", title="The Crucible", sub="Alchemy", icon=T + "crucible", deps=["theory"],
         tasks=[item(T + "crucible")], rewards=[xp(150)], x=18, y=0,
         desc=["Research &eAlchemy&r. It asks for observations, so scan more things first. Then Salis Mundus on a cauldron "
               "makes a Crucible.",
               "Heat under it, water in it, wait for the boil. Whatever you drop in boils down into essentia, and a "
               "catalyst thrown in last turns that essentia into something new.",
               PONDER + "Boiling things down is an art. Ponder the Crucible ([W]) before you waste an afternoon of "
                        "essentia.&r"]),
    dict(key="nitor", title="Nitor", icon=T + "nitor_yellow", deps=["crucible"], tasks=[item(T + "nitor_yellow")],
         rewards=[xp(75)], x=20, y=-1.5,
         desc=["The book's first alchemy: glowstone transmuted into Nitor, a steady magical light. It heats a crucible "
               "too."]),
    dict(key="flux", title="A Word on Flux", icon="minecraft:fermented_spider_eye", deps=["crucible"], tasks=[check()],
         rewards=[xp(50)], x=20, y=1.5,
         desc=["Wasted essentia doesn't vanish. It becomes &5flux&r, and flux settles into the aura around you. Too much "
               "of it and the land starts to sicken.",
               "Steep yourself in it, carrying enough warp, and you'll start seeing the taint everywhere, whether anyone "
               "else can or not.",
               "Measure your crucible carefully, and don't build your workshop in your bedroom."]),
    dict(key="brass", title="Alchemical Brass", sub="Metallurgy", icon=T + "ingot_brass", deps=["crucible"],
         tasks=[item(T + "ingot_brass", 4)], rewards=[xp(100)], x=20, y=0,
         desc=["Research &eMetallurgy&r. Its first lesson is brass, transmuted in the crucible."]),
    dict(key="thaumium", title="Thaumium", icon=T + "ingot_thaumium", deps=["brass"],
         tasks=[item(T + "ingot_thaumium", 4)], rewards=[xp(150)], x=22, y=0,
         desc=["The second lesson: an iron ingot thrown into a crucible holding &ePraecantatio&r and &eTerra&r comes out as "
               "Thaumium. Harder than iron, and it takes enchantments iron can't.",
               "Most of what comes next is built from it."]),
    dict(key="alumentum", title="Alumentum", icon=T + "alumentum", deps=["crucible"], tasks=[item(T + "alumentum", 4)],
         rewards=[xp(75)], x=22, y=1.5,
         desc=["Coal with more of its own essentia boiled into it, and a little Perditio for kick. It burns three times "
               "as long as coal.", "It is also energetic. Don't throw it at anything you like."]),
    dict(key="wand", title="A Simple Wand", sub="Auromancy", icon=T + "wand", deps=["crucible"], tasks=[item(T + "wand")],
         rewards=[xp(100)], x=22, y=-2,
         desc=["Research &eAuromancy&r, then build your first wand: two iron caps (five iron nuggets each) and a stick.",
               "It is rough. Iron caps waste a tenth of every drop of vis, and a wooden rod holds only 25 of each primal. "
               "Better caps and rods come later."]),
    dict(key="charge", title="Drawing Vis", icon=T + "vis_resonator", deps=["wand"], tasks=[check()], rewards=[xp(75)],
         x=24, y=-3.25,
         desc=["Hold the wand up to slowly condense raw aura into vis. It works, but it's slow and wasteful.",
               "Aura nodes are richer: the Thaumometer shows them. Right-click and hold on one to tap it. Don't drain an "
               "aspect dry, or the node withers.",
               "Creatures you kill shed motes of vis, and vis plants give a little when harvested."]),
    dict(key="focus", title="A First Focus", icon=T + "focal_manipulator", deps=["wand"],
         tasks=[item(T + "focus_1"), item(T + "focal_manipulator")], rewards=[xp(150)], x=24, y=-2,
         desc=["A focus is grown, not built: an Ordo crystal core in the crucible, absorbing Praecantatio and Auram.",
               "The Focal Manipulator (Arcane Workbench) imprints spell patterns into it. Root, Touch and Fire are the "
               "first you learn."]),
    dict(key="goggles", title="Goggles of Revealing", sub="Artifice", icon=T + "goggles_revealing", deps=["thaumium"],
         tasks=[item(T + "goggles_revealing")], rewards=[xp(100)], x=24, y=0,
         desc=["Research &eArtifice&r. The goggles reveal hidden things, show the essentia in what you look at, and make "
               "some vis work cheaper."]),
    dict(key="smelter", title="Essentia Smelting", icon=T + "smelter_basic", deps=["alumentum", "thaumium"],
         tasks=[item(T + "smelter_basic")], rewards=[xp(150)], x=24, y=1.5,
         desc=["The Essentia Smelter burns items straight down into essentia: a crucible without the water.",
               PONDER + "A smelter, alembics and a row of jars: [W] over the Essentia Smelter sorts out which goes "
                        "where.&r"]),
    dict(key="jars", title="Warded Jars", icon=T + "jar_normal", deps=["smelter"], tasks=[item(T + "jar_normal", 4)],
         rewards=[xp(75)], x=26, y=0.75, desc=["Each jar holds one aspect of essentia. Label them, or regret it later."]),
    dict(key="alembic", title="Alembics", icon=T + "alembic", deps=["smelter"], tasks=[item(T + "alembic", 2)],
         rewards=[xp(75)], x=26, y=2.25, desc=["Stack them on the smelter to catch what it boils off."]),
    dict(key="infusion", title="The Runic Matrix", sub="Infusion", icon=T + "infusion_matrix", deps=["thaumium", "wand"],
         tasks=[item(T + "infusion_matrix")], rewards=[xp(200)], x=26, y=-1.5,
         desc=["Research &eInfusion&r. Pedestals, arcane stone and a Runic Matrix make an altar that forces aspects into "
               "an item, along with the items on pedestals around it.",
               PONDER + "Four pillars and a floating rune: ponder the Infusion Matrix ([W]) before you build it wrong in "
                        "front of witnesses.&r"]),
    dict(key="caps", title="Thaumium Caps", icon=T + "wand_cap_thaumium", deps=["infusion"],
         tasks=[item(T + "wand_cap_thaumium", 2)], rewards=[xp(150)], x=28, y=-1.5,
         desc=["Your first infusion worth bragging about: thaumium caps, infused rather than cast. Put them on a better "
               "wand."]),
    dict(key="golem", title="A Clockwork Mind", sub="Golemancy", icon=T + "mind_clockwork", deps=["infusion", "goggles", "jars"],
         tasks=[item(T + "mind_clockwork")], rewards=[xp(200)], x=28, y=0.75,
         desc=["Research &eGolemancy&r, then design a mind that does what it's told: a clockwork mind for your first "
               "golem.", "Golems haul, harvest and guard. The bell tells them where."]),
    dict(key="done", title="The Old Ways, Relearned", icon=T + "salis_mundus",
         deps=["golem", "caps", "focus", "alembic", "charge"], tasks=[check()], rewards=[xp(500), pts("arcana", 2)],
         x=30, y=0, extra={"shape": "gear", "size": 1.6},
         desc=["Alchemy, auromancy, artifice, infusion and golemancy. You know as much as Marsh did when the Board came "
               "calling.", "&6Salt and Vis&r carries on from here: void metal, and the primordial pearl."]),
]

CHAPTER = ("relearning_thaumaturgy", "1C6C41D6798C3267", 2, "Relearning the Old Ways: Thaumaturgy",
           "Thaumaturge, from square one", T + "thaumonomicon", QS)


def main():
    cname, group, order, title, sub, icon, qs = CHAPTER
    cid, ids, ch = build_chapter(cname, group, order, icon, qs)
    (Q / "chapters" / f"{cid.lower()}.snbt").write_text(snbt.dump(ch) + "\n")
    lang_p = Q / "lang/en_us.snbt"
    lines = lang_p.read_text().rstrip("\n").split("\n")
    assert lines[-1] == "}"
    all_ids = set(ids.values()) | {cid}
    keep = [l for l in lines[:-1] if not any(f".{i}." in l for i in all_ids)]
    new = [f'\tchapter.{cid}.title: "{esc(title)}"', f'\tchapter.{cid}.chapter_subtitle: ["{esc(sub)}"]']
    for q in qs:
        qid = ids[q["key"]]
        new.append(f'\tquest.{qid}.title: "{esc(q["title"])}"')
        if q.get("sub"): new.append(f'\tquest.{qid}.quest_subtitle: "{esc(q["sub"])}"')
        new.append(f'\tquest.{qid}.quest_desc: [' + ", ".join(f'"{esc(x)}"' for x in q["desc"]) + "]")
    lang_p.write_text("\n".join(keep + new + ["}"]) + "\n")
    print(f"{title}: {len(qs)} quests -> chapters/{cid.lower()}.snbt")


if __name__ == "__main__":
    main()
