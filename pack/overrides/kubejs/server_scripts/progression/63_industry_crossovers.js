// Industry <-> magic crossovers (switches in gh_progression_config.js). Rhino-safe; every recipe is skipped with a
// console warning if an item or fluid is missing.
//
//  cokeVis        The coke ovens feed Thaumaturge. Data: worldgen/kubejs_base/data/thaumaturge/data_maps/item/base_aspects.json
//                 gives CE's materials aspects (coke, slag, steels, sulfur, niter, wax, rubber, fuel buckets) - Thaumaturge's
//                 aspect index only reads crafting/cooking/smithing/crucible/infusion recipes, so anything made by coking,
//                 the blast furnace or Create machines had none, nor did what's crafted from it. Here: coal coke is an
//                 Alumentum catalyst that makes 2 (a cleaner fuel than the coal/charcoal of the original recipe).
//  fluxWaste      Industry that handles thaumic matter makes flux. Crushing thaumic clusters (60_thaumaturge_create.js)
//                 leaves 10% Tainted Goo. Here: mixing Tainted Goo -> 250 mB Flux Goo, so goo can be pooled in a tank,
//                 piped to a Flux Scrubber or dumped (spilt Flux Goo evaporates into the chunk's flux); it is also
//                 crucible fodder (vitium). The machines themselves release flux into the chunk as they work:
//                 kskills_perks [create_flux] (config/kskills_perks-common.toml) lists the recipes and amounts.
//  sanguineSteel  The Penitent's answer: Guild steel quenched in what the altar gives back. Create filling: CE steel ingot +
//                 250 mB Essentia Vitae (Ara Vitae fills a bucket for 1000 LP) -> Sanguine Steel Ingot; or by hand on the
//                 Ara Vitae, tier 1, 500 LP. The Hellfire Forge takes one in place of its iron block (61_neovitae_create.js).
ServerEvents.recipes(function (event) {
    var C = global.GH_PROGRESSION
    if (!C) return

    function exists(items, label) {
        for (var i = 0; i < items.length; i++) {
            if (!Item.exists(items[i])) {
                console.warn('[gearwrights] ' + label + ' skipped: missing item ' + items[i])
                return false
            }
        }
        return true
    }

    // ---- cokeVis -------------------------------------------------------------------------------------------------
    if (C.cokeVis && Platform.isLoaded('thaumaturge') && exists(['creativeengineering:coal_coke', 'thaumaturge:alumentum'], 'cokeVis alumentum')) {
        event.custom({
            type: 'thaumaturge:crucible',
            aspects: [
                { amount: 10, aspect: 'thaumaturge:ignis' },
                { amount: 10, aspect: 'thaumaturge:potentia' },
                { amount: 5, aspect: 'thaumaturge:perditio' }
            ],
            catalyst: { item: 'creativeengineering:coal_coke' },
            research: { entry: 'thaumaturge:alumentum' },
            result: { count: 2, id: 'thaumaturge:alumentum' }
        }).id('gearwrights:crossover/alumentum_from_coke')
    }

    // ---- fluxWaste -----------------------------------------------------------------------------------------------
    if (C.fluxWaste && exists(['thaumaturge:tainted_goo'], 'fluxWaste goo')) {
        if (Fluid.exists('thaumaturge:flux_goo')) {
            event.custom({
                type: 'create:mixing',
                ingredients: [{ item: 'thaumaturge:tainted_goo' }],
                results: [{ id: 'thaumaturge:flux_goo', amount: 250 }]
            }).id('gearwrights:crossover/flux_goo_from_tainted_goo')
        } else console.warn('[gearwrights] fluxWaste goo skipped: missing fluid thaumaturge:flux_goo')
    }

    // ---- sanguineSteel -------------------------------------------------------------------------------------------
    if (C.sanguineSteel && exists(['gearwrights:sanguine_steel_ingot', 'creativeengineering:steel_ingot'], 'sanguineSteel')) {
        if (Fluid.exists('neovitae:essentia_vitae')) {
            event.custom({
                type: 'create:filling',
                ingredients: [
                    { tag: 'c:ingots/steel' },
                    { type: 'neoforge:single', amount: 250, fluid: 'neovitae:essentia_vitae' }
                ],
                results: [{ id: 'gearwrights:sanguine_steel_ingot' }]
            }).id('gearwrights:crossover/sanguine_steel_filling')
        } else console.warn('[gearwrights] sanguineSteel filling skipped: missing fluid neovitae:essentia_vitae')
        if (Platform.isLoaded('neovitae')) {
            event.custom({
                type: 'neovitae:ara_vitae_recipe',
                bloodNeeded: 500,
                craftSpeed: 5,
                drainSpeed: 5,
                input: { tag: 'c:ingots/steel' },
                minTier: 1,
                output: { count: 1, id: 'gearwrights:sanguine_steel_ingot' }
            }).id('gearwrights:crossover/sanguine_steel_ara_vitae')
        }
    }
})
