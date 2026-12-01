#!/usr/bin/env python3
"""gen_i49.py - Incursions pass I-49: the Tinkerer's Ledger - the skill tree rebuilt as seven trees.
Run after gen_i45, before `build.py data`. Safe to re-run.
Mining nodes (I-58): only Apothic mining_speed and vanilla block_break_speed (both multiply any tool, bare hand too), in
+15-35% steps so each point crosses a tick step; no Puffish tool-type speeds (vanilla PickaxeItem/AxeItem/ShovelItem only)
or mining_efficiency (flat +1, correct tool only). Puffish fortune = fortune levels (0.5 = 50% chance of +1).
Durability/anvil-cost nodes also carry an equal second reward: the pack runs a zero-durability mod (I-57).
No magic_proficiency (stacks multiplicatively with Lodestone magic damage) or cooldown_reduction (nothing reads it) - I-50. (The old PoE wheel is in backups/kskills_tree_backup_2026-12-01.zip.)

Kragnoth: separate trees; base building + bonuses every player wants in their own easily-levelled tree (the ultimate
version of each lives in its ledger tree); ~50 skills per tree, each one mattering; milestones = free full points,
activities = slower XP towards more points (grindable, not insignificant); existing kskills_perks perks only.

Trees (puffish categories kskills:<id>; one XP pool + level curve each):
  homestead    everyday QoL + base building (crops, mining, furnaces, magnet I, fall damage)   XP: everything you do anyway
  frontier     combat + movement (bulwark, warpath, deadeye, pathfinder)                       XP: fighting, travelling
  workshop     Guild/Gale: Create, Creative Engineering, Cog & Cultivar (overclock I-III, ultimine, crop growth III)
  arcana       Thaumic/Marsh: Thaumaturge (vis discount, wards, hexes, prospector)
  blood        Penitent: NeoVitae (sacrifice, self-sacrifice, sigils, bloodrush, soul siphon)
  spirits      Brandt: Tarbound (luck, magnet II, treasure, stealth, bargains)
  convergence  exploration: points mostly from discovering places; ends in the four exclusive faction keystones (I-40)
Milestones = 'Ledger' advancements (reality_incursions:ledger/...): each one, when first earned, runs
  `puffish_skills points add @s kskills:<tree> N` (N = 1 task, 2 goal, 3 challenge) - points outside the XP curve.
Activity XP uses Puffish sources; mod-item crafting XP reads item tags kskills:crafts/<tree> (entries required=false).
Writes: worldgen/kubejs_base/data/kskills/puffish_skills (replaces categories/skill_tree), the ledger advancements,
functions and tags in worldgen/datapack/data/{reality_incursions,kskills}.
"""
import json, math, shutil, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_pass4_2a import w, OUT

ROOT = Path(__file__).resolve().parents[1]
KS = ROOT / "kubejs_base/data/kskills/puffish_skills"
DP = OUT.parent
RI = DP / "reality_incursions"
REG = Path("/tmp/audit/server_registry.json")       # built in I-47 from the server jars; used for the craft tags only

# ---------------------------------------------------------------- reward helpers + text
PCT = {"minecraft:generic.knockback_resistance", "minecraft:generic.fall_damage_multiplier", "minecraft:generic.water_movement_efficiency",
       "minecraft:generic.movement_efficiency", "minecraft:generic.burning_time", "minecraft:generic.explosion_knockback_resistance",
       "minecraft:player.block_break_speed", "minecraft:player.sneaking_speed", "minecraft:player.submerged_mining_speed",
       "minecraft:player.sweeping_damage_ratio", "apothic_attributes:crit_chance", "apothic_attributes:crit_damage",
       "apothic_attributes:dodge_chance", "apothic_attributes:life_steal", "apothic_attributes:arrow_damage",
       "apothic_attributes:arrow_velocity", "apothic_attributes:draw_speed", "apothic_attributes:experience_gained",
       "apothic_attributes:mining_speed", "apothic_attributes:projectile_damage", "apothic_attributes:healing_received",
       "apothic_attributes:cooldown_reduction", "apothic_attributes:armor_shred", "apothic_attributes:prot_shred",
       "apothic_attributes:current_hp_damage", "apothic_attributes:overheal", "caverns_and_chasms:lifesteal", "caverns_and_chasms:magic_protection",
       "caverns_and_chasms:stealth", "hallmarked:damage_resistance", "hallmarked:projectile_damage", "thaumaturge:vis_discount",
       "neovitae:player.self_sacrifice_multiplier"}
INTPCT = {"neovitae:bonus_sacrifice", "neovitae:bonus_self_sacrifice", "neovitae:bonus_spiritus", "neovitae:sigil_cost_reduction"}
LABEL = {
    "minecraft:generic.max_health": "Max Health", "minecraft:generic.armor": "Armor", "minecraft:generic.armor_toughness": "Armor Toughness",
    "minecraft:generic.knockback_resistance": "Knockback Resistance", "minecraft:generic.attack_damage": "Attack Damage",
    "minecraft:generic.attack_speed": "Attack Speed", "apothic_attributes:overheal": "Overheal", "minecraft:generic.attack_knockback": "Attack Knockback", "minecraft:generic.gravity": "Gravity", "minecraft:generic.movement_speed": "Movement Speed", "minecraft:generic.luck": "Luck",
    "minecraft:generic.fall_damage_multiplier": "Fall Damage Taken", "minecraft:generic.safe_fall_distance": "Safe Fall Distance",
    "minecraft:generic.step_height": "Step Height", "minecraft:generic.jump_strength": "Jump Strength", "minecraft:generic.oxygen_bonus": "Oxygen",
    "minecraft:generic.water_movement_efficiency": "Water Movement", "minecraft:generic.movement_efficiency": "Terrain Efficiency",
    "minecraft:generic.burning_time": "Burning Time", "minecraft:generic.explosion_knockback_resistance": "Blast Knockback Resistance",
    "minecraft:player.block_break_speed": "Block Break Speed", "minecraft:player.block_interaction_range": "Block Reach",
    "minecraft:player.entity_interaction_range": "Entity Reach", "minecraft:player.mining_efficiency": "Mining Efficiency",
    "minecraft:player.sneaking_speed": "Sneaking Speed", "minecraft:player.submerged_mining_speed": "Underwater Mining",
    "minecraft:player.sweeping_damage_ratio": "Sweeping Damage", "neoforge:swim_speed": "Swim Speed",
    "apothic_attributes:crit_chance": "Crit Chance", "apothic_attributes:crit_damage": "Crit Damage", "apothic_attributes:dodge_chance": "Dodge Chance",
    "apothic_attributes:life_steal": "Life Steal", "apothic_attributes:arrow_damage": "Arrow Damage", "apothic_attributes:arrow_velocity": "Arrow Velocity",
    "apothic_attributes:draw_speed": "Draw Speed", "apothic_attributes:experience_gained": "Experience Gained", "apothic_attributes:mining_speed": "Mining Speed",
    "apothic_attributes:projectile_damage": "Projectile Damage", "apothic_attributes:healing_received": "Healing Received",
    "apothic_attributes:cooldown_reduction": "Cooldown Reduction", "apothic_attributes:armor_shred": "Armor Shred",
    "apothic_attributes:armor_pierce": "Armor Pierce", "apothic_attributes:prot_pierce": "Protection Pierce", "apothic_attributes:ghost_health": "Ghost Health",
    "apothic_attributes:fire_damage": "Fire Damage", "apothic_attributes:cold_damage": "Cold Damage", "apothic_attributes:current_hp_damage": "Current-HP Damage",
    "caverns_and_chasms:lifesteal": "Lifesteal", "caverns_and_chasms:magic_protection": "Magic Protection", "caverns_and_chasms:stealth": "Stealth",
    "caverns_and_chasms:magic_damage": "Magic Damage", "lodestone:magic_damage": "Magic Damage (Lodestone)",
    "lodestone:magic_resistance": "Magic Resistance", "lodestone:magic_proficiency": "Magic Proficiency",
    "hallmarked:damage_resistance": "Damage Resistance", "hallmarked:projectile_damage": "Projectile Damage (Hallmarked)",
    "ftbultimine:max_blocks_modifier": "Ultimine Max Blocks", "ftbultimine:cooldown_modifier": "Ultimine Cooldown (ticks)",
    "ftbultimine:exhaustion_modifier": "Ultimine Exhaustion", "puffish_attributes:axe_speed": "Axe Speed",
    "puffish_attributes:pickaxe_speed": "Pickaxe Speed", "puffish_attributes:shovel_speed": "Shovel Speed",
    "puffish_attributes:consuming_speed": "Eating Speed", "puffish_attributes:natural_regeneration": "Natural Regeneration",
    "puffish_attributes:repair_cost": "Anvil Repair Cost", "puffish_attributes:fortune": "Fortune Level", "puffish_attributes:stamina": "Stamina",
    "neovitae:bonus_sacrifice": "Altar Sacrifice LP", "neovitae:bonus_self_sacrifice": "Self-Sacrifice Yield", "neovitae:bonus_spiritus": "Spiritus Gain",
    "neovitae:sigil_cost_reduction": "Sigil Cost Reduction", "neovitae:blood_shield": "Blood Shield", "neovitae:blood_siphon": "Blood Siphon",
    "neovitae:player.self_sacrifice_multiplier": "Self-Sacrifice Multiplier", "thaumaturge:vis_discount": "Vis Discount"}
PERK = {"crop_growth": {1: "Crops within 5 blocks grow ~2x faster", 2: "Crops within 7 blocks grow ~2.7x faster", 3: "Crops within 9 blocks grow ~4x faster"},
        "auto_replant": "Harvested crops replant themselves", "rancher": "Baby animals within 8 blocks grow ~3x faster",
        "hearth": "Regeneration I within 24 blocks of your bed / respawn point",
        "magnet": {1: "Pulls items and XP within 5 blocks (Item Magnet key)", 2: "Item Magnet reaches 10 blocks"},
        "stoker": "Furnaces within 8 blocks burn fuel 50% longer", "careful_hands": "Tools wear 40% slower",
        "overclock": {1: "Machines within 6 blocks run 2x speed", 2: "Machines within 8 blocks run 3x speed",
                      3: "Machines within 12 blocks run 5x speed", 4: "Machines within 14 blocks run 7x speed"},
        "auto_smelt": "50% chance mined ores drop their smelted result",
        "prospector": "Prospector's Sense key: outline ores within 12 blocks through walls",
        "treasure_hunter": "1% chance of bonus loot when mining stone",
        "shield_wall": "While blocking, allies near you take 25% less damage; axes can't disable your shield",
        "ironclad_upkeep": "Armor wears 50% slower; a full set regenerates out of combat", "last_stand": "Survive a lethal hit at 1 HP (5 min cooldown)",
        "bloodrush": "Kills stack +5% attack speed and damage for 8s (max 5)", "cleave": "Melee hits splash 30% damage around the target",
        "executioner": "Double damage below 20% HP; non-bosses below 10% die", "ricochet": "Arrows bounce once to another enemy within 6 blocks",
        "hunters_mark": "Your first hit makes a target glow and take +20% damage for 10s",
        "long_shot": "Projectile damage grows with distance, up to +50% at 40 blocks", "dash": "Dash key: burst forward with brief invulnerability",
        "double_jump": "Jump once more in mid-air", "wall_cling": "Hold sneak against a wall to slide slowly; jump to kick off",
        "arcane_ward": "A 4-12 point absorption shield that refills out of combat", "hex": "Hits have a 25% chance to stack Weakness and Wither",
        "soul_siphon": "Kills heal you and feed your NeoVitae soul network"}

