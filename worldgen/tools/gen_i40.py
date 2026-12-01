#!/usr/bin/env python3
"""gen_i40.py - Incursions pass I-40: the four faction keystones (lore: docs/lore_incursions.md). Edits the skill tree in
worldgen/kubejs_base (Kragnoth's tree). Safe to re-run. Pufferfish's Skills 0.19.2 fields (checked in its jar):
required_spent_points, exclusive connections, puffish_skills:tag, puffish_skills:command {unlock_command}.

Layout: under the centre, between the Pathfinder and Foreman spokes. 'The Convergence' (0,95) hangs off the root and needs
30 points spent; the four keystones fan out below it (y 150). Each pair of keystones is joined by an EXCLUSIVE connection,
so buying one excludes the other three (a respec reopens them). Cost: entry 1, keystones 5.
  Gale's Bracing        Guild    Overclock IV (needs overclock lists with a 4th value) +4 armor +2 toughness +20% KB res
  Marsh's Survey        Thaumic  Prospector, +10% vis discount (thaumaturge:vis_discount), +1 luck
  the Penitent's Vigil  Blood    Bloodrush, Last Stand, +4 max health
  Brandt's Bargain      Spirits  Treasure Hunter, Magnet II, +2 luck
Every keystone also: tag faction_<side>, and on unlock `hallmarked generate for @s 1 unique=<researcher's unique>`.
"""
import json
from pathlib import Path

T = Path(__file__).resolve().parents[1] / "kubejs_base/data/kskills/puffish_skills/categories/skill_tree"
ENTRY = ("x_convergence", "convergence_1", 0, 95)
GOLD = "#e8b84a"


def attr(a, v): return {"type": "puffish_skills:attribute", "data": {"attribute": a, "value": v, "operation": "add"}}
def perk(p, lvl=1): return {"type": "kskills_perks:perk", "data": {"perk": p, "level": lvl}}
def tag(t): return {"type": "puffish_skills:tag", "data": {"tag": t}}
def unique(u): return {"type": "puffish_skills:command", "data": {"unlock_command": f"hallmarked generate for @s 1 unique={u}"}}
def line(t, c="green"): return {"text": t, "color": c}


KEYSTONES = [  # def, skill, x, y, title, colour, icon, side, mods, flavour, lines, rewards
    ("x_faction_guild", "faction_guild_1", -54, 150, "Gale's Bracing", "#c08a4a", "create:cogwheel", "Guild",
     ["create", "hallmarked"], "Brace the gates with machinery and order.",
     ["✦ Overclock IV: machines near you run much faster\n", "+4 Armor\n", "+2 Armor Toughness\n", "+20% Knockback Resistance\n",
      "✦ Gale's Bank Shovel"],
     [perk("overclock", 4), attr("minecraft:generic.armor", 4), attr("minecraft:generic.armor_toughness", 2),
      attr("minecraft:generic.knockback_resistance", 0.2), tag("faction_guild"), unique("gales_bank_shovel")]),
    ("x_faction_thaumic", "faction_thaumic_1", -18, 150, "Marsh's Survey", "#b070e0", "thaumaturge:salis_mundus", "Thaumic",
     ["thaumaturge", "hallmarked"], "Learn the thinning, and use what you learn.",
     ["✦ Prospector: sense ore around you\n", "+10% Vis Discount\n", "+1 Luck\n", "✦ Marsh's Field Boots"],
     [perk("prospector"), attr("thaumaturge:vis_discount", 0.1), attr("minecraft:generic.luck", 1), tag("faction_thaumic"),
      unique("marshs_field_boots")]),
    ("x_faction_blood", "faction_blood_1", 18, 150, "the Penitent's Vigil", "#c0392b", "neovitae:blood_orb_weak", "Blood",
     ["neovitae", "hallmarked"], "What the gates took must be paid back in life.",
     ["✦ Bloodrush: hits heal you after you take damage\n", "✦ Last Stand\n", "+4 Max Health\n",
      "✦ the Penitent's Lamp"],
     [perk("bloodrush"), perk("last_stand"), attr("minecraft:generic.max_health", 4), tag("faction_blood"),
      unique("penitents_lamp")]),
    ("x_faction_spirits", "faction_spirits_1", 54, 150, "Brandt's Bargain", "#5fb8a0", "tarbound:blank_contract", "Spirits",
     ["tarbound", "hallmarked"], "Something already lives between the worlds. Answer it.",
     ["✦ Treasure Hunter\n", "✦ Magnet II: items come to you\n", "+2 Luck\n", "✦ Brandt's Waxed Hood"],
     [perk("treasure_hunter"), perk("magnet", 2), attr("minecraft:generic.luck", 2), tag("faction_spirits"),
      unique("brandts_waxed_hood")]),
]


