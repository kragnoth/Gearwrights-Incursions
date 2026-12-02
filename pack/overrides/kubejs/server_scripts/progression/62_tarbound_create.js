// Tarbound <-> Create (switch in gh_progression_config.js)
//  Tar is compressed weakened souls. Tarbound's own bucket recipe sets the exchange rate: 4 weakened souls + a bucket = 1000 mB tar,
//  so 1 weakened soul = 250 mB tar (the same 250 mB the chromatic compound in 50_incursion_alloys.js takes).
//  Tarbound already lets Create crush soul sand into weakened souls (about one per soul sand, against 8 soul sand by hand), so the
//  Create route to tar is cheap in souls and costs a Blaze Burner's heat instead.
//
//  tarCompactedFromSouls   Create compacting, heated: 4 weakened souls -> 1000 mB tar, the bucket recipe's rate in a basin.
// Rhino-safe; skipped with a console warning if an item or fluid is missing.
ServerEvents.recipes(function (event) {
    var C = global.GH_PROGRESSION
    if (!C || !C.tarCompactedFromSouls) return
    if (!Platform.isLoaded('tarbound') || !Platform.isLoaded('create')) return
    if (!Item.exists('tarbound:weakened_soul') || !Fluid.exists('tarbound:tar')) {
        console.warn('[gearwrights] tarCompactedFromSouls skipped: tarbound:weakened_soul or tarbound:tar missing')
        return
    }

    event.custom({
        type: 'create:compacting',
        ingredients: [
            { item: 'tarbound:weakened_soul' }, { item: 'tarbound:weakened_soul' },
            { item: 'tarbound:weakened_soul' }, { item: 'tarbound:weakened_soul' }
        ],
        results: [{ amount: 1000, id: 'tarbound:tar' }],
        heat_requirement: 'heated'
    }).id('gearwrights:tar/compact_weakened_souls')
})