def A(attr, v, op="add"): return ("a", attr, v, op)
def Pk(perk, lv=1): return ("p", perk, lv)

def reward_json(r):
    if r[0] == "a": return {"type": "puffish_skills:attribute", "data": {"attribute": r[1], "value": r[2], "operation": r[3]}}
    if r[0] == "p": return {"type": "kskills_perks:perk", "data": {"perk": r[1], "level": r[2]}}
    return r[1]                                          # raw reward json

def reward_text(r):
    if r[0] == "p":
        d = PERK[r[1]]; return ("✦ " + (d[r[2]] if isinstance(d, dict) else d), "light_purple")
    if r[0] != "a": return None
    attr, v, op = r[1], r[2], r[3]
    lab = LABEL[attr]
    if attr in INTPCT: s = f"{v:+g}%"
    elif op.startswith("multiply") or attr in PCT: s = f"{v * 100:+g}%"
    else: s = f"{v:+g}"
    good = v > 0 if attr not in ("minecraft:generic.fall_damage_multiplier", "puffish_attributes:repair_cost", "minecraft:generic.burning_time",
                                 "ftbultimine:cooldown_modifier", "ftbultimine:exhaustion_modifier") else v < 0
    return (f"{s} {lab}", "green" if good else "red")


# ---------------------------------------------------------------- tree content
# branch = (name, colour, [10 path nodes], [2 side nodes]); node = (title, icon, [rewards], flavour)
# path[9] is the branch capstone (cost 4); nodes with a perk are notables (cost 2); everything else cost 1.
H = "minecraft:"
TREES = {}

TREES["homestead"] = dict(title="Homestead", colour="#8fbf5a", icon=H + "oak_door", bg="minecraft:textures/block/spruce_planks.png",
    desc="Home comforts every tinkerer wants. Levels from everything you do anyway: mining, farming, smelting, fishing, eating, breeding.",
    root=("Homesteader", H + "campfire", [A(H + "generic.max_health", 2)], "Four walls and a fire. The rest is work."),
    branches=[
    ("Fields", "#9ccc65", [
        ("Early Riser", H + "wheat_seeds", [A("puffish_attributes:consuming_speed", 0.1, "multiply_base")], "Breakfast in the saddle."),
        ("Green Thumb", H + "wheat", [Pk("crop_growth", 1)], "Things grow when you're around."),
        ("Good Air", H + "oak_sapling", [A("puffish_attributes:natural_regeneration", 0.05, "multiply_base")], "Fresh air does wonders."),
        ("Second Planting", H + "carrot", [Pk("auto_replant")], "The field remembers its rows."),
        ("Hearty Fare", H + "bread", [A(H + "generic.max_health", 1)], "Bread and something to put on it."),
        ("Quick Bite", H + "apple", [A("puffish_attributes:consuming_speed", 0.1, "multiply_base")], "No time to sit down."),
        ("Rancher", H + "egg", [Pk("rancher")], "Calves and chicks grow up fast around you."),
        ("Mended Days", H + "honey_bottle", [A("puffish_attributes:natural_regeneration", 0.1, "multiply_base")], "Rest is a skill too."),
        ("Farmhand", H + "hay_block", [A(H + "generic.max_health", 2)], "Lifting bales builds a back."),
        ("Green Thumb II", H + "golden_carrot", [Pk("crop_growth", 2), A("puffish_attributes:natural_regeneration", 0.1, "multiply_base")], "The whole field, not just your row.")],
     [("Almanac", H + "book", [A(H + "generic.luck", 0.25)], "You know when to plant."),
      ("Hearth", H + "lantern", [Pk("hearth")], "There's no place like home.")]),
    ("Pit", "#bcaaa4", [
        ("Sharp Pick", H + "stone_pickaxe", [A("apothic_attributes:mining_speed", 0.2)], "Sharpen it twice a day."),
        ("Pick Work", H + "iron_pickaxe", [A("apothic_attributes:mining_speed", 0.2)], "Rock gives way."),
        ("Steady Swing", H + "cobblestone", [A("apothic_attributes:mining_speed", 0.2)], "Rhythm beats strength."),
        ("Spadework", H + "iron_shovel", [A(H + "player.block_break_speed", 0.2)], "Dirt is just impatient rock."),
        ("Vein Sense", H + "raw_iron", [A("ftbultimine:max_blocks_modifier", 8)], "Follow the seam."),
        ("Hard Rock", H + "deepslate", [A("apothic_attributes:mining_speed", 0.25)], "The deep stuff fights back."),
        ("Careful Hands", H + "iron_ingot", [Pk("careful_hands"), A("apothic_attributes:mining_speed", 0.2)], "Tools last when you're kind to them."),
        ("Timber", H + "iron_axe", [A("ftbultimine:max_blocks_modifier", 16), A(H + "player.block_break_speed", 0.15)], "Fell it, split it, stack it."),
        ("Know Your Rock", H + "stone", [A(H + "player.block_break_speed", 0.2)], "Every stone has a grain."),
        ("Pitman", H + "diamond_pickaxe", [A("apothic_attributes:mining_speed", 0.35), A("ftbultimine:max_blocks_modifier", 8)], "Twenty years underground, and still curious.")],
     [("Lucky Strike", H + "emerald", [A(H + "generic.luck", 0.25)], "Sometimes the rock pays out."),
      ("Wet Work", H + "prismarine_shard", [A(H + "player.submerged_mining_speed", 0.6)], "Flooded drifts are still drifts.")]),
    ("Hall", "#ffcc80", [
        ("Tidy Bench", H + "crafting_table", [A("puffish_attributes:repair_cost", -0.05, "multiply_base"), A("apothic_attributes:experience_gained", 0.05)], "A place for every tool."),
        ("Item Magnet", H + "iron_nugget", [Pk("magnet", 1)], "Drops find their way to you."),
        ("Long Arms", H + "stick", [A(H + "player.block_interaction_range", 0.5)], "Reach the top shelf."),
        ("Stoker", H + "furnace", [Pk("stoker")], "Feed the fire right and it eats less."),
        ("Ledgerwork", H + "writable_book", [A("apothic_attributes:experience_gained", 0.05)], "Write it down, learn it twice."),
        ("Soft Step", H + "white_wool", [A(H + "player.sneaking_speed", 0.15)], "Don't wake the house."),
        ("Patch & Mend", H + "anvil", [A("puffish_attributes:repair_cost", -0.1, "multiply_base"), A(H + "generic.luck", 0.25)], "Waste not."),
        ("Good Neighbour", H + "bell", [A(H + "generic.luck", 0.25)], "Help comes back around."),
        ("Shelf Reach", H + "ladder", [A(H + "player.block_interaction_range", 0.5)], "Built for your own height."),
        ("Master of the House", H + "chest", [A(H + "generic.luck", 0.5), A("apothic_attributes:experience_gained", 0.1), A("puffish_attributes:repair_cost", -0.1, "multiply_base")], "Everything in its place, and you know where.")],
     [("Step Up", H + "oak_stairs", [A(H + "generic.step_height", 0.5)], "Stairs are for other people."),
      ("Warm Kitchen", H + "smoker", [A("puffish_attributes:consuming_speed", 0.1, "multiply_base")], "Something's always on the stove.")]),
    ("Road", "#90caf9", [
        ("Bent Knees", H + "leather_boots", [A(H + "generic.fall_damage_multiplier", -0.1)], "Land like you mean it."),
        ("Swimmer", H + "cod", [A("neoforge:swim_speed", 0.1, "multiply_base")], "River crossings are routine."),
        ("Road Legs", H + "dirt_path", [A(H + "generic.movement_speed", 0.02, "multiply_base")], "Miles get shorter."),
        ("Safe Drop", H + "hay_block", [A(H + "generic.safe_fall_distance", 1)], "Know how far is too far."),
        ("Deep Breath", H + "turtle_scute", [A(H + "generic.oxygen_bonus", 1)], "Count to sixty."),
        ("Rough Ground", H + "coarse_dirt", [A(H + "generic.movement_efficiency", 0.1)], "Mud, sand, soul sand: just ground."),
        ("Tuck and Roll", H + "slime_ball", [A(H + "generic.fall_damage_multiplier", -0.15)], "Gravity's bark is worse than its bite."),
        ("Wader", H + "kelp", [A(H + "generic.water_movement_efficiency", 0.2)], "Water drags less."),
        ("Pathfinder's Pace", H + "compass", [A(H + "generic.movement_speed", 0.02, "multiply_base")], "You know a shortcut."),
        ("Sure-Footed", H + "feather", [A(H + "generic.fall_damage_multiplier", -0.2), A(H + "generic.safe_fall_distance", 2), A(H + "generic.step_height", 0.5)], "You never seem to fall wrong.")],
     [("Fire Drill", H + "flint_and_steel", [A(H + "generic.burning_time", -0.15)], "Stop, drop, roll."),
      ("Long Haul", H + "leather", [A("puffish_attributes:stamina", 1)], "Pack heavy, walk far.")]),
    ])

