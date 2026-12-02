// Shared XP fluid (switch: sharedXpFluids in startup_scripts/gh_progression_config.js)
// Rhino-safe; every recipe is skipped with a console warning if a fluid is missing.
//
// Four mods ship their own liquid XP. Create Enchantment Industry (CEI) is the Create-native one and the pack's canonical fluid:
//   CEI       1 mB per XP point   (nugget = 3 mB = 3 xp; vanilla bottle = 10 mB)
//   EnderIO   XP Juice, in c:experience already   (vanilla bottle = 250 mB)
//   Neo Vitae Liquified Experience, in c:experience already   (set to read/write CEI's fluid in neovitae-server.toml, see below)
//   Sophisticated Core xp_still, in c:experience already   (not converted here: its mB-per-xp is not in the pack's data)
//
//  1. CEI's fluid joins #c:experience, so every machine that reads the tag (EnderIO tanks, Neo Vitae's array) accepts it.
//  2. EnderIO XP Juice <-> CEI Experience conversion in a Create basin (mixer), anchored on the vanilla XP bottle, which both mods
//     fill and empty 1:1 (EnderIO 250 mB, CEI 10 mB), so 250 mB Juice = 10 mB CEI both ways and no conversion loop gains anything.
//
//  Neo Vitae: its array already supports an alternative fluid. In config/neovitae-server.toml under [liquified_experience] set
//      preferred_fluid = "create_enchantment_industry:experience"
//      mb_per_point = 1
ServerEvents.tags('fluid', function (event) {
    var C = global.GH_PROGRESSION
    if (!C || !C.sharedXpFluids) return
    if (!Platform.isLoaded('create_enchantment_industry')) return
    event.add('c:experience', 'create_enchantment_industry:experience')
})

ServerEvents.recipes(function (event) {
    var C = global.GH_PROGRESSION
    if (!C || !C.sharedXpFluids) return
    if (!Platform.isLoaded('create') || !Platform.isLoaded('create_enchantment_industry') || !Platform.isLoaded('enderio')) return

    var CEI = 'create_enchantment_industry:experience'
    var EIO = 'enderio:fluid_xp_juice_still'
    if (!Fluid.exists(CEI) || !Fluid.exists(EIO)) {
        console.warn('[gearwrights] sharedXpFluids conversion skipped: missing fluid ' + (Fluid.exists(CEI) ? EIO : CEI))
        return
    }

    event.custom({
        type: 'create:mixing',
        ingredients: [{ type: 'neoforge:single', amount: 250, fluid: EIO }],
        results: [{ amount: 10, id: CEI }]
    }).id('gearwrights:xp/enderio_juice_to_experience')

    event.custom({
        type: 'create:mixing',
        ingredients: [{ type: 'neoforge:single', amount: 10, fluid: CEI }],
        results: [{ amount: 250, id: EIO }]
    }).id('gearwrights:xp/experience_to_enderio_juice')
})
