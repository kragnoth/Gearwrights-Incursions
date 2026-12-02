// Crops -> fuel and farm chains (switch: cropFuels in startup_scripts/gh_progression_config.js)
// Additive only: no recipe is removed. Rhino-safe; every recipe is skipped with a console warning if an item is missing.
//
// Creative Engineering's Diesel Engine burns ethanol, wine, plant oil (engine_fuels tags), and its fermenter already takes
// wheat, apples, beetroot, sugar cane, potatoes, sweet berries, glow berries and honey. Cog & Cultivar breeds the crops
// (it adds no produce of its own), so this fills in the crops the fermenter skipped and gives Cultivar's own leftovers a job:
//  1. Fermenting (CE fermenter, 250 mB water, 400 t, same rates as CE's own): 4 carrots -> 250 mB ethanol;
//     4 rice (#c:crops/rice: Farmer's Delight rice, My Nether's Delight ghasmati) -> 250 mB ethanol;
//     8 melon slices -> 250 mB wine (counts as ethanol fuel).
//  2. Plant oil: compacting 4 Cultivar seed meal -> 250 mB plant oil (CE presses 4 #c:seeds for the same; Cultivar's
//     seeds aren't in #c:seeds, and crushing one seed gives ~1.5 meal, so the crushing step is worth a little extra).
//  3. Neo Vitae's Plant Oil (alchemy ingredient, 2 wheat + bone meal + 100 LP on the Alchemy Table): Create mixing
//     250 mB plant oil + bone meal -> 1, so a farm feeds the alchemy table without blood.
//  4. Farmer's Delight Organic Compost: mixing dirt + 2 Cultivar compost + 2 straw -> 1 (FD's own: dirt, 2 rotten flesh,
//     2 straw, 4 bone meal; Cultivar compost is already dirt + bone meal + rotten flesh).
// NOT done on purpose: Cultivar's sulfur dust is kept out of #c:dusts/sulfur - Cultivar mills 1 gunpowder into 2 sulfur
// dust and CE mixes sulfur into 3 gunpowder, so tagging it would multiply gunpowder.
ServerEvents.recipes(function (event) {
    var C = global.GH_PROGRESSION
    if (!C || !C.cropFuels) return

    function exists(items, label) {
        for (var i = 0; i < items.length; i++) {
            if (!Item.exists(items[i])) {
                console.warn('[gearwrights] cropFuels ' + label + ' skipped: missing item ' + items[i])
                return false
            }
        }
        return true
    }

    // ---- 1. fermenting -------------------------------------------------------------------------------------------
    if (Platform.isLoaded('creativeengineering')) {
        var ferments = [
            { id: 'carrot', ing: { item: 'minecraft:carrot', count: 4 }, out: 'creativeengineering:ethanol' },
            { id: 'rice', ing: { tag: 'c:crops/rice', count: 4 }, out: 'creativeengineering:ethanol' },
            { id: 'melon', ing: { item: 'minecraft:melon_slice', count: 8 }, out: 'creativeengineering:wine' }
        ]
        ferments.forEach(function (f) {
            if (!Fluid.exists(f.out)) {
                console.warn('[gearwrights] cropFuels ferment ' + f.id + ' skipped: missing fluid ' + f.out)
                return
            }
            event.custom({
                type: 'creativeengineering:fermenting',
                ingredients: [f.ing],
                fluid: { fluid: 'minecraft:water', amount: 250 },
                result: { id: f.out, amount: 250 },
                time: 400
            }).id('gearwrights:crop_fuels/ferment_' + f.id)
        })
    }

    // ---- 2. plant oil from seed meal -----------------------------------------------------------------------------
    if (Platform.isLoaded('cultivar') && Platform.isLoaded('creativeengineering') && exists(['cultivar:seed_meal'], 'plant oil')
        && Fluid.exists('creativeengineering:plant_oil')) {
        event.custom({
            type: 'create:compacting',
            ingredients: [
                { item: 'cultivar:seed_meal' }, { item: 'cultivar:seed_meal' },
                { item: 'cultivar:seed_meal' }, { item: 'cultivar:seed_meal' }
            ],
            results: [{ id: 'creativeengineering:plant_oil', amount: 250 }]
        }).id('gearwrights:crop_fuels/plant_oil_from_seed_meal')
    }

    // ---- 3. Neo Vitae plant oil from the fluid -------------------------------------------------------------------
    if (Platform.isLoaded('neovitae') && Fluid.exists('creativeengineering:plant_oil') && exists(['neovitae:plant_oil'], 'neovitae plant oil')) {
        event.custom({
            type: 'create:mixing',
            ingredients: [
                { item: 'minecraft:bone_meal' },
                { type: 'neoforge:single', amount: 250, fluid: 'creativeengineering:plant_oil' }
            ],
            results: [{ id: 'neovitae:plant_oil' }]
        }).id('gearwrights:crop_fuels/neovitae_plant_oil')
    }

    // ---- 4. organic compost from Cultivar compost ----------------------------------------------------------------
    if (exists(['cultivar:compost', 'farmersdelight:straw', 'farmersdelight:organic_compost'], 'organic compost')) {
        event.custom({
            type: 'create:mixing',
            ingredients: [
                { item: 'minecraft:dirt' },
                { item: 'cultivar:compost' }, { item: 'cultivar:compost' },
                { item: 'farmersdelight:straw' }, { item: 'farmersdelight:straw' }
            ],
            results: [{ id: 'farmersdelight:organic_compost' }]
        }).id('gearwrights:crop_fuels/organic_compost')
    }
})