TREES["frontier"] = dict(title="Frontier", colour="#e57373", icon=H + "iron_sword", bg="minecraft:textures/block/stripped_dark_oak_log.png",
    desc="Fighting and wandering the frontier. Levels from combat, taking hits and covering ground.",
    root=("Frontier Hand", H + "iron_sword", [A(H + "generic.attack_damage", 0.5)], "Everyone out here learns to swing."),
    branches=[
    ("Bulwark", "#c8c8c8", [
        ("Thick Skin", H + "leather_chestplate", [A(H + "generic.max_health", 2)], "Scar tissue is armor too."),
        ("Plated", H + "iron_chestplate", [A(H + "generic.armor", 1)], "Rivets where it counts."),
        ("Rooted", H + "anvil", [A(H + "generic.knockback_resistance", 0.1)], "Plant your feet."),
        ("Shield Wall", H + "shield", [Pk("shield_wall")], "Stand behind me."),
        ("Hardened", H + "iron_block", [A(H + "generic.armor_toughness", 1)], "Dents, not holes."),
        ("Stout", H + "cooked_beef", [A(H + "generic.max_health", 2)], "Eat like a smith."),
        ("Ironclad", H + "chainmail_chestplate", [Pk("ironclad_upkeep"), A(H + "generic.armor", 2)], "Look after your kit and it looks after you."),
        ("Brace", H + "tnt", [A(H + "generic.explosion_knockback_resistance", 0.2)], "Blasts move other people."),
        ("Second Wind", H + "golden_apple", [A("apothic_attributes:healing_received", 0.1)], "Get up."),
        ("Revenant", H + "totem_of_undying", [Pk("last_stand"), A("apothic_attributes:ghost_health", 4)], "Too stubborn to die today.")],
     [("Bulk", H + "iron_chestplate", [A(H + "generic.armor", 1)], "Another layer."),
      ("Sidestep", H + "leather_boots", [A("apothic_attributes:dodge_chance", 0.02)], "Not there when it lands.")]),
    ("Warpath", "#e05050", [
        ("Heavy Hand", H + "stone_sword", [A(H + "generic.attack_damage", 0.5)], "Hit it like you mean it."),
        ("Quick Hands", H + "golden_sword", [A(H + "generic.attack_speed", 0.04, "multiply_base")], "First swing wins."),
        ("Eye for Gaps", H + "spider_eye", [A("apothic_attributes:crit_chance", 0.02)], "Armour has seams."),
        ("Cleave", H + "iron_axe", [Pk("cleave")], "One swing, many problems solved."),
        ("Edge", H + "grindstone", [A(H + "generic.attack_damage", 0.5)], "A keen blade."),
        ("Brutal", H + "bone", [A("apothic_attributes:crit_damage", 0.1)], "Make it count."),
        ("Wide Arc", H + "iron_sword", [A(H + "player.sweeping_damage_ratio", 0.2)], "Swing through, not at."),
        ("Shred", H + "flint", [A("apothic_attributes:armor_shred", 0.05)], "Find the rivets."),
        ("Momentum", H + "blaze_powder", [A(H + "generic.attack_speed", 0.04, "multiply_base")], "Keep swinging."),
        ("Executioner", H + "wither_skeleton_skull", [Pk("executioner"), A("apothic_attributes:current_hp_damage", 0.03)], "End it.")],
     [("Reach", H + "trident", [A(H + "player.entity_interaction_range", 0.5)], "A longer arm."),
      ("Bruiser", H + "piston", [A(H + "generic.attack_knockback", 0.3)], "Send them back.")]),
    ("Deadeye", "#e8c55a", [
        ("Steady Draw", H + "bow", [A("apothic_attributes:draw_speed", 0.05)], "Breathe out, release."),
        ("Fletching", H + "arrow", [A("apothic_attributes:arrow_damage", 0.05)], "Straight shafts."),
        ("Far Sight", H + "spyglass", [A("apothic_attributes:arrow_velocity", 0.1)], "Lead the target."),
        ("Hunter's Mark", H + "target", [Pk("hunters_mark")], "Paint it, then everyone shoots."),
        ("Pinpoint", H + "feather", [A("apothic_attributes:crit_chance", 0.02)], "Through the visor."),
        ("Volley", H + "crossbow", [A("apothic_attributes:projectile_damage", 0.05)], "Any missile will do."),
        ("Ricochet", H + "dispenser", [Pk("ricochet")], "Bank shots."),
        ("Quick Quiver", H + "leather", [A("apothic_attributes:draw_speed", 0.05)], "Nock, draw, loose."),
        ("Broadhead", H + "iron_ingot", [A("apothic_attributes:arrow_damage", 0.1)], "Big holes."),
        ("Long Shot", H + "creeper_head", [Pk("long_shot"), A("apothic_attributes:crit_damage", 0.15)], "Further is better.")],
     [("Still Hunter", H + "fern", [A("caverns_and_chasms:stealth", 0.08)], "They never hear you."),
      ("Hallmarked Aim", H + "spectral_arrow", [A("hallmarked:projectile_damage", 0.05)], "Good kit shoots true.")]),
    ("Pathfinder", "#7ec0ee", [
        ("Light Step", H + "leather_boots", [A(H + "generic.movement_speed", 0.02, "multiply_base")], "Travel light."),
        ("Spring", H + "rabbit_foot", [A(H + "generic.jump_strength", 0.03)], "Up and over."),
        ("Nimble", H + "string", [A("apothic_attributes:dodge_chance", 0.02)], "Duck."),
        ("Dash", H + "sugar", [Pk("dash")], "Gone in a blink."),
        ("Cat Fall", H + "slime_ball", [A(H + "generic.fall_damage_multiplier", -0.15)], "Land soft."),
        ("Stride", H + "dirt_path", [A(H + "generic.step_height", 0.5)], "Ledges are steps."),
        ("Wall Cling", H + "cobweb", [Pk("wall_cling")], "Hold on."),
        ("Fleet", H + "sugar", [A(H + "generic.movement_speed", 0.03, "multiply_base")], "Outrun trouble."),
        ("Featherweight", H + "phantom_membrane", [A(H + "generic.gravity", -0.005)], "Lighter than you look."),
        ("Double Jump", H + "rabbit_foot", [Pk("double_jump"), A(H + "generic.fall_damage_multiplier", -0.2), A(H + "generic.safe_fall_distance", 3)], "One more step, on air.")],
     [("Mountaineer", H + "ladder", [A(H + "generic.movement_efficiency", 0.15)], "Any slope is a road."),
      ("Lungs", H + "turtle_scute", [A(H + "generic.oxygen_bonus", 2)], "Hold your breath.")]),
    ])

C = "create:"; CE = "creativeengineering:"
TREES["workshop"] = dict(title="Workshop", colour="#c08a4a", icon=C + "cogwheel", bg="minecraft:textures/block/copper_block.png",
    desc="The Guild's way: engines, steel, machinery. Levels from crafting Create, Creative Engineering and Cog & Cultivar parts. Foundation-Master Gale would approve.",
    root=("Apprentice Wright", C + "wrench", [A(H + "player.block_interaction_range", 0.5)], "Every wright starts with a wrench."),
    branches=[
    ("Gearwork", "#d4a25a", [
        ("Steady Hands", C + "shaft", [A(H + "player.block_break_speed", 0.15)], "Measure twice."),
        ("Overclock", C + "cogwheel", [Pk("overclock", 1)], "Your machines work harder when you're watching."),
        ("Torque", C + "large_cogwheel", [A(H + "player.block_interaction_range", 0.5)], "Leverage."),
        ("Gearing", C + "gearbox", [A(H + "player.block_break_speed", 0.15)], "The right ratio."),
        ("Overclock II", C + "rotation_speed_controller", [Pk("overclock", 2)], "Push the governor."),
        ("Tolerances", C + "precision_mechanism", [A(H + "player.block_break_speed", 0.15)], "A thou is a mile."),
        ("Spanner Reach", C + "mechanical_arm", [A(H + "player.block_interaction_range", 0.5)], "Get in there."),
        ("Shop Discipline", C + "brass_ingot", [A("puffish_attributes:repair_cost", -0.1, "multiply_base"), A(H + "player.block_break_speed", 0.15)], "Clean bench, clean work."),
        ("Clockwork Mind", C + "clockwork_bearing", [A(H + "player.block_break_speed", 0.15)], "You think in gears now."),
        ("Overclock III", C + "steam_engine", [Pk("overclock", 3), A(H + "player.block_interaction_range", 1)], "Everything near you runs hot.")],
     [("Boilerplate", CE + "steel_sheet", [A(H + "generic.armor", 1)], "Steel where it matters."),
      ("Gauge Reader", C + "goggles", [A("apothic_attributes:experience_gained", 0.05)], "You read the machine, the machine reads you.")]),
    ("Foundry", "#b0602c", [
        ("Coke Hand", CE + "coal_coke", [A(H + "generic.burning_time", -0.15)], "Heat is a tool."),
        ("Auto-Smelt", CE + "blast_furnace_bricks", [Pk("auto_smelt")], "Ore comes out ingots."),
        ("Cast Iron", CE + "cast_iron_ingot", [A(H + "generic.armor", 1)], "Brittle, but heavy."),
        ("Annealed", CE + "blister_steel_ingot", [A(H + "generic.armor_toughness", 1)], "Slow cooling, hard heart."),
        ("Forge Lungs", H + "blast_furnace", [A(H + "generic.burning_time", -0.15)], "Breathing smoke for years."),
        ("Steelwright", CE + "steel_ingot", [A("hallmarked:damage_resistance", 0.02)], "Good steel saves lives."),
        ("Smith's Eye", H + "smithing_table", [A("puffish_attributes:repair_cost", -0.1, "multiply_base"), A(H + "generic.armor", 1)], "Spot the flaw before it fails."),
        ("Heavy Plate", CE + "steel_gear", [A(H + "generic.armor", 1)], "Wear the work."),
        ("Quench", H + "water_bucket", [A(H + "generic.armor_toughness", 1)], "Hiss."),
        ("Master Smith", CE + "steel_ingot", [A("hallmarked:damage_resistance", 0.04), A("puffish_attributes:repair_cost", -0.15, "multiply_base"), A(H + "generic.armor_toughness", 1)], "The Guild's finest hands.")],
     [("Fireproof", H + "magma_cream", [A(H + "generic.burning_time", -0.15)], "Used to the heat."),
      ("Ironmonger", H + "iron_block", [A(H + "generic.knockback_resistance", 0.1)], "Heavy as your stock.")]),
    ("Field Works", "#8bc34a", [
        ("Assayer", "cultivar:assaying_engine", [A(H + "generic.luck", 0.25)], "Read the soil."),
        ("Limed Soil", "cultivar:agricultural_lime", [A("puffish_attributes:natural_regeneration", 0.05, "multiply_base")], "Sweeten the ground."),
        ("Cloche Keeper", "cultivar:bell_cloche", [A("puffish_attributes:consuming_speed", 0.1, "multiply_base")], "Glass and patience."),
        ("Mechanised Rows", C + "mechanical_harvester", [A(H + "generic.max_health", 1)], "Let the harvester walk."),
        ("Botanist", "cultivar:botanical_ledger", [A("apothic_attributes:experience_gained", 0.05)], "Every cross recorded."),
        ("Compost Heap", "cultivar:compost", [A("puffish_attributes:natural_regeneration", 0.05, "multiply_base")], "Nothing wasted."),
        ("Seed Bank", H + "wheat_seeds", [A(H + "generic.luck", 0.25)], "The good strains."),
        ("Irrigation", C + "fluid_pipe", [A(H + "generic.max_health", 1)], "Water where it's wanted."),
        ("Brass Dial", "cultivar:brass_dial", [A("apothic_attributes:experience_gained", 0.05)], "Measured growth."),
        ("Green Thumb III", "cultivar:chromatic_assaying_engine", [Pk("crop_growth", 3), A(H + "generic.luck", 0.5)], "The Guild's own farms, at your elbow.")],
     [("Plough", C + "mechanical_plough", [A(H + "player.block_break_speed", 0.2)], "Break the ground fast."),
      ("Orchard", H + "apple", [A(H + "generic.max_health", 1)], "Planted for your grandchildren.")]),
    ("Excavation", "#9e9e9e", [
        ("Drill Bit", C + "mechanical_drill", [A("apothic_attributes:mining_speed", 0.2)], "Spinning steel."),
        ("Chain Mining", H + "chain", [A("ftbultimine:max_blocks_modifier", 8)], "One swing, the whole vein."),
        ("Less Sweat", H + "bread", [A("ftbultimine:exhaustion_modifier", -2)], "Machines do the heavy part."),
        ("Bore", C + "andesite_alloy", [A("apothic_attributes:mining_speed", 0.2)], "Through, not around."),
        ("Bigger Bites", H + "raw_iron_block", [A("ftbultimine:max_blocks_modifier", 16)], "Take the whole seam."),
        ("Quick Reset", H + "clock", [A("ftbultimine:cooldown_modifier", -5)], "Again."),
        ("Shaft Sinker", H + "rail", [A("apothic_attributes:mining_speed", 0.2)], "Straight down, carefully."),
        ("Pneumatics", C + "encased_fan", [A("apothic_attributes:mining_speed", 0.2)], "Blow the dust out."),
        ("Lean Crew", H + "cooked_beef", [A("ftbultimine:exhaustion_modifier", -2)], "Fed men dig faster."),
        ("Strip Mine", C + "mechanical_drill", [A("ftbultimine:max_blocks_modifier", 32), A("apothic_attributes:mining_speed", 0.35)], "Take the mountain home.")],
     [("Blast Crew", H + "tnt", [A(H + "generic.explosion_knockback_resistance", 0.2)], "Stand back."),
      ("Tunnel Light", H + "lantern", [A(H + "generic.luck", 0.25)], "You see the glint first.")]),
    ])

