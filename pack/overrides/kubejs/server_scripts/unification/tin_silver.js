// Tin and silver (Caverns & Chasms) - Rhino-safe; every recipe is skipped with a console warning if an item is missing.
//
// FIX (always on): Create crushes C&C raw tin/silver (and, since I-62, Thaumaturge's tin/silver clusters) into
// create:crushed_raw_tin / crushed_raw_silver, but Create's smelting/washing recipes for those only exist for mods this
// pack doesn't have (Thermal, Mekanism, IC2, Galosphere...), so the crushed ore was a dead end. Thaumaturge also has no
// smelting recipe for its own tin/silver clusters (iron/copper/gold get 2 ingots). Added, at Create's / Thaumaturge's rates:
//    crushed raw tin/silver -> smelting/blasting 1 ingot, washing 9 nuggets
//    thaumaturge cluster_tin/silver -> smelting/blasting 2 ingots
//
// USES (switch: tinSilverUses in startup_scripts/gh_progression_config.js) - additive alternatives, nothing removed.
// Tin only fed C&C's own gadgets; silver had a few (Thaumaturge wand caps, EnderIO Evolution capacitors, a knife).
//    Tin solder: polished rose quartz + tin nugget + iron sheet -> 2 Electron Tubes (Create's own: quartz + sheet -> 1).
//    Tin circuit boards: superheated compacting stone + redstone + tin ingot + quartz -> 4 New Age Blank Circuits
//                        (New Age's own takes an iron ingot in the tin's place).
//    Silver contacts: andesite alloy + silver nuggets -> 4 New Age Electrical Connectors (copper nuggets give 2).
ServerEvents.recipes(function (event) {
    var C = global.GH_PROGRESSION

    function exists(items, label) {
        for (var i = 0; i < items.length; i++) {
            if (!Item.exists(items[i])) {
                console.warn('[gearwrights] tin/silver ' + label + ' skipped: missing item ' + items[i])
                return false
            }
        }
        return true
    }

    // ---- FIX: crushed ore and clusters smelt / wash -----------------------------------------------------------------
    var metals = ['tin', 'silver']
    metals.forEach(function (m) {
        var ingot = 'caverns_and_chasms:' + m + '_ingot'
        var nugget = 'caverns_and_chasms:' + m + '_nugget'
        var crushed = 'create:crushed_raw_' + m
        if (exists([ingot, nugget, crushed], 'crushed ' + m)) {
            event.custom({ type: 'minecraft:smelting', category: 'misc', cookingtime: 200, experience: 0.1,
                ingredient: { item: crushed }, result: { id: ingot } }).id('gearwrights:metals/' + m + '_ingot_from_crushed')
            event.custom({ type: 'minecraft:blasting', category: 'misc', cookingtime: 100, experience: 0.1,
                ingredient: { item: crushed }, result: { id: ingot } }).id('gearwrights:metals/' + m + '_ingot_blasting_from_crushed')
            event.custom({ type: 'create:splashing', ingredients: [{ item: crushed }],
                results: [{ id: nugget, count: 9 }] }).id('gearwrights:metals/' + m + '_nuggets_from_washing')
        }
        var cluster = 'thaumaturge:cluster_' + m
        if (Platform.isLoaded('thaumaturge') && exists([ingot, cluster], 'cluster ' + m)) {
            event.custom({ type: 'minecraft:smelting', category: 'misc', cookingtime: 200, experience: 1.0,
                ingredient: { item: cluster }, result: { id: ingot, count: 2 } }).id('gearwrights:metals/' + m + '_ingot_from_cluster')
            event.custom({ type: 'minecraft:blasting', category: 'misc', cookingtime: 100, experience: 1.0,
                ingredient: { item: cluster }, result: { id: ingot, count: 2 } }).id('gearwrights:metals/' + m + '_ingot_blasting_from_cluster')
        }
    })

    // ---- USES ------------------------------------------------------------------------------------------------------
    if (!C || !C.tinSilverUses) return

    if (exists(['create:electron_tube', 'create:polished_rose_quartz'], 'tin solder')) {
        event.shaped('2x create:electron_tube', [
            'L',
            'T',
            'N'
        ], {
            L: 'create:polished_rose_quartz',
            T: '#c:nuggets/tin',
            N: '#c:plates/iron'
        }).id('gearwrights:metals/electron_tube_tin_solder')
    }

    if (Platform.isLoaded('create_new_age') && exists(['create_new_age:blank_circuit'], 'tin circuit')) {
        event.custom({
            type: 'create:compacting',
            heat_requirement: 'superheated',
            ingredients: [{ tag: 'c:stones' }, { tag: 'c:dusts/redstone' }, { tag: 'c:ingots/tin' }, { item: 'minecraft:quartz' }],
            results: [{ id: 'create_new_age:blank_circuit', count: 4 }]
        }).id('gearwrights:metals/blank_circuit_tin')
    }

    if (Platform.isLoaded('create_new_age') && exists(['create_new_age:electrical_connector', 'create:andesite_alloy'], 'silver contacts')) {
        event.shaped('4x create_new_age:electrical_connector', [
            'AS',
            'SA',
            'AS'
        ], {
            A: 'create:andesite_alloy',
            S: '#c:nuggets/silver'
        }).id('gearwrights:metals/electrical_connector_silver')
    }
})
