// Blight Residue (switch: blightResidue in startup_scripts/gh_progression_config.js)
// Rhino-safe; every recipe is skipped with a console warning if an item is missing.
//
// Drop (data, worldgen/kubejs_base): neoforge global loot modifier gearwrights:blight_residue adds the table
// gearwrights:blight/residue when a mob dies to the Grinder Head (damage type tag gearwrights:blight_grinder =
// blightworks:grinder) while it carries the blightworks:blighted effect (spawned by Grave Loam). Table: 60% one Blight
// Residue; 4% the mob's head (zombie/husk -> zombie head, skeleton/stray/bogged -> skeleton skull, creeper -> creeper head).
// Grave Loam needs Witherbile (wither skeletons), so this starts after the Nether.
//
// One farm, three sides - the player picks which machine the residue goes into:
//   Spirits (Tarbound)  Create haunting (fan through soul fire): residue -> 75% weakened soul (-> tar, 62_tarbound_create.js)
//   Blood (Neo Vitae)   Alchemy Table, 6 residue + 500 LP, orb tier 2: Spiritus Essence holding 5 will. Kept low so the
//                       Sentient weapons stay the main source of will.
//   Guild (EnderIO)     SAG Mill: residue -> 2 bone meal, 4% zombie head, 4% skeleton skull (Zombie Electrode /
//                       Skeletal Contractor parts)
ServerEvents.recipes(function (event) {
    var C = global.GH_PROGRESSION
    if (!C || !C.blightResidue) return
    var R = 'gearwrights:blight_residue'
    if (!Item.exists(R)) {
        console.warn('[gearwrights] blightResidue skipped: ' + R + ' not registered (startup_scripts/registry.js)')
        return
    }

    if (Platform.isLoaded('tarbound') && Item.exists('tarbound:weakened_soul')) {
        event.custom({
            type: 'create:haunting',
            ingredients: [{ item: R }],
            results: [{ id: 'tarbound:weakened_soul', chance: 0.75 }]
        }).id('gearwrights:blight/residue_haunting')
    } else console.warn('[gearwrights] blightResidue haunting skipped: tarbound:weakened_soul missing')

    if (Platform.isLoaded('neovitae') && Item.exists('neovitae:base_spiritus_soul_raw')) {
        event.custom({
            type: 'neovitae:alchemytable',
            input: [{ item: R }, { item: R }, { item: R }, { item: R }, { item: R }, { item: R }],
            output: { count: 1, id: 'neovitae:base_spiritus_soul_raw', components: { 'neovitae:spiritus_amount': 5.0 } },
            syphon: 500,
            ticks: 200,
            upgradeLevel: 2
        }).id('gearwrights:blight/residue_spiritus')
    } else console.warn('[gearwrights] blightResidue spiritus skipped: neovitae:base_spiritus_soul_raw missing')

    if (Platform.isLoaded('enderio')) {
        event.custom({
            type: 'enderio:sag_milling',
            energy: 2400,
            input: { item: R },
            outputs: [
                { item: { count: 2, id: 'minecraft:bone_meal' } },
                { chance: 0.04, item: { count: 1, id: 'minecraft:zombie_head' } },
                { chance: 0.04, item: { count: 1, id: 'minecraft:skeleton_skull' } }
            ]
        }).id('gearwrights:blight/residue_sag_milling')
    }
})