T = "thaumaturge:"
TREES["arcana"] = dict(title="Arcana", colour="#b388ff", icon=T + "salis_mundus", bg="minecraft:textures/block/amethyst_block.png",
    desc="Marsh's way: vis, wards and the thinning studied up close. Levels from Thaumaturge crafting and enchanting.",
    root=("Salted Fingers", T + "salis_mundus", [A("thaumaturge:vis_discount", 0.02)], "The salts tell the truth."),
    branches=[
    ("Vis Craft", "#ce93d8", [
        ("Thrift", T + "wand", [A("thaumaturge:vis_discount", 0.02)], "A little vis goes a long way."),
        ("Proficient", T + "wand_cap_iron", [A("apothic_attributes:experience_gained", 0.05)], "Practice."),
        ("Thin Hands", T + "amber", [A("thaumaturge:vis_discount", 0.02)], "Don't spill."),
        ("Gold Caps", T + "wand_cap_gold", [A("thaumaturge:vis_discount", 0.02)], "Better conductors."),
        ("Resonance", T + "vis_resonator", [A("thaumaturge:vis_discount", 0.02)], "Tune it."),
        ("Thaumium", T + "ingot_thaumium", [A(H + "generic.armor", 1)], "Metal that remembers."),
        ("Quicksilver Wits", T + "quicksilver", [A(H + "generic.movement_speed", 0.02, "multiply_base")], "Fast and slippery."),
        ("Matrix", T + "infusion_matrix", [A("thaumaturge:vis_discount", 0.03)], "Hold it all in balance."),
        ("Scholar", T + "thaumonomicon", [A("apothic_attributes:experience_gained", 0.1)], "Read the margins too."),
        ("Thrifty Focus", T + "wand_cap_thaumium", [A("thaumaturge:vis_discount", 0.05), A("apothic_attributes:experience_gained", 0.1)], "Marsh's own trick.")],
     [("Crucible Hands", T + "crucible", [A(H + "generic.burning_time", -0.15)], "Used to the boil."),
      ("Alembic", T + "alembic", [A("apothic_attributes:healing_received", 0.1)], "Distil it down.")]),
    ("Warding", "#80deea", [
        ("Warded", T + "warded_glass", [A("caverns_and_chasms:magic_protection", 0.05)], "Glass that says no."),
        ("Resist", T + "amber_block", [A("lodestone:magic_resistance", 1)], "Bend, don't break."),
        ("Grounded", T + "stone_arcane", [A("caverns_and_chasms:magic_protection", 0.05)], "Stand on old stone."),
        ("Steady Mind", T + "research_table", [A(H + "generic.max_health", 2)], "Don't let it in."),
        ("Ward Lines", T + "inlay", [A("lodestone:magic_resistance", 1)], "Draw the circle."),
        ("Amber Skin", T + "amber", [A("caverns_and_chasms:magic_protection", 0.05)], "Preserved."),
        ("Pedestal", T + "pedestal_arcane", [A("lodestone:magic_resistance", 1)], "Set it apart."),
        ("Clear Head", H + "glass_bottle", [A("apothic_attributes:healing_received", 0.1)], "Bounce back."),
        ("Inner Ward", T + "goggles_revealing", [A("caverns_and_chasms:magic_protection", 0.05)], "See it coming."),
        ("Arcane Ward", T + "jar_normal", [Pk("arcane_ward"), A("lodestone:magic_resistance", 2)], "A shield that refills itself.")],
     [("Thick Hide", H + "leather", [A(H + "generic.armor", 1)], "Mundane, but it works."),
      ("Calm", H + "lily_pad", [A("puffish_attributes:natural_regeneration", 0.1, "multiply_base")], "Breathe.")]),
    ("Hexcraft", "#7e57c2", [
        ("Spark", T + "crystal_ignis", [A("caverns_and_chasms:magic_damage", 0.5)], "Ignis bites."),
        ("Frost", T + "crystal_aqua", [A("apothic_attributes:cold_damage", 1)], "Aqua chills."),
        ("Burn", H + "blaze_powder", [A("apothic_attributes:fire_damage", 1)], "Make it hurt longer."),
        ("Lodestar", H + "lodestone", [A("lodestone:magic_damage", 0.25)], "Pull it true."),
        ("Hex", T + "crystal_perditio", [Pk("hex")], "Rot and weakness, on a whim."),
        ("Focus", T + "focal_manipulator", [A("caverns_and_chasms:magic_damage", 0.5)], "Aim the spell."),
        ("Blight", H + "wither_rose", [A("apothic_attributes:current_hp_damage", 0.02)], "Eats the strong."),
        ("Cold Iron", H + "iron_ingot", [A("apothic_attributes:cold_damage", 1)], "Fey things hate it."),
        ("Overload", H + "end_crystal", [A("lodestone:magic_damage", 0.5)], "More than it can hold."),
        ("Arcane Overload", T + "crystal_vitium", [A("caverns_and_chasms:magic_damage", 2), A("apothic_attributes:fire_damage", 1), A("apothic_attributes:cold_damage", 1)], "Flux, thrown at people.")],
     [("Thin Edge", H + "amethyst_shard", [A("apothic_attributes:crit_chance", 0.02)], "Cuts between."),
      ("Pierce", H + "trident", [A("apothic_attributes:prot_pierce", 1)], "Through the ward.")]),
    ("Surveyor", "#4db6ac", [
        ("Field Stakes", H + "stick", [A(H + "generic.luck", 0.25)], "Mark it."),
        ("Counts", T + "research_note", [A("apothic_attributes:experience_gained", 0.05)], "Write every number."),
        ("Divining", T + "salis_mundus", [A(H + "generic.luck", 0.25)], "The salts point."),
        ("Ore Sense", T + "ore_cinnabar", [A("apothic_attributes:mining_speed", 0.2)], "Cinnabar sings."),
        ("Prospector", H + "spyglass", [Pk("prospector")], "See the ore through the walls."),
        ("Footwork", H + "leather_boots", [A(H + "generic.movement_speed", 0.02, "multiply_base")], "Walk every stake."),
        ("Sleep in Boots", H + "white_bed", [A(H + "generic.max_health", 2)], "Ready to move."),
        ("Mapper", H + "map", [A("apothic_attributes:experience_gained", 0.05)], "Every soft spot logged."),
        ("Lucky Find", H + "emerald", [A(H + "generic.luck", 0.25)], "Somebody dropped this."),
        ("Marsh's Eye", T + "goggles_revealing", [A(H + "generic.luck", 0.5), A("apothic_attributes:experience_gained", 0.15), A("apothic_attributes:mining_speed", 0.25)], "Nothing in the field escapes you.")],
     [("Pathfinding", H + "compass", [A(H + "generic.movement_efficiency", 0.1)], "Any ground."),
      ("Collector", H + "chest", [A(H + "generic.luck", 0.25)], "Specimens everywhere.")]),
    ])