def main():
    d = json.loads((T / "definitions.json").read_text())
    s = json.loads((T / "skills.json").read_text())
    c = json.loads((T / "connections.json").read_text())
    ours_d = {ENTRY[0]} | {k[0] for k in KEYSTONES}
    ours_s = {ENTRY[1]} | {k[1] for k in KEYSTONES}
    d = {k: v for k, v in d.items() if k not in ours_d}
    s = {k: v for k, v in s.items() if k not in ours_s}
    norm = [e for e in c["normal"]["bidirectional"] if not set(e) & ours_s]
    excl = c.get("exclusive", {}).get("bidirectional", [])
    excl = [e for e in excl if not set(e) & ours_s]

    d[ENTRY[0]] = {
        "title": {"text": "The Convergence", "color": "gold", "bold": True},
        "description": ["", line("Four researchers, four answers to the thinning.\n", "gray"),
                        line("Beyond this node you may follow only one.", "yellow")],
        "icon": {"type": "item", "data": {"item": "minecraft:ender_eye"}},
        "frame": {"type": "advancement", "data": {"frame": "goal"}}, "size": 1.1, "cost": 1,
        "required_spent_points": 30,
        "rewards": [tag("convergence_seen")],
        "extra_description": ["", line("The Guild calls it progress.\n", "dark_gray") | {"italic": True},
                              line("Convergence • Gate • Cost 1 • Needs 30 points spent", "dark_aqua")]}
    s[ENTRY[1]] = {"x": ENTRY[2], "y": ENTRY[3], "definition": ENTRY[0]}
    norm.append(["awakening_1", ENTRY[1]])

    for k in KEYSTONES:
        dk, sk, x, y, title, col, icon, side, mods, flavour, lines, rewards = k
        d[dk] = {
            "title": {"text": title, "color": col, "bold": True},
            "description": [""] + [line(t, "light_purple" if t.startswith("✦") else "green") for t in lines],
            "icon": {"type": "item", "data": {"item": icon}},
            "frame": {"type": "advancement", "data": {"frame": "challenge"}}, "size": 1.35, "cost": 5,
            "required_spent_points": 30,
            "rewards": rewards,
            "extra_description": ["", line(flavour + "\n", "dark_gray") | {"italic": True},
                                  line(f"{side} • Faction Keystone • Cost 5 • excludes the other three\n", "dark_aqua"),
                                  line("Requires: kskills_perks, " + ", ".join(mods), "dark_purple")],
            "required_mods": ["kskills_perks"] + mods}
        s[sk] = {"x": x, "y": y, "definition": dk}
        norm.append([ENTRY[1], sk])
    ks = [k[1] for k in KEYSTONES]
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)): excl.append([ks[i], ks[j]])

    c["normal"]["bidirectional"] = norm
    c["exclusive"] = {"bidirectional": excl}
    for name, obj in (("definitions.json", d), ("skills.json", s), ("connections.json", c)):
        (T / name).write_text(json.dumps(obj, indent="\t", ensure_ascii=False) + "\n")
    print(f"I-40: The Convergence + {len(KEYSTONES)} faction keystones, {len(excl)} exclusive links")


if __name__ == "__main__":
    main()
