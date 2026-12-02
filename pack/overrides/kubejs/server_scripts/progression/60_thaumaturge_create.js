// Thaumaturge <-> Create (switches in gh_progression_config.js)
// Rhino-safe. Every recipe is skipped with a console warning if an item is missing, so a wrong id never breaks a reload.
//
//  1. thaumPlatesNeedPress   Thaumaturge crafted iron / brass / thaumium / void plates at a crafting table (3 ingots -> 3 plates),
//                            skipping Create's press. The table recipes are removed. Create already presses iron and brass
//                            ingots into sheets (same c:plates tags Thaumaturge's recipes read), so only thaumium and void
//                            metal get new pressing recipes here.
//  2. thaumComplexNeedsPrecision   Complex Mechanism (gates the arcane bore, void siphon and most late infusion recipes) takes
//                            a Create precision mechanism in place of the piston, putting Thaumaturge's late tier after
//                            Create's precision tier.
//  3. thaumClustersCrushable   Ore clusters (previously smelting-only) can be crushed into Create's crushed raw ore, so they
//                            feed washing and its results. 2 crushed per cluster, matching the 2 ingots a cluster smelts to.
//                            Quartz and cinnabar clusters are left alone (no Create crushed form to wash); lead too (no lead
//                            ingot in the pack). Tin/silver crushed ore smelts and washes via unification/tin_silver.js.
ServerEvents.recipes(function (event) {
    var C = global.GH_PROGRESSION
    if (!C) return
    if (!Platform.isLoaded('thaumaturge') || !Platform.isLoaded('create')) return

    function exists(items, label) {
        for (var i = 0; i < items.length; i++) {
            if (!Item.exists(items[i])) {
                console.warn('[gearwrights] ' + label + ' skipped: missing item ' + items[i])
                return false
            }
        }
        return true
    }

    // ---- 1. plates need Create's press ----------------------------------------------------------------------------
    if (C.thaumPlatesNeedPress) {
        var plates = ['iron', 'brass', 'thaumium', 'void']
        plates.forEach(function (m) {
            event.remove({ id: 'thaumaturge:plate_' + m })
        })

        var pressed = [
            { tag: 'c:ingots/thaumium', plate: 'thaumaturge:plate_thaumium', id: 'thaumium' },
            { tag: 'c:ingots/void_metal', plate: 'thaumaturge:plate_void', id: 'void' }
        ]
        pressed.forEach(function (p) {
            if (!exists([p.plate], 'thaumPlatesNeedPress ' + p.id)) return
            event.custom({
                type: 'create:pressing',
                ingredients: [{ tag: p.tag }],
                results: [{ id: p.plate }]
            }).id('gearwrights:progression/thaumaturge_press_' + p.id)
        })
    }

    // ---- 2. complex mechanism needs a precision mechanism ---------------------------------------------------------
    // identical to thaumaturge:arcane_workbench/mechanism_complex except the piston -> create:precision_mechanism
    if (C.thaumComplexNeedsPrecision && exists(['thaumaturge:mechanism_complex', 'create:precision_mechanism'], 'thaumComplexNeedsPrecision')) {
        event.remove({ id: 'thaumaturge:arcane_workbench/mechanism_complex' })
        event.custom({
            type: 'thaumaturge:arcane_workbench_shaped',
            crystals: [{ aspect: 'thaumaturge:ignis' }, { aspect: 'thaumaturge:aqua' }],
            key: {
                M: { item: 'thaumaturge:mechanism_simple' },
                Q: { item: 'create:precision_mechanism' },
                T: { tag: 'c:plates/thaumium' }
            },
            pattern: [' M ', 'TQT', ' M '],
            research: { entry: 'thaumaturge:base_artifice' },
            result: { count: 1, id: 'thaumaturge:mechanism_complex' },
            vis: 50
        }).id('gearwrights:progression/thaumaturge_mechanism_complex')
    }

    // ---- 3. clusters -> Create crushed raw ore ----------------------------------------------------------------------
    if (C.thaumClustersCrushable) {
        var metals = ['iron', 'copper', 'gold', 'silver', 'tin']   // no lead: no mod in the pack makes a lead ingot
        metals.forEach(function (m) {
            var cluster = 'thaumaturge:cluster_' + m
            var crushed = 'create:crushed_raw_' + m
            if (!exists([cluster, crushed], 'thaumClustersCrushable ' + m)) return
            event.custom({
                type: 'create:crushing',
                ingredients: [{ item: cluster }],
                processing_time: 400,
                results: (C.fluxWaste && Item.exists('thaumaturge:tainted_goo')) ? [
                    { count: 2, id: crushed },
                    { chance: 0.75, id: 'create:experience_nugget' },
                    { chance: 0.1, id: 'thaumaturge:tainted_goo' }      // fluxWaste: grinding thaumic ore leaves taint
                ] : [
                    { count: 2, id: crushed },
                    { chance: 0.75, id: 'create:experience_nugget' }
                ]
            }).id('gearwrights:progression/thaumaturge_crush_cluster_' + m)
        })
    }
})