NV = "neovitae:"
TREES["blood"] = dict(title="Blood", colour="#c62828", icon=NV + "blood_orb_weak", bg="minecraft:textures/block/red_nether_bricks.png",
    desc="The Penitent's way: what the gates took must be paid back. Levels from NeoVitae crafting, bleeding and healing.",
    root=("First Drop", NV + "blood_orb_weak", [A(NV + "bonus_self_sacrifice", 5)], "Nothing crosses for free."),
    branches=[
    ("Altar", "#e53935", [
        ("Offering", NV + "ara_vitae", [A(NV + "bonus_sacrifice", 5)], "Give."),
        ("Steady Rite", NV + "rune_blank", [A(H + "generic.max_health", 1)], "The rite takes as long as it takes."),
        ("Tithe", NV + "rune_sacrifice", [A(NV + "bonus_sacrifice", 5)], "A tenth, then more."),
        ("Incense", NV + "incense_altar", [A("puffish_attributes:natural_regeneration", 0.1, "multiply_base")], "Smoke and patience."),
        ("Runecutter", NV + "rune_capacity", [A(NV + "bonus_sacrifice", 10)], "Deeper grooves."),
        ("Kept Vigil", H + "candle", [A(H + "generic.max_health", 1)], "The lamp stays lit."),
        ("Bloodstone", NV + "bloodstone_brick", [A(NV + "bonus_sacrifice", 10)], "Stone that drinks."),
        ("Activation", NV + "activation_crystal_weak", [A(NV + "bonus_spiritus", 10)], "Wake the circle."),
        ("Master Stone", NV + "master_ritual_stone", [A(H + "generic.max_health", 2)], "The centre holds."),
        ("Penitent's Toll", NV + "blood_orb_magician", [A(NV + "bonus_sacrifice", 20), A(NV + "bonus_spiritus", 15)], "Paid in full, and then some.")],
     [("Ritual Diviner", NV + "ritual_diviner", [A("apothic_attributes:experience_gained", 0.05)], "See the shape before you build it."),
      ("Imperfect Rite", NV + "imperfect_ritual_stone", [A(H + "generic.luck", 0.25)], "Close enough, sometimes.")]),
    ("Offering", "#ad1457", [
        ("Steel Nerve", NV + "throwing_dagger", [A(NV + "bonus_self_sacrifice", 10)], "It only hurts at first."),
        ("Thick Blood", H + "red_dye", [A(H + "generic.max_health", 2)], "More to give."),
        ("Penance", H + "red_candle", [A(NV + "bonus_self_sacrifice", 10)], "Each cut a payment."),
        ("Clot", H + "rotten_flesh", [A("apothic_attributes:healing_received", 0.1)], "Stop the flow."),
        ("Martyr's Tally", NV + "blood_orb_apprentice", [A(NV + "player.self_sacrifice_multiplier", 0.25)], "Count every drop."),
        ("Scar Tissue", H + "leather", [A(H + "generic.max_health", 2)], "Healed over, stronger."),
        ("Soul Siphon", H + "soul_lantern", [Pk("soul_siphon")], "Their life, your debt paid."),
        ("Bleed Well", H + "glass_bottle", [A(NV + "bonus_self_sacrifice", 10)], "Clean cuts."),
        ("Overflow", H + "golden_apple", [A("apothic_attributes:overheal", 0.15)], "More life than fits."),
        ("Martyr", NV + "blood_orb_master", [A(NV + "player.self_sacrifice_multiplier", 0.25), A(NV + "bonus_self_sacrifice", 20), A(H + "generic.max_health", 2)], "All of it, gladly.")],
     [("Regrowth", H + "sweet_berries", [A("puffish_attributes:natural_regeneration", 0.1, "multiply_base")], "It comes back."),
      ("Stoic", H + "shield", [A(H + "generic.knockback_resistance", 0.1)], "Bleed standing.")]),
    ("Sigils", "#ff7043", [
        ("Bound Water", NV + "sigil_water", [A(NV + "sigil_cost_reduction", 5)], "Cheap miracles."),
        ("Bound Air", NV + "sigil_air", [A(H + "generic.fall_damage_multiplier", -0.1)], "Lighter on your feet."),
        ("Bound Lava", NV + "sigil_lava", [A(NV + "sigil_cost_reduction", 5)], "Fire on tap."),
        ("Scribe", NV + "lex_vitae", [A("apothic_attributes:experience_gained", 0.05)], "Write the binding small."),
        ("Bound Void", NV + "sigil_void", [A(NV + "sigil_cost_reduction", 5)], "Swallow it."),
        ("Tabula", NV + "tabula_vitae", [A(NV + "bonus_spiritus", 10)], "A slate for souls."),
        ("Efficient Bind", NV + "sigil_holding", [A(NV + "sigil_cost_reduction", 5)], "Less LP per wonder."),
        ("Demonite", NV + "demonite_fragment", [A(H + "generic.armor_toughness", 1)], "Hard-won metal."),
        ("Hellfire", NV + "hellfire_forge", [A(NV + "bonus_spiritus", 10)], "Forged in will."),
        ("Bound Sigils", NV + "sigil_magnetism", [A(NV + "sigil_cost_reduction", 15), A(NV + "bonus_spiritus", 15)], "Every sigil half price.")],
     [("Spiritus Gem", NV + "spiritus_gem_petty", [A(NV + "bonus_spiritus", 10)], "Hold the will."),
      ("Alchemist", NV + "arcane_scribe_tool", [A("puffish_attributes:natural_regeneration", 0.1, "multiply_base")], "Arrays, not recipes.")]),
    ("Sanguine", "#b71c1c", [
        ("Thirst", H + "iron_sword", [A("caverns_and_chasms:lifesteal", 0.02)], "Take a little back."),
        ("Blood Shield", NV + "blood_orb_weak", [A(NV + "blood_shield", 0.25)], "Wear it."),
        ("Red Edge", H + "redstone", [A(H + "generic.attack_damage", 0.5)], "Wet steel."),
        ("Siphon", H + "glass_bottle", [A(NV + "blood_siphon", 1)], "Drink deep."),
        ("Bloodrush", H + "wither_rose", [Pk("bloodrush")], "Every kill makes you faster."),
        ("Leech", H + "spider_eye", [A("apothic_attributes:life_steal", 0.02)], "Heal on the hit."),
        ("Crimson Ward", H + "red_stained_glass", [A(NV + "blood_shield", 0.5)], "Blood hardens."),
        ("Feral", H + "bone", [A("apothic_attributes:crit_damage", 0.1)], "Smell it."),
        ("Deep Siphon", H + "honey_bottle", [A(NV + "blood_siphon", 2)], "More."),
        ("Sentient", NV + "sentient_sword", [A("caverns_and_chasms:lifesteal", 0.04), A(NV + "blood_shield", 1), A(H + "generic.attack_damage", 1)], "The blade remembers who it fed.")],
     [("Gore", H + "rotten_flesh", [A("apothic_attributes:armor_shred", 0.05)], "Open them up."),
      ("Hunger", H + "cooked_beef", [A("puffish_attributes:consuming_speed", 0.1, "multiply_base")], "Always hungry now.")]),
    ])

TB = "tarbound:"
TREES["spirits"] = dict(title="Spirits", colour="#5c6bc0", icon=TB + "tar_bucket", bg="minecraft:textures/block/black_concrete.png",
    desc="Brandt's way: tar, wax and the machine spirits between worlds. Levels from Tarbound crafting and from trading.",
    root=("Candle Money", TB + "tallow", [A(H + "generic.luck", 0.25)], "The things in the tanks prefer candlelight."),
    branches=[
    ("Bargain", "#7986cb", [
        ("Haggler", H + "emerald", [A(H + "generic.luck", 0.25)], "Never take the first price."),
        ("Contract", TB + "blank_contract", [A("apothic_attributes:experience_gained", 0.05)], "Read the small print."),
        ("Fair Trade", H + "gold_nugget", [A(H + "generic.luck", 0.25)], "Fair is negotiable."),
        ("Scribe's Desk", TB + "scribing_lectern", [A("puffish_attributes:repair_cost", -0.1, "multiply_base"), A(H + "generic.luck", 0.25)], "Everything has a price, written."),
        ("Votive", TB + "votive_rack", [A(H + "generic.luck", 0.25)], "A coin for the box."),
        ("Reliquary", TB + "reliquary", [A("apothic_attributes:experience_gained", 0.05)], "They work while you sleep."),
        ("Treasure Hunter", H + "gold_ingot", [Pk("treasure_hunter")], "The rock gives up its secrets."),
        ("Ledger", TB + "spirit_contract", [A(H + "generic.luck", 0.5)], "Paid on time."),
        ("Dealer", H + "emerald_block", [A("puffish_attributes:fortune", 0.5)], "Always a little extra."),
        ("Brandt's Bargain", TB + "spirit_board", [A(H + "generic.luck", 1), A("puffish_attributes:fortune", 1)], "You've started answering.")],
     [("Tithe Box", H + "chest", [A(H + "generic.luck", 0.25)], "They count it."),
      ("Wax Seal", TB + "plant_wax", [A("puffish_attributes:repair_cost", -0.05, "multiply_base"), A("apothic_attributes:experience_gained", 0.05)], "Sealed and binding.")]),
    ("Pull", "#9fa8da", [
        ("Reach Out", H + "fishing_rod", [A(H + "player.entity_interaction_range", 0.5)], "Things come closer."),
        ("Antenna", TB + "tar_antenna", [A(H + "player.block_interaction_range", 0.5)], "Hear further."),
        ("Draw", H + "lead", [A(H + "generic.luck", 0.25)], "Gently."),
        ("Transient", TB + "transient_antenna", [A(H + "player.block_interaction_range", 0.5)], "Here and not."),
        ("Weeping Seep", TB + "weeping_seep", [A("apothic_attributes:experience_gained", 0.05)], "It gives what it's given."),
        ("Pitch Cask", TB + "pitch_cask", [A(H + "player.entity_interaction_range", 0.5)], "Barrel of night."),
        ("Scrying", TB + "scrying_font", [A(H + "generic.luck", 0.25)], "Look into the black."),
        ("Grasp", H + "slime_ball", [A(H + "player.block_interaction_range", 0.5)], "Sticky fingers."),
        ("Bottomless", TB + "bottomless_seep", [A("apothic_attributes:experience_gained", 0.1)], "It never runs out."),
        ("Brandt's Pull", TB + "essence_of_the_void_bucket", [Pk("magnet", 2), A(H + "player.block_interaction_range", 1)], "Everything drifts your way.")],
     [("Collector", H + "bundle", [A(H + "generic.luck", 0.25)], "Pockets everywhere."),
      ("Long Fingers", H + "stick", [A(H + "player.entity_interaction_range", 0.5)], "Just out of reach, until now.")]),
    ("Shade", "#424242", [
        ("Quiet", H + "black_wool", [A("caverns_and_chasms:stealth", 0.05)], "Spirits don't hear you either."),
        ("Soft Soles", H + "leather_boots", [A(H + "player.sneaking_speed", 0.15)], "Creep."),
        ("Slip", H + "ink_sac", [A("apothic_attributes:dodge_chance", 0.02)], "Into the black."),
        ("Ossuary", TB + "ossuary", [A("apothic_attributes:ghost_health", 2)], "Bones remember."),
        ("Shadowed", H + "black_candle", [A("caverns_and_chasms:stealth", 0.05)], "Lightless."),
        ("Votive Skull", TB + "votive_skull", [A("apothic_attributes:ghost_health", 2)], "Keep the racks lit."),
        ("Fade", H + "glass", [A("apothic_attributes:dodge_chance", 0.02)], "Look again."),
        ("Weakened Soul", TB + "weakened_soul", [A(H + "generic.max_health", 2)], "Something to borrow from."),
        ("Night Walker", H + "ender_eye", [A("caverns_and_chasms:stealth", 0.08)], "They lose you."),
        ("Shade-Touched", TB + "shade", [A("apothic_attributes:ghost_health", 4), A("apothic_attributes:dodge_chance", 0.04), A("caverns_and_chasms:stealth", 0.1)], "Half in the between.")],
     [("Cold Hands", H + "snowball", [A("apothic_attributes:cold_damage", 1)], "The between is cold."),
      ("Tar Feet", TB + "tar_bucket", [A(H + "generic.movement_efficiency", 0.1)], "Tar doesn't slow you now.")]),
    ("Tar", "#212121", [
        ("Tarred", TB + "tar_bucket", [A(H + "generic.armor", 1)], "Black and sticky armour."),
        ("Soaked Planks", TB + "tar_soaked_planks", [A(H + "generic.armor_toughness", 1)], "Waterproof, rotproof."),
        ("Tallow Lamp", TB + "tallow", [A(H + "generic.burning_time", -0.15)], "Slow burn."),
        ("Pitch", H + "coal_block", [A(H + "generic.knockback_resistance", 0.1)], "Heavy."),
        ("Sealed", TB + "plant_wax", [A(H + "generic.armor", 1)], "Nothing gets in."),
        ("Black Lungs", H + "smoker", [A(H + "generic.oxygen_bonus", 2)], "Used to the fumes."),
        ("Tar Wall", TB + "tar_soaked_log", [A(H + "generic.armor_toughness", 1)], "Hold the line."),
        ("Steward", H + "iron_ingot", [A("hallmarked:damage_resistance", 0.02)], "Look after the place."),
        ("Pitch Black", H + "black_concrete", [A(H + "generic.knockback_resistance", 0.1)], "Immovable."),
        ("Tarbound", TB + "tar_bucket", [A(H + "generic.armor", 2), A(H + "generic.armor_toughness", 2), A("hallmarked:damage_resistance", 0.04)], "The tar keeps you now.")],
     [("Smoke Eater", H + "campfire", [A(H + "generic.burning_time", -0.15)], "Breathe it in."),
      ("Stick Around", H + "slime_block", [A(H + "generic.max_health", 2)], "Hard to shift.")]),
    ])

