// Neo Vitae after Create (switches in gh_progression_config.js)
//  Target ladder: Create kinetics -> CE steel + Create brass -> Create precision + electricity -> Neo Vitae / Tarbound.
//  Neo Vitae's recipes only use vanilla iron/diamond/obsidian next to its own tablets, so nothing tied it to Create.
//  Neo Vitae keeps its own tablet progression; these two changes only add the Create step in front of it.
//
//  neoVitaeCasingNeedsBrass     Sanguine Casing (the base of every sanguine machine): its 3 iron ingots become 3 brass plates.
//  neoVitaeForgeNeedsPrecision  Hellfire Forge (the crafting station for most Neo Vitae gear): its 2 iron ingots become 2 Create
//                               precision mechanisms.
// Rhino-safe; skipped with a console warning if an item is missing.
ServerEvents.recipes(function (event) {
    var C = global.GH_PROGRESSION
    if (!C) return
    if (!Platform.isLoaded('neovitae') || !Platform.isLoaded('create')) return

    if (C.neoVitaeCasingNeedsBrass) {
        // identical to neovitae:sanguine_casing except 'i': #c:ingots/iron -> #c:plates/brass
        event.remove({ id: 'neovitae:sanguine_casing' })
        event.shaped('4x neovitae:sanguine_casing', [
            'bdb',
            'iTi',
            'bib'
        ], {
            b: 'neovitae:bloodstone',
            d: '#c:gems/diamond',
            i: '#c:plates/brass',
            T: 'neovitae:tabula_animata'
        }).id('gearwrights:progression/sanguine_casing')
    }

    if (C.neoVitaeForgeNeedsPrecision && Item.exists('create:precision_mechanism')) {
        // identical to neovitae:hellfire_forge except the top row: 2 iron ingots -> 2 precision mechanisms
        event.remove({ id: 'neovitae:hellfire_forge' })
        event.shaped('neovitae:hellfire_forge', [
            'i i',
            'sSs',
            'sos'
        ], {
            i: 'create:precision_mechanism',
            S: 'neovitae:tabula_rasa',
            o: (C.sanguineSteel && Item.exists('gearwrights:sanguine_steel_ingot')) ? 'gearwrights:sanguine_steel_ingot' : '#c:storage_blocks/iron',
            s: '#neovitae:vitae_stone'
        }).id('gearwrights:progression/hellfire_forge')
    }
})
