# PROGRESS - Gearwright's Incursions  (read this first)

Current state, open items, regen order and the pass log for **Gearwright's Incursions**. The previous pack's log
(Gearwright's Hollow, passes 1 to 9-96, with every decision and its reasoning) is kept for reference in
`worldgen/docs/hollow/` (`PROGRESS_hollow.md` = its last state; `progress_history.md` = passes 1 to 9-74). Search it when
you need the why behind an inherited structure or tool; don't read it whole.

## Working rules
- Kragnoth: efficient, direct answers; fish shell; don't launch the game headless unless asked; "can you X?" = brief
  feasibility answer. Use the handle Kragnoth in repos, commits and published files.
- When he gives a specific instruction (where a file goes, how something loads), do exactly that. If it looks wrong, ask
  whether he's tried it and offer the alternative alongside; don't substitute it.
- One pass = one commit named after the pass. Passes are numbered **I-1, I-2, ...**; add a `## Pass I-<n>` entry at the
  end of this file and keep the open items current. A pass that needs a generator gets `worldgen/tools/gen_i<n>.py`.
  Say so when a pass DELETES files (unzipping over the top would leave them behind).
- New structure work goes in the `reality_incursions` namespace. `dying_world` (Hollow era) is inherited and left as is
  unless asked. Keep `reality_incursions`, `dying_world` and `gearwrights` separate.
- Hand edits to generated data live in `worldgen/user_overrides/data/`; hand-made pack data in `worldgen/kubejs_base/data/`;
  never edit `pack/overrides/kubejs/data` directly (it is rebuilt by `python3 build.py data`).
- Run Python over extracted third-party files with `-I`.
- KubeJS (Rhino 2101): `let` not `const` inside loops/try blocks (`python3 -I worldgen/tools/lint_kubejs.py`); avoid
  overloaded Java methods; `event.cancel()` last; `runCommandSilent` returns nothing.

## Aim
A sequel/prequel to Gearwright's Hollow with a slightly different feel: same world of over-used technology, tar, spirits
and decay, now with incursions from another reality. The Hollow's structures, endgame and tools carry over as the starting
point; new and reworked structures are built under `reality_incursions` with our own rules (processor lists, loot, tags),
including mod structures pulled in so they can be tuned. Mod structures not pulled in stay disabled. Work ships as pushes
(versioned client + server zips from `build.py`).

## Starting point (inherited from Gearwright's Hollow 1.0.7 Alpha + Hollow passes 9-93 to 9-96)
- Minecraft 1.21.1, NeoForge 21.1.262, 254 CurseForge projects (`pack/manifest.json`, name "Gearwrights Incursions",
  version 1.0.7 Alpha until the first Incursions push). Data pack format 48.
- `dying_world` datapack: survivor/abandoned villages (5 families + rare styles), landmarks, scavenger strongholds,
  research gates/stations (Overworld, Nether on cavern floors, End), Nether foundry, proving grounds, sunken lab, sculk dig
  camp, lore trail, mineshaft kit; softened vanilla terrain; villages off steep biomes. Endgame: the Hollow (altar,
  doppelganger, Escapement chain). Incision removed (I-5).
- Own mods: Wasteland Vision 0.24.5, kskills_perks 1.3.1, Mob Rules, Hallmarked 1.20.3, Tarbound, Rust & Rebar,
  Cog & Cultivar 0.2.17, Workbench Wisdom 2.0.4.
- Resource side: Excalibur stack; Neko's Deer Creeper recolour in `kubejs/assets` (Neko's pack itself is coming with the
  next push).

## Commands (fish)
```fish
python3 build.py data                         # rebuild worldgen -> pack/overrides/kubejs/data (lists removed files)
python3 build.py check                        # datapack JSON, our structures, KubeJS const rule, server-mods vs manifest
python3 build.py "<version>"                  # client + server zips in dist/ (Gearwrights_Incursions_<version>.zip)
python3 build.py add-mod <forgecdn jar url>   # add/update a server mod (SHA-1) in server/server-mods.txt
python3 -I worldgen/tools/lint_kubejs.py      # Rhino const check over pack/overrides/kubejs
python3 worldgen/tools/coherence_audit.py; python3 worldgen/tools/theme_audit.py   # dying_world only for now
```
- Never re-zip a CurseForge-app export: it drops `config/wastelandvision/.installed_examples` and sweeps in JourneyMap
  data, logs and caches.
- CDN url for a CurseForge file: `edge.forgecdn.net/files/<id/1000>/<id%1000>/<file>`; check with `curl -sIL`.

