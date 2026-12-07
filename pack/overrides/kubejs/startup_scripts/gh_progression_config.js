// priority: 1000
// startup script: KubeJS only lets startup scripts write to `global`. Edit, then restart the game
// (or run /kubejs reload startup_scripts, then /reload) for changes to apply.
// ============================================================================================================
//  Gearwright's Incursions - progression re-tiering                                           (server_scripts/progression)
//  Target ladder:  Create kinetics  ->  CE steel + Create brass  ->  Create precision + electricity
//                  ->  Neo Vitae / Tarbound (magic-tech side branches)  ->  EnderIO (end game)
//  Every change below is a switch: set it to false and restart to get the old behaviour back.
// ============================================================================================================
global.GH_PROGRESSION = {
    // --- Create dev shortcuts (from create/create_recipes.js + recipes.js) -----------------------------------
    removePrecisionShortcut: true,    // clock -> incomplete mechanism (press) + shapeless finish. Sequenced assembly stays.
    removeCrafterShortcut:   true,    // 4 crafters from table + large cog + brass casing -> Create's 3 from electron tube
    removePressShortcut:     false,   // stone + shaft + andesite casing press. Kept: it is a fair early-game Create recipe

    // --- EnderIO becomes the late tier ------------------------------------------------------------------------
    gateVoidChassis:         true,    // every starter EnderIO machine uses it: needs Creative Engineering steel sheet + Create brass casing
    sagMillNeedsCrushing:    true,    // SAG Mill takes a Crushing Wheel instead of flint: ore tripling after Create's doubling

    // --- Create New Age electricity after brass ---------------------------------------------------------------
    gateEnergiser:           true,    // basic energiser: brass casing instead of andesite casing
    generatorCoilUsesWire:   true,    // generator coil wound from copper wire (saw-cut plates) instead of raw ingots

    // --- Incursion alloys: Create's discontinued chromatic compound / shadow steel / refined radiance ----------
    incursionAlloys:         true,    // craftable (tar + superheated mixing, End and Nether steps) and used (seal, casings)

    // --- Thaumaturge / Tarbound after Create --------------------------------------------------------------------
    thaumPlatesNeedPress:        true,   // Thaumaturge plates: table recipes removed, Create presses them (thaumium + void metal added)
    thaumComplexNeedsPrecision:  true,   // Complex Mechanism: precision mechanism instead of the piston
    thaumClustersCrushable:      true,   // ore clusters crush into 2 Create crushed raw ore (iron/copper/gold/lead/silver/tin)
    tarCompactedFromSouls:       true,   // heated compacting: 4 weakened souls -> 1000 mB tar

    // --- Shared XP fluid / Neo Vitae ---------------------------------------------------------------------------
    sharedXpFluids:              true,   // CEI experience joins #c:experience; EnderIO Juice <-> CEI conversion in a Create basin
    neoVitaeCasingNeedsBrass:    true,   // Sanguine Casing: 3 brass plates instead of 3 iron ingots
    neoVitaeForgeNeedsPrecision: true,   // Hellfire Forge: 2 Create precision mechanisms instead of 2 iron ingots

    // --- Cross-mod processing (additive: no recipe removed) -----------------------------------------------------
    cropFuels:                   true,   // carrots/rice/melon ferment to fuel, Cultivar seed meal -> plant oil, Neo Vitae plant oil, FD compost
    tinSilverUses:               true,   // tin solder electron tubes, tin circuit boards, silver contact connectors
    cokeVis:                     true,   // coke is an Alumentum catalyst (2 per craft); CE materials get Thaumaturge aspects (data)
    fluxWaste:                   true,   // crushing thaumic clusters leaves Tainted Goo (machine flux itself: kskills_perks [create_flux])
    sanguineSteel:               true,   // CE steel quenched in Essentia Vitae; Hellfire Forge takes it in place of the iron block
    blightResidue:               true,
    cultDigs:                    true,   // Crimson dig sites: cultists only there, after Infusion research, in darkness (64_cult_digs.js)   // Blightworks grinder kills of blighted mobs -> Blight Residue: tar souls / Spiritus / EnderIO SAG

}