# the convergence: four branches, each ending in one researcher's exclusive keystone (I-40 rewards kept)
KEY = {
    "guild": ("Gale's Bracing", "#c08a4a", C + "cogwheel", [Pk("overclock", 4), A(H + "generic.armor", 4), A(H + "generic.armor_toughness", 2), A(H + "generic.knockback_resistance", 0.2)], "gales_bank_shovel", "Gale's Bank Shovel", "Brace the gates. Hold the worlds apart."),
    "thaumic": ("Marsh's Survey", "#b388ff", T + "salis_mundus", [Pk("prospector"), A("thaumaturge:vis_discount", 0.1), A(H + "generic.luck", 1)], "marshs_field_boots", "Marsh's Field Boots", "Understand the thinning. Then use it."),
    "blood": ("the Penitent's Vigil", "#c62828", NV + "blood_orb_weak", [Pk("bloodrush"), Pk("last_stand"), A(H + "generic.max_health", 4)], "penitents_lamp", "the Penitent's Lamp", "What the gates took must be paid back."),
    "spirits": ("Brandt's Bargain", "#5c6bc0", TB + "tar_bucket", [Pk("treasure_hunter"), Pk("magnet", 2), A(H + "generic.luck", 2)], "brandts_waxed_hood", "Brandt's Waxed Hood", "The spirits were always between. Answer them."),
}
TREES["convergence"] = dict(title="Convergence", colour="#ffd54f", icon=H + "ender_eye", bg="minecraft:textures/block/end_stone_bricks.png",
    desc="What the Guild is building toward. Points come from finding the places where the world runs thin; at the end you may follow only one researcher.",
    root=("The Thinning", H + "ender_eye", [("r", {"type": "puffish_skills:tag", "data": {"tag": "convergence_seen"}}), A(H + "generic.luck", 0.25)], "Leaning grass. Warm stone. Voices in the boiler rooms."),
    branches=[
    ("Gale", "#c08a4a", [
        ("Foundations", C + "andesite_casing", [A(H + "generic.armor", 1)], "Forty tons of steel, not a hair out of true."),
        ("Bracing", CE + "steel_rod", [A(H + "generic.knockback_resistance", 0.05)], "Order a lot more bracing."),
        ("Gate One", H + "iron_bars", [A(H + "generic.armor_toughness", 1)], "The ground under it hums."),
        ("Riveter", CE + "steel_sheet", [A(H + "generic.armor", 1)], "Tobin, riveter. Fell."),
        ("Circular No. 7", H + "paper", [A(H + "generic.max_health", 2)], "Morale is a structural material."),
        ("Frame", C + "metal_girder", [A(H + "generic.armor_toughness", 1)], "A hole is only as safe as its frame."),
        ("Committee", H + "writable_book", [A("apothic_attributes:experience_gained", 0.05)], "Give me committees, and I'll give you a hole."),
        ("Steel Will", CE + "steel_ingot", [A(H + "generic.knockback_resistance", 0.05)], "Hold."),
        ("Headframe", C + "rope_pulley", [A(H + "generic.armor", 2)], "The proving grounds."),
        ("Gale's Bracing", None, [], "")],
     [("Survey Order", H + "map", [A(H + "generic.luck", 0.25)], "If you're not sure whether it's rock, it isn't."),
      ("Gauge Card", H + "paper", [A("apothic_attributes:experience_gained", 0.05)], "Burn this card.")]),
    ("Marsh", "#b388ff", [
        ("Eastern Stake", H + "stick", [A(H + "generic.luck", 0.25)], "Readings have doubled since the first test."),
        ("Leaning Grass", H + "short_grass", [A("caverns_and_chasms:magic_protection", 0.05)], "A wind that isn't blowing."),
        ("Boots On", H + "leather_boots", [A(H + "generic.movement_speed", 0.02, "multiply_base")], "I have taken to sleeping with my boots on."),
        ("Pooling", T + "crystal_aer", [A("thaumaturge:vis_discount", 0.02)], "Not leaking out. Pooling in."),
        ("Stake 9", T + "salis_mundus", [A("lodestone:magic_resistance", 1)], "Somebody surveyed this before me."),
        ("Unsent", H + "writable_book", [A("apothic_attributes:experience_gained", 0.05)], "That frightens me less than it should."),
        ("Soft Ground", H + "mud", [A(H + "generic.luck", 0.25)], "Places where the world gives."),
        ("Index of Thin Places", H + "book", [A("thaumaturge:vis_discount", 0.03)], "Every place a compass points wrong."),
        ("Black Shape", H + "crying_obsidian", [A("caverns_and_chasms:magic_protection", 0.05)], "Every compass in the camp points at it."),
        ("Marsh's Survey", None, [], "")],
     [("Ringing Geode", H + "amethyst_shard", [A(H + "generic.luck", 0.25)], "The men hum back."),
      ("Old Bones", H + "bone_block", [A("apothic_attributes:experience_gained", 0.05)], "Reaching for the same place.")]),
    ("Penitent", "#c62828", [
        ("The Lamp", H + "lantern", [A(H + "generic.max_health", 2)], "It has not gone out since the second gate."),
        ("Owed", H + "gold_nugget", [A(NV + "bonus_sacrifice", 5)], "Every pound of heat was owed to someone."),
        ("Vigil", H + "red_candle", [A("puffish_attributes:natural_regeneration", 0.1, "multiply_base")], "Keep it lit for the crew."),
        ("West Transept", NV + "bloodstone_brick", [A(NV + "bonus_self_sacrifice", 10)], "The blood side."),
        ("Payment", H + "emerald", [A(H + "generic.max_health", 2)], "Better we choose what to give."),
        ("Burial Register", H + "writable_book", [A("apothic_attributes:healing_received", 0.05)], "Drowned dry: no water in him at all."),
        ("Ritual Ring", NV + "ritual_stone", [A(NV + "bonus_sacrifice", 10)], "Someone paid here before us."),
        ("Collector", H + "soul_lantern", [A(H + "generic.max_health", 2)], "It will take whatever we have not given."),
        ("Epitaph", H + "skeleton_skull", [A("apothic_attributes:ghost_health", 2)], "Here lies one who opened nothing."),
        ("the Penitent's Vigil", None, [], "")],
     [("Penance", H + "red_dye", [A(NV + "bonus_self_sacrifice", 5)], "Each cut a payment."),
      ("Crypt Air", H + "cobweb", [A("apothic_attributes:healing_received", 0.05)], "Cold and still.")]),
    ("Brandt", "#5c6bc0", [
        ("Wax and Tar", TB + "plant_wax", [A(H + "generic.luck", 0.25)], "Forty pounds of wax for the seals."),
        ("Candlelight", H + "candle", [A("caverns_and_chasms:stealth", 0.05)], "They go still in it."),
        ("Listening", TB + "tar_antenna", [A(H + "generic.luck", 0.25)], "Listening."),
        ("Torn Page", H + "paper", [A("apothic_attributes:experience_gained", 0.05)], "I've started answering."),
        ("Between", TB + "tar_bucket", [A("apothic_attributes:dodge_chance", 0.02)], "They were always between."),
        ("Last Broadcast", TB + "transient_antenna", [A(H + "generic.luck", 0.25)], "Counting, maybe."),
        ("The Table", TB + "weeping_seep", [A("caverns_and_chasms:stealth", 0.05)], "The tar is the table."),
        ("Haggling", H + "emerald", [A(H + "generic.luck", 0.5)], "They never left the table."),
        ("Fair Trade", H + "candle", [A("apothic_attributes:dodge_chance", 0.02)], "I left a candle. It was taken."),
        ("Brandt's Bargain", None, [], "")],
     [("Ossuary Register", TB + "ossuary", [A(H + "generic.luck", 0.25)], "Answer politely."),
      ("Wayside Notice", TB + "votive_skull", [A("apothic_attributes:experience_gained", 0.05)], "A coin for the box, a candle for the skull.")]),
    ])
CONV_KEYS = ["guild", "thaumic", "blood", "spirits"]

# ---------------------------------------------------------------- experience (activity)
def num(x):
    """Plain decimal for Puffish expressions: never 5e-05."""
    return f"{x:.10f}".rstrip("0").rstrip(".")


def stat_src(stat, rate):
    return {"type": "puffish_skills:increase_stat", "data": {"variables": {
        "ok": {"operations": [{"type": "get_stat"}, {"type": "puffish_skills:test", "data": {"stat": stat}}]},
        "amt": {"operations": [{"type": "get_increase_amount"}]}}, "experience": [{"condition": "ok", "expression": f"amt * {num(rate)}"}]}}
def craft_src(tag, rate):
    return {"type": "puffish_skills:craft_item", "data": {"variables": {
        "ok": {"operations": [{"type": "get_crafted_item_stack"}, {"type": "get_item"}, {"type": "puffish_skills:test", "data": {"item": f"#{tag}"}}], "fallback": 0},
        "n": {"operations": [{"type": "get_crafted_item_stack"}, {"type": "get_count"}]}},
        "experience": [{"condition": "ok", "expression": f"min(n, 16) * {num(rate)}"}]}}
KILL = {"type": "puffish_skills:kill_entity", "data": {"variables": {"hp": {"operations": [{"type": "get_killed_living_entity"}, {"type": "get_max_health"}]},
        "xp": {"operations": [{"type": "get_dropped_experience"}]}}, "experience": "xp + min(hp, 200) * 0.15",
        "anti_farming_per_chunk": {"limit_per_chunk": 15, "reset_after_seconds": 300}}}
DEAL = {"type": "puffish_skills:deal_damage", "data": {"variables": {"dmg": {"operations": [{"type": "get_dealt_damage"}]}},
        "experience": "min(dmg, 20) * 0.15", "anti_farming_per_entity": {"limit_per_entity": 20, "reset_after_seconds": 300}}}
def take(rate): return {"type": "puffish_skills:take_damage", "data": {"variables": {"dmg": {"operations": [{"type": "get_taken_damage"}]}}, "experience": f"min(dmg, 12) * {num(rate)}"}}
def heal(rate): return {"type": "puffish_skills:heal", "data": {"variables": {"amt": {"operations": [{"type": "get_heal_amount"}]}}, "experience": f"min(amt, 6) * {num(rate)}"}}
MINE = {"type": "puffish_skills:mine_block", "data": {"variables": {
        "hard": {"operations": [{"type": "get_mined_block_state"}, {"type": "get_block"}, {"type": "get_hardness"}], "fallback": 0},
        "ore": {"operations": [{"type": "get_mined_block_state"}, {"type": "get_block"}, {"type": "puffish_skills:test", "data": {"block": "#c:ores"}}], "fallback": 0},
        "crop": {"operations": [{"type": "get_mined_block_state"}, {"type": "get_block"}, {"type": "puffish_skills:test", "data": {"block": "#minecraft:crops"}}], "fallback": 0}},
        "experience": [{"condition": "hard > 0", "expression": "min(hard, 5) * 0.12"}, {"condition": "ore", "expression": "2.5"}, {"condition": "crop", "expression": "0.6"}]}}