## Regen order (full rebuild of `worldgen/datapack/`, run from `worldgen/`)
Generators need `worldgen/reference/*.zip` (`tools/make_reference.py`; not in git). Hollow chain, unchanged (see
PROGRESS_hollow.md for superseded scripts and the independent ones):
```
1, 3b, 3b2, 3c4, 3c5, 4_1, 4_2a, 4_2b, 9_9, 4_2c, 4_2e, 4_2s, 4_3a, 5_1, 6_1,
8_2, 8_3, 8_4, 8_5, 8_6, 7_1, 7_2, 8_8, 8_11, 9_1, 9_2, 9_3, 9_4, 9_5, 9_6, 9_7, 9_8, 9_10,
9_11, 9_12, 9_34, 9_35, 9_36, 9_44, 9_13, 9_15, 9_18, 9_23, 9_21, 9_24, 9_29, 9_25, 9_27, 9_26, 9_28,
9_14, 9_20, 9_19, 9_22, 9_16, 9_33, 9_76, 9_78, 9_82, 9_83, 9_91, 9_92, 9_93, 9_95, 8_9
```
(`N` = `tools/gen_passN.py`; 9_96 retired in I-5), then the Incursions generators: `gen_i2` (needs the cog-and-cultivar
repo's data dir), `gen_i3` (needs the Windswept jar), `gen_i5` (Incision scrub), `gen_i10` (pre-corruption settlements), `gen_i13` (living hamlets), `gen_i14` (active stations, no lore), `gen_i36` (Hollow system out), `gen_i37` (pre-Incursion landmarks), `gen_i39` (researchers + notes), `gen_i41` (chapel), `gen_i42` (minehead), `gen_i43` (place notes), `gen_i44` (living leftovers + id renames; generators after it must use the new ids), `gen_i45` (piglin hold), `gen_i49` (skill trees + ledger; gen_i40 retired - it edited the old skill_tree category), `gen_i51` (Thin Places + Salt and Vis quest chapters, faction advancements, structure tags), `gen_i52` (Relearning the Old Ways: Thaumaturgy chapter), `gen_i53` (Relearning the Old Ways: Vitaemancy chapter), `gen_i56` (placed villagers get their Offers), `gen_i61` (foundry raised to the ground + caged kiln; once - it skips raised pieces), `gen_i66` (Blight Residue loot modifier entry), `gen_i70` (Thaumaturge obelisks/mounds off, reality_incursions:mound), `gen_i71` (Thaumaturge crates/urns roll our tables; reads worldgen/reference/thaumaturge_loot), `gen_i77` (Crimson dig site), `gen_i80` (underground spawner rooms), `gen_i81` (themed spawner sites), `gen_i82` (template fix-ups; after every structure generator), `gen_i83` (Hallmarked wealth bands), `gen_i85` (Hallmarked provenance materials), `gen_i59` (LAST: chest loot quality for Luck), then `python3 build.py data` from the root.

## Roadmap (pencilled in 2026-12-01, Kragnoth away from his PC; passes that need no in-game testing)
1. DONE (I-51): quests for new content - Thin Places (sites, researchers, the Convergence choice) and Salt and Vis
   (Thaumaturge). The "Thank you for playing Gearwright's Hollow" quest was already gone with the Hollow chapters.
2. DONE (I-60): test checklist - the 'Incursions Playtest Checklist' Sheet (claude.ai artifact, 33 rows, P1-P3).
**NEXT WIP (Kragnoth, 2026-12-02): integration processing + harder recipe chains.** Proper cross-mod processing
   (ore/material lines that route through Create, CE, Thaumaturge, Neo Vitae, Tarbound, EnderIO instead of parallel
   shortcuts) and longer, harder recipe chains for the key components. Builds on I-62's progression switches
   (startup gh_progression_config.js, server_scripts/progression/). Kragnoth is working on it himself; stages 3-5 wait.
3. Cleanup + branding: DONE (I-64) leftover list, changelog catch-up, version scheme (0.2.0 Alpha). Left: logo.py
   title + icon re-render (drop the Occult Foundry haze), CurseForge page draft.
4. Loose mechanics: Thaumaturge cultists replace the wither-skeleton stand-in, a Sanguine Rot trigger, uniques
   re-granted after a respec.
**Possible todo (2026-12-02, scoped, not started): corruption-scaled loot and spawns.** No Hallmarked / Mob Rules code.
   Signals via Java.loadClass: player warp (WarpHelper.getActualWarp) and chunk flux saturation (AuraHelper.getFlux-
   Saturation; Thaumaturge trouble starts at 0.75). Loot: LootJS pools gated by when(c => c.matchPlayerCustom(...)) on
   chests / mob drops / crates (vis crystals, salis, brains -> tainted goo, thaumium nuggets...). Mobs: KubeJS
   EntityEvents.checkSpawn, NATURAL spawns only, nearest player (loop level.players() - getNearestPlayer has two 5-arg
   overloads Rhino can't pick): past thresholds cancel + spawn a Thaumaturge counterpart (zombie/husk/drowned -> brainy,
   spider -> mind spider; inhabited zombie, Nether firebats; high flux: taint crawler/swarm, rare eldritch crab).
   Reuse the corruption-vision thresholds; cultists stay with mound portals / item 4. Open choice: warp, flux or both.
5. Endgame (Kragnoth, 2026-12-01): an Incursion event. Late game the gates break open: an incursion site or boss per
   faction path, ending in the chosen researcher's ending. Design pass first, then build.

## Open items
**Before the release candidate**
- I-78: thaumaturge_solver is becoming Demiurge's Cradle (kragnoth/Demiurges-Cradle, essentia-to-item-clone matrix);
  Kragnoth plans to keep it in the pack as a full addon - swap in the release jar and balance it, rather than remove.
**Verify in game**
- I-2/I-3: `/locate structure reality_incursions:derelict_conservatory` (plains/forest/savanna/taiga/swamp/meadow),
  `reality_incursions:chestnut_weathered_house` (chestnut forests), `reality_incursions:grove_weathered_house` (grove,
  frozen/jagged peaks); chest + suspicious-snow loot; Windswept's and Cultivar's own copies never spawn.
- I-17: Coke and Steel chapter (Creative Engineering) completes start to end; Sparks and Sails' Second Tier takes CE steel;
  no IE/IP errors in the KubeJS log; EnderIO void chassis craftable with CE steel sheet.
- I-14: quest book loads (13 chapters, no missing-dependency warnings); `/place structure dying_world:research_gate_nether`,
  `research_nether`, `research_end`, `sculk_research_site`, `proving_grounds`: staff villagers keep their jobs, golem in the
  hall, no hostile spawns; `/place structure dying_world:sunken_research_lab` underwater: dry halls, no leaks at piece joins,
  tank water stays put, specimens don't move or laser, roof hatch lets you in without flooding; no lore journals in chests.
- I-13: `/place structure reality_incursions:hamlet_plains` (and taiga/savanna/desert/snowy): one short street of
  lived houses with villagers, ends closed; `/locate` one from a dark forest, glistering meadow, sparse jungle.
- I-10: `/place structure dying_world:village_plains` (no ruined houses), `dying_world:scavenger_stronghold_taiga`
  (lived fortified houses with villagers, keep with 2 golems + 2 villagers, treasure chest); Fortified Hold quest still
  completes.
- I-9: granite/diorite/andesite blobs generate again; swamp/cherry/forest/meadow/birch ground cover, sand/clay/gravel
  disks, firefly bushes, dry grass, bushes, azalea/cherry/plum trees at vanilla / Vanilla Backport / Environmental rates.
- I-8: every biome is exactly its mod's (no biome overrides left; RU grass/flowers/shrubs gone from vanilla biomes).
- I-7: vanilla biomes look like Geophilic again (its trees, rocks, logs, moss, tree ornaments); desert/badlands
  ground cover, diamonds, armadillos/turtles/bogged back.
- I-6: new chunks show normal biome colours (no grey-green grass, brown fog, ash motes); forests/plains/rivers
  back to their full tree counts; meadow trees, river/ice-spikes trees and mushroom-field huge mushrooms are back.
- I-5: world loads without Incision; Hollow boss summons + foundry haunting + Foundry Revenant residue use wither
  skeletons; the Incursion quest chapter opens cleanly (3 Eroded Yard quests gone).
- Inherited from the Hollow and still untested: Nether stations on cavern floors (Lithostitched codecs: world loads), softened terrain, house plinths, Cultivar scaffold,
  Hollow endgame details, Windows server scripts. Full list in PROGRESS_hollow.md "Open items".

**To do**
- Thaumaturge is in (I-18): its cultists can replace the interim wither-skeleton stand-in where it still matters
  (gen_i5 MOB; the Hollow uses of it are gone since I-36); magic-tree notes: proficiency rebalance, vis_discount nodes,
  Hallmarked Thaumaturge set; a Thaumaturge quest chapter.
- Gearwright's Incursions branding: CurseForge page, logo (`worldgen/tools/logo/logo.py` still draws the Hollow title),
  in-game texts that name Gearwright's Hollow (final quest "Thank you for playing Gearwright's Hollow.").
- DONE (I-50, new trees have neither): magic side of the skill tree: magic_proficiency stacking is multiplicative with Lodestone's on-hit magic damage
  (overpowered); 13 cooldown_reduction nodes do nothing (no mod reads Apothic's ability cooldowns).
- I-10 follow-ups: the stronghold keep still looks ruined/patched (corrugated metal) and its ids/loot tables are still
  named scavenger_*; the keep's lore journal (lore_scavenger) and the dying_world:chests/scavenger_* tables' names still
  tell the scavenger story; swamps have no village now (only rare hamlets).
- Thaumaturge flavouring for the Nether later (bastions and fortresses stay off; wild piglins only).
- Retired quest generators (I-14; do not run, they would bring the Hollow chapters back): tools/quests/
  gen_occult_quests.py (Incursion chapter), add_hollow_quests.py, add_escapement_quests.py, add_unique_rewards.py.
- Hollow system removed in I-36. Still from the Hollow era and kept: the Nether foundry (fortress replacement),
  dying_world:map/* structure tags (unused), kskills_perks' Hollow code (off: [hollow] enabled = false).
- Kept on purpose (I-9): lava lakes -> Caverns & Chasms magma lakes, Nether lava springs off, canyon carver retune.
- coherence/theme audits: score reality_incursions structures too.
- Carried over from the Hollow: scrambled journals (designed, not built); Excalibur textures for the Hollow items;
  kskills_perks HollowCommands stale javadoc; WV `installExamples=false` option; strip orphan namespaces of removed jars;
  dead templates (5 old wells, 62 `*_base` houses) can go.

**Known, harmless**
- Amendments logs "Couldn't load tag minecraft:mineable/pickaxe" on every dedicated-server boot.
- Rust & Rebar file 3.6.2.3 declares 3.6.2.2-beta in its mods.toml.

## Pass I-1 (2026-11-30) - new home: kragnoth/Gearwrights-Incursions  (logged as Hollow 9-97 at the time)
- Repo = gearwrights-hollow (pack/, server/, build.py, docs/, CHANGELOG, LICENSE, CI) + dying_world as `worldgen/`
  (datapack/, kubejs_base/, user_overrides/, datapack_imported/, reference indices, tools/, docs/). dying_world's
  `modpack/` dropped (= pack/ + server/); tools/export*.py dropped (root build.py builds the zips); generator paths into the
  pack (9-43/44/46/47/49 lang + config writers, lint_kubejs default) point at ../pack.
- Root `build.py data`: runs worldgen/tools/build.py and replaces pack/overrides/kubejs/data with the result.
  `kskills_perks/tags/block/growable.json` (committed straight into gearwrights-hollow's built data) moved to kubejs_base.
  Rebuilt data = gearwrights-hollow's exactly; both zips matched its 1.0.7 Alpha file for file except the pack name.

## Pass I-2 (2026-11-30) - reality_incursions namespace; derelict conservatories  (logged as 9-98)
- `tools/gen_i2.py <cultivar data dir>` (default /tmp/r_cog-and-cultivar clone): copies Cog & Cultivar's conservatory
  (greenhouse + lean_to templates, derelict_decay processors, pool, biome tag, chest loot) into reality_incursions with
  its own ids and salt, same spacing 40/14 and beard_thin; chests point at reality_incursions:chests/derelict_conservatory.
  cultivar:derelict_conservatories stays an empty override. Biome tag as Cultivar ships it (includes meadow).
- validate.py + root build.py check structure sets, pools and biome tags in both namespaces (and read delegating
  structures).

## Pass I-3 (2026-11-30) - Windswept weathered houses into reality_incursions  (logged as 9-99)
- I-2 first re-enabled Windswept's own chestnut/grove weathered-house sets; Kragnoth wanted them in our namespace
  instead, so their empty overrides are restored (and listed in worldgen/docs/disabled_structure_sets.txt again).
- `tools/gen_i3.py [windswept jar]`: copies template, pool, biome tag, chest + archaeology loot (random_sequence renamed)
  into reality_incursions:chestnut_weathered_house / grove_weathered_house, own salts, Windswept's spacing (28/8, 24/6),
  beard_thin and empty spawn overrides; 3 + 15 loot containers re-pointed. Each pool element runs our own processor list
  reality_incursions:<name> (empty `{"processors": []}`; the script never overwrites it once edited). Windswept's Blueprint
  ladder/bookshelf repaletters don't follow (they key on Windswept's ids).

## Pass I-4 (2026-11-30) - the log restarts for Gearwright's Incursions
Kragnoth: restart the log from the start with the current pack's aim and the push passes; keep the previous logs as
reference for the previous pack; fix the text references everywhere in the repo.
- This file is new (root `PROGRESS.md`): aim, starting point, commands, regen order, open items, passes I-1 to I-4
  (I-1 to I-3 were logged as Hollow 9-97 to 9-99 when they ran; the commits keep those names).
- Moved (git mv, nothing lost): `worldgen/PROGRESS.md` -> `worldgen/docs/hollow/PROGRESS_hollow.md` (frozen header; the
  9-97..9-99 entries moved here), `worldgen/docs/progress_history.md` -> `worldgen/docs/hollow/progress_history.md`,
  `docs/CURSEFORGE_PAGE.html` + `docs/logo.png` -> `worldgen/docs/hollow/*_hollow.*` (the Hollow's page and logo).
  Generators renamed `gen_pass9_98.py` -> `gen_i2.py`, `gen_pass9_99.py` -> `gen_i3.py`.
- Text: CLAUDE.md, README, CHANGELOG (Hollow releases under their own heading), server scripts and server-mods header,
  KubeJS script headers name Gearwright's Incursions. In-game texts that name the Hollow (final quest line) and the logo
  generator are left for the branding to-do.

## Pass I-5 (2026-11-30) - Incision removed from the pack
Kragnoth: Incision is out (Thaumaturge will bring the magic/corruption side); remove it cleanly from everything.
- Mod list: project 1501949 out of pack/manifest.json + modlist.html; its line out of server/server-mods.txt.
- **DELETED**: `kubejs/assets/incision/` (lang); kubejs_base `incision/worldgen/biome/eroded_yard.json` and
  `gearwrights/worldgen/placed_feature/trees/incision/eroded_yard_tree.json`; `worldgen/tools/gen_pass9_96.py` (retired)
  and its output (16 flesh-pocket placed features, 8 biome modifiers, 7 Incision overrides); `tarbound/tags/item/candle_wax.json`
  (only held incision:tallow). 34 files leave kubejs/data in all.
- NEW `tools/gen_i5.py`: scrubs Incision from the generated datapack (overrides, flesh pockets, `incision:*` tag entries -
  concrete_pad_wild, industrial_mineshaft, road_sign biome tags; mob ids -> minecraft:wither_skeleton). Hollow generators
  patched to match (9-43 no tallow tag; 9-44/46/48 wither skeletons; quests/gen_occult_quests.py without the Eroded Yard).
- Interim stand-in: minecraft:wither_skeleton for the Hollow boss summons (the_hollow, the_hollow_echo), the overworld
  foundry haunting (mobrules) and kskills_perks `revenant` (Foundry Revenant residue).
- Quests: 'The Wound Below', 'Those Who Stayed', 'Burial Knife' removed from The Incursion chapter (+ 9 lang lines);
  nothing else depended on them.
- Configs: unifier.js wall tag (6 Incision walls), biome_replacer comment, JEI mod sort orders, FTB Chunks minimap icons,
  Biome Spawn Point list. kskills_perks-common.toml gets `[worldgen] nether_biome_swaps = []` (the 1.3.x swap only
  matched Incision's biome; it never needed Incision installed).
- Left as is: reference indices and generated audit reports (rebuilt from a fresh instance export later).

## Pass I-6 (2026-11-30) - biomes lose the dying-world look
Kragnoth: first prequel stage - remove the biome colour changes that made the world washed out, and any tree changes that
made trees less common.
- NEW `tools/gen_i6.py` (one-shot migration of kubejs_base, idempotent; not in the regen order; needs the instance mods
  dir + the vanilla server resources jar): compares the 147 biome overrides with what they override (vanilla + Vanilla
  Backport + Geophilic's 1.21 overlay + Geophilic Backport; the RU/Atmospheric/Environmental/Windswept/Autumnity jars).
- `effects` restored in all 48 vanilla biome overrides that had them changed (sky/fog/water/grass/foliage colours, the
  ash particle, dropped biome music). Modded biome overrides never changed effects.
- All 152 `gearwrights:trees/*` placed features lose their 20% skip roll (same tree, same placement); this covers the
  biome overrides and the Atmospheric/Autumnity/Environmental/Windswept/RU biome modifiers that point at them.
- Tree features dropped with no replacement put back: `trees_water` (river, frozen_river), `trees_snowy` (ice_spikes),
  `geophilic:meadow/trees` (meadow), `mushroom_island_vegetation` (mushroom_fields).
- Left alone (not colour/tree reductions; listed in Open items): RU-style tree sets in vanilla biomes, desert/badlands
  ground cover, diamond ore, spawners, beach/meadow climate. No files deleted.

## Pass I-7 (2026-11-30) - biome overrides reset to base
Kragnoth: Geophilic tree sets back; desert + badlands, diamonds, mob spawns and beach/meadow climate back to base;
questionable additions listed for approval.
- NEW `tools/gen_i7.py` (one-shot on kubejs_base, idempotent, imports gen_i6; same args): each biome override is rebuilt
  from its base (vanilla + Vanilla Backport + Geophilic + Geophilic Backport, or the mod jar), keeping only the Hollow's
  added non-tree, non-desert/badlands decorations (list in Open items).
- Reverted: the RU-style tree sets and fallen logs in vanilla biomes (Geophilic trees, rocks, logs, moss, ornaments,
  mushroom/pumpkin/cane/flower/grass patches back); RU outback trees/shrubs/cacti in badlands; desert/badlands
  flowers, dead bush, cactus, grass; `ore_diamond_medium` (48 biomes); spawners (armadillo, turtle, bogged, wolf;
  grove/meadow farm animals, skeleton/wolf/rabbit/fox/sheep weights); badlands creature_spawn_probability; beach +
  meadow temperature/downfall.
- RU lithostitched vanilla_changes (beach palms, jungle bamboo, swamp willows) point at RU's own features again.
- **DELETED (284 files)** - unzip-over-the-top leaves them behind, delete `kubejs/data` before unzipping:
  - 117 biome overrides now identical to base: all 93 modded (RU 60, Atmospheric 16, Environmental 8, Windswept 7,
    Autumnity 2) and 24 vanilla (badlands x3, desert, jungles x3, savannas, pale_garden, mushroom_fields, ...);
  - 14 mod biome modifiers identical to the mod's own (Atmospheric 3, Autumnity 3, Environmental 2, Windswept 6);
  - all 152 `gearwrights:trees/*` placed features and `gearwrights:util/nothing` (unreferenced).
- 28 vanilla biome overrides remain (base + the additions awaiting approval).

## Pass I-8 (2026-11-30) - biome additions stripped too
Kragnoth: strip the remaining Hollow additions; start from the world as the biome mods imagine it, tweak from there.
- `tools/gen_i7.py --strip-all` (keeps nothing): the 28 remaining vanilla biome overrides were base + RU ground
  patches/shrubs/rocks/icicles/moss and beach fossils; all now equal base.
- **DELETED (28 files)**: every remaining `minecraft/worldgen/biome/*.json` override in kubejs_base. kubejs_base now has
  no biome overrides at all (only biome tags and NeoForge villager data maps).
- Not touched: feature-level edits (listed in Open items).

## Pass I-9 (2026-11-30) - cosmetic feature overrides reset
Kragnoth: reset the cosmetic feature edits, keep the lava changes; granite/diorite/andesite back to defaults.
- **DELETED (26 files)** from kubejs_base (and kubejs/data): `minecraft/worldgen/placed_feature/` - ore_granite/diorite/
  andesite upper+lower (were count 0), disk_clay/gravel/sand, brown/red_mushroom_swamp, flower_swamp, flower_cherry,
  patch_grass_forest, forest_rock, trees_cherry, and the Vanilla Backport ones patch_bush, patch_dry_grass_badlands/desert,
  patch_firefly_bush_near_water/swamp, wildflowers_birch_forest/meadow; `minecraft/worldgen/configured_feature/azalea_tree`;
  `environmental/worldgen/placed_feature/plum_tree_blossom_valleys` + `_woods`. No generator (plain deletion).
- Kept: configured_feature lake_lava (C&C magma lake), spring_lava_nether / spring_nether_closed / spring_nether_open
  (no_op), configured_carver canyon.

## Pass I-10 (2026-11-30) - pre-corruption settlements
Kragnoth: keep the odd abandoned cabin/hamlet as flavour (some small villages just fail); remove the abandoned villages;
villages get no abandoned houses (fully furnished, lived in); scavenger strongholds become human-held fortified
settlements that still hold bastion loot (smithing templates); scavenger outposts stay (raider skins) with pillager
outposts back; hamlets ~15% of settlements; ruins/plague house/chapel/crypt stay.
- NEW `tools/gen_i10.py` (regen order: after gen_i5): village houses pools lived-only (40% ruined share gone);
  abandoned_village_* structures + biome tags deleted and stripped from the settlements set and
  #dying_world:abandoned_settlements (the hamlets keep using the abandoned street/town-centre pools); hamlet weight
  12 -> 2; strongholds rebuilt from each family's LIVED houses (plain/fort 40/60, villager jigsaws kept, no piglins),
  keep piglin_brute -> iron golem, first 2 keep piglins -> villagers, decor guard post -> 1 golem, camp/cache/scrap
  piglin -> villager; keep chests unchanged (bastion loot). New sets reality_incursions:bastions (bastion_remnant,
  vanilla placement) and reality_incursions:pillager_outposts (vanilla placement, 10 chunks from settlements).
- Quest 'Scavenger Hold' -> 'Fortified Hold' (lang only; task still #dying_world:scavenger_strongholds).
- **DELETED (462 files)**: 6 abandoned_village structures + 6 biome tags; 450 stronghold house templates
  `structure/scavenger_stronghold/**/houses/*_ruined_{plain,fort}.nbt` (replaced by `*_lived_{plain,fort}.nbt`).

## Pass I-11 (2026-11-30) - no bastions, no vanilla pillager outposts
Kragnoth: the scavenger outposts ARE the pillager-outpost replacement (active pillager spawns, raider skins); bastions
were not meant to come back (wild Nether piglins are fine; Thaumaturge flavouring later).
- `tools/gen_i10.py` step 5 now removes them. **DELETED (2 files)**: `reality_incursions/worldgen/structure_set/bastions.json`
  and `pillager_outposts.json`. minecraft:nether_complexes / pillager_outposts stay empty as before I-10.

## Pass I-12 (2026-11-30) - abandoned scavenger outpost removed
Kragnoth: remove the abandoned outpost (the scavenger outposts are active raider camps).
- `tools/gen_i10.py` step 6. **DELETED (1 file)**: `dying_world/worldgen/structure/scavenger_outpost_abandoned.json`
  (weight 3 out of the landmarks set; its camps pool is shared with the live outposts, so no templates go).

## Pass I-13 (2026-11-30) - living hamlets
Kragnoth: lived-in hamlets next to the abandoned ones, some in overlooked biomes that fit; 80% living / 20% abandoned;
no living swamp hamlet for now.
- NEW `tools/gen_i13.py` (regen order: after gen_i10): reality_incursions:hamlet_<fam> for plains/taiga/savanna/desert/
  snowy = a middle street (copies of the family's straight16_1/2 / straight10_1 village streets) with an arm at each end
  (end_1 dead end or corner_1 bend closed by the family's street_end), houses from the lived-only village houses pool
  (villagers included); size 2, ~4-10 houses. Templates in `reality_incursions/structure/<fam>/hamlet/`, pools
  `reality_incursions:<fam>/hamlet/{start,arms}`.
- Biomes = the family's survivor-village tag + flat biomes nothing settled: plains + RU glistering_meadow; taiga + dark
  forest; savanna + sparse jungle, Atmospheric and RU sparse rainforest (9-92's steep biomes stay out).
- Settlements set: living hamlets weight 8, abandoned 2 (per biome 80/20; swamps only have the abandoned one); listed in
  #minecraft:village. Per settlement slot in a plains-family biome: village 55%, living hamlet 36%, abandoned 9%.

## Pass I-14 (2026-11-30) - Hollow questline + lore out; research stations active
Kragnoth: remove the Gearwright's Hollow questline, keep only mod-helper quests; lore packages out; research stations
stay but staffed (active research); sunken lab = specimens in large tanks, dry halls, access hatch up top, specimens NoAI.
- Quests (`tools/quests/strip_hollow_i14.py`, one-shot on pack/overrides/config/ftbquests): **DELETED** chapters The
  Incursion (6e5c1a7d0b9f4a21) and Master of the Hollow (047b3beda87cb20d); removed Wilds & Ruins' Gone Quiet, Landmarks,
  Ruined Chapel, The Plague House, Collapsed Minehead, Proving Grounds, Pathfinder and Into the Depths' The Foundry,
  Fortified Hold; dependants re-linked through them; 95 lang lines out. Lore lines in 22 kept quests rewritten neutrally
  (Awakening welcome, Wilds intro, waystones, Arcana intro, tar/spirits, NeoVitae gate/sculk/crystal); 'The Hollow
  Wakes' title -> 'The Journey Begins'.
- NEW `tools/gen_i14.py` (regen order: after gen_i13): derelict research gates/stations/foundry deleted; monster spawn
  overrides cleared on gates, stations, sunken lab, sculk site, proving grounds; shulkers + elder guardian out (allays
  stay, blaze/breeze spawners stay as caged specimens); 88 staff villagers (fixed professions, Xp 1) + 12 iron golems
  (gatehouse librarian/cleric/cartographer, Nether/End station librarian/armorer/toolsmith, sunken fisherman/librarian/
  cartographer, sculk librarian/mason, proving armorer/weaponsmith/fletcher); sunken lab drained, hub 7x7 glass tank
  (elder guardian + 2 guardians), lab 2 tanks (1 guardian each), all NoAI + Silent; hub ladder to a roof trapdoor.
  15 lore_* global loot modifiers + dying_world:lore/* + dying_world:map/the_hollow out.
- **DELETED (131 files)**: kubejs/data 129 (5 derelict structures, 81 derelict templates, 19 derelict pools, 15 lore
  modifiers, 15 lore tables, 1 map table) + 2 quest chapter files in config/ftbquests/quests/chapters.

## Pass I-15 (2026-11-30) - pre-staging sweep + working client build
Kragnoth: before staging a working client copy, look for anything completely broken.
- Checked: build.py check, validate.py, lint_kubejs, coherence_audit (0 issues), every own-namespace id in kubejs/data,
  templates (jigsaw pools, loot tables), scripts and configs against the pack + mod jars; worldgen pool/processor/
  structure/feature/biome-tag references; quest dependencies, lang orphans, quest item namespaces.
- Fixed: In Control port rule no_surface_hostiles (kubejs_base) still listed the deleted derelict gates; Tar and Spirits'
  4 structure quests used Tarbound advancements for Tarbound's own structures, whose sets are empty (the dying_world
  copies spawn) -> now structure tasks on dying_world:researcher_cabin / wayside_shrine / drowned_radio / charnel_crypt;
  Seed and Sprocket's Derelict Conservatory quest pointed at cultivar:derelict_conservatory (set emptied in I-2) ->
  reality_incursions:derelict_conservatory (I-15 also removed Sparks and Sails' 'On the Road'
  for offroad:tire; wrong, see I-16).
- Not broken, noted: coherence_audit doesn't know the reality_incursions hamlets yet (lists their extra biomes as
  unsettled); unifier/structure_tiers name absent mods (harmless, guarded or loot-id only).
- Client build `Gearwrights_Incursions_0.1.0_Dev.zip` (dist/, not committed). Thaumaturge to be added locally.

## Pass I-16 (2026-11-30) - 'On the Road' quest restored
Kragnoth: Offroad ships inside the Create Aeronautics jar (create-aeronautics-bundled), so offroad:tire exists. The I-15
removal is reverted (chapter 156f61f3859c6d15 + its 3 lang lines back as before I-15). 0.1.0 Dev client rebuilt.

## Pass I-17 (2026-11-30) - Immersive Engineering + Petroleum out, Creative Engineering in
Kragnoth: IE removed (Creative Engineering replaces it in place); fix the quests/skills that needed IE and clean up loose
ends. Source: datapack workbench rerun without IE/IP (worldgen/reference/datapack_workbench.zip) + the CE 0.30.2-alpha jar.
- Mods: IE (231951) and Immersive Petroleum (268250) out of manifest, modlist, server-mods.txt; Kragnoth's Creative
  Engineering 0.30.2-alpha (1838635 / 9880160) in.
- Quests: NEW `tools/quests/ce_chapter_i17.py` (one-shot, re-runnable) rewrites 'Coke and Current' as 'Coke and Steel'
  (20 quests, CE's own progression: carbon-packed iron, blister steel, coke oven, treated wood, blast furnace, steel,
  dies, steel parts/mechanism, gunsmith, fermenting vat, distilling, crude oil, asphalt, pumpjack, fuels, diesel engine,
  Chief Engineer). Quest ids kept (Steel 197FA0167B33DAD3 is a dependency of Sparks and Sails / Ender Engineering);
  Petroleum, Railgun, Tesla Coil, Medium Voltage dropped. Sparks and Sails' Second Tier task -> CE steel ingot. Reward
  tables: Engineer's Crate -> CE steel/coke/treated wood; one IE lead ingot reward -> CE cast iron. All 292 quest item /
  advancement ids checked against the workbench item registry + CE jar.
- Skills: kskills tree, kskills_perks and puffish_skills configs had no IE references; nothing to change.
- Scripts: escapement's IE creative capacitor recipe, the IE brass alloy-smelter removal, the IE crusher in Create
  removals and IE in the wrench list removed; IE/IP chest loot in structure_tiers.js and dying_world_loot_bridge.js mapped
  to CE / Create / vanilla items (lead/nickel/aluminium had no other source); unifier.js IE tag entries stripped;
  almostunified mod priority immersiveengineering -> creativeengineering; EnderIO chassis comment.
- Datapack: gearwrights ore_budget remove_duplicate_silver no longer names immersiveengineering:silver (a missing
  feature id fails the biome modifier).
- **DELETED (4 files)**: kubejs/server_scripts/immersive_cloche/cloche_recipes.js (IE garden cloche recipes; soils.js
  in that folder stays, it's farmland recipes), kubejs/server_scripts/concrete/concrete_recipes.js (wrongly: arkaneworx is
  the pack's own KubeJS namespace, see I-19, which restores it), worldgen kubejs_base immersiveengineering/cultivar/{plant,
  mutation}/hemp.json (Cultivar hemp, IE-conditional).
- Left as harmless: IE entries in jade/jei/gnetum configs and options.txt key binds.

## Pass I-18 (2026-11-30) - instance export merged (Thaumaturge, Blightworks, Creative Engineering)
Kragnoth's current Incursions export.
- Mods (manifest + modlist from the export): Thaumaturge 1.1.1 and Blightworks 1.0.0.1 added; Cog & Cultivar 0.2.21,
  kskills_perks 1.3.1; Creative Engineering 0.30.2-alpha in, IE/IP out (as I-17). server-mods.txt: the 4 new jars.
- Configs: 237 files from the instance (new mod configs, attributefix, Jade/JEI/iris/FTB Chunks client prefs;
  wastelandvision-client startActive = false, i.e. no vision at start). options.txt (Thaumaturge key binds).
- Not taken (repo is newer): quests, KubeJS scripts and kubejs/data (the export predates I-17, it still had the IE bits);
  kskills_perks-common.toml keeps `[worldgen] nether_biome_swaps = []`; runtime junk (*.bak, WV generated files).

## Pass I-19 (2026-11-30) - final export of this phase merged, sweep against the new workbench
Kragnoth: fully up-to-date export + workbench; compare, double-check, push, new client zip.
- Export vs repo: only new mod is Neko's Deer Creeper resource pack (1546894) -> manifest/modlist, and enabled in
  options.txt resourcePacks + incompatibleResourcePacks exactly as in Gearwright's Hollow 1.0.0 Beta. Almost Unified's
  generated duplicates/placeholders/startup/tags.json taken. Everything else that differs is I-17/I-18 work the
  instance doesn't have yet (quests, scripts, IE cleanup, kskills_perks worldgen line, Almost Unified materials) -> repo kept.
- Workbench check (244 jars): Creative Engineering 0.30.2-alpha, Thaumaturge 1.1.1, Blightworks 1.0.0.1, Cultivar
  0.2.21, kskills_perks 1.3.1 present; no IE/IP. Every quest item / advancement / structure / entity id resolves; the
  skill tree (kskills, kskills_perks, puffish_skills) references only installed namespaces.
- Fix to I-17: `arkaneworx` is the pack's own KubeJS namespace (startup_scripts/registry.js), not a missing mod.
  concrete_recipes.js restored without IE: gravel + clay ball -> concrete pile -> splash -> light gray concrete (the old
  `#c:clay` tag has no members in this pack); the hempcrete pile (needed IE hemp fibre) is unregistered.
- Client build Gearwrights_Incursions_0.1.1_Dev.zip.

## Pass I-20 (2026-11-30) - Marauder skins (living versions of the Hollow Dead combos)
Kragnoth: rebuild the Hollow Dead combo zombies as a starting point for Marauders: same variants, less dead.
- NEW `worldgen/tools/textures/marauders.py <HollowDead_ZombieCombos.zip> <HumanEraVillagersIllagers3.91.6.zip> <out>`
  (both inputs in worldgen/reference/, gitignored: personal-use packs). For every combo pixel that matches its Human Era
  zombie-villager source, the living villager twin's pixel is used (exact); leftover dead skin (Human Era plain zombies,
  Excalibur zombies, sources without a twin; green/teal skin anywhere, pallid/grey/lilac on usual skin spots) gets a
  living tone fitted per combo, keeping its shading. Glowing-eye emissives dropped; models, .properties and variant
  numbers unchanged (282 textures: 200 zombie, 40 husk, 40 drowned, + bases).
- Not in the pack yet (deliverable Marauders.zip only). Known: painted wounds/ribs, tatters and a few all-grey/white
  Excalibur-based skins still read as rough; husks keep their sun-dried tan.

## Pass I-21 (2026-11-30) - Marauders: skull heads become hoods/masks, fully dead skins dropped
Kragnoth: skull-looking ones -> mask/helmet/hair layer; fully dead ones removed.
- marauders.py classifies each combo by its recipe. No Human Era villager source at all (pure Human Era / Excalibur
  zombies: ribs, rot, bare skull) -> dropped. Head from a zombie-only source -> living face from one of its villager
  sources' twin on the base head, the dead head moved to the outer head layer (texture 96,0; sizeAdd 0.5 box in the
  .jem) as a hood/helmet; bone-white dead faces keep their front as a skull mask. Masks with no twin available -> dropped.
- Result: 175 kept, 43 masked, 62 dropped -> zombie 159 variants (34 baby/curated), husk 26, drowned 33; variants
  renumbered consecutively, .properties ranges updated, marauders_manifest.csv in the pack maps old -> new.
- Known: a few bodies/arms from Excalibur zombies keep a faint grey-teal cast (low saturation, outside the usual skin
  spots).

## Pass I-22 (2026-11-30) - Marauders: rough-and-tumble grime
Kragnoth: make them look like they've lived in their clothes in the wild, out of an abandoned castle, for a week.
- marauders.py grime(): clothes ~12% darker and 30% less saturated; dirt blotches (value noise, seeded per skin) that
  rise from the boots - legs heaviest, hems, cuffs and hands next, light face smudges - placed through the .jem box UVs
  (uv_map) so 'down' is down on the model. Dust shows LIGHT on dark cloth, mud DARK on light cloth and skin (the first
  try used dark mud only and was invisible on the brown clothes). Skin takes half strength. Tune base/rise/strength.

## Pass I-23 (2026-11-30) - Marauders: torn clothes, thaumic and NeoVitae madness variants
Kragnoth: some should show touches of madness from thaumic corruption or NeoVitae - random duplicates (lots of
variants is fine); torn sleeves and missing trouser legs here and there.
- marauders.py torn(): ~1/3 of skins lose one sleeve or one trouser leg below a ragged, frayed hem (outer cloth layers
  cut away, base shows the skin's own tone, a bit grubby; feet keep boots).
- corrupt(): a quarter of each mob's skins duplicated twice and appended after the normal range (adults only; the
  curated/baby range is unchanged): 'thaumic' = violet taint veins on skin, taint stains, glowing violet eyes; 'vitae' =
  blood on hands/forearms/clothes, a ritual cut across the chest, glowing red eyes. Glow in <skin>_e.png (ETF emissive),
  written when eyes are readable (72 of 106). ~40% of duplicates are also torn.
- Totals: zombie 237 variants, husk 38, drowned 49. marauders_manifest.csv lists each duplicate with its source + kind.

## Pass I-24 (2026-11-30) - Deep sea marauders (diver drowned)
Kragnoth: a diving-suit layer with a bell helmet on the drowned, several variations - deep sea marauders.
- marauders.py diver(): 24 drowned duplicates (drowned50-73, adults only) repainted as standard dress divers on the
  outer layers: bell helmet on head overlay (32,0) with a round front window the face shows through, side ports, top
  grille, back hose fitting; corselet + rubber gasket, lead chest/back weights and strap; baggy suit on the .24/.25
  sleeve/leg layers; rubber cuffs and gloves; lead-soled boots with toe caps and straps. Other outer layers and the hat
  plane are cleared. Variations: helmet copper/brass/verdigris/rusted iron/blackened steel/tinned; suit canvas/grey
  twill/olive/rubber/navy/oxblood; glass clear/cracked/dark/abyssal (glowing teal eyes, _e.png); barnacles/kelp/salt.
- drowned total 73. Manifest class column describes each diver.
- Open: divers could get their own loot (salvage) once the Marauder loot table exists.

## Pass I-25 (2026-11-30) - client 0.1.2 Dev: Marauders on, Neko's Deer Creeper forced
- Marauders.zip (I-24 output) in pack/overrides/resourcepacks; options.txt resourcePacks: "file/HollowDead.zip" swapped
  for "file/Marauders.zip" (HollowDead's per-variant CEMs/emissives would bleed into Marauders; the file stays, disabled).
- Neko's Deer Creeper forced on: its creeper.jem copied into kubejs/assets/minecraft/optifine/cem (KubeJS assets are
  always loaded; the deer textures + creeper.properties were already there). The CF pack stays in manifest + options.
- Rebuilt: build.py data/check/lint/validate OK; dist/Gearwrights_Incursions_0.1.2_Dev.zip (+ server). Verified in the
  zip: Coke and Steel chapter present, no immersiveengineering/immersivepetroleum refs in quests or skills.

## Pass I-26 (2026-11-30) - KubeJS IE leftovers tidied, client 0.1.3 Dev
Kragnoth: the scripts need fixing for the IE change - were they live? (His last loaded zip didn't have them; the
I-17 script changes were in 0.1.1/0.1.2, the stale 1.0.7 Alpha zip in dist predated them.)
- No script referenced IE/IP ids any more (I-17). Stale comments updated (gh_progression_config ladder + void chassis,
  structure_tiers header now lists the CE loot). Dead `removeKilnBrass` switch removed (CE has no alloy-kiln brass).
- DELETED: kubejs/server_scripts/progression/40_brass.js (empty handler; harmless if left behind by an unzip-over).
- dist cleaned to only 0.1.3 Dev zips.

## Pass I-27 (2026-11-30) - Marauders kitbashed from living Human Era villagers, client 0.1.4 Dev
Kragnoth: kitbash marauders from Human Era alone (as Hollow Dead made its zombies) - a curated set that suits each
marauder type, avoids on-screen repeats but isn't overdone in volume.
- NEW `worldgen/tools/textures/marauders_kitbash.py <combos zip (models only)> <HE zip> <out>`. HE's villager.jem and the
  combo zombie/husk/drowned models share one 128x128 UV layout, so each marauder = base villager (+ another same-build
  villager's head in ~30%) + biome type layer + profession layer, by weighted rules per kind (zombie: plains/taiga/snow
  raiders, rough trades, no librarian/cleric/cartographer; husk: desert/savanna; drowned: swamp folk, mostly
  fishermen). No base villager or outfit combo repeats within a kind; profession arm layers refitted 4<->3-wide to the
  base's arms. Then marauders.py passes: grime all, torn ~30% of adults, thaumic/NeoVitae duplicates, divers.
- Set: zombie 48 + 6 thaumic + 6 vitae = 60; husk 20 + 3 + 3 = 26; drowned 20 + 3 + 3 + 12 divers = 38. Babies = first
  16/8/8 (the base villagers' own child heads). No dead skins or dead-pack emissives at all.
- marauders.py (dead-combo conversion) kept as the library for grime/torn/corrupt/diver; its own output is retired.
- pack/overrides/resourcepacks/Marauders.zip replaced; client 0.1.4 Dev built.

## Pass I-28 (2026-11-30) - Drowned breathing rigs, Marauder voices, client 0.1.5 Dev
Kragnoth: all drowned should spawn with some way to breathe underwater; do the sound fixes.
- marauders_kitbash.py rebreather(): every drowned skin (the 20 + their thaumic/NeoVitae duplicates; divers keep their
  helmets) gets a mouthpiece mask strapped round the head on the adult and baby outer head layers, in rubber or leather
  with a brass/copper/iron fitting, fed by a back tank, twin back tanks (with harness) or a leather chest air bladder.
- Marauders.zip sounds.json: zombie/husk/drowned ambient, hurt and death (drowned's _water ones too, muffled and
  lower) replaced by pillager + vindicator voices via sound-event references (no new audio); husk pitched .92, drowned
  .85. Steps, door breaking, swim, trident and conversion sounds unchanged. lang/en_us.json renames the subtitles
  ("Marauder mutters", "Sea marauder gurgles through a mask"...). Entity names themselves are not renamed yet.

## Pass I-29 (2026-11-30) - every drowned is a diver; why divers never showed; client 0.1.6 Dev
Kragnoth: all drowned should use the diving suit; the diving suit never spawned in 0.1.2 (log from that instance).
- Cause: the I-20..I-24 marauders.py copied the combos' husk/drowned.properties, which only had `skins.1=1-40` (no
  baby rule, no adult range), so husk/drowned never picked anything past 40 - all divers and madness variants there
  were unreachable. Log shows Marauders.zip loaded fine (ETF/EMF OK). The kitbash pack (I-27+) writes
  `skins.1=1-<baby>` + `baby.1=true` and `skins.2=1-<all>` for every mob.
- Drowned are now 24 divers only (over kitbashed swamp/fisher villagers, varied helmet metal, suit, glass, wear);
  no plain or madness drowned. marauders.diver also paints the helmet on the baby head (head3 .525 layer, glowing
  abyssal eyes included) and clears the baby inner head overlay. rebreather() kept but unused.
- Totals: zombie 60, husk 26, drowned 24.

## Pass I-30 (2026-11-30) - Just Enough Immersive Multiblocks removed, client 0.1.7 Dev
Kragnoth: remove Just Enough Immersive Multiblocks (sguest, CF 634571) - it halts game load (IE is gone, I-17).
- Out of manifest.json, modlist.html and server/server-mods.txt (jeimultiblocks-1.21.1-1.0.6.jar). No configs/scripts
  referenced it. Existing instances: delete mods/jeimultiblocks-1.21.1-1.0.6.jar by hand if an update leaves it.
- RESOLVED (I-50): the lag spike on first zombie/husk spawn was Kragnoth's PC (a runaway local search), not the pack.

## Pass I-31 (2026-11-30) - Marauder behaviour (kskills_perks 1.4.0), loot, names, not undead; client 0.1.8 Dev
Kragnoth: code for the remaining zombie/drowned -> marauder changes in kskills_perks without breaking packs that use it.
- kskills_perks 1.4.0 (kragnoth/kskills-perks f088bb3): `[marauders]` switches, all default false - no_sunburn
  (Zombie.isSunSensitive mixin), no_water_conversion (Zombie/Husk.convertsInWater mixins), no_villager_infection
  (LivingConversionEvent.Pre -> zombie villager cancelled), ignore_villagers (villager target goal removed on join),
  no_chicken_jockeys; `mobs` = zombie, husk, drowned. Incursions' kskills_perks-common.toml turns them all on.
- Jar bundled in pack/overrides/mods for now (manifest entry 1799553 and server-mods 1.3.1 line removed). When 1.4.0 is
  on CurseForge: delete the override jar, re-add the manifest entry + `build.py add-mod <url>`.
- kubejs_base: minecraft:undead replaced (replace:true) = vanilla + every mod contribution in the reference, minus
  #minecraft:zombies' zombie/husk/drowned (zombie horse/villager, zombified piglin, zoglin and modded zombies stay
  undead; modded entries required:false). Smite, healing/harm inversion, Hollow undead residue no longer apply to them.
- Loot tables entities/zombie, husk, drowned: raider food, travel gear and nuggets (no rotten flesh); player-kill rares
  (iron/gold/copper ingot, emerald, compass, nautilus shell) with looting.
- Marauders.zip lang: Marauder / Desert Marauder / Sea Marauder (+ spawn eggs).
- Open: zombie villagers still spawn naturally (~5% of zombie spawns); no_surface_hostiles still blocks natural
  zombie/husk spawns at Y>=57.

## Pass I-32 (2026-11-30) - Corruption visions (Thaumaturge / NeoVitae), client 0.1.9 Dev
Kragnoth: NeoVitae and Thaumaturge progression should change the world - two new visions that switch on and off with
corruption. Choices: thaumic = warp with local flux boosting; NeoVitae = soul network LP; past the threshold = forced on.
- kskills_perks 1.5.0 (kskills-perks ca8283c): `[corruption_visions]`, off by default. Every `interval` ticks:
  thaumic = Thaumaturge warp (permanent+normal+temporary, api.warp.WarpHelper) + flux_boost x chunk flux saturation
  (api.aura.AuraHelper, capped 2.0); vitae = NeoVitae IAnima.getCurrentEV (LP). >= *_on locks the player into the vision
  (Wasteland Vision per-player lock), < *_off lifts it (hysteresis); both on -> the one further past its threshold (20%
  margin to switch). Op locks/releases untouched (attachment kskills_perks:auto_vision remembers our own lock).
  Reflection only. Incursions: enabled, thaumic 40/25 (+30 per flux saturation), vitae 50000/30000 LP, every 60 ticks.
- Wasteland Vision 0.24.5 (1c6b205): lifting a lock switches its vision off; VisionServer.getLock/lock API.
  0.24.6 (5c88691): `"lock_only": true` visions - the H/J keys never pick them. NOTE: CurseForge already has a different
  0.24.5 build; use 0.24.6.
- NEW worldgen/tools/gen_i32.py -> config/wastelandvision/visions/thaumic_taint + sanguine_rot (lock_only, no new art):
  light overlay (stained foliage, taint/blood decals with drips on masonry, bark and woodwork, faint ground stain, tinted
  grass/foliage/water/sky/fog, particles) + 25% blight patches (scale 16): thaumic = Thaumaturge taint log textures,
  violet bare canopies, purple soil, taint fibre/growth/spore-stalk plants (Thaumaturge textures as stand-ins);
  sanguine = black-red bark, crimson bare canopies, crimson soil, crimson roots; crimson spores.
- Jars bundled in pack/overrides/mods: kskills_perks-1.5.0 (1.4.0 jar DELETED), wastelandvision-0.24.6 (manifest 1799504 +
  server-mods 0.24.5 line removed). When on CurseForge: drop the jars, re-add via manifest + `build.py add-mod`.
- Not previewed in game. Note: defaultconfigs/wastelandvision-server.toml still has forceVision = true (occult_foundry);
  corruption locks override it and hand back to it when they lift.

## Open (2026-11-30, from Kragnoth)
- DONE (I-33, his Marauders_Thaumaturge.zip): angry zombies used the wrong textures.
- RESOLVED: Sanguine Rot "not triggering" was the OP bypass; works with creativeBypass = false, bypassPermissionLevel = 5
  in the world's serverconfig/wastelandvision-server.toml. Option still open: per-player locks apply to ops too.

## Pass I-33 (2026-12-01) - instance export merged; Marauders retired; kskills_perks 1.6.0; client 0.1.10 Dev
Kragnoth's export (gearwrights_incursion_latest.zip): Marauders not used after all - zombies back on Hollow Dead; revert
the kskills Marauder code, keep the corruption visions; keep his I-32-era kskills values; keep the pack's quest IDs.
- kskills_perks 1.6.0 (kskills-perks 1306138): `[marauders]` module, Zombie/Husk mixins and accessors removed; corruption
  visions unchanged. Jar in pack/overrides/mods (1.5.0 jar DELETED).
- Resource packs: Marauders.zip DELETED; his Marauders_Thaumaturge.zip added (re-lays Thaumaturge's brainy zombie/
  husk/drowned + czombie textures onto the 128x128 combo models - the "angry zombies" fix); options.txt from the export
  (HollowDead.zip + Marauders_Thaumaturge.zip on, vision packs thaumic_taint/sanguine_rot on, JEI keys).
- Marauder data DELETED from kubejs_base (and the built datapack): minecraft loot_table entities/zombie, husk, drowned;
  tags/entity_type/undead.json - zombies are undead with vanilla loot again. config/kskills_perks-common.toml: only the
  [marauders] section removed (crop_chance, revenant = wither_skeleton, nether_biome_swaps = [] kept).
- Wasteland Vision: config + defaultconfigs server toml = forceVision false, forcedVision "", creativeBypass false,
  bypassPermissionLevel 5 (corruption locks hold for ops too); client activeVision "". So no vision at start (the I-? todo).
- Manifest: Wasteland Visions CF entry 1799504 out and server-mods 0.24.5 line out (both had been lost from I-32); the
  0.24.6 jar is bundled.
- Taken from the export: cultivar-server, workbenchwisdom-rules (CE armour upgrades), jade, jei client + new jei/server,
  thaumaturge aspect_index, ftbchunks-client, new creativeengineering-server/-client, blightworks-server.
  DELETED: config/kskills_perks-server.toml (stale; kskills has only a common config). Not taken: .bak files,
  spark/activity.json, wastelandvision generated mappings/.generated/README, kubejs/README.txt, the Coke and Steel
  chapter (only regenerated task IDs).
- marauders.py / marauders_kitbash.py stay in worldgen/tools/textures as retired tools.
- Angry-zombie texture item: done by Marauders_Thaumaturge.zip (his).

## Pass I-34 (2026-12-01) - kskills_perks 1.6.1: the pack's Crop Growth tuning becomes the default
Kragnoth: bake the raised stats into kskills so a regenerated config keeps them.
- Only crop_chance differed from the source defaults as a stat (pack 0.05/0.1/0.2 since Hollow RC 3; no recorded reason).
  kskills_perks 1.6.1 (kskills-perks, see git log) makes that the default. Other non-default pack values are choices, not
  stats: revenant = wither_skeleton and nether_biome_swaps = [] (defaults point at Incision, not in this pack),
  corruption_visions.enabled = true, overclock_blacklist_mods + storagehub.
- Jar in pack/overrides/mods (1.6.0 jar DELETED).

## Pass I-35 (2026-12-01) - vision triggers tightened, Sanguine Rot = red sight, Occult Foundry gone; client 0.1.12 Dev
Kragnoth: flux must never trigger Thaumic Taint on a chunk alone (only when the player has more than normal); take
Sanguine Rot off LP until it's reworked and make it redden sight instead of swapping blocks; remove Occult Foundry
from the configs/defaults (gone in this pack). Wasteland Vision mod itself unchanged.
- kskills_perks 1.6.2 (kskills-perks 9f4bfbd): `flux_min_warp` (default 10) - chunk flux adds to the thaumic level only
  while the player's own warp is >= that. Jar in pack/overrides/mods (1.6.1 jar DELETED).
- kskills_perks-common.toml: flux_min_warp = 10; vitae_vision = "" (Sanguine Rot has no trigger for now);
  [hollow] vision = "" (no Occult Foundry to lock Hollowed players into).
- NEW worldgen/tools/gen_i35.py -> visions/sanguine_rot: no rules/recolours/decals/stand-ins; red-tinted atmosphere,
  crimson spores, post shader sanguine:shaders/post/redden.json (luminance onto a blood-red ramp at ~40%, dark red
  vignette, slow faint pulse, light grain). gen_i32.py now writes only thaumic_taint.
- DELETED: config/wastelandvision/visions/occult_foundry/ (whole folder) and its options.txt resource-pack entry.
  config/wastelandvision/.installed_examples still lists occult_foundry, so Wasteland Vision won't reinstall it (the
  marker must keep shipping; it's in the client zip).
- Open: Hollow leftovers still reference the Foundry vision and are now inert - 60_the_hollow.js (FOUNDRY lock, Foundry
  Lens), mobrules dying_world:foundry_haunting (wv_occult_foundry tag), skill tree Hollowed node while_tags
  wv_occult_foundry, kskills [hollow] vision_tag. Decide whether the Hollow system stays in the prequel at all.
- Open: Sanguine Rot trigger + final look (rework).

## Pass I-36 (2026-12-01) - the Hollow system removed; client 0.1.13 Dev
Kragnoth: the Hollow system won't be in this pack (it's a prequel, built on new systems) - clean up its loose ends.
- NEW `worldgen/tools/gen_i36.py` (regen order: after gen_i14) deletes the Hollow outputs from worldgen/datapack and the
  Hollow nodes from the skill tree: structure dying_world:the_hollow (structure, set, map tag, station/hollow pools +
  4 templates); Mob Rules the_hollow, the_hollow_echo, hollow_taken, foundry_haunting; Hallmarked set hollowed and
  uniques revenants_shroud, kiln_hook, hollow_bell; skill tree hollowed_1, hollow_sight_1, lens_sight_1 (no connections).
- kubejs DELETED: server_scripts/progression/60_the_hollow.js (altar, doppelganger, Foundry lock) and 70_escapement.js
  (Escapement chain + creative-item recipes - creative items are now creative-only), startup_scripts/hollow_items.js,
  client_scripts/hollow_items_tooltips.js, the 7 item textures (gearwrights: foundry/distilled residue, incomplete/
  unwound/bled/wound movement, escapement), assets/mobrules/lang/en_us.json (doppelganger = "Hollow").
  gh_progression_config.js: hollowEndgame switch gone. dying_world lang: 12 Hollowed set / Hollow unique keys gone.
- kskills_perks-common.toml [hollow]: enabled = false, locked_uniques = [] (the mod keeps the code for the Hollow pack).
- Kept: Nether foundry (replaces fortresses), dying_world:map/* tags, HollowDead.zip (zombie skins), Gearwright's Seal +
  incursion alloys (still in other recipes). Quests had no Hollow references left (I-14).
- Generators that write the removed files (gen_pass9_44/46/48/53 etc.) stay in the Hollow chain; gen_i36 undoes them.

## Hand sweep after I-36 (2026-12-01) - no Hollow remnants left in the pack
Checked by hand: every kubejs script/asset/lang, the built datapack (Mob Rules, uniques, sets, loot, structures, tags,
advancements, skill tree text/tags), quests + quest lang, configs/defaultconfigs, options.txt keybinds, server/, build.py.
No references remain to the_hollow, residue/escapement items, gh_hollow/gh_residue/gh_escaped, wv_occult_foundry,
doppelganger, Hollowed set or the Hollow uniques. Deliberate leftovers: kskills [hollow] section (off; mod-generated
keys still name gearwrights:foundry_residue - inert), .installed_examples listing occult_foundry (keeps it deleted),
HollowDead.zip (zombie skins), the "Escapement" cooldown node in the skill tree (a clock-part name, unrelated).
- Kept (Kragnoth): the 4 Guild uniques (brandts_waxed_hood, gales_bank_shovel, marshs_field_boots, penitents_lamp), no
  source for now (their quest rewards went in I-14). Idea: bring them back as rewards tied to the original characters
  they're named after (Brandt, Gale, Marsh, the Penitent) as they were before the Incursion event caused the Hollow.
- Open: creative items have no survival route since the Escapement chain went (I-36) - intended?

## Pass I-37 (2026-12-01) - pre-Incursion landmarks: plague house lived, cabins + smithies active, chapel/minehead stubbed; 0.1.14 Dev
Kragnoth: plague house gets an uninfected villager in the infected one's role, lore pre-Incursion; nether foundry and
shipwrecks fine as is (foundry lore pass later); ruined chapel and collapsed minehead removed and stubbed for active
replacements (minehead's worn set too worn to use); abandoned smithies and cabins become active places now.
- NEW `worldgen/tools/gen_i37.py` (regen order: after gen_i36):
  - plague_house: rebuilt from the same dogtrot (gen_pass9_29) with the lived 'base' finish (glass, doors, beds, smoker,
    lanterns; no boards, cobwebs or moss); 'Quarantined Scholar' zombie villager -> villager 'Reclusive Scholar', master
    librarian, same fixed trades (Mending / Protection IV / Unbreaking III books, name tags, golden apples); no cure step.
  - cabins (spruce/oak/dark oak) + smithies (1, 2, arid): mossy/cracked blocks cleaned, anvils whole, vines/roof moss/
    cobwebs off, campfires lit; one resident each (spruce cabin leatherworker, oak/dark oak fletcher, smithy_1 armorer,
    smithy_2 weaponsmith; arid = desert villagers); loot unchanged.
  - plague_house, cabins, smithies: monster spawn_overrides cleared (no zombie/skeleton/zombie-villager packs).
  - STUBS: ruined_chapel, collapsed_minehead out of dying_world:landmarks (restore weights 5 / 9); structure json + biome
    tag kept with `_todo`, template pool EMPTY. DELETED: structure/landmarks/ruined_chapel_chapel.nbt,
    collapsed_minehead_minehead.nbt.
- Ids still say abandoned_* / plague_house (internal only). The minehead's "core sample for the oil quest" loot
  note is stale: no quest needs a core sample since IE left (I-17); other Tier B landmarks still roll survey gear.
- Open: build the active chapel and minehead; lore pass (nether foundry, plague house name).

## Pass I-38 (2026-12-01) - lore direction set (no pack changes)
Kragnoth's answers: weird-frontier tone; the player is an independent tinkerer; the Gearwright's Guild's research gates
thin the world, toward what the Guild calls the Convergence; the four gate researchers lead four sides (Gale = Guild,
Marsh = Thaumic, the Penitent = Blood, Brandt = Spirits/Tarbound); the late-game choice is a skill tree keystone and
decides who the Hollow's history blames; lore arrives through quest text, named characters and found notes.
- NEW `worldgen/docs/lore_incursions.md` = the lore bible (decisions + drafts + open questions). Write against it.

## Pass I-39 (2026-12-01) - the four gate researchers + found notes; client 0.1.15 Dev
Kragnoth: researchers one per station; faction keystones = mutually exclusive skill tree nodes with mod-themed power
(next pass); found notes as chest loot.
- NEW `worldgen/tools/gen_i39.py` (regen order: after gen_i37):
  - researchers = named master villagers (Xp 250, level 5, persistent) with fixed side-themed trades, on a covered floor
    cell of each station's start piece: Foundation-Master Gale (toolsmith, proving grounds headframe; precision
    mechanism, electron tubes, CE steel ingots, schematic and quill, goggles), Surveyor Marsh (cartographer, sculk site
    pit; salis mundus, amber, quicksilver, scribing tools, primordial pearl), the Penitent (cleric, Nether station hall;
    weak blood orb, weak activation crystal, petty spiritus gem, NeoVitae guide, candles), Chandler Brandt
    (leatherworker, sunken lab hub; blank contracts, plant wax, tallow, tar bucket, candles). Ids checked against the mods.
  - 9 found notes (written books, 35% per chest) via reality_incursions:note_* global loot modifiers: two per researcher
    in their station's archive/quarters/lab/store chests, plus the Guild's 'Convergence Board, Circular No. 7' in both
    gate archives. Pre-event vocabulary only (the Convergence, the thinning).
- Open: faction keystones (I-40); unverified in game: researchers spawn inside, trades load, notes roll.

## Pass I-40 (2026-12-01) - faction keystones: the Convergence; client 0.1.16 Dev
Kragnoth: inner ring gated, existing perks only for now, powers as proposed.
- NEW `worldgen/tools/gen_i40.py` (edits kubejs_base skill tree; safe to re-run). Fields checked in the Pufferfish's Skills
  0.19.2 jar: required_spent_points, exclusive connections, puffish_skills:tag, puffish_skills:command (unlock_command runs
  with server permission, @s = the player).
  - 'The Convergence' (0,95) off the root: cost 1, needs 30 points spent, tag convergence_seen.
  - Four keystones below it (y 150), cost 5, need 30 spent, pairwise EXCLUSIVE (one per player; a respec reopens):
    Gale's Bracing (Guild: Overclock IV, +4 armor, +2 toughness, +20% KB res), Marsh's Survey (Thaumic: Prospector,
    +10% thaumaturge:vis_discount, +1 luck), the Penitent's Vigil (Blood: Bloodrush, Last Stand, +4 max health),
    Brandt's Bargain (Spirits: Treasure Hunter, Magnet II, +2 luck). Each: tag faction_<guild|thaumic|blood|spirits> and,
    on unlock, `hallmarked generate for @s 1 unique=<gales_bank_shovel|marshs_field_boots|penitents_lamp|brandts_waxed_hood>`
    (arrives Unappraised).
- kskills_perks-common.toml: overclock_radius [6, 8, 12, 14], overclock_extra_ticks [1, 2, 4, 6] (Overclock IV = 7x, r 14).
  A regenerated config falls back to 3 entries (level 4 then acts as level 3).
- Open: unique re-granted after a respec + re-unlock (respec is op-only today); later kskills hooks (Create stress, warp,
  LP, contracts); quest chapter/notes for the choice; verify in game (gate at 30 spent, exclusion, tags, uniques).

## Pass I-41 (2026-12-01) - the chapel: ruined_chapel stub replaced by a jigsaw cathedral; client 0.1.17 Dev
Kragnoth: repair the chapel as a large jigsaw structure (dungeon-like, one structure) using NeoVitae + Thaumaturge blocks,
candles, end rods, spooky cathedral dressing.
- NEW `worldgen/tools/gen_i41.py` (regen order: after gen_i39). `reality_incursions:chapel`, 13 script-built pieces in
  `reality_incursions/structure/chapel/`, pools `reality_incursions:chapel/*`; size 5, radius 80, beard_box, one floor level.
  Cross plan: crossing (start; tower, belfry + bell, slate spire, inlay ring, candle crown) -> nave (2 variants) -> narthex
  (facade, rose window, two bell turrets, fonts, crimson cult banners); apse (raised sanctuary, altar, end rods, stair down)
  -> crypt (entry pool: corridors/ossuaries; then corridors, ossuaries, tombs; caps fallback), 6-17 crypt pieces in a sim;
  W blood transept (Blood Altar on bloodstone, blood glass, blood lanterns, incense altar); E thaumic transept (arcane stone,
  inlay ring, arcane pedestal, arcane lamp, amber + amethyst plinths, stone tables, books). Arm pieces are built canonical
  (attached side south) and turned by jigsaw rotation. Two clerics (crossing, apse); brewing stand in the narthex.
- Thaumaturge crystals were left out on purpose: in ordinary aura they turn into flux (vitium) crystals.
- Loot: `reality_incursions:chests/chapel_crypt` (ossuaries) and `chapel_tomb` (tombs; curios, thaumium nuggets, rare weak
  blood orb); Thaumaturge loot urns drop their own loot. Item/block ids checked against both mods' sources.
- Placement: dying_world landmarks set weight 5 (the old ruined_chapel slot), in #dying_world:landmarks; biomes
  #gearwrights:has_structure/ruined_chapel (plains, forests, meadow).
- DELETED (dying_world stub): worldgen/structure/ruined_chapel.json, worldgen/template_pool/landmarks/ruined_chapel.json,
  tags/worldgen/biome/has_structure/ruined_chapel.json.
- Open: verify in game (`/place structure reality_incursions:chapel`: pieces join, crypt stair, roofs, candles/holders
  survive, clerics stay, no flux); chapel lore later.

## Pass I-42 (2026-12-01) - the minehead: collapsed_minehead stub replaced by a working jigsaw mine; client 0.1.18 Dev
Kragnoth: mostly neutral ore mines, some neutral and some faction-themed buried finds; miners alive around the entrance
with a few below, not in the way; "obelisk" = an obsidian shape (Thaumaturge's eldritch obelisk for the thaumic find).
- NEW `worldgen/tools/gen_i42.py` (regen order: after gen_i41; imports gen_i41's helpers). `reality_incursions:minehead`,
  23 pieces in `reality_incursions/structure/minehead/`, pools `reality_incursions:minehead/*`; size 6, radius 80, beard_box.
  - head (start): timber headframe + Create large cogwheel sheave over a ladder shaft, winding house, lean-to tool shed
    (stores chest, smithing table, stonecutter, grindstone), spoil heap, cart line; miners: toolsmith + mason.
  - shaft: 16 deep, timbered, ladder; vertical jigsaws 'aligned' so every piece keeps the head's rotation (ladders line up).
  - bottom pool: seam_hub 6 (rail drifts: straights, bend, tee, two stopes, ore-face ends; ore in walls incl. Create
    zinc; miner at the hub, one in stope_1), probe_hub 2 (1-wide survey probes, forks, core-sample ends, a fenced breach
    into a void; cartographer), excavation 2 (19x16x19 cut dome, ladder tower, props, scaffolds; cartographer + mason).
  - finds (inside the excavation): obsidian obelisk 3, amethyst geode 2, fossil 2 (suspicious gravel corners), thaumic 1
    (eldritch obelisk, all six parts placed, on glyphed ancient stone/tile), blood 1 (NeoVitae ritual stone ring, dungeon
    altar, red candles), spirits 1 (Tarbound tar pool, weeping seep, votive skulls/rack, pitch cask), guild 1 (Create
    cogwork set in smooth basalt). Unbreakable Thaumaturge stones not used.
  - Loot: minehead_store, minehead_cache, minehead_dig. Ids checked (Create/Tarbound from the reference index,
    Thaumaturge/NeoVitae sources).
- Sim (rotation + connector alignment + overlap + inside-parent rule): all three bottoms build; seam 5-12 drift pieces,
  probes 3-11; finds always fit.
- Placement: dying_world landmarks weight 9 (old collapsed_minehead slot); biomes #gearwrights:has_structure/collapsed_minehead.
- DELETED (dying_world stub): worldgen/structure/collapsed_minehead.json, worldgen/template_pool/landmarks/
  collapsed_minehead.json, tags/worldgen/biome/has_structure/collapsed_minehead.json.
- Open: verify in game (`/place structure reality_incursions:minehead` a few times: ladder continuity head->shaft->bottom,
  drift joins, villagers stay put, obelisk parts render, tar doesn't spread); finds' lore/notes later.
- Note for future builds (Kragnoth): moving Create parts in a structure = a hidden water wheel behind a deployer that
  places a bucket of water when the structure loads, starting the wheel. The guild find's cogwork stays static for now.

## Pass I-43 (2026-12-01) - lore: timeline + place lore (drafts) and 16 found notes; client 0.1.19 Dev
Kragnoth: before skill trees and quests, lock the lore (timeline/cast) and add notes for the new places (Claude drafts,
he edits).
- docs/lore_incursions.md: NEW *draft* sections Timeline (year -12 Marsh finds the soft ground ... year 0 player arrives),
  The last day (each researcher's final act, for each side's last quest), Who is blamed (one line per keystone), Place lore
  (chapel: Sexton Ivo, the split transepts; minehead: soft spots, finds older than the hills - the thinning has happened
  before; plague house: E. Hesketh, ex-Guild archivist, index of thin places).
- NEW `worldgen/tools/gen_i43.py` (regen order: after gen_i42): 16 written-book notes in reality_incursions/loot_table/notes/:
  chapel 4 (crypt/tomb chests), minehead 3 (store/cache/dig), one per find (7, always, in a barrel beside the find),
  scholar 2. Loot modifiers reality_incursions:lore_* (gen_i39's note_* cleanup leaves them alone).
- gen_i42: each find piece gets a barrel (table minehead_find_<kind> = note + a cache roll).
- plague_house.nbt: its chest now uses reality_incursions:chests/scholar_house (= village plains house loot + his notes),
  so ordinary village houses don't get his notes.
- Open: Kragnoth to edit the drafts (timeline, last day, blame lines, names Ivo/Pike/Hesketh); next lore items: rumour maps,
  Guild notice boards, thinning oddities, nether foundry/End lore pass, named villagers.

## Pass I-44 (2026-12-01) - Hollow leftovers made living, internal ids renamed; client 0.1.20 Dev
Kragnoth: zombies stay (still a feature); mines = active communities, no tar/water sections, well lit, spawners kept but
half walled off with signs of tampering; lighthouse keeper; foundry as a research site; concrete pads = small active
scouting sites; conservatory active; fortified holds less worn; internal ids renamed; rusty stations as is.
- NEW `worldgen/tools/gen_i44.py` (regen order: LAST generator, after gen_i43 - it renames files other generators write).
  - industrial mineshaft: flooded_/tarred_ tunnels out of the pool; tar drums -> drums, broken windows -> steel factory
    windows, rotting crates -> weathered, cobwebs out; every lamp lit, no flicker; miners: head (mason + toolsmith),
    hubs, workshops, offices (cartographer/librarian). Spawner rooms: bars + boards across z=3 with a pried gap, KEEP OUT
    sign (Survey Office), lever left ON, redstone through the gap into a redstone block at the spawner, glass casing half
    removed, the room's floodlight off (the spawner side stays dark so it still spawns).
  - lighthouse: fisherman keeper; moss/cracks mostly repaired.
  - nether foundry: cracked bricks mostly repaired; hall armorer + toolsmith + weaponsmith + golem, barracks mason, terrace
    cleric; spawn_overrides {} (like the Nether station). The kiln's blaze spawner stays.
  - scouting sites (ex concrete pads): concrete mostly fresh, no cobwebs/moss; scout (cartographer), lit campfire,
    cartography table, 2 lantern posts, 2 red-flagged survey stakes.
  - conservatory: decay processor gone; farmer in the greenhouse.
  - fortified holds: keeps + barricades repaired (85%), floodlights lit; the lived houses untouched.
  - ids renamed (structures, sets, tags, pools, templates; loot tables keep their names for the LootJS bridge):
    dying_world abandoned_cabin* -> frontier_cabin*, abandoned_smithy* -> frontier_smithy*, plague_house -> scholar_house,
    scavenger_stronghold* -> fortified_hold*, concrete_pad_* -> scouting_site_*; reality_incursions derelict_conservatory
    -> conservatory. Quest chapter 17ef47503a06bf01 structure task updated. Reference check: every pool/start/biome/set/
    jigsaw target resolves.
- DELETED: 601 files under pack/overrides/kubejs/data (old-name copies of the renamed files, the 4 flooded/tarred
  mineshaft templates, reality_incursions processor_list/derelict_decay.json).
- (wither skeleton gap closed by I-45's piglin hold.)
- Open: verify in game (spawner rooms still spawn; villagers stay inside; renamed /locate ids).

## Pass I-45 (2026-12-01) - the piglin hold: fortress + bastion replacement; client 0.1.21 Dev
Kragnoth: a barricaded piglin fort, bastion-meets-fortress: central bastion (piglins, brutes, smithing templates) inside
an old-fortress ring (wither skeletons), blaze spawner towers; dependable set pieces, >= 2 blaze spawners, >= 1 template
chest. Answers: placed garrison only; vanilla-fortress size; netherite upgrade + trims; lore = native piglin hold in an
older abandoned fortress (the Guild avoids it). Spawn-proofing by height (his idea): wither skeletons need 3 clear blocks.
- NEW `worldgen/tools/gen_i45.py` (regen order: after gen_i44). `reality_incursions:piglin_hold`, 11 pieces, size 7,
  radius 112, Nether (all biomes), start y 40-56, deck level 18 above the template base on tall pillars, own set
  reality_incursions:piglin_holds (random_spread 27/6).
  - bastion (start, 37x37): full-block floors; courtyard = 2-high arcades (crimson/blackstone slab roof on basalt posts,
    lantern posts) with four open lava light wells; keep with a 2-high ground storey, slab-floored upper storeys, ladder;
    gates and doors 2 high (wither skeletons can't fit through); vault chest on a gold dais (gold plates) + 3
    bastion_other chests; garrison 8 piglins + 3 brutes (placed, finalized -> gear). check_bastion(): 0 leftover
    3-high spots.
  - 3 blaze towers on dedicated connectors (placement/selection priority 10; pool = towers only): ladder shaft to a top
    chamber with a blaze spawner behind fence windows. Sim: 2-3 per hold even without priority.
  - fortress pool: long/short bridges, crossings, tees, corridors, chest corridors (minecraft:chests/nether_bridge),
    turns, nether wart rooms; caps fallback. Sim: 35-65 pieces.
  - natural spawns (piece boxes): wither skeleton 10, skeleton 2, blaze 3, magma cube 3. Vault: netherite upgrade
    template always, snout/rib trim 60%, gold/debris/crying obsidian/etc.
- Open: verify in game (`/place structure reality_incursions:piglin_hold`): wither skeletons spawn on the decks but not
  in the bastion, towers' spawners work, piglins keep their gear, no leaks where pieces cut through netherrack/lava.

## Pass I-46 (2026-12-01) - headless server test of the piglin hold + loot fixes; client 0.1.22 Dev
Kragnoth asked for a headless server run and a 3/4 picture of the piglin hold.
- Server (0.1.21 Dev server zip, 232 mods, Xmx5G) booted in 75 s; `/place structure reality_incursions:piglin_hold`
  in the Nether (area force-loaded first): generated whole - bastion floor y 70, 3 blaze tower spawners, 10 chests,
  bridges/corridors/wart rooms on pillars. Picture rendered from the real region files (isometric, average block
  texture colours; /place keeps no structure start, so blocks were picked by the hold's palette).
- FIXED (found in the server log): three notes never loaded - written-book titles over the 32-character limit
  (guild_circular_7 -> "Convergence Board Circular 7", chapel_order_of_service -> "Order of Service, Gate Eve",
  chapel_epitaph -> "Epitaph from the North Tomb"; gen_i39/gen_i43 + generated tables); minehead_store used create:rope
  (not an item) -> string (gen_i42 + table).
- Not ours: create_connected / createcasing / sfm block loot tables reference missing items (mod bugs, harmless).
- Test-dir note: /tmp/srv held files from an older run (Hollow mobrules, Incision refs); unzipping a server over an
  old install leaves such files behind - clear kubejs/data before updating a server.

## Pass I-47 (2026-12-01) - piglin hold pillars reach the bottom; client 0.1.23 Dev
Kragnoth: no floating pillars (a pillar standing in lava is fine).
- gen_i45: deck level F 18 -> 40 above the template base, start height y 40-56 -> 14-30, so every support pillar ends at
  or below the lava sea (y 31); decks now y 54-70, tallest parts ~y 96.
- Server check (fresh world, /place in the Nether): bastion floor y 66, base y 26; all 495 hold pillar feet grounded -
  301 on netherrack, 194 in the lava sea, 0 in air.

## Pass I-48 (2026-12-01) - unifier.js filtered to the pack; client 0.1.24 Dev
Kragnoth (after the I-47 audit): make unifier.js useful for this pack or remove it; leave Thaumaturge cinnabar/amber
skipped in ore processing (they aren't crush/wash products).
- kubejs/server_scripts/unification/unifier.js (a generic tag-compat script from another pack): every event.add kept only
  if its tag's namespace is installed and its entries exist - checked against a registry built from the server's 232
  mod jars (+ jar-in-jar), the 1.21.1 client jar and KubeJS-registered items (VanillaBackport puts pale oak, resin,
  eyeblossoms under minecraft:, so those stay). 200 tag calls -> 147, 781 entries -> 575. Gone: AE2/ExtendedAE/AE2WTLib,
  Ars Nouveau/Additions/Delight, Alex's Caves/Mobs, Powah, Cognition, Fruits Delight, Lootr, Flux Networks, Simply Swords,
  Not Enough Shears, Create Diesel Generators, Accessories, Carry On entries. node --check clean; lint clean.
- Audit results kept for later (not changed): dead leftovers listed in the I-47 audit reply (IP configs,
  spawnbiomes_old.txt, 62 *_base templates, 5 old single-piece wells, village_worn processor, chests/watchtower table,
  4 structure_tiers.js lines for removed mods' chests).

## Pass I-49 (2026-12-01) - the Tinkerer's Ledger: skill tree rebuilt as seven trees; client 0.1.25 Dev
Kragnoth: rebuild from the ground up; separate trees; everyday base-building/QoL bonuses in their own easily-levelled
tree, the ultimate version of each in its ledger tree; ~50 skills per tree, each one mattering; XP from both milestones
(free full points) and activities (slower, grindable, not insignificant); existing kskills_perks perks only.
Backup of the old wheel: backups/kskills_tree_backup_2026-12-01.zip (kskills source + puffish/kskills_perks configs).
- NEW `worldgen/tools/gen_i49.py` (regen order: after gen_i45). Writes worldgen/kubejs_base/data/kskills/puffish_skills
  (7 categories), the Ledger advancements/functions (datapack reality_incursions) and craft-XP item tags (datapack kskills).
  gen_i40 is retired (it patched the deleted skill_tree category; its keystones now live in the convergence tree).
  - Trees (49 skills each: root + 4 branches x (10-node path + 2 side nodes); minor 1 pt, perk notable 2, capstone 4):
    homestead (Fields/Pit/Hall/Road: crop growth I-II, auto-replant, rancher, hearth, magnet I, stoker, careful hands,
    mining/ultimine, luck, fall damage, reach), frontier (Bulwark/Warpath/Deadeye/Pathfinder: shield wall, ironclad,
    last stand, cleave, executioner, hunter's mark, ricochet, long shot, dash, wall cling, double jump), workshop
    (Gearwork overclock I-III, Foundry auto-smelt + smithing, Field Works crop growth III, Excavation ultimine),
    arcana (Vis Craft vis discount, Warding arcane ward, Hexcraft hex, Surveyor prospector), blood (Altar, Offering soul
    siphon, Sigils, Sanguine bloodrush), spirits (Bargain treasure hunter, Pull magnet II, Shade, Tar), convergence
    (Gale/Marsh/Penitent/Brandt branches in their own words, each ending in the I-40 faction keystone: cost 5, pairwise
    exclusive, faction tag + Hallmarked unique; root grants tag convergence_seen).
  - Points to master: 62-68 per tree. Level caps 60 (convergence 40); curves homestead 20+0.8L (fast), frontier 30+1.2L,
    faction trees 40+1.5L, convergence 60+3L. Every tree starts with 1 point.
  - Activity XP: homestead = mining (hardness, ores, crops), smelting, fishing, eating, any crafting, breeding;
    frontier = kills, damage dealt/taken, travel; workshop/arcana/blood/spirits = crafting their mods' items (tags
    kskills:crafts/<tree>, entries required=false); + arcana enchanting, blood taking damage/healing, spirits villager
    trades; convergence = travel at half rate.
  - Milestones: 91 'Tinkerer's Ledger' advancements (own advancement tab, root granted on login): homestead 12, frontier
    12, workshop 14, arcana 12, blood 12, spirits 11, convergence 18 (entering the chapel, minehead, piglin hold, gates,
    stations, labs, foundry, holds, ...). Reward function reality_incursions:ledger/<tree>/<n> runs
    `puffish_skills points add @s kskills:<tree> <n>` (task 1, goal 2, challenge 3) - points outside the XP curve.
  - Quests: 23 rewards that added points to kskills:skill_tree now go to the matching tree by chapter (workshop: Coke and
    Steel, Gears and Steam, Sparks and Sails, Seed and Sprocket, Ender Engineering; homestead: Awakening, Hearth & Harvest,
    Crates and Conduits; frontier: Into the Depths, Marks of the Maker; blood: Blood and Ritual; spirits: Tar and Spirits).
  - Every icon, milestone item and structure checked against the server registry / datapack.
- DELETED: kubejs/data/kskills/puffish_skills/categories/skill_tree/ (5 files: the old wheel).
- Open: verify in game - trees load (Puffish logs), ledger tab shows, a milestone adds a point, quest point rewards land in
  the right tree, perks fire from the new nodes; balance after play (XP rates, costs).

## Pass I-50 (2026-12-01) - skill tree attribute fixes, welcome popup + Ledger explainer; client 0.1.26 Dev
Kragnoth: fix the I-49 nodes that reused known-bad attributes; lag spikes were his PC; new players get a welcome quest
popup explaining the Ledger (they already get the starter kit).
- gen_i49.py: no lodestone:magic_proficiency (multiplies with Lodestone on-hit magic damage) or
  apothic_attributes:cooldown_reduction (nothing in the pack reads it). Arcana: Proficient -> +5% XP gained, Gold Caps ->
  +2% vis discount, Thaumium -> +1 armor, Quicksilver Wits -> +2% move speed, Thrifty Focus -> +10% XP gained (with its 5%
  vis discount), Alembic -> +10% healing received. Blood: Alchemist -> +10% natural regeneration.
- Quests (lang en_us): Awaken (first quest) is now a 3-page welcome: starter kit, the seven trees, how points are earned
  (tree XP, Ledger milestones 1/2/3, quests; points stay in their tree). Wake the Wheel text updated for the new trees.
- kubejs/server_scripts/starter_kit/starter_kit.js: second loggedIn handler, once per player (persistentData
  welcome_book_shown), 60 ticks after login runs `execute as <player> run ftbquests open_book 09B0A9A33A74B374`
  (FTB Quests 2101.1.39: open_book takes a quest id and opens for the source player).
- Lag-spike open item closed (Kragnoth's PC).
- Open: verify in game - the book pops open on a new player's first login (not again after), on the Awaken quest;
  {@pagebreak} pages render.

## Pass I-51 (2026-12-01) - quests: Thin Places + Salt and Vis chapters; client 0.1.27 Dev
Kragnoth: roadmap stage 1 - quests for the new content (Incursion endgame decided: an incursion event, later stage).
- NEW `worldgen/tools/gen_i51.py` (regen order: after gen_i49; re-runnable, fixed crc ids). Writes the two chapter files
  straight into pack/overrides/config/ftbquests/quests (like ce_chapter_i17.py) and their en_us lang lines.
  - **Thin Places** (Foundations, order 6, chapters/154173e8dbaeb695.snbt, 18 quests; root after The Lay of the Land):
    scholar's house -> minehead / survey camp (#scouting_sites) -> chapel; Gate One (#research_gates) -> the four
    researchers' sites (Gale proving grounds, Marsh sculk site, the Penitent Nether station [+Through the Gate], Brandt
    sunken lab; 1 Convergence point each); Nether foundry + piglin hold (after Through the Gate); End station (after
    The End); 'The Convergence' (all four researchers) explains the exclusive keystones; then four optional choice
    quests, each completed by taking that keystone, ending on the side's "who is blamed" line (lore drafts).
  - **Salt and Vis** (Arcana, order 2, chapters/356929791b93cb3d.snbt, 20 quests; root after Iron Resolve): salis mundus,
    thaumonomicon, arcane workbench, wand, goggles, crucible, gold caps, thaumium, jars, smelter, alembic, infusion,
    thaumium caps, golemancy, void metal, primordial pearl; optional amber, quicksilver, greatwood, silverwood. Arcana
    points: book 1, thaumium 1, infusion 1, pearl 2. Recipe facts from datapack_workbench (dust triggers, crucible).
  - Datapack: hidden advancements reality_incursions:faction/{guild,thaumic,blood,spirits} (tick + player Tags contain
    faction_<side>, the tag Puffish's keystone reward adds); structure tags reality_incursions:fortified_holds,
    scouting_sites, research_gates.
- gen_i49: the Convergence 'A Fortified Hold' milestone now uses #reality_incursions:fortified_holds (any variant).
- Checked: every item/icon in the server registry, every structure/tag/advancement in the built datapack, every
  dependency id exists, no duplicate quest/task ids, lang entries present.
- Open: verify in game - both chapters show in their groups, structure tasks tick on entry, a keystone completes its
  choice quest (and a respec leaves it complete - the advancement stays), {@pagebreak} pages.

## Pass I-52 (2026-12-01) - Relearning the Old Ways: Thaumaturgy + ponders; kskills_perks 1.7.0; client 0.1.28 Dev
Kragnoth: separate standalone "Relearning the Old Ways" chains for NeoVitae and Thaumaturge (Thaumaturge first), from
square one through each stage of progression; where a stage needs visuals, the quest says to ponder an item and the
ponder is registered on that item (hold [W] in JEI/inventory, like Create's); ponder code in kskills_perks; keep Salt and
Vis alongside.
- kskills_perks 1.7.0 (kskills-perks 5eec911): client/ponder - a Ponder plugin (Create 6's bundled Ponder library,
  compile-only, optional dep; only registers when ponder + thaumaturge are loaded) with 5 Thaumaturge scenes:
  Salis Mundus (on salis_mundus, thaumonomicon, arcane_workbench: bookshelf/crafting table/cauldron transmutations),
  Research Table (research_table, scribing_tools, table_wood), Crucible, Infusion Altar (infusion_matrix,
  pedestal_arcane, stone_arcane; layout from the infusion_altar blueprint), Essentia Smelter (smelter_basic, alembic).
  Schematics from tools/gen_ponder_schematics.py; scene text in its en_us.json (Ponder reads it through I18n).
  Jar in pack/overrides/mods; **DELETED** kskills_perks-1.6.2.jar.
- NEW `worldgen/tools/gen_i52.py` (after gen_i51): chapter **Relearning the Old Ways: Thaumaturgy** (Arcana, order 2,
  chapters/2c9223145e2a67e0.snbt, 29 quests, no outside dependencies): crystals -> strange dreams -> salis mundus ->
  Thaumonomicon -> First Steps (arcane workbench) -> thaumometer -> scanning; scribing tools + two tables -> research
  table -> research notes; crucible (alchemy) -> nitor, a word on flux (ties to the Thaumic Taint vision), brass,
  thaumium, alumentum; wand (auromancy) -> drawing vis, first focus; goggles (artifice); essentia smelter -> jars,
  alembics; runic matrix (infusion) -> thaumium caps; clockwork mind (golemancy); capstone (2 Arcana points) pointing
  on to Salt and Vis. Five quests carry a pink ponder nudge (salis, workbench, research table x2, crucible, smelter,
  infusion). Facts from the Thaumaturge 1.1.1 jar (research entries, recipes, lang, progression events).
- gen_i51: Salt and Vis moved to Arcana order 3 (after the new chain).
- Open: verify in game - ponders appear on those items ([W] in JEI) and play (block states, BER-rendered blocks like
  the research table/crucible may need tweaks), scene text shows (not raw keys); the chain's checkmark steps read right.
  NeoVitae's Relearning chain next.

## Pass I-53 (2026-12-01) - Relearning the Old Ways: Vitaemancy (NeoVitae basics); client 0.1.29 Dev
Kragnoth: NeoVitae basics, filling in the super-grindy parts with useful rewards from the previous quests so it progresses
smoothly. (He playtests the Thaumaturge chain before any trim.)
- NEW `worldgen/tools/gen_i53.py` (after gen_i52): chapter **Relearning the Old Ways: Vitaemancy** (Arcana, order 3,
  chapters/0752362eb87147e8.snbt, 28 quests, standalone): Scriptura Vitae, Ara Vitae, Novicius orb, the off-hand orb
  kill trick, Tabula Rasa, Tabula Vitae, daggers, arcane scribe tool, divination, Incense Altar, Tier One (8 runes),
  Discipulus orb, Tabula Robur, runes of self-sacrifice / sacrifice (optional), blood-stained glass, Tier Two (proved by
  a Tabula Animata), the four inscription tools, ritual diviner, ritual stones + master stone, weak activation crystal,
  first ritual (NeoVitae advancement), Hellfire Forge -> Spiritus -> Petty gem -> Sentient Sword, capstone Veneficus Orb
  (2 Blood points) pointing on to Blood and Ritual.
  - Grind smoothing: each reward pays down the next wall. 72 Tabula Ampoules (500 EV each when crushed beside the altar,
    unaffected by runes) = 36,000 EV of the ~125,000 EV the chain costs; 192 deepslate (most of the ~200 the slates and
    24 runes eat); regeneration potions + golden carrots before the orb bleeds you; 12 wood brick paths (first incense
    ring); redstone block (Discipulus), gold (runes, Veneficus block), glowstone, soul sand route, ghast tear + magma
    cream + lapis block (three of the four inscription tools), obsidian + 4 Tabula Robur (ritual stones), diamonds
    (diviner, lava crystal), iron/string (daggers), lapis/gold (petty gem), an iron sword (sentient sword).
  - No ponders: the Scriptura Vitae already projects every altar tier and ritual in-world (Visualize); quests nudge to it.
- gen_i51: build_chapter learns item rewards (give(), potion()); Salt and Vis moves to Arcana order 4.
- Facts from the NeoVitae 1.1.53 jar (recipes, modonomicon guide, advancements).
- Open: verify in game - reward potions are regeneration, ampoules crush into the altar, the first-ritual advancement
  ticks; balance after a playthrough (ampoule count, deepslate).

## Pass I-54 (2026-12-01) - fixes from Kragnoth's first 0.1.29 run: skill trees load, quest % format; client 0.1.30 Dev
His log: Pufferfish's Skills refused the whole kskills pack (so no trees showed): `neovitae:alchemy_array` and
`tarbound:essence_of_the_void` are blocks/fluids with no item, and `amt * 5e-05` (Python wrote 0.0001 * 0.5 in exponent
form; Puffish reads `5e` as a variable). Quest text with a bare `%` showed format errors.
- gen_i49: Alchemist icon -> neovitae:arcane_scribe_tool; Brandt's Pull icon and the 'Essence of the Void' Ledger
  milestone -> tarbound:essence_of_the_void_bucket; every rate goes through num() (plain decimals, never 5e-05).
- gen_i51 esc(): a lone % in quest lang becomes %% (gen_i52/gen_i53 use it); fixed the two NeoVitae rune lines and the
  hand-written Diamond Briar line (Seed and Sprocket) in lang.
- build.py check, new checks: (1) lone % in the FTB Quests lang, (2) exponent notation in Puffish expressions, (3) every
  item id in the skill trees, our advancements and the quest chapters exists - against the instance reference zip, and
  with `GI_MODS_DIR=<mods folder>` also against current jars (strict; without it unknowns are warnings, since the
  reference predates e.g. the newer Creative Engineering). Also checked by hand: all 72 attribute ids in the trees exist
  in the jars, all 26 perk ids exist in kskills_perks, overclock level 4 is configured.
- Open: verify in game - the seven trees show (puffish log has no 'could not be loaded'), quest text with % reads right.

## Pass I-55 (2026-12-01) - quest ids FTB can parse ("Unnamed" chapter); client 0.1.31 Dev
Kragnoth's 0.1.30 run: the skill trees load now (puffish: "Data pack kskills loaded successfully"), but Thin Places shows
as "Unnamed". Cause: FTB Quests 2101 reads ids with Long.parseLong(hex, 16), so a 16-hex id whose first digit is 8-F
overflows; FTB's own editor never makes those, but the crc-based hexid() in gen_i51 / ce_chapter_i17 did (177 refs in
Thin Places, Salt and Vis, both Relearning chapters and Coke and Steel).
- hexid() now clears the top bit (ids that were already 0-7 are unchanged); the 177 existing refs were remapped the same
  way in the chapter files and lang (no collisions). Thin Places' file renamed: **DELETED**
  chapters/954173e8dbaeb695.snbt, new chapters/154173e8dbaeb695.snbt (same content, new id).
- build.py check: fails on any quest id with the top bit set.
- Quest progress on the remapped quests resets in existing test worlds (dev only).
- Noted, not fixed: NeoForge logs "kskills_perks-common.toml is not correct. Correcting" - every key/section and value
  in the pack file matches the 1.7.0 spec (types, ranges, lists checked); valid values survive the correction.

## Pass I-56 (2026-12-01) - worldgen deadlock: placed villagers carry their trades; client 0.1.32 Dev
Kragnoth's 0.1.30 game hard-locked (ModernFix watchdog: one tick 40 s, 80 s, 120 s ...). Thread dump: Worker-Main-4 was
placing one of our structure templates; saving its villager into the ProtoChunk called getOffers -> updateTrades ->
TreasureMapForEmeralds -> findNearestMapStructure -> ServerChunkCache.getChunk(...).join(), while the Server thread sat
in managedBlock waiting on that worker. Every villager in our templates (188, in 132 templates: miners, keepers,
researchers, villagers of the hamlets, holds, lighthouse, chapel ...) had no "Offers" tag, so worldgen rolled the trades;
cartographers (26) carry explorer-map trades (and Supplementaries' adventurer maps), which search for structures.
- NEW `worldgen/tools/gen_i56.py`, LAST in the regen order: every villager in every template under worldgen/datapack
  gets an explicit Offers list - two plain level-1 trades for its profession, no maps (none/nitwit: empty). Higher
  levels still roll their trades at run time, on the server thread, where a structure search is safe.
- build.py check: a villager without Offers in one of our templates is an error.
- Not ours: other mods' structures that place cartographers with no trades can hit the same vanilla bug.
- Open: verify in game - exploring new chunks no longer locks; a placed cartographer trades paper and maps.

## Pass I-57 (2026-12-01) - durability/anvil skills get a real second reward; literal & escaped; client 0.1.33 Dev
Kragnoth: the pack runs a zero-durability mod, so every skill that gives durability or anvil repair cost must also give
an equally good second reward; escape literal & in quest text (FTB's escape \& - his choice after the bytecode showed
FTB Library 2101.1.40's TextComponentParser only honours a backslash before &).
- gen_i49: Careful Hands +10% mining speed; Ironclad +2 armor; Tidy Bench +5% XP gained; Patch & Mend +0.25 luck; Shop
  Discipline +5% block break speed; Smith's Eye +1 armor; Scribe's Desk +0.25 luck; Wax Seal +5% XP gained. (Master of
  the House and Master Smith already had two other rewards.)
- gen_i51 esc(): a literal & (not followed by a format code 0-9 a-f k-o r or #) becomes \& in the lang; fixed "Cog &
  Cultivar" on the welcome quest. build.py check fails on an unescaped literal & in the FTB Quests lang.

## Pass I-58 (2026-12-01) - mining skills you can feel; client 0.1.34 Dev
Kragnoth: mining-speed skills "don't really add up". From the jars: Puffish pickaxe/axe/shovel_speed only apply to vanilla
PickaxeItem/AxeItem/ShovelItem on their correct blocks (not paxels, hammers, modded tools); player.mining_efficiency is a
flat +1 for the correct tool only; block_break_speed (vanilla) and Apothic mining_speed (BreakSpeed event, base 1)
multiply any tool. Break time is a whole number of ticks, so +5-10% steps rarely changed anything. He: drop the Puffish
tool-type nodes for real effects, and use bigger steps - "I'd like to feel it every time I take a skill point".
- gen_i49: mining nodes now use only Apothic mining_speed / block_break_speed in +15-35% steps.
  Homestead Pit: Sharp Pick, Pick Work, Steady Swing +20% mining speed; Spadework, Know Your Rock +20% break speed;
  Hard Rock +25%; Careful Hands +20%; Timber (side) +16 Ultimine blocks + 15% break speed; Pitman +35% (+8 Ultimine).
  Workshop: Steady Hands, Gearing, Tolerances, Shop Discipline, Clockwork Mind +15% break speed; Plough +20% break speed;
  Drill Bit, Bore, Shaft Sinker, Pneumatics +20% mining speed; Strip Mine +35% (+32 Ultimine).
  Arcana: Ore Sense +20%, Marsh's Eye +25% mining speed.
  Spirits: Puffish fortune is fortune LEVELS (a fraction = chance of +1): Dealer 0.05 -> 0.5, Brandt's Bargain 0.1 -> 1.
- Stacking: Homestead's Pit alone x2.4 mining speed x1.55 break speed (about x3.7); every tree maxed about x9.4, which is
  near instant-mining stone with an iron pickaxe - fine as endgame across three trees, tune down if it's too much.

## Pass I-59 (2026-12-01) - our chest loot responds to Luck; client 0.1.35 Dev
Kragnoth: add quality values to our own chest tables (Luck only moves entries that set "quality": weight + quality*luck;
a chest rolls with the opener's Luck; none of ours had any).
- NEW `worldgen/tools/gen_i59.py`, LAST in the regen order: every chest table in dying_world / reality_incursions
  (generator output, kubejs_base and Kragnoth's user_overrides - quality only added there) gets, per pool of 2+ entries:
  rarity (heaviest weight / own weight) <2 -> 0, <4 -> +1, <8 -> +2, >=8 -> +3; junk (rotten flesh, bones, string,
  sticks, dirt, gravel, paper, coal, ...) and empty entries -> -1; existing qualities untouched.
  114 tables, 105 changed, 1446 entries.
- Not touched: notes/archaeology/entity tables, other mods' chests (NeoVitae's dungeons already use quality).

## Pass I-60 (2026-12-01) - playtest checklist; Votive Skull text; Hallmarked LuckFactor 0.3; client 0.1.36 Dev
- Roadmap stage 2: every open "verify in game" item (I-2 to I-59, still relevant after the Hollow removal) is a row in
  the 'Incursions Playtest Checklist' Sheet: Result dropdown (Not tested/Pass/Fail/Partly), priority P1-P3, area, pass,
  what to check, how to test (commands), notes. 33 rows; P1 = stability, trees, quest book, piglin hold.
- Tar and Spirits: Votive Skull quest says any one mob head + a candle (the recipe takes one; it read as all six).
- config/hallmarked-common.toml LuckFactor 0.15 -> 0.3 (each grade's weight x (1 + luck * 0.3 * luck_scaling)).

## Pass I-61 (2026-12-01) - Nether foundry grounded, kiln caged, hold battlements; client 0.1.37 Dev
Kragnoth (0.1.36 playtest): foundry spawns floating, fix it like the piglin hold; a free-range blaze spawner at the
foundry (intentional: 9-18's Blaze Kiln) -> contain it; a piglin hold generated beside the foundry; hold battlement walls
don't connect to the slab under them -> full block under each wall.
- NEW `worldgen/tools/gen_i61.py` (regen order: after gen_i56, before gen_i59). Every dying_world:foundry/* template
  raised 28: each support column continues 28 blocks down with its own base block (rest = structure void); start height
  y 36-60 -> 8-30, so column feet are at or below the lava sea; decks y 48-70 (was 48-72). Kiln: iron-bar cage round
  the 5x5 plinth (3 high, connections set), air inside, nether-brick lid; spawner kept.
- gen_i45: battlement walls (68) stand on polished blackstone bricks instead of the slab walk; set piglin_holds gets
  exclusion_zone dying_world:nether_foundries, 10 chunks (separate structures, they could overlap before).
- Open: verify in game - `/place structure dying_world:nether_foundry` (columns reach netherrack/lava, kiln cage holds
  blazes, staff stay put), hold battlements connect, a hold no longer generates beside a foundry (new chunks only).


## Pass I-62 (2026-12-02) - instance dump merged: Create-side progression for Thaumaturge / Neo Vitae / Tarbound, shared XP fluid; client 0.1.38 Dev
Kragnoth sent an instance export (his private script work + a fresh extract_datapack_ref.py run). Modlist identical; config
and kubejs/data identical to the repo. Taken:
- NEW kubejs/server_scripts/progression/60_thaumaturge_create.js (Thaumaturge plates only from Create's press - thaumium
  and void metal pressing added; Complex Mechanism takes a precision mechanism instead of the piston; iron/copper/gold/
  lead/silver/tin clusters crush to 2 Create crushed raw ore), 61_neovitae_create.js (Sanguine Casing: brass plates for
  iron ingots; Hellfire Forge: precision mechanisms for iron ingots), 62_tarbound_create.js (heated compacting 4 weakened
  souls -> 1000 mB tar), unification/xp_fluids.js (CEI experience in #c:experience; EnderIO XP Juice <-> CEI 250:10 in
  a mixer).
- FIXED on the way in: the copied Complex Mechanism pattern ['M','TQT','M'] -> [' M ','TQT',' M '] and the Hellfire
  Forge top row 'ii' -> 'i i' (rows must be the same width; the originals are 3 wide).
- startup gh_progression_config.js: his three switches (sharedXpFluids, neoVitaeCasingNeedsBrass,
  neoVitaeForgeNeedsPrecision) + the four the new scripts read but the config lacked (thaumPlatesNeedPress,
  thaumComplexNeedsPrecision, thaumClustersCrushable, tarCompactedFromSouls), all true (his choice).
- neovitae-server.toml [liquified_experience]: preferred_fluid = create_enchantment_industry:experience, mb_per_point 1
  (his choice); also written to defaultconfigs/ (it is a SERVER config, seeded per world from there).
- Not taken: the export lacks config/wastelandvision/.installed_examples (dotfile); kept, it stops Wasteland Vision
  reinstalling the deleted occult_foundry vision.
- worldgen/reference/datapack_workbench.zip replaced with his 2026-12-02 run (not in git; same mods).
- Open: verify in game - JEI shows the new recipes (press: thaumium/void plates; arcane workbench complex mechanism;
  crushing clusters; compacting tar; mixer XP conversions; casing/forge), Neo Vitae's experience array fills a CEI tank.

## Pass I-63 (2026-12-02) - scraper output committed as a working folder
Kragnoth: unzip the workbench data into a working folder in git (sections approved one by one).
- NEW worldgen/reference/workbench/ from his 2026-12-02 extract_datapack_ref.py run: extracted_by_origin/<jar>/ with all
  data/ (recipes, structure nbt, tags, loot, advancements, worldgen, modifiers, data maps, overlays), assets en_us lang,
  block models and blockstates; plus _jars.json and _SUMMARY.md. 76,491 files, 84 MB.
- Left out (rebuildable or duplicates of pack/): _index.json, _llm_manifest.jsonl, config_snapshot/, kubejs_snapshot/,
  non-English lang. The full zip stays local at worldgen/reference/datapack_workbench.zip (build.py still reads it).
- CLAUDE.md notes the folder. To refresh after mod changes: rerun the scraper, replace the folder with the same filter.

## Pass I-64 (2026-12-02) - cleanup: dead files out, changelog caught up, version 0.2.0 Alpha
Kragnoth picked cleanup items 1-4, 6, 7 (logo and CurseForge page later).
- DELETED pack/overrides/config: immersiveengineering-client/-server/-startup.toml, immersivepetroleum-client/-server.toml
  (IE/IP not installed; only createpropulsion lists IE as an optional dep), serilum/biomespawnpoint/spawnbiomes_old.txt.
- structure_tiers.js tier A: abandoned_cabins:chests/abandonedcabinloot/freshcabinloot and watchtower_building:chests/
  towerloot/fresh_towerloot out (mods not installed; every other table id checked against the workbench + our data);
  the matching comment in dying_world_loot_bridge.js too.
- user_overrides/removed.txt += 74 generated files nothing references (checked against every template_pool and
  Lithostitched "location", kubejs scripts and functions; loot table also against structure NBTs): 62 dying_world
  *_base house templates (desert/plains/savanna/snowy/taiga), 5 single-piece wells (dying_world:wells/arid, cold,
  temperate, washhouse, wild - the wells use the _top/_shaft pieces), 5 gearwrights *_burnt mills, processor_list
  dying_world:village_worn, loot_table dying_world:chests/watchtower. kubejs/data 2774 -> 2700 files.
- pack/manifest.json version 1.0.7 Alpha (Hollow leftover) -> 0.2.0 Alpha; Dev builds from here are 0.2.x Dev.
- CHANGELOG.md: player-facing "0.2.0 Alpha (unreleased)" section for I-19 to I-64; the stale Incision line (Hollow summons
  / foundry haunting) fixed.


## Pass I-65 (2026-12-02) - cross-mod freebies: crops to fuel, tin and silver get jobs (+ dead-end crushed ore fixed); client 0.2.1 Dev
Kragnoth picked suggestions #9 and #11 (additive, can't hurt). All ids checked against worldgen/reference/workbench.
- NEW kubejs/server_scripts/unification/crop_fuels.js (switch cropFuels): CE fermenter 4 carrots / 4 #c:crops/rice ->
  250 mB ethanol, 8 melon slices -> 250 mB wine; compacting 4 cultivar:seed_meal -> 250 mB CE plant oil; mixing 250 mB
  plant oil + bone meal -> neovitae:plant_oil; mixing dirt + 2 cultivar:compost + 2 FD straw -> FD organic compost.
  Deliberately NOT done: cultivar:sulfur_dust into #c:dusts/sulfur (Cultivar mills 1 gunpowder -> 2 sulfur dust, CE mixes
  sulfur -> 3 gunpowder: tagging it would multiply gunpowder).
- NEW kubejs/server_scripts/unification/tin_silver.js. FIX (always on): create:crushed_raw_tin/silver had no smelting or
  washing recipe in this pack (Create's compat recipes need Thermal/Mekanism/IC2/Galosphere...) and Thaumaturge's
  cluster_tin/silver had no smelting recipe - now crushed -> 1 C&C ingot (smelt/blast), washing -> 9 nuggets; cluster ->
  2 ingots. USES (switch tinSilverUses): rose quartz + tin nugget + iron sheet -> 2 electron tubes; superheated compacting
  with a tin ingot -> 4 New Age blank circuits; andesite alloy + silver nuggets -> 4 New Age electrical connectors.
- 60_thaumaturge_create.js: lead dropped from the cluster crushing list (no lead ingot in the pack; it made a dead end).
- gh_progression_config.js: cropFuels, tinSilverUses (true).
- Open: verify in JEI (CE fermenter carrots/rice/melon; compacting seed meal; washing crushed tin/silver; the three
  tin/silver crafts).

## Pass I-66 (2026-12-02) - Blight Residue: one Blightworks farm, three sides; client 0.2.2 Dev
Kragnoth picked suggestion #10 with my recommendation: a new item, blighted mobs only, low Spiritus yield, heads as a bonus.
- Hooks checked in the jars: Grinder Head kills use damage type blightworks:grinder; Grave Loam mobs carry the
  blightworks:blighted mob effect; NeoForge 21.1.262 has neoforge:add_table; Neo Vitae will lives in the
  neovitae:spiritus_amount component (double).
- NEW item gearwrights:blight_residue (startup_scripts/registry.js; texture kubejs/assets/gearwrights/textures/item/
  blight_residue.png = the pack's concrete_pile shape recoloured ash/sickly green with violet specks - placeholder until an
  Excalibur pass; tooltip line in client_scripts/incursion_alloys_tooltips.js).
- kubejs_base: gearwrights:tags/damage_type/blight_grinder (blightworks:grinder, required false),
  gearwrights:loot_modifiers/blight_residue (neoforge:add_table, conditions: damage tag + blighted effect),
  gearwrights:loot_table/blight/residue (60% 1 residue; 4% head: zombie/husk -> zombie head, skeleton/stray/bogged ->
  skeleton skull, creeper -> creeper head). NEW worldgen/tools/gen_i66.py appends the modifier to the generated
  neoforge global_loot_modifiers.json (generators own that list).
- NEW server_scripts/unification/blight_residue.js (switch blightResidue): haunting residue -> 75% tarbound:weakened_soul;
  Neo Vitae Alchemy Table 6 residue, 500 LP, orb tier 2 -> Spiritus Essence (5 will); EnderIO SAG Mill -> 2 bone meal,
  4% zombie head, 4% skeleton skull.
- Open: verify in game - a Grave Loam mob ground up drops residue into the Grinder Head (and an ordinary or hand-killed
  mob doesn't); the three recipes show in JEI; the Spiritus Essence carries its 5 will (gauge/gem fill).


## Pass I-67 (2026-12-02) - coke feeds vis, industry makes flux, sanguine steel; client 0.2.3 Dev
Kragnoth picked suggestions #5, #6, #7.
- Why CE items had no aspects: Thaumaturge's aspect index (config/thaumaturge/aspect_index.json, a cache keyed by a
  fingerprint and per-namespace recipe hashes; rebuilds itself when they change) derives aspects only from crafting,
  cooking, smithing, crucible and infusion recipes - coking, the blast furnace and Create machines aren't read, so coke,
  slag, steels, creosote and everything crafted from them had none.
- #5 cokeVis: NEW worldgen/kubejs_base/data/thaumaturge/data_maps/item/base_aspects.json (replace false, merges with the
  mod's): coal coke ignis/potentia 15, slag, carbon-packed iron, blister/cast/plain steel, sulfur, niter, paraffin wax,
  rubber sheet, creosote/plant oil/ethanol/crude/kerosene/gasoline/diesel buckets, plus gearwrights:blight_residue and
  sanguine_steel_ingot. Crucible: coal coke catalyst -> 2 Alumentum (same aspects as the coal recipe).
- #6 fluxWaste: crushing thaumic clusters adds 10% thaumaturge:tainted_goo (60_thaumaturge_create.js); chromatic compound
  mixing also yields 100 mB thaumaturge:flux_goo (50_incursion_alloys.js); mixing Tainted Goo -> 250 mB Flux Goo.
- #7 sanguineSteel: NEW item gearwrights:sanguine_steel_ingot (tags c:ingots, c:ingots/sanguine_steel; texture = the
  pack's Neo Vitae hellforged ingot recoloured blued steel with a red quench, placeholder until an Excalibur pass; tooltip).
  Create filling #c:ingots/steel + 250 mB neovitae:essentia_vitae, or Ara Vitae tier 1 500 LP. Hellfire Forge: the iron
  block becomes one sanguine steel ingot (61_neovitae_create.js).
- NEW server_scripts/progression/63_industry_crossovers.js; switches cokeVis, fluxWaste, sanguineSteel (true).
- Open: verify in game - coke/steel/slag show aspects with a thaumometer and dissolve in the crucible (if not, delete
  config/thaumaturge/aspect_index.json once to force a rebuild); goo/flux recipes in JEI; spout fills steel with
  Essentia Vitae; Hellfire Forge recipe shows the ingot.

## Pass I-68 (2026-12-02) - Create machines release Thaumaturge flux (kskills_perks 1.8.0); client 0.2.4 Dev
Kragnoth: Create machines processing thaumic material should dump flux like Thaumaturge's machines (option 3: a hook in
kskills_perks - Create 6 on 1.21.1 won't change again).
- kskills_perks 1.8.0 (kskills-perks cba0d25): [create_flux] enabled + recipes ("recipe_id=flux", trailing * = prefix).
  Mixins (own non-required config kskills_perks.create.mixins.json + plugin that applies them only if Create is loaded):
  SmartBlockEntityTicker.tick HEAD/RETURN = which Create machine is ticking (level, pos; nested-safe ThreadLocal);
  ProcessingRecipe.rollResults(List, RandomSource) = one craft for every processing machine (RecipeApplier covers press
  on belt/depot/ground, fans, deployer); BasinRecipe.apply(basin, recipe) counts basins once on success (their simulated
  pass rolls too, so rolls inside apply are ignored). Recipe id by identity lookup in the server RecipeManager (rebuilt
  after /reload). Flux via reflection AuraHelper.addFlux(Level, BlockPos, float). Hand application (no machine) counts
  nothing. Create 6.0.10 jar is compileOnly in kskills-perks/libs (gitignored).
- Pack: kskills_perks-1.8.0.jar in pack/overrides/mods (1.7.0 jar DELETED). kskills_perks-common.toml [create_flux]:
  cluster crushing 0.5, thaumium plate pressing 1.0, void plate 2.0, chromatic compound 2.0, shadow steel 1.0, refined
  radiance 1.0 per craft. The chromatic compound's 100 mB Flux Goo byproduct (I-67) is gone - replaced by the machine
  flux; cluster crushing keeps its 10% Tainted Goo.
- Open: verify in game - flux rises in the chunk (thaumometer / Jade) while a crushing wheel grinds clusters or a basin
  mixes chromatic compound; nothing happens for unlisted recipes; game loads fine (mixins apply, no errors in log).

## Pass I-69 (2026-12-02) - Thaumaturge biomes fitted to the lore; client 0.2.5 Dev
Kragnoth: no Tainted Lands (year 0 is before the Incursion: taint should only come from flux the world or the player
makes); keep Magical Forest + caves but rarer; leave the Outer Lands (Eldritch) alone. Eerie has no placement in the jar.
- config/thaumaturge-common.toml generateTaintedLands = false (its region + biome injector are conditioned on it; taint
  from flux goo, tainted nodes and seeds still works).
- NEW worldgen/kubejs_base/data/thaumaturge/lithostitched/region/magical_forest.json: the mod's region with weight 60 -> 30
  (other Lithostitched regions in the pack are 100; caves share the region).
- New chunks only.

## Pass I-70 (2026-12-02) - Thaumaturge structures: obelisks off, mounds ours; client 0.2.6 Dev
Kragnoth: drop the free-standing Eldritch Obelisks (the minehead's thaumic dig-site find already has one, I-42); pull
the mounds into reality_incursions. Audit of the Incursions-era mods: Tarbound's 4 structures and Cultivar's conservatory
were already emptied (ours replace them); Creative Engineering, Blightworks, Neo Vitae place none in the overworld.
- NEW worldgen/tools/gen_i70.py: thaumaturge:eldritch_obelisks + thaumaturge:mounds sets emptied;
  reality_incursions:mound = type thaumaturge:mound (code-built barrow: 2 spawners, Thaumaturge loot crates/urns, a chest,
  a Lesser Cultist Portal), biome tag reality_incursions:has_structure/mound (the mod's list minus Eerie), set
  reality_incursions:mounds spacing 36 / separation 12 (mod: 20/10).
- Loot stays Thaumaturge's own (crates/urns pick their tables in code), outside our Luck quality and tiering.
- Open: verify in game - /locate structure reality_incursions:mound finds one and it builds whole; /locate
  thaumaturge:eldritch_obelisk and thaumaturge:mound find nothing in new chunks. Cultist portals: tie into roadmap item 4.

## Pass I-71 (2026-12-02) - Thaumaturge crates and urns roll our tables, join the tiers, feel Luck; client 0.2.7 Dev
Kragnoth: pull the mound crates/urns into our namespace with our loot modifiers, pools unchanged; both Luck quality and
the LootJS tier lists.
- NEW worldgen/reference/thaumaturge_loot/ (committed): Thaumaturge 1.1.1's six block tables loot_<crate|urn>_<common|
  uncommon|rare> (the workbench skips block loot as noise). NEW worldgen/tools/gen_i71.py: their item pools copied
  unchanged to reality_incursions:chests/thaumaturge/<crate|urn>_<tier> (rolls 1; gen_i59 gives them quality, 214
  entries); thaumaturge:blocks/loot_* overridden = the same silk-touch pool + the item pool's rolls/condition rolling our
  table (same distribution). Applies wherever Thaumaturge places them (our mounds, its labyrinth / Outer Lands).
- Found: block breaks never carry luck (vanilla Block.getDrops sets no luck), so quality can't act on crate/urn loot, and
  LootJS modifiers only fire on top-level tables. So in lootjs/structure_tiers.js (Tier A/B pools moved into shared
  functions tierARemnants/tierBLandmarks, unchanged): per block table, a tier pool (common -> Tier A remnants,
  uncommon/rare -> Tier B landmarks) and Luck bonus rolls of the crate's own table (one at Luck >= 1, one more at >= 3,
  read from the breaking player). All three pools skip silk touch (a silk-touched crate drops itself and could be
  re-placed and broken again).
- Open: verify in game - breaking a mound crate/urn drops Thaumaturge loot + a tier pool; with Luck >= 1 more; silk touch
  gives only the block; no LootJS errors in the log (matchCustomCondition / matchPlayerCustom).


## Pass I-72 (2026-12-02) - Thaumaturge and Variants & Ventures zombies wear the pack's zombies; client 0.2.8 Dev
Kragnoth: Thaumaturge's zombie mobs should look like our zombies (HollowDead) with the most organic exposed brain /
taint, curated subsets; Variants & Ventures zombies too where valid.
- NEW worldgen/tools/textures/thaumic_zombies.py <HollowDead.zip> <out.zip> (reuses marauders.py: uv_map, noise,
  corrupt). Thaumaturge draws its zombie-types with the vanilla zombie/husk/drowned model layers, which HollowDead's CEM
  makes 128x128, so HollowDead skins fit as they are. Curated by farthest-point colour sampling from HollowDead's curated
  1-40: brainy_zombie 12, brainy_husk 6, brainy_drowned 6; czombie (Inhabited Zombie) 6 from 41-200. Each: an irregular
  torn wound over the crown (raw rim, bruised ring), a brain with meandering sulci (noise-contour folds, wet glints;
  dried for husks, pale/waterlogged for drowned) spilling down the back/sides (front at most 1 row), a lumpy bulge
  through the hat and hood layers, violet taint veins from the wound, marauders.corrupt('thaumic') (taint blotches,
  glowing violet eyes). Inhabited: split crown of eldritch chitin with a glowing eye, black void veins. Variant 1 =
  base texture, rest ETF random skins in assets/thaumaturge/optifine/random/entity/; emissives (_e) merge the source's.
- Variants & Ventures: own 64x64 model layers, so Gelid/Thicket get 6 of our zombies each, cropped to the vanilla 64x64
  region and tinted cold / mossy; V&V's frost/vine overlays stay. Murk/Verdant (skeletons) untouched (no skeleton style).
- NEW pack/overrides/resourcepacks/Gearwrights_Thaumic_Zombies.zip (42 skins), options.txt resourcePacks: added last
  (highest; it only touches thaumaturge: and variantsandventures: textures). Marauders_Thaumaturge.zip stays below it.
- Open: verify in game (ETF/EMF): brainy zombies/husks/drowned and inhabited zombies show our skins with brains, UVs
  right on the 128 models; Gelid/Thicket look right with their overlays; baby brainy zombies.

## Pass I-73 (2026-12-02) - hidden zombies (Ashen, Chilled) and the Mountebank fixed; client 0.2.9 Dev
Kragnoth: any other zombie variants without a proper texture/model? Do both; also the Mountebank (Hallmarked) needs a
proper Human Era render in Easy Villagers blocks.
- Audit (lang names + every mod/jar-in-jar renderer using vanilla zombie layers or extending the zombie renderers):
  covered already - vanilla, Neo Vitae servants (vanilla renderer + textures -> HollowDead), Thaumaturge (I-72, giant
  reuses brainy_zombie), V&V Gelid/Thicket (I-72); Easy Villagers blocks draw vanilla zombies. Found: Regions
  Unexplored Ashen (extends vanilla ZombieRenderer -> HollowDead's 128 model over its 64x64 skin + eyes layer: broken
  UVs; spawns in Ashen Woodland, enabled) and Windswept Chilled (own layer; correct but off-style).
- worldgen/tools/textures/thaumic_zombies.py now takes <HollowDead.zip> <HumanEra.zip> <hallmarked.jar>
  <regions_unexplored.jar> <out.zip>: Ashen 6 (our zombies charred ash-grey with glowing cinder cracks, _e emissive;
  ashen_eyes re-laid onto the 128 canvas), Chilled 6 (cropped to 64x64, frost tint), Mountebank = Human Era's
  non_wandering_trader traveller2 coat recoloured (blue coat -> crimson, hat rows -> charcoal, green waistcoat ->
  charcoal, gold kept) as hallmarked:textures/entity/{villager,zombie_villager}/profession/mountebank.png (128x128; Easy
  Villagers blocks get no ETF pick, so the base texture must be the Human Era one).
- Resource pack renamed: Gearwrights_Thaumic_Zombies.zip DELETED -> Gearwrights_Mob_Skins.zip (options.txt updated).
- Open: verify in game - Ashen look right (no scrambled UVs, eyes on the face); Chilled; Mountebank in the world and
  inside an Easy Villagers trader block.

## Pass I-74 (2026-12-02) - Excalibur-shape sweep: ingots, nuggets, dusts; client 0.2.10 Dev
Kragnoth: sweep ingots/nuggets/dusts for textures that don't take an Excalibur shape; override in kubejs/assets;
approval sheet first. Approved all but Thaumaturge brass (unified to Create's).
- collect.py + analyze.py over /tmp/srv/mods + kubejs/assets (the Excalibur packs aren't in the repo; they only cover
  Create / Vanilla Backport / vanilla, so those were treated as styled). Also checked 'powder' names (collect.py misses
  them): EnderIO's powders already have overrides. Off-shape and uncovered: Thaumaturge ingots/nuggets (vanilla 16x12
  ingots), Create Aquatic Ambitions calcium_rich_powder.
- NEW kubejs/assets: thaumaturge ingot_thaumium, ingot_void, nugget_thaumium, nugget_void, nugget_quicksilver,
  nugget_quartz (Excalibur ingot/nugget shapes; templates = the 9-38 restyles with the most shades, caverns_and_chasms
  exposed_copper_ingot / necromium_nugget), create_aquatic_ambitions calcium_rich_powder (Neo Vitae copper_dust pile,
  lift .3). Same rank-mapping recolour as restyle.py. Script kept as worldgen/tools/textures/sweep_i74.py.
- Skipped: titanium library textures, experience nuggets, neovitae corrupted_tiny_dust (tiny on purpose),
  cultivar:sulfur_dust (its own excalibur_style pack loads above kubejs), Thaumaturge brass ingot/nugget (unified).

## Pass I-75 (2026-12-02) - modded ores sit on the pack's stone; client 0.2.11 Dev
Quick asset sweep (Kragnoth: blocks/mobs heavily used in normal play that look jarring). Found only the ores out of
place: Thaumaturge amber/cinnabar/quartz (stone), createpropulsion platinum and EnderIO Evolution silver (stone +
deepslate) were flat textures on vanilla stone/deepslate. Building blocks (54 sampled: RU, Windswept, Environmental,
Autumnity, Thaumaturge, Tarbound, CE, Rust & Rebar) and natural-spawn mobs (C&C, Windswept frostbiter, Thaumaturge
pechs/taint crawler) are fine; V&V Murk/Verdant mildly cleaner-vanilla (no skeleton style to match); Thaumaturge firebat
bright red (Nether, judgement call). Caveat: Excalibur packs not in the repo, compared against mod textures.
- Fix (no Excalibur texture needed): the ores become layered models - base minecraft:block/stone|deepslate (so whatever
  stone the resource packs give, Excalibur here) + a cutout overlay of the ore spots. Thaumaturge's deepslate ores were
  already built that way; its stone ores now reuse its own ore_*_overlay textures. Platinum/silver overlays cut out
  against vanilla stone/deepslate (1.21.1 client jar) at a colour-distance threshold of 12.
- NEW kubejs/assets: thaumaturge/models/block/ore_{amber,cinnabar,quartz}.json; createpropulsion/models/block/
  {,deepslate_}platinum_ore.json + textures/block/*_overlay.png; enderio_evolution/models/block/{,deepslate_}silver_ore
  .json + textures/block/*_overlay.png. Block items inherit the models.
- Note: the Caverns & Chasms ore overrides in kubejs/assets don't share one stone background (per-pixel mode agreed on
  only 83/256), so Excalibur stone can't be rebuilt from them.

## Pass I-76 (2026-12-06) - playtest instance merged (0.2.11 export): Excalibur redraws, skill-tree retune, Thaumaturge XP bridge; client 0.2.12 Dev
Kragnoth's playtest export. Modlist identical. Taken:
- kubejs/assets: 1240 new + 2915 changed textures/models - his Excalibur redraw work (Regions Unexplored, Caverns &
  Chasms, Atmospheric, EnderIO + Evolution, Create Deco, Create Casing, Bits n Bobs, Rustic Delight, Autumnity,
  Environmental, Windswept, Fluid Logistics, Create Connected, Aeronautics, Miner's Delight, Toms Storage GUI...).
- Skill trees (his hand edits, now in worldgen/user_overrides/data/kskills): all seven experience.json retuned (steeper
  curves, caps 64-67 where raised, homestead XP by smelting tier, crafting XP for ingots/nuggets/blocks), arcana
  category text (research XP), NEW tags kskills:smelts/t0-t3, crafts/frontier + homestead (crafts/spirits + workshop
  changed).
- NEW mods/kskills_bridge-1.0.0.jar (kskills Thaumaturge Bridge: Puffish XP for Thaumaturge research - aspects,
  scanning, stages, theories, infusion and crucible crafts).
- config/thaumaturge/aspect_index.json: his freshly rebuilt cache (includes I-67's base aspects).
- DELETED worldgen/kubejs_base/data/immersiveengineering/kubejs/recipe_schema/turn_and_copy.json (gone from his
  instance; IE isn't installed) -> kubejs/data/immersiveengineering/ removed from the pack.
- build.py (worldgen/tools): user_overrides now also beat generator output that lives in kubejs_base (gen_i49 writes the
  skill trees there; a hand edit used to stop the build with "conflict between kubejs_base and structures").
Not taken: Thaumaturge Research Assistant (thaumaturge_solver, kept personal) and its Jade/JEI/Sophisticated Sorter/
keybind entries; quest chapters (FTB re-saved them, no real changes); Workbench Wisdom rules (regenerated, reordered);
personal client state (brightness, iris, ftbchunks minimap, JEI per-world bookmarks, master volume, .bak files);
Wasteland Vision's .generated folder (the mod writes it; .installed_examples kept as I-62); kubejs/data/kskills.zip (a
backup zip inside the datapack folder).
- Open: verify in game - skill XP from Thaumaturge research (bridge) and the new smelting tiers; the redrawn textures.

## Pass I-77 (2026-12-06) - Crimson dig sites: cultists appear after Infusion; client 0.2.13 Dev
Kragnoth: cultists only at special dig sites cloned from the obelisk dig, flagged to start spawning once the player has
unlocked Infusion (my choice: thaumaturge:infusion completed - mid-game; Unlock Infusion was the earlier option).
Background checked in the jars: Thaumaturge cultists are plain hostile monsters (no neutral mode, no natural spawns -
only cult portals); research fires NeoForge events but no advancements; Mob Rules' never_target also blocks retaliation
and its conditions can't read player state.
- NEW worldgen/tools/gen_i77.py -> reality_incursions:cult_dig: one 21x12x21 surface piece - terraced open-cut pit around
  an Eldritch Obelisk on glyphed ancient stone (the I-42 thaumic find), red tallow candle ring, 4 red banners, red wool
  A-frame tent with chest (reality_incursions:chests/cult_dig: Crimson Rites book 60%, candles, paper, salis, amber,
  fabric, rare crimson robe pieces...) and lectern, dead soul campfire, skulls, ladder down. spawn_overrides monster
  (full box): cultist_knight 6, cultist_cleric 4, cultist_ranger 1. Set reality_incursions:cult_digs 52/20, biomes =
  the mound list. beard_box, start projected to the surface at -4.
- NEW server_scripts/progression/64_cult_digs.js (switch cultDigs): EntityEvents.checkSpawn for the three cultists -
  NATURAL/CHUNK_GENERATION spawns cancelled unless light <= 7 and a player within 48 blocks has completed
  thaumaturge:infusion (PlayerResearchAccess.of(p).hasCompleted via Java.loadClass). Portal-summoned cultists untouched.
- Open: verify in game - /locate structure reality_incursions:cult_dig; empty before Infusion; at night after Infusion
  cultists spawn at the site and nowhere else; no KubeJS errors (Java.loadClass of the research API). Later options:
  passive stage (target filter), Mob Rules cultist gear + ignore_players_wearing crimson robes.

## Pass I-78 (2026-12-06) - Thaumaturge Research Assistant packaged for Dev builds; client 0.2.14 Dev
Kragnoth: package the thaumaturge helper mod until we push a final release candidate (reverses I-76's "kept personal").
- mods/thaumaturge_solver-1.0.0.jar (from his 0.2.11 export; side BOTH - registers blocks, so the server zip carries it
  like the other override jars), config/thaumaturge_solver-client.toml + -common.toml, Jade plugin/sort-order entries
  (demiurgic_matrix), options.txt keybinds (toggle V, variant/place_all unbound).
- **RC TODO: remove before the release candidate** - delete the jar, both configs, the Jade entries and the three
  options.txt keybinds (tell Kragnoth: that pass deletes files). Worlds that placed its blocks will lose them.

## Pass I-79 (2026-12-07) - Blightworks 1.3.0 bundled
Kragnoth: pull in Blightworks; build 1.3.0 from kragnoth/blightworks and bundle it (CurseForge has 1.0.0.1).
- mods/blightworks-1.3.0.3.jar (built from 8a7c19d; Registrate/Flywheel/Ponder from Create 6.0.10's jarjar). CurseForge
  entry (project 1840406, 1.0.0.1) removed from manifest, modlist and server-mods.txt; the server zip carries the jar.
- Open: swap back to the CurseForge file (`build.py add-mod` + manifest) once 1.3.0 is live there.

## Pass I-80 (2026-12-07) - underground spawner rooms and lairs; client 0.2.15 Dev
Kragnoth: replacements for the underground spawners we removed (dungeons, mineshaft cave spiders, stronghold silverfish,
trial chambers, Realm RPG skeleton chambers); he picked all eight, plus Blightworks variants dressed with loam and other
pack mods' blocks.
- NEW worldgen/tools/gen_i80.py (reality_incursions):
  small rooms, set spawner_rooms (spacing 5 / separation 2): ossuary (skeleton), gallery (cave spider, collapsed timber
  stub), pump_room (drowned, flooded concrete cistern), survey_cache (zombie behind KEEP-OUT bars);
  lairs, set spawner_lairs (24 / 8): specimen_lab (witch, zombie villager, husk in cells, one broken open),
  flux_pocket (2 brainy zombies, flux crystals, Thaumaturge urns), brood_warren (spider, cave spider, silverfish,
  infested bricks), slag_sump (slime, magma cube, lava sump, y -56..-24).
  Each pool: plain template (3) + _blightworks template (2: grave/drowned/slime/magma loam, Gloom Lanterns, lapis
  lamps, blackout glass, Rust & Rebar girders/crates, tar drum). Overworld biomes, underground_structures step,
  terrain_adaptation none; walls have structure-void gaps so passing caves open into them. No real light near the
  spawners (bulbs/battens unlit). Slime, drowned and the flux-pocket zombies use light-only custom_spawn_rules.
  Chest tables chests/spawner_room, specimen_lab, flux_pocket, brood_warren, slag_sump (gen_i59 adds Luck quality).
- Open: verify in game - /locate structure reality_incursions:ossuary (gallery, pump_room, survey_cache, specimen_lab,
  flux_pocket, brood_warren, slag_sump); spawners run (incl. slime/drowned); density feels right (tune spacing in the
  generator); rooms open into caves often enough. If Blightworks ever leaves the pack, drop the _blightworks elements.

## Pass I-81 (2026-12-07) - themed spawner sites; structure lint + jigsaw simulator; client 0.2.16 Dev
Kragnoth: make the spawner sites bigger with their own feel (lab gone awry, skeleton hermitage, castle with zombies and
strays, drowned pumping station); pull in Create / Rust & Rebar blocks wherever possible; mixed placement; castle
60-80 across; keep the I-80 rooms as filler; learn from earlier structure mistakes.
- NEW worldgen/tools/gen_i81.py (reality_incursions; 31 templates):
  research_lab (underground y -30..5, set research_labs 40/14): lobby (dead lift, reception, nixie tubes) -> halls ->
  containment (witch, zombie villager, a breached cell), flooded server room (drowned), flux wing (2 brainy zombies),
  director's office (best chest), generator hall (Create shaft/large cogs/tanks/steam engine, zombie), infirmary
  (husk); blast-door caps. pump_station (underground y -20..15, set pump_stations 40/14): turbine hall (water wheels,
  large cogs, catwalks, tanks, pumps, crane, drowned) -> flooded tunnels -> valve chamber, sump, maintenance (murk),
  control room (best chest). hermitage (surface, set hermitages 30/10, forest/taiga/meadow/snowy/windswept): patched
  cottage over a root cellar (skeleton) over an ossuary (skeleton + stray). castle_keep (surface sunk 3, set
  castle_keeps 56/20, plains/meadow/savanna/forest/taiga): great hall (collapsed roof, 2 zombies) + curtain walls +
  watch / ruined towers + gatehouse (portcullis, scavenger barricade) + crypt (zombies, strays, best chest).
  Loot: chests/research_lab, _director, pump_station, _control, hermitage, hermitage_ossuary, castle_keep, _armory,
  _crypt (Luck quality via gen_i59). Surface sets keep 8 chunks from dying_world:settlements.
- Lessons applied (from I-42/I-45/I-61 and the Hollow log): wall/tower/gate pieces carry a 10-deep foundation (no
  floating); connection states written into the NBT; every ladder backed, doors whole on a floor; no real light near
  vanilla-rule spawners, hanging lights >= floor + 3; ignore_waterlogging; underground walls keep cave-opening gaps;
  crypt kept clear of the curtain wall's foundation (the simulator caught that overlap).
- NEW worldgen/tools/check_templates.py: lints templates (ids, block props, unbacked ladders, half doors, light near
  spawners, low hanging lights, jigsaw connectors on the boundary + pools exist). All I-80/I-81 templates pass.
- NEW worldgen/tools/sim_jigsaw.py: assembles a jigsaw structure like vanilla over N seeds (rotation, connector match,
  overlap, inside-parent rule, max distance): pieces, span, unfilled connectors, spawners per run. 300 runs each:
  lab 7-23 pieces (avg 11), pump station 6-11, keep 8-11 / span 83-92 / ~9 spawners; no unfilled connectors.
- I-80 fix: Collapsed Gallery's Gloom Lantern raised to floor + 3.
- Lint findings in older templates (not changed here): minehead/head ladder at 12,1,11 backed by a fence gate;
  piglin_hold/bastion 4 soul lanterns at floor + 2 and a ladder with air behind (12,41-42,18); piglin_hold/tower ladders
  backed by nether brick fence (4,45,1 / 4,50,1).
- Open: verify in game - /locate structure reality_incursions:research_lab (pump_station, hermitage, castle_keep);
  spawners work (hermitage cellar = block-light-only rule); keep pieces sit on their foundations on slopes; crypt stair.

## Pass I-82 (2026-12-07) - structure deep dive: pump station rebuilt, lint extended, older templates fixed; client 0.2.17 Dev
Kragnoth (0.2.16 playtest): pump station water exposed and flowing on a tick update, floating catwalk railings,
unrealistic cog/shaft/water-wheel placement, flow shutoffs in the wrong layout; deep-dive every structure for weirdness.
Corrections from him: in-line water wheel runs on one axis are normal (Create only rejects wheels side by side or on
another axis - WaterWheelBlock.canSurvive).
- Facts checked in the jars: R&R catwalk = 2px plate at the bottom of its block, rusted_railing = a 2px edge panel
  (so a railing ON a catwalk floats 14px; it belongs level with the catwalk or on a full block); Create fluid_valve
  facing = handle side, pipe runs across it (axis_along_first picks which); steam engine must sit on a fluid tank
  (canSurvive) and drives the shaft 2 blocks out; small water wheel is a 1-block wheel.
- gen_i81 pump_station rebuilt: every piece has a solid base, floor y1, connectors y2; water only in pools/gutters
  sunk into the floor (solid all round and below). Turbine hall: one channel, two in-line wheel runs on a shaft just
  above the water, gearbox -> vertical shaft -> large cog into the ceiling; railings on the walkway edges; header tanks
  linked over the ceiling, intakes on inline pumps. Valve chamber: valves in vertical pipe lines, handles on the side
  (facing south, axis_along_first false = vertical pipe), header pipe into the walls. Sump: 4-deep pool inside a ledge,
  railings on the ledge, ladder out. Lab server room: flood sunk into the floor with a dry strip at the door.
  Generator hall: boiler tank + steam engine on top + the shaft 2 above. Containment/survey signs on solid backing;
  lamps under the ceiling, not in it; castle wall bulbs under planks; seal() walls up any wall gap beside water or a
  pipe/shaft end. I-80: Collapsed Gallery chest off the frame post; Pump Room water sealed. I-77: cult dig chest moved
  under the tent ridge (the wool slope sat on it), skulls only on ground.
- check_templates.py extended: [leak] [float] (incl. anything on a catwalk plate, railings not level with one) [hang]
  [wall] [kinetic] (dangling shafts, cog sweep, wheel water/neighbours, steam engine mount, valve axis, pump pipes)
  [pipe] [chest] [crystal]; exemptions: minehead find_guild (cogwork set in basalt) and the desert watermills (flume pours
  flowing water on the wheel).
- NEW worldgen/tools/gen_i82.py fixes older generator output in place (idempotent; run after every structure generator):
  minecraft:tuff_tiles (doesn't exist -> air) -> tuff_bricks in the proving station (704 blocks, 24 templates); 47
  ladders on glass panes -> glass behind (barns, stations), ladders on air / fence gate / nether brick fence (minehead,
  piglin hold); support under 38 floating crates/chests/barrels/barbed wire (mineshaft closets, station stores,
  fortified hold keeps); chains over 2 minehead stope lanterns; 4 piglin-bastion soul lanterns at head height -> floor;
  windmill irrigation water at the template edge -> farmland + wheat; minehead sheave slot + spare cog lies flat; a
  head-height caged lamp removed from the sculk camp shack.
- sim_jigsaw.py: list/feature/empty pool elements; reads vanilla/mod originals from the workbench reference. Baseline:
  vanilla plains village leaves ~59 connectors unfilled per build (plots that don't fit), so unfilled counts on village
  style structures aren't errors; for corridor-style sites (lab, pump station, keep) the target stays 0.
- Result: all 1411 templates lint clean; lab / pump station / keep assemble with 0 unfilled connectors over 300 runs.
- Open: verify in game - pump station (no flowing water, railings, wheel runs, valves), lab server room + generator,
  barns' loft ladders, proving station floors (tuff bricks), mineshaft closets.

## Pass I-83 (2026-12-08) - Hallmarked 1.21.0 (workmanship + charms) bundled; wealth bands for our chests; client 0.2.18 Dev
Kragnoth: replicate Asheron's Call loot (stats rolled min..max, enchants and minor enchants) in Hallmarked, in the way
that best fits Gearwright's Incursions. Hallmarked already had AC's structure (wealth = loot odds/regions/tiers, quality
= luck, mutation = affixes); added the two missing pieces in kragnoth/Hallmarked 1f9583d (docs/WORKMANSHIP.md):
- Workmanship: every graded piece's own base stats (edge/balance on weapons, bite on diggers, draw on bows, plating/
  temper on armor, boss on shields) roll inside data ranges, in the grade's band (Shoddy 0-35 % .. Gearwrought
  70-100 %); luck skews the roll inside the band. Tooltip "Workmanship N/10"; +-15 % max durability.
- Charms (AC cantrips): lesser +1 / greater +2 virtual enchantment levels; Journeyman 8 %, Masterwork 30 %/5 %,
  Gearwrought 2 slots 50 %/20 %; only enchantments the item supports, never clashing; dormant while Unappraised.
- Pack: mods/hallmarked-neoforge-1.21.1-1.21.0.jar replaces CurseForge 1.20.3 (manifest, modlist, server-mods.txt);
  hallmarked-common.toml gains Workmanship / WorkmanshipLuck 0.25 / WorkmanshipDurability 0.15 / Charms.
- NEW worldgen/tools/gen_i83.py -> reality_incursions/loot_odds (AC wealth ratings for our chests; entries add, so
  each table is listed once; Nether/End also get Hallmarked's dimension luck): remnants -1 (abandoned houses/camps,
  outposts, weathered houses, scraps), landmarks/spawner rooms/mineshaft rooms 0 (no file), delves +0.5 (dig finds,
  crypts, lairs, cult dig, themed sites, strongholds, research stations), hoards +1 (ossuary, armory, stronghold
  treasure, piglin vault, foundry, sculk lab), vaults +1.5 cap_shift 1 (lab director, pump control, keep crypt, proving
  breeze, End elytra).
- Open: verify in game - workmanship line/stat lines (Shift, F3+H ranges), charms (e.g. /hallmarked test gear in a vault
  table), durability; swap back to the CurseForge Hallmarked once 1.21.0 is uploaded there. Gear graded before 1.21
  has no workmanship.

## Pass I-84 (2026-12-08) - Hallmarked 1.22.0: workmanship rolls real base stats, feeds salvage/tempering; client 0.2.19 Dev
Kragnoth: make the changes (wider, noticeable rolls; workmanship as an economy input like AC), noting that damage can be
modified through components, so a sword can be 1 or 20 base damage with enchantments etc. on top.
- kragnoth/Hallmarked 3a31fea: workmanship "operation": "base" rescales the item's own default attribute modifiers
  (base_attack_damage / base_attack_speed / armor.* / a modded item's) through NeoForge's ItemAttributeModifierEvent -
  i.e. the stack's effective attribute_modifiers - so the green tooltip number is the rolled base and Sharpness,
  affixes, qualities, inlays and charms stack on top. Computed, not written to the stack, so netherite upgrades re-base
  and data edits rebalance existing gear. Ranges: edge x0.8-1.3 (iron sword 4.8-7.8, a modded 20 -> 16-26), balance
  x0.9-1.12, plating x0.8-1.25, temper x0.75-1.35 (only on armor that has toughness), bite -15..+20 %, draw
  -12..+18 %, boss -0.5..+1.5. Salvage: Workmanship 1-3 -1 scrap, 7-9 +1, 10 +2. Ashen Altar: Workmanship 1 = 35 %
  good / 44 % marred, 10 = 63 % / 18 %. Inlays unchanged (deterministic).
- Offline roll simulation (1000 per scenario, same formulas, real data + pack config): every stat covers 97-99 % of
  its range; bands, charms, caps as designed (details in the I-84 chat).
- Pack: mods/hallmarked-neoforge-1.21.1-1.22.0.jar replaces 1.21.0 (DELETED: mods/hallmarked-neoforge-1.21.1-1.21.0.jar);
  hallmarked-common.toml + WorkmanshipSalvage / WorkmanshipTempering.
- Open: verify in game - green base damage/armor lines vary per item and Sharpness stacks on top; netherite upgrade
  re-bases; scrap amounts; swap to the CurseForge Hallmarked once uploaded.


## Pass I-85 (2026-12-08) - Hallmarked 1.23.0: cantrips, workmanship names, cosmetic materials; client 0.2.20 Dev
Kragnoth: #1-#3 of the AC follow-ups (cantrip tiers, workmanship words, name-only materials); no wield requirements
unless he asks for them.
- kragnoth/Hallmarked 4e18c2d:
  - Wielder cantrips Minor/Major/Epic/Legendary (15: fortune, vitality, warding, fleetness, delving, ferocity, alacrity,
    marksmanship, reach, long arm, sure footing, deep breath, steadfast, learning [apothic_attributes], arcana
    [irons_spellbooks]). Strongest per group across held/worn gear and Curios counts, as player modifier
    hallmarked:cantrip/<group>. Journeyman 1 slot Minor 12 %; Masterwork 1 slot Minor 35 / Major 12 %; Gearwrought 2 slots
    Minor 40 / Major 30 / Epic 12 % (luck >= 1, hoards up) / Legendary 4 % (luck >= 1.5, vaults).
  - Workmanship words in the tooltip (Botched ... Priceless) and, for 1-2 and 7-10, in the name ("Flawless Teak Bow").
  - Cosmetic materials: families (Teak/Yew/Ash bows, Wrought/Hammered iron, Boiled leather, Rose gold, Brilliant diamond,
    Ancient netherite ...) and vanilla provenances (Drowned, Ashen, Pale, Barrow). Kept through re-rolls.
- NEW worldgen/tools/gen_i85.py -> reality_incursions/materials (priority 20): Drowned (pump station, sunken stations),
  Barrow (keep crypt, hermitage ossuary, chapel crypt/tomb, mineshaft dungeon), Brass-bound (research labs, specimen lab,
  sculk/proving stations), Flux-stained (flux pocket, cult dig, thaumic minehead find, Thaumaturge crates/urns),
  Scavenged (scavenger sites, concrete pads), Soot-black (foundry, piglin hold vault). Lang in
  pack/overrides/kubejs/assets/reality_incursions/lang/en_us.json.
- Pack: mods/hallmarked-neoforge-1.21.1-1.23.0.jar replaces 1.22.0 (DELETED: mods/hallmarked-neoforge-1.21.1-1.22.0.jar);
  hallmarked-common.toml + Cantrips / Materials.
- Open: verify in game - cantrip buffs apply/remove on swap (max health clamps), names read right on titled items,
  provenance words on structure loot.

## Pass I-86 (2026-12-08) - Hallmarked 1.23.1: visible workmanship base rolls; client 0.2.21 Dev
Kragnoth's test: the real Attack Damage rolled (Shoddy iron swords 5.0 / 5.7 vs 6 unrolled) but the tooltip (Apothic
Attributes renderer) still showed the vanilla green base, since it reads the item's defaults.
- kragnoth/Hallmarked 627e3a4: the base modifier is left alone; the workmanship difference is its own signed addition
  (hallmarked:work/<attribute>/<n>), shown as a blue +X / red -X line under the green base by any renderer. Same totals.
- Pack: mods/hallmarked-neoforge-1.21.1-1.23.1.jar replaces 1.23.0 (DELETED: mods/hallmarked-neoforge-1.21.1-1.23.0.jar).
- Open: confirm the +/- lines in game (Apothic may merge them into the base line on Shift).

## Pass I-87 (2026-12-08) - Hallmarked 1.23.2: one final-value attribute line; client 0.2.22 Dev
Kragnoth: only one line - the final modified damage - with the original and the modifier on demand.
- kragnoth/Hallmarked a543c0c: turns on NeoForge's merged attribute tooltips (NeoForgeMod.enableMergedAttributeTooltips): the
  base line shows the final value in gold with every modifier for that stat folded in; Shift lists the raw base and
  each modifier (workmanship +/-, affixes, quality). Pack-wide: any item with base + extra modifiers shows this way.
  Workmanship now scales from the player's base value (1 for Attack Damage), not the attribute default (2).
- Pack: mods/hallmarked-neoforge-1.21.1-1.23.2.jar replaces 1.23.1 (DELETED: mods/hallmarked-neoforge-1.21.1-1.23.1.jar).

## Pass I-88 (2026-12-08) - Hallmarked 1.23.3: base-stat workmanship actually rolls; client 0.2.23 Dev
Kragnoth's starter-chest dump: a Journeyman stone sword had no "work" at all; stone tools only "bite".
- kragnoth/Hallmarked 779957e: vanilla 1.21.1 items keep damage/speed/armor in the item's default attribute_modifiers
  component; Item.getDefaultAttributeModifiers(stack) is EMPTY for them, so edge / balance / plating / temper were never
  rolled or applied (the earlier 5.0 / 5.7 readings were Thin quality + flaw affixes). Marks.ownModifiers reads the
  component first, the method second (modded items). Items already rolled keep their (missing) work; new rolls get it.
- Pack: mods/hallmarked-neoforge-1.21.1-1.23.3.jar replaces 1.23.2 (DELETED: mods/hallmarked-neoforge-1.21.1-1.23.2.jar).

## Pass I-89 (2026-12-08) - Hallmarked 1.23.4: headless QA of 1.23; command fixes; client 0.2.24 Dev
Kragnoth: headless test with useful mods (chose Apothic Attributes + Placebo, Farmer's Delight, our loot data; Curios
always). QA server = Hallmarked's runQaServer (dev NeoForge bumped 21.1.176 -> 21.1.262 to match the pack) + those jars
+ a world datapack of reality_incursions/dying_world loot tables, materials and loot_odds.
- Results: workmanship moves base stats as designed (iron sword 6 -> Shoddy 4.8-5.8 / Common 5.3-6.9 / Gearwrought
  6.9-7.8; armor and Farmer's Delight knives likewise); merged tooltip = one gold line, Shift = base + each modifier;
  cantrip tiers obey min_luck (no Epic below luck 1, Legendary only at 1.5+), best-per-group, removal and health clamp
  correct; provenance materials win ~70 % in their places (Barrow 62/85 real keep-crypt rolls), families otherwise.
- kragnoth/Hallmarked f9c47af: /hallmarked generate|lootbarrel with grade= now use luck= and location (Epic/Legendary and
  provenance materials were impossible from the command) and apply grade durability; grade set likewise; NaN/infinite
  luck or roll rejected. QA suite gains the 1.23 checks.
- Pack: mods/hallmarked-neoforge-1.21.1-1.23.4.jar replaces 1.23.3 (DELETED: mods/hallmarked-neoforge-1.21.1-1.23.3.jar).
