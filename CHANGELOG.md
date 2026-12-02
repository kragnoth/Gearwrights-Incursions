# Changelog - Gearwright's Incursions

## 0.2.0 Alpha (unreleased)
New since the 0.1.x Dev builds (newest first):
- Thaumaturge, Neo Vitae and Tarbound now sit after Create: Thaumaturge plates come from Create's press (thaumium and void metal plates can be pressed), the Complex Mechanism takes a precision mechanism, and ore clusters crush into Create crushed ore. Neo Vitae's Sanguine Casing takes brass plates and the Hellfire Forge takes precision mechanisms. Weakened souls compact into tar in a heated basin. Each change can be switched off in kubejs/startup_scripts/gh_progression_config.js.
- One XP fluid: Create Enchantment Industry's experience counts as liquid XP for every mod. EnderIO XP Juice converts to and from it in a mixer, and Neo Vitae's experience array uses it.
- Nether foundry: its support columns reach the ground or the lava sea (no more floating foundries), the blaze kiln's spawner is caged, and piglin holds no longer generate next to a foundry. Piglin hold battlements stand on full blocks, so the walls connect. New chunks only.
- Chest loot in our structures responds to Luck: rarer entries get more likely as Luck goes up. Hallmarked's luck factor doubled (0.15 to 0.3), so Luck also pushes gear grades harder.
- Skill trees: mining skills now give real break-speed boosts you notice with each point, and fortune nodes give fortune levels. Every durability or anvil-cost skill also gives a second reward that matters with zero durability on (mining speed, armour, XP or luck).
- Fixed a world-generation freeze: structures with villagers could lock the game while exploring new chunks.
- Quest fixes: no more format errors from % and & in quest text, and the Thin Places chapter shows its name instead of "Unnamed".
- New quest chains "Relearning the Old Ways" for Thaumaturgy and Vitaemancy (Neo Vitae), from a first touch of the mod through its main tiers, with rewards that cut down the grindy steps. Thaumaturge's key items (Salis Mundus, research table, crucible, infusion altar, essentia smelter) have Ponder scenes: hold W over them in JEI.
- New quest chapters: Thin Places (the research sites, the four researchers and the Convergence choice) and Salt and Vis (Thaumaturge).
- The quest book opens on first login with a welcome quest that explains the starting kit and the Tinkerer's Ledger.
- The Tinkerer's Ledger: the skill tree is now seven trees (Homestead, Frontier, Workshop, Arcana, Blood, Spirits, Convergence) of about 50 skills each. Points come from doing each tree's activities and from 91 Ledger milestones in their own advancement tab. Convergence ends in a choice of one faction keystone (Gale, Marsh, the Penitent or Brandt), each with its own Hallmarked unique.
- The piglin hold replaces Nether fortresses and bastions: a barricaded piglin bastion inside an old fortress ring, with wither skeletons on the decks, three blaze spawner towers, nether wart rooms and a vault holding a netherite upgrade template.
- New structures: a jigsaw cathedral (the chapel) with a crypt, and a working minehead with a shaft and drifts. The plague house, cabins, smithies, mineshaft, lighthouse and Nether foundry are lived in and staffed instead of ruined.
- The four gate researchers and 16 found notes tell the story before the Incursion.
- Corruption visions: heavy thaumic warp shows Thaumic Taint, and Neo Vitae's Sanguine Rot reddens your sight. No vision is active at the start.
- The Gearwright's Hollow endgame (the Hollow, the Escapement chain, the Hollowed set) is gone from this pack.
- Kragnoth's Skill Perks 1.7.0, Wasteland Visions 0.24.6. Just Enough Immersive Multiblocks removed (it stopped the game loading without Immersive Engineering).
- Leftover files cleaned up: Immersive Engineering/Petroleum configs, unused structure templates and an unused loot table. Delete kubejs/data before installing over an older build.

## Earlier Incursions changes
- Added Thaumaturge and Blightworks; Cog & Cultivar 0.2.21, Kragnoth's Skill Perks 1.3.1. Wasteland Vision starts with no vision active.
- Immersive Engineering and Immersive Petroleum replaced by Kragnoth's Creative Engineering. The 'Coke and Current' quest chapter is now 'Coke and Steel' (Creative Engineering's progression); IE loot in structures swapped for Creative Engineering items.
- The Gearwright's Hollow storyline is out: The Incursion and Master of the Hollow chapters, the Hollow structure quests and the lore journals. The quest book now covers the mods. Research stations are staffed and active (no derelict ones); the sunken lab is dry, with specimens in tanks and a roof hatch.
- Before the corruption: villages are fully lived in (no ruined houses), abandoned villages are gone and abandoned hamlets are rare. New living hamlets (a short street of lived-in houses) in the village biomes plus dark forests, glistering meadows and sparse jungles/rainforests. Scavenger outposts are always manned (the abandoned variant is gone). Scavenger strongholds are now fortified human settlements (villagers and iron golems) that still keep bastion treasure. 462 files removed from kubejs/data.
- Granite, diorite and andesite patches generate again; flowers, grass, mushrooms, firefly bushes and sand/clay/gravel patches back to their normal amounts (26 more files removed from kubejs/data).
- Vanilla biomes are Geophilic's again (trees, rocks, logs, moss); deserts and badlands get their cactus, dead bushes and grass back; diamonds, armadillos, turtles and bogged are back; beach and meadow climate back to normal. Every biome is now exactly as its own mod makes it. Delete kubejs/data before installing (312 files removed).
- Biomes get their normal colours back (no more washed-out grass, foliage, water, sky and fog, no ash in the air) and trees are as common as their mods intend; river, ice spikes, meadow and mushroom field trees are back. New chunks only.
- Derelict Conservatories (Cog & Cultivar greenhouses) now generate, as Reality Incursions structures. Windswept's weathered houses are back as Reality Incursions structures.
- Neko's Deer Creeper gets an Excalibur-style recolour (kubejs/assets).
- Crop Growth perk now also speeds Cog & Cultivar trellis crops, My Nether's Delight crops and fungus colonies (kskills_perks growable tag, in kubejs/data).
- Incision removed. Its quests (The Wound Below, Those Who Stayed, Burial Knife) are gone.
- Cog & Cultivar 0.2.17. Hallmarked: appraisal on. Tarbound anti-magnet radius 4. Champion/elite mobs drop Hallmarked parcels.
- Nether research stations now stand on cavern floors instead of inside or on top of the netherrack.
- Nether foundry no longer leaves invisible structure-void blocks in the world.

---

# Gearwright's Hollow (previous pack)

### 1.0.7 Alpha (2026-11-26)
- Terrain: old terrain-overhaul leftovers removed; vanilla terrain softened (lower mountains, fewer cliffs/overhangs). New chunks only.
- Villages and abandoned villages no longer generate in steep biomes.
- Houses: no terrain inside rooms/attics; village and stronghold houses stand on a stone foundation (no air gaps on slopes).

### 1.0.6 Alpha (2026-11-26)
- Updated Cog & Cultivar 0.2.16, Hallmarked 1.20.3, Wasteland Visions 0.24.5.
- Creative Engineering left out for now.
- New stack script: most items stack to 64 (not tools, armour or filled buckets).
- Cultivar weeds on; Occult Foundry vision spawns less often; worldgen data cleanup.

Earlier history: `worldgen/docs/hollow/` (and https://github.com/kragnoth/dying_world).