SMELT = {"type": "puffish_skills:smelt_item", "data": {"variables": {"n": {"operations": [{"type": "get_smelted_item_stack"}, {"type": "get_count"}]}}, "experience": "n * 0.25"}}
FISH = {"type": "puffish_skills:fish_item", "data": {"variables": {}, "experience": "4"}}
EAT = {"type": "puffish_skills:eat_food", "data": {"variables": {}, "experience": "1"}}
ENCH = {"type": "puffish_skills:enchant_item", "data": {"variables": {"lv": {"operations": [{"type": "get_levels"}]}}, "experience": "lv * 2.5"}}
TRAVEL = lambda k: [stat_src("minecraft.custom:minecraft.walk_one_cm", 0.0002 * k), stat_src("minecraft.custom:minecraft.sprint_one_cm", 0.0003 * k),
                    stat_src("minecraft.custom:minecraft.swim_one_cm", 0.0005 * k), stat_src("minecraft.custom:minecraft.aviate_one_cm", 0.0001 * k)]
CURVE = {"homestead": (60, "20 + level * 0.8"), "frontier": (60, "30 + level * 1.2"), "workshop": (60, "40 + level * 1.5"),
         "arcana": (60, "40 + level * 1.5"), "blood": (60, "40 + level * 1.5"), "spirits": (60, "40 + level * 1.5"),
         "convergence": (40, "60 + level * 3")}
SOURCES = {
    "homestead": [MINE, SMELT, FISH, EAT, {"type": "puffish_skills:craft_item", "data": {"variables": {"n": {"operations": [{"type": "get_crafted_item_stack"}, {"type": "get_count"}]}}, "experience": "min(n, 16) * 0.05"}}, stat_src("minecraft.custom:minecraft.animals_bred", 3)],
    "frontier": [KILL, DEAL, take(0.5)] + TRAVEL(1),
    "workshop": [craft_src("kskills:crafts/workshop", 0.6)],
    "arcana": [craft_src("kskills:crafts/arcana", 1.0), ENCH],
    "blood": [craft_src("kskills:crafts/blood", 1.0), take(0.6), heal(0.3)],
    "spirits": [craft_src("kskills:crafts/spirits", 1.0), stat_src("minecraft.custom:minecraft.traded_with_villager", 4)],
    "convergence": TRAVEL(0.5),
}
CRAFT_NS = {"workshop": ("create", "creativeengineering", "cultivar"), "arcana": ("thaumaturge",), "blood": ("neovitae",), "spirits": ("tarbound",)}

# ---------------------------------------------------------------- milestones (Ledger advancements): (id, title, icon, trigger, conditions, frame)
def inv(item): return ("minecraft:inventory_changed", {"items": [{"items": item}]})
def loc(structure): return ("minecraft:location", {"player": [{"condition": "minecraft:entity_properties", "entity": "this",
                                                               "predicate": {"location": {"structures": structure}}}]})
def kill(entity): return ("minecraft:player_killed_entity", {"entity": [{"condition": "minecraft:entity_properties", "entity": "this", "predicate": {"type": entity}}]})
MILESTONES = {
    "homestead": [("first_iron", "Smelted Iron", H + "iron_ingot", *inv(H + "iron_ingot"), "task"),
                  ("bread", "Daily Bread", H + "bread", *inv(H + "bread"), "task"),
                  ("bed", "A Bed of Your Own", H + "red_bed", "minecraft:slept_in_bed", {}, "task"),
                  ("bred", "Livestock", H + "wheat", "minecraft:bred_animals", {}, "task"),
                  ("tamed", "Companion", H + "bone", "minecraft:tame_animal", {}, "task"),
                  ("fished", "Gone Fishing", H + "fishing_rod", "minecraft:fishing_rod_hooked", {}, "task"),
                  ("diamond", "Deep Pay", H + "diamond", *inv(H + "diamond"), "goal"),
                  ("enchanted", "Enchanted Tool", H + "enchanting_table", "minecraft:enchanted_item", {}, "task"),
                  ("brewed", "Home Brew", H + "brewing_stand", "minecraft:brewed_potion", {}, "task"),
                  ("ledger", "Botanical Ledger", "cultivar:botanical_ledger", *inv("cultivar:botanical_ledger"), "task"),
                  ("cloche", "Under Glass", "cultivar:bell_cloche", *inv("cultivar:bell_cloche"), "task"),
                  ("lantern", "Light in the Window", H + "lantern", *inv(H + "lantern"), "task")],
    "frontier": [("zombie", "First Blood", H + "rotten_flesh", *kill(H + "zombie"), "task"),
                 ("skeleton", "Bone Breaker", H + "bone", *kill(H + "skeleton"), "task"),
                 ("creeper", "Defused", H + "gunpowder", *kill(H + "creeper"), "task"),
                 ("pillager", "Raider Down", H + "crossbow", *kill(H + "pillager"), "task"),
                 ("nether", "Through the Gate", H + "obsidian", "minecraft:changed_dimension", {"to": "minecraft:the_nether"}, "goal"),
                 ("blaze", "Rod Hunter", H + "blaze_rod", *kill(H + "blaze"), "task"),
                 ("wither_skeleton", "Black Bones", H + "wither_skeleton_skull", *kill(H + "wither_skeleton"), "goal"),
                 ("enderman", "Tall Stranger", H + "ender_pearl", *kill(H + "enderman"), "task"),
                 ("end", "The Far Gate", H + "end_stone", "minecraft:changed_dimension", {"to": "minecraft:the_end"}, "challenge"),
                 ("raid", "Hero of the Village", H + "white_banner", "minecraft:hero_of_the_village", {}, "challenge"),
                 ("iron_armor", "Suited Up", H + "iron_chestplate", *inv(H + "iron_chestplate"), "task"),
                 ("diamond_sword", "Sharp Answer", H + "diamond_sword", *inv(H + "diamond_sword"), "task")],
    "workshop": [("alloy", "Andesite Alloy", C + "andesite_alloy", *inv(C + "andesite_alloy"), "task"),
                 ("cog", "First Gear", C + "cogwheel", *inv(C + "cogwheel"), "task"),
                 ("press", "Under Pressure", C + "mechanical_press", *inv(C + "mechanical_press"), "task"),
                 ("brass", "Brass Age", C + "brass_ingot", *inv(C + "brass_ingot"), "task"),
                 ("mechanism", "Precision", C + "precision_mechanism", *inv(C + "precision_mechanism"), "goal"),
                 ("tube", "Electron Tube", C + "electron_tube", *inv(C + "electron_tube"), "task"),
                 ("crafter", "Mechanical Crafting", C + "mechanical_crafter", *inv(C + "mechanical_crafter"), "task"),
                 ("steam", "Steam Power", C + "steam_engine", *inv(C + "steam_engine"), "goal"),
                 ("train", "All Aboard", C + "controls", *inv(C + "controls"), "goal"),
                 ("coke", "Coke and Steel", CE + "coal_coke", *inv(CE + "coal_coke"), "task"),
                 ("cast_iron", "Cast Iron", CE + "cast_iron_ingot", *inv(CE + "cast_iron_ingot"), "task"),
                 ("steel", "Guild Steel", CE + "steel_ingot", *inv(CE + "steel_ingot"), "goal"),
                 ("crude", "Black Gold", CE + "crude_oil_bucket", *inv(CE + "crude_oil_bucket"), "task"),
                 ("diesel", "Diesel", CE + "diesel_bucket", *inv(CE + "diesel_bucket"), "challenge")],
    "arcana": [("salis", "Salis Mundus", T + "salis_mundus", *inv(T + "salis_mundus"), "task"),
               ("book", "The Thaumonomicon", T + "thaumonomicon", *inv(T + "thaumonomicon"), "task"),
               ("workbench", "Arcane Workbench", T + "arcane_workbench", *inv(T + "arcane_workbench"), "task"),
               ("crucible", "The Crucible", T + "crucible", *inv(T + "crucible"), "task"),
               ("thaumium", "Thaumium", T + "ingot_thaumium", *inv(T + "ingot_thaumium"), "goal"),
               ("amber", "Amber", T + "amber", *inv(T + "amber"), "task"),
               ("quicksilver", "Quicksilver", T + "quicksilver", *inv(T + "quicksilver"), "task"),
               ("wand", "A Proper Wand", T + "wand_cap_gold", *inv(T + "wand_cap_gold"), "task"),
               ("jar", "Bottled Essentia", T + "jar_normal", *inv(T + "jar_normal"), "task"),
               ("matrix", "Infusion", T + "infusion_matrix", *inv(T + "infusion_matrix"), "goal"),
               ("void", "Void Metal", T + "ingot_void", *inv(T + "ingot_void"), "challenge"),
               ("pearl", "Primordial Pearl", T + "primordial_pearl", *inv(T + "primordial_pearl"), "challenge")],
    "blood": [("altar", "Blood Altar", NV + "ara_vitae", *inv(NV + "ara_vitae"), "task"),
              ("weak_orb", "Weak Blood Orb", NV + "blood_orb_weak", *inv(NV + "blood_orb_weak"), "task"),
              ("rune", "Blank Rune", NV + "rune_blank", *inv(NV + "rune_blank"), "task"),
              ("apprentice", "Apprentice Orb", NV + "blood_orb_apprentice", *inv(NV + "blood_orb_apprentice"), "goal"),
              ("water_sigil", "Water Sigil", NV + "sigil_water", *inv(NV + "sigil_water"), "task"),
              ("lava_sigil", "Lava Sigil", NV + "sigil_lava", *inv(NV + "sigil_lava"), "task"),
              ("crystal", "Activation Crystal", NV + "activation_crystal_weak", *inv(NV + "activation_crystal_weak"), "task"),
              ("ritual", "Master Ritual Stone", NV + "master_ritual_stone", *inv(NV + "master_ritual_stone"), "goal"),
              ("magician", "Magician's Orb", NV + "blood_orb_magician", *inv(NV + "blood_orb_magician"), "goal"),
              ("sentient", "Sentient Blade", NV + "sentient_sword", *inv(NV + "sentient_sword"), "task"),
              ("demonite", "Demonite", NV + "demonite_fragment", *inv(NV + "demonite_fragment"), "task"),
              ("master", "Master's Orb", NV + "blood_orb_master", *inv(NV + "blood_orb_master"), "challenge")],
    "spirits": [("tar", "Black Bucket", TB + "tar_bucket", *inv(TB + "tar_bucket"), "task"),
                ("tallow", "Tallow", TB + "tallow", *inv(TB + "tallow"), "task"),
                ("contract", "Blank Contract", TB + "blank_contract", *inv(TB + "blank_contract"), "task"),
                ("lectern", "Scribing Lectern", TB + "scribing_lectern", *inv(TB + "scribing_lectern"), "task"),
                ("antenna", "Tar Antenna", TB + "tar_antenna", *inv(TB + "tar_antenna"), "task"),
                ("reliquary", "Reliquary", TB + "reliquary", *inv(TB + "reliquary"), "goal"),
                ("votive", "Votive Rack", TB + "votive_rack", *inv(TB + "votive_rack"), "task"),
                ("font", "Scrying Font", TB + "scrying_font", *inv(TB + "scrying_font"), "goal"),
                ("seep", "Weeping Seep", TB + "weeping_seep", *inv(TB + "weeping_seep"), "goal"),
                ("trade", "Brandt's Rate", H + "emerald", "minecraft:villager_trade", {}, "task"),
                ("void", "Essence of the Void", TB + "essence_of_the_void_bucket", *inv(TB + "essence_of_the_void_bucket"), "challenge")],
    "convergence": [("chapel", "The Chapel", H + "bell", *loc("reality_incursions:chapel"), "goal"),
                    ("minehead", "The Minehead", H + "iron_pickaxe", *loc("reality_incursions:minehead"), "task"),
                    ("piglin_hold", "The Piglin Hold", H + "gilded_blackstone", *loc("reality_incursions:piglin_hold"), "goal"),
                    ("scholar", "The Scholar's House", H + "lectern", *loc("dying_world:scholar_house"), "task"),
                    ("gate_nether", "A Research Gate (Nether)", H + "obsidian", *loc("dying_world:research_gate_nether"), "goal"),
                    ("gate_end", "A Research Gate (End)", H + "end_portal_frame", *loc("dying_world:research_gate_end"), "goal"),
                    ("station_nether", "The Nether Station", H + "nether_bricks", *loc("dying_world:research_nether"), "challenge"),
                    ("station_end", "The End Station", H + "purpur_block", *loc("dying_world:research_end"), "challenge"),
                    ("proving", "The Proving Grounds", C + "cogwheel", *loc("dying_world:proving_grounds"), "goal"),
                    ("sculk", "The Sculk Research Site", H + "sculk", *loc("dying_world:sculk_research_site"), "goal"),
                    ("sunken", "The Sunken Lab", H + "prismarine", *loc("dying_world:sunken_research_lab"), "challenge"),
                    ("foundry", "The Nether Foundry", H + "blast_furnace", *loc("dying_world:nether_foundry"), "goal"),
                    ("hold", "A Fortified Hold", H + "stone_bricks", *loc("#reality_incursions:fortified_holds"), "task"),
                    ("conservatory", "The Conservatory", H + "glass", *loc("reality_incursions:conservatory"), "task"),
                    ("lighthouse", "The Lighthouse", H + "lantern", *loc("dying_world:lighthouse"), "task"),
                    ("crypt", "The Charnel Crypt", H + "skeleton_skull", *loc("dying_world:charnel_crypt"), "task"),
                    ("radio", "The Drowned Radio", "tarbound:tar_antenna", *loc("dying_world:drowned_radio"), "task"),
                    ("shrine", "A Wayside Shrine", H + "candle", *loc("dying_world:wayside_shrine"), "task")],
}
POINTS = {"task": 1, "goal": 2, "challenge": 3}


