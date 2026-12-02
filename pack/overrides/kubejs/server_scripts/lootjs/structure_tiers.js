// ================================================================
// Gearwright's Incursions - structure loot tiers (Industry on-ramp)
// kubejs/server_scripts/lootjs/structure_tiers.js
//
// Your create_drops.js seeds Create parts into vanilla chests, and the
// global chest pool adds cogs/nuggets everywhere. Nothing seeds the
// Industry tier (Creative Engineering, Caverns & Chasms metals, oil) and your own
// gearwrights landmark/abandoned chests are vanilla-only. This adds:
//
//   TIER A  abandoned homes, camps, cabins, villages  -> cast iron/steel
//           nuggets, carbon-packed iron, tin, silver (starts the CE steel line)
//   TIER B  landmarks (chapel, mine, crypt, tower...) -> silver, blister/
//           steel sheet, steel rod, oil can
//   OIL     Tarbound research sites                    -> seismic survey,
//           core sample, paraffin (points players at Creative Engineering's oil)
//
// Deliberately NOT seeded: steel plates/components, EnderIO parts and
// Create New Age parts - your progression/*.js scripts gate those.
// Same API style as create_drops.js (LootJS 3.x, [min, max] arrays).
// All item and table ids were checked against the pack scrape.
// ================================================================

// Shared tier pools (also used for Thaumaturge's mound crates/urns below)
function tierARemnants(p) {
    p.rolls([0, 1]);
    p.addEntry(LootEntry.of("creativeengineering:cast_iron_nugget", [2, 5]).withWeight(5));
    p.addEntry(LootEntry.of("minecraft:copper_nugget", [2, 5]).withWeight(4));
    p.addEntry(LootEntry.of("creativeengineering:carbon_packed_iron", [1, 2]).withWeight(3));
    p.addEntry(LootEntry.of("creativeengineering:steel_nugget", [1, 3]).withWeight(2));
    p.addEntry(LootEntry.of("caverns_and_chasms:raw_tin", [1, 2]).withWeight(2));
    p.addEntry(LootEntry.of("caverns_and_chasms:silver_nugget", [1, 3]).withWeight(1));
}

function tierBLandmarks(p) {
    p.rolls([1, 2]);
    p.addEntry(LootEntry.of("caverns_and_chasms:silver_ingot", [1, 2]).withWeight(4));   // silver hurts the undead
    p.addEntry(LootEntry.of("caverns_and_chasms:silver_nugget", [3, 6]).withWeight(4));
    p.addEntry(LootEntry.of("creativeengineering:blister_steel_sheet", [1, 2]).withWeight(3));
    p.addEntry(LootEntry.of("creativeengineering:steel_sheet", [1, 2]).withWeight(2));
    p.addEntry(LootEntry.of("creativeengineering:steel_rod", [1, 2]).withWeight(2));
    p.addEntry(LootEntry.of("creativeengineering:oil_can").withWeight(1));
}

// Thaumaturge loot crates/urns (mounds, labyrinth, Outer Lands). Their block tables roll our copies
// reality_incursions:chests/thaumaturge/* (worldgen gen_i71); LootJS only sees the top-level block tables, so the extra
// pools go there. A silk-touched crate drops itself and must not roll these (it could be placed and broken again).
// Block breaks carry no luck (vanilla never sets it), so Luck quality can't act on them: Luck adds whole bonus rolls of
// the crate's own table instead - one at Luck >= 1, another at Luck >= 3.
var THAUM_NOT_SILK = {
    condition: "minecraft:inverted",
    term: { condition: "minecraft:match_tool",
            predicate: { predicates: { "minecraft:enchantments": [{ enchantments: "minecraft:silk_touch", levels: { min: 1 } }] } } }
};
var THAUM_LOOT = [
    { id: "crate_common", tier: "a" }, { id: "urn_common", tier: "a" },
    { id: "crate_uncommon", tier: "b" }, { id: "urn_uncommon", tier: "b" },
    { id: "crate_rare", tier: "b" }, { id: "urn_rare", tier: "b" }
];

