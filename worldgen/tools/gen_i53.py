#!/usr/bin/env python3
"""gen_i53.py - Incursions pass I-53: "Relearning the Old Ways: Vitaemancy", the NeoVitae beginner chain (standalone,
no outside dependencies), from the first altar to a Tier II altar, the first ritual and the Veneficus Orb.

Kragnoth: focus on the super-grindy parts, with useful rewards from the previous quests so progression runs smoothly.
So each quest's reward is chosen to pay down the NEXT wall:
  EV walls (orb 2,000 drawn from you; slates 1,000-5,000 each; Discipulus 5,000; activation crystal 10,000;
    Veneficus 25,000) -> Tabula Ampoules (NeoVitae's own item: crush near an altar for 500 EV, unaffected by runes),
    regeneration potions and golden food for the bleeding, the off-hand orb kill trick and the Incense Altar early;
  material walls (deepslate: 4 per altar, 1 per slate, 7 per rune - 24 runes = 168; obsidian for ritual stones;
    one-off Nether/odd items for the inscription tools) -> deepslate stacks, obsidian, soul sand, ghast tear, magma
    cream, lapis block, redstone block, gold block, a diamond for the lava crystal.
Facts from the NeoVitae 1.1.53 jar (recipes, modonomicon guide, advancements): ara_vitae = 4 deepslate + furnace + 3 gold;
Novicius orb = diamond on a bare altar, 2,000 EV drawn from nearby players; self-sacrifice 200 EV per heart; off-hand
orb kills 10 EV per max HP; Tabula Rasa = deepslate 1,000 EV (cobblestone -> cobbled deepslate 50 EV); Robur 2,000 (T1),
Animata 5,000 (T2); rune_blank = rasa + 7 deepslate + orb; T1 = 8 runes; T2 = 24 runes + 4 pillars capped with blood
stained glass (soul sand -> sands of vitae 250 EV -> smelt); Discipulus = redstone block 5,000 (T1); Veneficus = gold
block 25,000 (T2); tabula vitae; throwing daggers (2 iron + string, 500 EV); arcane scribe tool; divination sigil array
(redstone + rasa); incense altar + paths; scribe tools at T2 (ghast tear / obsidian / magma cream / lapis block, 1,000 EV
each); diviner = 4 tools + 4 diamonds + stick; ritual stones = 4 robur + 4 obsidian + orb -> 4; master = 4 stones + 4
obsidian + T2 orb; lava crystal; weak activation crystal = lava crystal 10,000 EV (T2); hellfire forge, petty gem,
sentient sword = iron sword + petty gem in the forge.
Run after gen_i52 (regen order); safe to re-run.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_i51 import xp, pts, item, check, adv, give, potion, Q, esc, build_chapter
import snbt

NV = "neovitae:"
M = "minecraft:"
AMP = NV + "tabula_ampoule"
BOOK = "&d"   # nudges toward the Scriptura Vitae's own multiblock previews

def amp(n): return give(AMP, n)

QS = [
    dict(key="root", title="Relearning the Old Ways: Vitaemancy", sub="Blood, from the first cut", icon=NV + "blood_orb_weak",
         deps=[], tasks=[check()], rewards=[give(M + "deepslate", 32)], x=0, y=0, extra={"shape": "hexagon", "size": 1.5},
         desc=["Vitaemancy is older than the Guild. The Penitent relearned it from what the station crews dug up and from "
               "what the chapel crypt keeps, and swears the old practitioners paid in exactly the same coin: life.",
               "This chain walks NeoVitae from the first altar to your first ritual. Its rewards are chosen to pay down "
               "the &cgrind&r ahead: deepslate, Tabula Ampoules (crush one beside an altar for 500 EV) and things for the bleeding.",
               "{@pagebreak}",
               "Have a stack of deepslate on the house. You will need far more than this."]),
    dict(key="book", title="Scriptura Vitae", icon=NV + "guide_book", deps=["root"], tasks=[item(NV + "guide_book")],
         rewards=[xp(25)], x=2, y=-1.5,
         desc=["A book ringed with redstone. NeoVitae's guide: every altar tier and ritual circle in it has a "
               "&eVisualize&r button that projects the layout into the world.",
               BOOK + "When a structure looks complicated, visualise it rather than counting blocks.&r"]),
    dict(key="altar", title="Ara Vitae", sub="The Altar of Life", icon=NV + "ara_vitae", deps=["root"],
         tasks=[item(NV + "ara_vitae")], rewards=[give(M + "golden_carrot", 8), potion(M + "regeneration", 2)], x=2, y=0,
         desc=["Four deepslate, a furnace and three gold ingots. It turns raw blood into &4Essentia Vitae&r (EV), and "
               "uses EV to transmute whatever you lay in its basin.",
               "The next step bleeds you. Eat first: the carrots and potions are for that."]),
    dict(key="orb", title="First Blood", sub="The Novicius Orb of Vitae", icon=NV + "blood_orb_weak", deps=["altar"],
         tasks=[item(NV + "blood_orb_weak")], rewards=[amp(4), give(M + "deepslate", 32)], x=4, y=0,
         desc=["Lay a diamond on the empty altar and stay close. With no EV of its own it draws 2,000 EV straight from you. "
               "It won't kill you, but keep your health topped up.",
               "The orb binds to your &4Anima&r, the EV reserve every sigil and ritual draws from. Right-click it to bleed "
               "into it directly: 200 EV per heart.",
               "Four ampoules for the altar. Crush them beside it."]),
    dict(key="offhand", title="Let Them Pay", sub="The off-hand orb", icon=M + "iron_sword", deps=["orb"], tasks=[check()],
         rewards=[amp(4)], x=4, y=-1.75,
         desc=["The best trick in the book: kill anything while the Orb of Vitae sits in your &eoff-hand&r and it drinks 10 EV "
               "per point of the victim's max health. A zombie is worth 200 EV, the same as a whole heart of your own.",
               "Place the orb back on the altar and its stored EV pours into the basin ten times faster than normal.",
               "Your own veins are the slow way. Night-time is the fast one."]),
    dict(key="rasa", title="Tabula Rasa", sub="Blank slates", icon=NV + "tabula_rasa", deps=["orb"],
         tasks=[item(NV + "tabula_rasa", 4)], rewards=[amp(6), give(M + "deepslate", 64)], x=6, y=0,
         desc=["Deepslate on the altar for 1,000 EV becomes a Tabula Rasa. Nearly everything starts with one.",
               "Out of deepslate? Cobblestone on the altar sinks into cobbled deepslate for 50 EV; smelt it.",
               "Six ampoules and a stack of deepslate: enough for most of your first ring of runes."]),
    dict(key="tabula_vitae", title="The Tabula Vitae", icon=NV + "tabula_vitae", deps=["rasa"],
         tasks=[item(NV + "tabula_vitae")], rewards=[give(M + "iron_ingot", 6), give(M + "string", 4)], x=8, y=-1.5,
         desc=["Deepslate, planks, iron, gold and a Tabula Rasa. A workbench that spends EV from your Anima, through the orb "
               "you seat in it, on reagents, daggers, tools and conversions (rotten flesh to leather, gravel to flint).",
               "Iron and string for your first daggers."]),
    dict(key="daggers", title="Throwing Daggers", icon=NV + "throwing_dagger", deps=["tabula_vitae"],
         tasks=[item(NV + "throwing_dagger", 4)], rewards=[xp(75)], x=10, y=-2.5,
         desc=["Two iron and a string at the Tabula Vitae. They hit hard and come back.",
               "A creature wounded by one and then killed drops &5Spiritus&r, the other currency of the craft."]),
    dict(key="scribe", title="Arcane Scribe Tool", icon=NV + "arcane_scribe_tool", deps=["tabula_vitae"],
         tasks=[item(NV + "arcane_scribe_tool")], rewards=[give(M + "redstone", 8)], x=10, y=-0.75,
         desc=["Redstone, white dye, gunpowder and coal at the Tabula Vitae. Use it on the ground to draw an &eAlchemy Array&r: "
               "give the circle a base item, then a catalyst, and it works.",
               "The tool has twenty uses."]),
    dict(key="divination", title="Divination", icon=NV + "sigil_divination", deps=["scribe"],
         tasks=[item(NV + "sigil_divination")], rewards=[amp(2)], x=12, y=-0.75,
         desc=["Draw an array, then add redstone dust as the base and a Tabula Rasa as the catalyst.",
               "Use it on the altar to read its tier and EV, or in the air to read your Anima. You'll check it constantly."]),
    dict(key="incense", title="The Incense Altar", sub="Bleed better", icon=NV + "incense_altar", deps=["orb"],
         tasks=[item(NV + "incense_altar")], rewards=[give(NV + "wood_brick_path", 12), give(M + "oak_sapling", 4)],
         x=6, y=1.75,
         desc=["Deepslate, coal, logs and your orb. Set it on a 3x3 platform. Stand near it, then sacrifice: the next "
               "right-click of your orb spills almost all your blood at once, with a bonus.",
               "Paths three wide in each direction form rings around it. Every complete ring raises the cap, and the plants, "
               "crops, trees, earth, water, fire and lava on those rings raise the bonus. Variety counts more than volume.",
               "Twelve wooden paths: your first ring. This pack also counts plain dirt paths as path blocks."]),
    dict(key="tier1", title="Tier One", sub="Eight runes", icon=NV + "rune_blank", deps=["rasa"],
         tasks=[item(NV + "rune_blank", 8)], rewards=[give(M + "redstone_block", 1), amp(6)], x=8, y=0,
         desc=["A Blank Rune is a Tabula Rasa ringed in seven deepslate, with your orb in the middle (it isn't used up). "
               "Eight of them around the altar make Tier One.",
               BOOK + "The Scriptura Vitae's altar page shows the ring: visualise it.&r",
               "The redstone block is for the Discipulus Orb, and the ampoules are its down payment."]),
    dict(key="apprentice", title="Discipulus Orb", icon=NV + "blood_orb_apprentice", deps=["tier1"],
         tasks=[item(NV + "blood_orb_apprentice")], rewards=[give(M + "gold_ingot", 6), amp(4)], x=10, y=1,
         desc=["A redstone block on a Tier One altar, 5,000 EV. A bigger Anima, and the key to the better runes.",
               "Gold for those runes."]),
    dict(key="robur", title="Tabula Robur", icon=NV + "tabula_robur", deps=["tier1"], tasks=[item(NV + "tabula_robur", 4)],
         rewards=[amp(4), give(M + "glowstone_dust", 4)], x=10, y=2.5,
         desc=["A Tabula Rasa on a Tier One altar for another 2,000 EV. Runes of purpose and ritual stones are built "
               "on these."]),
    dict(key="self_rune", title="Rune of Self-Sacrifice", icon=NV + "rune_sacrifice_self", deps=["apprentice", "robur"],
         tasks=[item(NV + "rune_sacrifice_self", 2)], rewards=[amp(4)], x=12, y=1.75,
         desc=["Deepslate, a Tabula Robur, glowstone and a blank rune, with the Discipulus Orb. Each one in the ring adds "
               "+10% EV from your own blood. Swap them in for blank runes on the four cardinal spots.",
               "The &4Blood&r skill tree's Offering branch stacks with these."]),
    dict(key="sac_rune", title="Rune of Sacrifice", icon=NV + "rune_sacrifice", deps=["apprentice", "robur"],
         tasks=[item(NV + "rune_sacrifice", 2)], rewards=[xp(100)], x=12, y=3.25, extra={"optional": True},
         desc=["The same, with gold instead of glowstone: +10% EV from creatures killed near the altar. Worth it if you "
               "farm mobs beside it."]),
    dict(key="glass", title="Blood-Stained Glass", icon=NV + "blood_stained_glass", deps=["tier1"],
         tasks=[item(NV + "blood_stained_glass", 4)], rewards=[give(M + "deepslate", 64), amp(4)], x=10, y=4,
         desc=["Soul sand on the altar (250 EV) becomes Sands of Vitae; smelt it into Blood-Stained Glass. Tier Two caps "
               "its four corner pillars with it.",
               "A stack of deepslate toward the sixteen more runes Tier Two needs."]),
    dict(key="tier2", title="Tier Two", sub="Tabula Animata", icon=NV + "tabula_animata", deps=["glass", "self_rune"],
         tasks=[item(NV + "tabula_animata")], rewards=[give(M + "ghast_tear", 1), give(M + "magma_cream", 1),
                                                         give(M + "lapis_block", 1), amp(4)], x=14, y=1.75,
         desc=["Tier Two: sixteen more runes in an octagon one level down and two blocks out, with four pillars capped in "
               "Blood-Stained Glass. Then lay a Tabula Robur on the altar for 5,000 EV: a Tabula Animata only forms on "
               "Tier Two, so it proves the altar.",
               BOOK + "The octagon is fiddly. Visualise it from the Scriptura Vitae's altar page and fill in the ghost.&r",
               "The odd ingredients for three of the four inscription tools are in the reward."]),
    dict(key="tools", title="Elemental Inscription Tools", icon=NV + "fire_scribe_tool", deps=["tier2"],
         tasks=[item(NV + "air_scribe_tool"), item(NV + "earth_scribe_tool"), item(NV + "fire_scribe_tool"),
                item(NV + "water_scribe_tool")], rewards=[give(M + "diamond", 2), give(M + "obsidian", 16)], x=16, y=0.75,
         desc=["On a Tier Two altar, 1,000 EV each: a ghast tear makes Air, obsidian Earth, magma cream Fire, a lapis block "
               "Water. They never wear out."]),
    dict(key="diviner", title="Ritual Diviner", icon=NV + "ritual_diviner", deps=["tools"], tasks=[item(NV + "ritual_diviner")],
         rewards=[give(NV + "tabula_robur", 4), give(M + "obsidian", 8)], x=18, y=0.75,
         desc=["The four tools, four diamonds and a stick. Pick a ritual from it, then hold use on a Master Ritual Stone and "
               "it builds the circle for you from blank ritual stones.",
               "Four slates and obsidian: a set of ritual stones, paid for."]),
    dict(key="stones", title="Ritual Stones", icon=NV + "master_ritual_stone", deps=["diviner"],
         tasks=[item(NV + "ritual_stone", 8), item(NV + "master_ritual_stone")], rewards=[give(M + "diamond", 1), amp(6)],
         x=20, y=0.75,
         desc=["Four Tabula Robur and four obsidian around an orb make four ritual stones. Four of those and four obsidian "
               "around a Tier Two orb make the Master Ritual Stone.",
               "Breaking an inscribed stone gives the blank back, so circles are reusable."]),
    dict(key="crystal", title="Weak Activation Crystal", icon=NV + "activation_crystal_weak", deps=["stones"],
         tasks=[item(NV + "activation_crystal_weak")], rewards=[amp(6)], x=22, y=0.75,
         desc=["A Lava Crystal (glass, lava buckets, obsidian, a diamond and your orb) laid on a Tier Two altar for 10,000 EV.",
               "The crystal wakes the ritual. Right-click it once to bind it to your Anima."]),
    dict(key="ritual", title="First Ritual", icon=NV + "master_ritual_stone", deps=["crystal"],
         tasks=[adv(NV + "neovitae/first_ritual")], rewards=[give(M + "gold_block", 1), amp(10)], x=24, y=0.75,
         desc=["Build any ritual the Diviner offers and strike the Master Ritual Stone with the bound crystal. Rituals draw "
               "on your Anima while they run; a lever on the master stone silences one.",
               BOOK + "Every ritual page in the Scriptura Vitae can be visualised too.&r",
               "Gold and ten ampoules toward the Veneficus Orb."]),
    dict(key="forge", title="Hellfire Forge", icon=NV + "hellfire_forge", deps=["daggers"], tasks=[item(NV + "hellfire_forge")],
         rewards=[give(M + "lapis_lazuli", 4), give(M + "gold_ingot", 2)], x=12, y=-2.5,
         desc=["Iron, an iron block, deepslate and a Tabula Rasa. Twin to the altar: where the altar spends EV, the forge "
               "spends Spiritus.",
               "Lapis and gold for your first Spiritus Gem."]),
    dict(key="spiritus", title="Spiritus", icon=NV + "base_spiritus_soul_raw", deps=["daggers"],
         tasks=[item(NV + "base_spiritus_soul_raw", 16)], rewards=[xp(75)], x=12, y=-4,
         desc=["Hit hostile mobs with a Throwing Dagger, then kill them. What they drop is raw Spiritus."]),
    dict(key="gem", title="Petty Spiritus Gem", icon=NV + "spiritus_gem_petty", deps=["forge", "spiritus"],
         tasks=[item(NV + "spiritus_gem_petty")], rewards=[give(M + "iron_sword", 1)], x=14, y=-3.25,
         desc=["Redstone, gold, glass and lapis in the forge. A vessel for Spiritus: loose Spiritus dropped near it is "
               "drawn in.",
               "An iron sword, for what comes next."]),
    dict(key="sword", title="Sentient Sword", icon=NV + "sentient_sword", deps=["gem"], tasks=[item(NV + "sentient_sword")],
         rewards=[xp(150)], x=16, y=-3.25,
         desc=["An iron sword in the forge with the Petty Spiritus Gem as catalyst. It harvests Spiritus from every kill and "
               "grows sharper the more you carry. Right-click to recalibrate it after a big haul."]),
    dict(key="veneficus", title="Veneficus Orb", sub="The basics, mastered", icon=NV + "blood_orb_magician",
         deps=["ritual", "sword", "divination"], tasks=[item(NV + "blood_orb_magician")],
         rewards=[xp(500), pts("blood", 2), amp(8)], x=26, y=0, extra={"shape": "gear", "size": 1.6},
         desc=["A gold block on a Tier Two altar for 25,000 EV. The last of the basics: the Athanor, potion flasks, "
               "Sentient armour and the road to Tier Three all open from here.",
               "The &6Blood and Ritual&r chapter carries on: the Demon Realm, bloodstone and the greater orbs."]),
]

CHAPTER = ("relearning_vitaemancy", "1C6C41D6798C3267", 3, "Relearning the Old Ways: Vitaemancy",
           "NeoVitae, from square one", NV + "blood_orb_weak", QS)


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
    amps = sum(r[2] for q in qs for r in q["rewards"] if r[0] == "give" and r[1] == AMP)
    print(f"{title}: {len(qs)} quests -> chapters/{cid.lower()}.snbt; {amps} ampoules = {amps * 500} EV in rewards")


if __name__ == "__main__":
    main()