# ---------------------------------------------------------------- build
def text(t, colour, bold=False): return {"text": t, "color": colour, "bold": bold}

def definition(title, icon, rewards, flavour, kind, tree, branch, cost, colour):
    desc = [""]; lines = [reward_text(r) for r in rewards]; lines = [l for l in lines if l]
    for i, (t, c) in enumerate(lines): desc.append({"text": t + ("\n" if i < len(lines) - 1 else ""), "color": c})
    d = {"title": text(title, "gold" if kind == "keystone" else colour if kind == "notable" else "white", kind != "minor"),
         "description": desc, "icon": {"type": "item", "data": {"item": icon}},
         "frame": {"type": "advancement", "data": {"frame": "challenge" if kind == "keystone" else "goal" if kind == "notable" else "task"}},
         "size": 1.3 if kind == "keystone" else 1.1 if kind == "notable" else 1.0, "cost": cost,
         "rewards": [reward_json(r) for r in rewards],
         "extra_description": ["", {"text": flavour + "\n", "color": "dark_gray", "italic": True},
                               {"text": f"{TREES[tree]['title']} • {branch} • Cost {cost}", "color": "dark_aqua"}]}
    if any(r[0] == "p" for r in rewards): d["required_mods"] = ["kskills_perks"]
    return d

def build_tree(tid, t):
    defs, skills, conns, excl = {}, {}, [], []
    # root
    rt, ricon, rrew, rfl = t["root"]
    defs["root"] = definition(rt, ricon, rrew, rfl, "notable", tid, "Origin", 1, t["colour"])
    skills["root"] = {"x": 0, "y": 0, "definition": "root", "root": True}
    angles = [-90, 0, 90, 180]
    for bi, (bname, bcol, path, sides) in enumerate(t["branches"]):
        a = math.radians(angles[bi]); dx, dz = math.cos(a), math.sin(a); px, pz = -dz, dx
        prev = "root"
        for i, node in enumerate(path):
            title, icon, rew, fl = node
            kind = "keystone" if i == len(path) - 1 else "notable" if any(r[0] == "p" for r in rew) else "minor"
            cost = 4 if kind == "keystone" else 2 if kind == "notable" else 1
            sid = f"{bname.lower().replace(' ', '_')}_{i}"
            if tid == "convergence" and i == len(path) - 1:
                key = CONV_KEYS[bi]; kt, kc, kicon, krew, uniq, uname, kfl = KEY[key]
                rew = krew + [("r", {"type": "puffish_skills:tag", "data": {"tag": f"faction_{key}"}}),
                              ("r", {"type": "puffish_skills:command", "data": {"unlock_command": f"hallmarked generate for @s 1 unique={uniq}"}})]
                d = definition(kt, kicon, rew, kfl, "keystone", tid, bname, 5, kc)
                d["description"].append({"text": f"\n✦ {uname} (arrives Unappraised)", "color": "light_purple"})
                d["extra_description"][2]["text"] = f"Convergence • {bname} • Cost 5 • You may follow only one researcher"
                defs[sid] = d; excl.append(sid)
            else:
                defs[sid] = definition(title, icon, rew, fl, kind, tid, bname, cost, bcol)
            r = 70 + i * 52
            skills[sid] = {"x": round(dx * r), "y": round(dz * r), "definition": sid}
            conns.append([prev, sid]); prev = sid
            if i in (3, 6):                               # side nodes off the 4th and 7th path nodes
                k = 0 if i == 3 else 1; st, sicon, srew, sfl = sides[k]; sgn = 1 if k == 0 else -1
                sk = f"{bname.lower().replace(' ', '_')}_s{k}"
                defs[sk] = definition(st, sicon, srew, sfl, "notable" if any(x[0] == "p" for x in srew) else "minor", tid, bname,
                                      2 if any(x[0] == "p" for x in srew) else 1, bcol)
                skills[sk] = {"x": round(dx * r + px * 58 * sgn), "y": round(dz * r + pz * 58 * sgn), "definition": sk}
                conns.append([sid, sk])
    connections = {"normal": {"bidirectional": conns}}
    if excl: connections["exclusive"] = {"bidirectional": [[a, b] for i, a in enumerate(excl) for b in excl[i + 1:]]}
    return defs, skills, connections

def main():
    cats = KS / "categories"
    if (cats / "skill_tree").exists(): shutil.rmtree(cats / "skill_tree")
    for d in cats.glob("*"):
        if d.is_dir() and d.name not in TREES: shutil.rmtree(d)
    summary = []
    for tid, t in TREES.items():
        defs, skills, conn = build_tree(tid, t)
        cost = sum(d["cost"] for d in defs.values())
        lim, curve = CURVE[tid]
        miles = sum(POINTS[m[-1]] for m in MILESTONES[tid])
        D = cats / tid
        w(D / "definitions.json", defs); w(D / "skills.json", skills); w(D / "connections.json", conn)
        w(D / "experience.json", {"level_limit": lim, "experience_per_level": {"type": "expression", "data": {"expression": curve}},
                                  "sources": SOURCES[tid]})
        w(D / "category.json", {"title": text(t["title"], t["colour"], True), "description": text(t["desc"], "gray"),
            "extra_description": ["", {"text": f"{len(defs)} skills • {cost} points to master • Ledger milestones: {miles} points", "color": "dark_aqua"}],
            "icon": {"type": "item", "data": {"item": t["icon"]}},
            "background": {"texture": t["bg"], "width": 16, "height": 16, "position": "tile"},
            "colors": {"connections": {"locked": {"fill": "#3a3a3a", "stroke": "#000000"}, "available": {"fill": "#9a9a9a", "stroke": "#000000"},
                                       "affordable": {"fill": "#ffffff", "stroke": "#000000"}, "unlocked": {"fill": t["colour"], "stroke": "#000000"},
                                       "excluded": {"fill": "#6b1010", "stroke": "#000000"}}, "points": {"fill": t["colour"], "stroke": "#000000"}},
            "unlocked_by_default": True, "starting_points": 1})
        summary.append((tid, len(defs), cost, miles, lim))
    w(KS / "config.json", {"version": 3, "categories": list(TREES)})
    # ledger advancements + functions
    L = RI / "advancement/ledger"
    if L.exists(): shutil.rmtree(L)
    F = RI / "function/ledger"
    if F.exists(): shutil.rmtree(F)
    w(L / "root.json", {"display": {"icon": {"id": "minecraft:writable_book"}, "title": {"text": "The Tinkerer's Ledger"},
        "description": {"text": "What you've learned, and who you learned it from. Each entry is a skill point in its tree."},
        "background": "minecraft:textures/block/spruce_planks.png", "frame": "task", "show_toast": False, "announce_to_chat": False},
        "criteria": {"start": {"trigger": "minecraft:tick"}}})
    n = 0
    for tid, ms in MILESTONES.items():
        t = TREES[tid]
        w(L / f"{tid}/root.json", {"parent": "reality_incursions:ledger/root", "display": {"icon": {"id": t["icon"]},
            "title": {"text": t["title"], "color": t["colour"]}, "description": {"text": t["desc"]}, "frame": "task",
            "show_toast": False, "announce_to_chat": False}, "criteria": {"start": {"trigger": "minecraft:tick"}}})
        for p in (1, 2, 3):
            (F / tid).mkdir(parents=True, exist_ok=True)
            (F / tid / f"{p}.mcfunction").write_text(f"puffish_skills points add @s kskills:{tid} {p}\n")
        for mid, title, icon, trig, cond, frame in ms:
            pts = POINTS[frame]
            w(L / f"{tid}/{mid}.json", {"parent": f"reality_incursions:ledger/{tid}/root", "display": {"icon": {"id": icon},
                "title": {"text": title}, "description": {"text": f"+{pts} {t['title']} point{'s' if pts > 1 else ''}", "color": t["colour"]},
                "frame": frame, "show_toast": True, "announce_to_chat": True},
                "criteria": {"done": {"trigger": trig, "conditions": cond} if cond else {"trigger": trig}},
                "rewards": {"function": f"reality_incursions:ledger/{tid}/{pts}"}})
            n += 1
    # craft tags (activity XP); required=false so a missing id never breaks the tag
    reg = json.loads(REG.read_text())["items"] if REG.exists() else []
    import re
    clean = [i for i in reg if re.fullmatch(r"[a-z0-9_]+:[a-z0-9_/]+", i)]
    K = DP / "kskills/tags/item/crafts"
    for tid, nss in CRAFT_NS.items():
        vals = [{"id": i, "required": False} for i in clean if i.split(":")[0] in nss]
        w(K / f"{tid}.json", {"replace": False, "values": vals})
    for s in summary: print("%-12s %2d skills, %3d points to master, milestones %2d pts, level cap %d" % s)
    print(f"ledger advancements: {n}")

if __name__ == "__main__":
    main()