LootJS.modifiers(event => {

    // ---------------- Thaumaturge crates / urns ----------------
    THAUM_LOOT.forEach(t => {
        let block = "thaumaturge:blocks/loot_" + t.id;
        let ours = "reality_incursions:chests/thaumaturge/" + t.id;
        event.addTableModifier(block)
        .name("gearwrights_thaum_" + t.id + "_tier")
        .pool(p => {
            p.when(c => c.matchCustomCondition(THAUM_NOT_SILK));
            if (t.tier == "a") tierARemnants(p); else tierBLandmarks(p);
        })
        .pool(p => {
            p.rolls(1);
            p.when(c => {
                c.matchCustomCondition(THAUM_NOT_SILK);
                c.matchPlayerCustom(pl => pl.getLuck() >= 1);
            });
            p.addEntry(LootEntry.reference(ours));
        })
        .pool(p => {
            p.rolls(1);
            p.when(c => {
                c.matchCustomCondition(THAUM_NOT_SILK);
                c.matchPlayerCustom(pl => pl.getLuck() >= 3);
            });
            p.addEntry(LootEntry.reference(ours));
        });
    });

    // ---------------- TIER A ----------------
    event.addTableModifier([
        "gearwrights:chests/abandoned/house",
        "gearwrights:chests/abandoned/workshop",
        "gearwrights:chests/abandoned/study",
        "gearwrights:chests/abandoned/larder",
        "environmental:chests/log_cabin",
        "minecraft:chests/abandoned_camp_common_chest",
        "minecraft:chests/abandoned_camp_secret_chest"
    ])
    .name("gearwrights_tier_a_remnants")
    .pool(p => tierARemnants(p));

    // Vanilla village house chests (Towns & Towers and the abandoned
    // villages fall back to these). The two smith tables are skipped:
    // create_drops.js already handles them.
    event.addTableModifier([
        "minecraft:chests/village/village_armorer",
        "minecraft:chests/village/village_butcher",
        "minecraft:chests/village/village_cartographer",
        "minecraft:chests/village/village_desert_house",
        "minecraft:chests/village/village_fisher",
        "minecraft:chests/village/village_fletcher",
        "minecraft:chests/village/village_mason",
        "minecraft:chests/village/village_plains_house",
        "minecraft:chests/village/village_savanna_house",
        "minecraft:chests/village/village_shepherd",
        "minecraft:chests/village/village_snowy_house",
        "minecraft:chests/village/village_taiga_house",
        "minecraft:chests/village/village_tannery",
        "minecraft:chests/village/village_temple",
        "windswept:chests/village/village_frozen_house"
    ])
    .name("gearwrights_tier_a_villages")
    .pool(p => {
        p.rolls([0, 1]);
        p.addEntry(LootEntry.of("creativeengineering:cast_iron_nugget", [1, 4]).withWeight(4));
        p.addEntry(LootEntry.of("minecraft:copper_nugget", [1, 4]).withWeight(4));
        p.addEntry(LootEntry.of("creativeengineering:steel_nugget", [1, 2]).withWeight(2));
        p.addEntry(LootEntry.of("caverns_and_chasms:silver_nugget", [1, 2]).withWeight(1));
    });

    // Outposts: a little more metal, still ore-grade only.
    event.addTableModifier([
        "minecraft:chests/pillager_outpost",
        "kaisyn:outpost/common/armory"
    ])
    .name("gearwrights_tier_a_outposts")
    .pool(p => {
        p.rolls([0, 2]);
        p.addEntry(LootEntry.of("creativeengineering:carbon_packed_iron", [1, 3]).withWeight(3));
        p.addEntry(LootEntry.of("create:raw_zinc", [1, 2]).withWeight(2));
        p.addEntry(LootEntry.of("creativeengineering:cast_iron_nugget", [2, 5]).withWeight(4));
    });

    // ---------------- TIER B ----------------
    event.addTableModifier([
        "gearwrights:chests/landmark/chapel",
        "gearwrights:chests/landmark/crypt",
        "gearwrights:chests/landmark/cellar",
        "gearwrights:chests/landmark/study",
        "gearwrights:chests/landmark/tower_top"
    ])
    .name("gearwrights_tier_b_landmarks")
    .pool(p => tierBLandmarks(p));

    // Collapsed minehead: ore and survey tools (oil quest needs a core sample).
    event.addTableModifier("gearwrights:chests/landmark/mine")
    .name("gearwrights_tier_b_minehead")
    .pool(p => {
        p.rolls([1, 2]);
        p.addEntry(LootEntry.of("creativeengineering:carbon_packed_iron", [2, 4]).withWeight(4));
        p.addEntry(LootEntry.of("create:raw_zinc", [1, 3]).withWeight(3));
        p.addEntry(LootEntry.of("caverns_and_chasms:raw_silver", [1, 3]).withWeight(3));
        p.addEntry(LootEntry.of("caverns_and_chasms:raw_tin", [1, 3]).withWeight(3));
        p.addEntry(LootEntry.of("minecraft:raw_copper", [1, 2]).withWeight(2));
        p.addEntry(LootEntry.of("creativeengineering:sulfur").withWeight(2));
    });

    // ---------------- OIL ----------------
    event.addTableModifier([
        "tarbound:chests/researcher_cabin",
        "tarbound:chests/drowned_radio",
        "tarbound:chests/charnel_crypt",
        "tarbound:chests/wayside_shrine",
        "tarbound:chests/burned_cabin",
        "tarbound:chests/trapper_cabin"
    ])
    .name("gearwrights_tarbound_oil_hints")
    .pool(p => {
        p.rolls([0, 1]);
        p.addEntry(LootEntry.of("creativeengineering:sulfur").withWeight(3));
        p.addEntry(LootEntry.of("creativeengineering:seismic_probe").withWeight(2));
        p.addEntry(LootEntry.of("creativeengineering:paraffin_wax", [1, 3]).withWeight(3));
        p.addEntry(LootEntry.of("creativeengineering:empty_canister").withWeight(1));
    });

});
