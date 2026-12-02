// kubejs/startup_scripts/zinc_dust.js
StartupEvents.registry('item', event => {
    // Register zinc_dust
    event.create('arkaneworx:zinc_dust')
    .displayName('Zinc Dust')
    .tag('c:dusts')
    .tag('c:dusts/zinc');

    event.create('arkaneworx:concrete_pile')
    .displayName('Pile of Concrete Dust');

    // Blightworks: dropped by blighted (Grave Loam) mobs killed by a Grinder Head; processed in
    // server_scripts/unification/blight_residue.js (switch blightResidue)
    event.create('gearwrights:blight_residue')
    .displayName('Blight Residue');

    // CE steel quenched in Neo Vitae's Essentia Vitae (server_scripts/progression/63_industry_crossovers.js, switch sanguineSteel)
    event.create('gearwrights:sanguine_steel_ingot')
    .displayName('Sanguine Steel Ingot')
    .tag('c:ingots')
    .tag('c:ingots/sanguine_steel');
});
