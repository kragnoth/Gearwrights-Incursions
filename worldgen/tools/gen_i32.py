"""Pass I-32 (sanguine_rot rewritten by gen_i35.py since I-35): corruption visions for Wasteland Vision (kskills_perks [corruption_visions] locks players into them).

  python3 -I worldgen/tools/gen_i32.py      -> pack/overrides/config/wastelandvision/visions/{thaumic_taint,sanguine_rot}/

Both are LIGHT overlays in the soot_and_tar mould (every block keeps its own model and most of its colour) plus blighted
patches where the corruption has really taken hold. No new art: recolour sets, decals, plant rules and atmosphere.
  thaumic_taint - Thaumaturge warp/flux: violet taint seeping through stone and bark, purple-shot canopies; blight patches
                  are full taint (Thaumaturge's own taint log / fibre / growth textures, bare violet canopies, purple soil),
                  drifting reverse-portal motes and witch sparks, a violet haze.
  sanguine_rot  - NeoVitae blood magic: blood drips down masonry and bark, rust-red foliage; blight patches are blood-soaked
                  (black-red bark, bare crimson canopies, crimson soil, crimson roots), crimson spores, a red haze.
"""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "pack/overrides/config/wastelandvision/visions"
SKIP = ["create", "framedblocks", "copycats", "chipped_framed", "sophisticatedstorage", "sophisticatedbackpacks"]
LEAVES = ["*:block/*leaves*", "*:block/*foliage*", "*:block/*needles*"]
BARK = ["*:block/*_log*", "*:block/*_bark*", "*:block/*_wood*", "*:block/*_branch*", "*:block/*_stem*", "*:block/*/log/*"]
STRIPPED = ["*:block/stripped*", "*:block/*/stripped*"]
PLANKS = ["*:block/*planks*", "*:block/*_door_top*", "*:block/*_door_bottom*", "*:block/*_trapdoor*", "*:block/barrel*", "*:block/*/planks/*"]
MASONRY = ["*:block/stone", "*:block/smooth_stone*", "*:block/*cobblestone*", "*:block/*bricks*", "*:block/*brick", "*:block/*_tiles*",
           "*:block/*andesite*", "*:block/*diorite*", "*:block/*granite*", "*:block/*terracotta*", "*:block/*concrete*",
           "*:block/*tuff*", "*:block/calcite", "*:block/packed_mud", "*:block/*chiseled_stone*", "*:block/*stone_decoration/*"]
GROUND = ["*:block/*grass*", "*:block/*fern*", "*:block/dirt", "*:block/coarse_dirt", "*:block/podzol*", "*:block/rooted_dirt",
          "*:block/moss*", "*:block/*flower*", "*:block/*tulip*", "*:block/dandelion", "*:block/poppy", "*:block/blue_orchid",
          "*:block/allium", "*:block/azure_bluet", "*:block/oxeye_daisy", "*:block/cornflower", "*:block/lily_of_the_valley",
          "*:block/lilac*", "*:block/rose_bush*", "*:block/peony*", "*:block/*bush*"]
SOIL = ["*:block/grass_block_top", "*:block/grass_block_side", "*:block/dirt", "*:block/coarse_dirt", "*:block/podzol*",
        "*:block/rooted_dirt", "*:block/moss_block"]
BLIGHT = {"percent": 25, "scale": 16}


def vision(v):
    b = lambda **k: {**BLIGHT, **k}
    rules = [
        {"_comment": "The Nether keeps its fungus wood.", "if": {"id_contains": ["crimson", "warped"]}, "then": "keep"},
        {"_comment": "Corruption mods' own blocks are already corrupted.", "if": {"namespace": "thaumaturge"}, "then": "keep"},
        {"if": {"namespace": "neovitae"}, "then": "keep"},
        {"if": {"blocks": ["minecraft:short_grass"], "occludes": False}, "then": "plant", "visible_percent": 100,
         "standins": v["grass"], "blight": b(visible_percent=85, standins=v["grass_blight"])},
        {"if": {"blocks": ["minecraft:tall_grass", "minecraft:fern", "minecraft:large_fern"], "occludes": False}, "then": "plant",
         "visible_percent": 100, "standins": v["grass"], "tall": {"id": "self", "chance": 80},
         "blight": b(visible_percent=80, standins=v["grass_blight"], tall={"id": "self", "chance": 30})},
        {"if": {"blocks": ["#minecraft:small_flowers", "#minecraft:tall_flowers"], "occludes": False, "not_blocks": ["minecraft:wither_rose"]},
         "then": "plant", "visible_percent": 100, "standins": v["flowers"], "tall": {"id": "self", "chance": 85},
         "blight": b(visible_percent=70, standins=v["flowers_blight"], tall={"id": "self", "chance": 40})},
        {"if": {"blocks": ["#minecraft:leaves"]}, "then": "retexture", "recolor": "foliage", "tint": "keep",
         "blight": b(recolor=["blight_leaves"], tint="drop")},
        {"if": {"blocks": ["#minecraft:logs"]}, "then": "retexture", "recolor": ["stripped", "bark"],
         "blight": b(**v["blight_logs"])},
        {"if": {"blocks": ["#minecraft:planks", "#minecraft:wooden_stairs", "#minecraft:wooden_slabs", "#minecraft:wooden_fences",
                           "#minecraft:fence_gates", "#minecraft:wooden_doors", "#minecraft:wooden_trapdoors",
                           "#minecraft:wooden_buttons", "#minecraft:wooden_pressure_plates", "#c:barrels/wooden"],
                "not_id_contains": ["copycat"], "not_namespaces": SKIP}, "then": "retexture", "recolor": "woodwork"},
        {"_comment": "Ground: a light touch, blighted patches fully corrupted.",
         "if": {"blocks": ["minecraft:grass_block", "#minecraft:dirt", "minecraft:moss_block", "minecraft:moss_carpet",
                           "#minecraft:replaceable_by_trees", "#minecraft:saplings"],
                "not_blocks": ["#minecraft:leaves", "minecraft:water", "minecraft:seagrass", "minecraft:tall_seagrass"],
                "not_namespaces": SKIP}, "then": "retexture", "recolor": "growth", "tint": "keep",
         "blight": b(recolor=["blight_soil", "growth"], tint="drop")},
        {"if": {"id_contains": ["stone", "brick", "cobble", "andesite", "diorite", "granite", "tuff", "calcite", "terracotta",
                                "concrete", "tiles"], "not_id_contains": ["ore", "redstone", "glowstone", "copycat", "lodestone"],
                "not_namespaces": SKIP}, "then": "retexture", "recolor": "masonry"},
        {"_comment": "FALLBACK: untagged trunks.", "if": {"id_ends_with": ["_log", "_wood", "_bark", "_branch", "_branches", "_stem"],
         "not_id_contains": ["coral", "copycat", "mushroom", "melon", "pumpkin"], "not_namespaces": SKIP},
         "then": "retexture", "recolor": ["stripped", "bark"], "blight": b(**v["blight_logs"])},
        {"_comment": "FALLBACK: foliage outside #leaves.", "if": {"id_contains": ["leaves", "foliage", "needles"],
         "not_id_contains": ["coral", "copycat"], "not_namespaces": SKIP}, "then": "retexture", "recolor": "foliage",
         "tint": "keep", "blight": b(recolor=["blight_leaves"], tint="drop")},
    ]
    decal = v["decal"]
    sets = {
        "foliage": {"sprites": LEAVES, "saturation": 0.8, "brightness": 0.9, "stain": {**v["leaf_stain"], "clump": 4},
                    "variants": 3, "variant_spread": 0.7},
        "blight_leaves": {"sprites": LEAVES, "palettes": v["leaf_palettes"], "weights": [5, 3, 2], "clump": 4,
                          "knockout": 0.45, "contrast": 0.9},
        "bark": {"sprites": BARK, "saturation": 0.85, "brightness": 0.9, "variants": 2, "variant_spread": 0.5, "decal": decal},
        "stripped": {"sprites": STRIPPED, "saturation": 0.85, "brightness": 0.92, "decal": decal},
        "blight_bark": {"sprites": BARK + STRIPPED, "palette": v["bark_palette"], "contrast": 0.9, "decal": decal},
        "woodwork": {"sprites": PLANKS, "saturation": 0.85, "brightness": 0.92, "decal": decal},
        "growth": {"sprites": GROUND, "saturation": 0.85, "brightness": 0.95, "stain": {**v["ground_stain"], "clump": 3}},
        "blight_soil": {"sprites": SOIL, "palette": v["soil_palette"], "mix": 0.8, "contrast": 0.9},
        "masonry": {"sprites": MASONRY, "saturation": 0.9, "brightness": 0.93, "decal": decal, "variants": 3, "variant_spread": 0.7},
    }
    return {
        "name": v["name"], "description": v["description"], "lock_only": True,
        "_readme": "Generated by gearwrights-incursions worldgen/tools/gen_i32.py. Locked on by kskills_perks [corruption_visions].",
        "standins": v.get("standins", {}),
        "recolor_sets": sets,
        "decals": {decal: v["decal_def"]},
        "plants": {"visible_percent": 100, "hide_hidden_outlines": True},
        "hazards": {"marker": "minecraft:wither_rose", "blocks": [], "ignore": []},
        "atmosphere": v["atmosphere"],
        "variation": {"scale": 8, "jitter": 0.3, "grime": {"strength": 0.08, "scale": 10, "coverage": 0.4, "color": v["grime"]}},
        "rules": rules,
    }


THAUMIC = {
    "name": "Thaumic Taint", "description": "Warp has its hooks in you: violet taint seeps through stone and bark, canopies "
    "run purple, and where the flux is thick the land is fully tainted.",
    "standins": {
        "taint_fibre": {"type": "cross", "textures": {"cross": "thaumaturge:block/taint_fibre"}},
        "taint_growth": {"type": "cross", "textures": {"cross": "thaumaturge:block/taint_growth_2"}},
        "taint_stalk": {"type": "cross", "textures": {"cross": "thaumaturge:block/taint_spore_stalk_1"}},
    },
    "grass": [{"id": "self", "weight": 78}, {"id": "taint_fibre", "weight": 16}, {"id": "minecraft:dead_bush", "weight": 6}],
    "grass_blight": [{"id": "taint_fibre", "weight": 45}, {"id": "taint_growth", "weight": 30}, {"id": "taint_stalk", "weight": 10},
                     {"id": "self", "weight": 15}],
    "flowers": [{"id": "self", "weight": 80}, {"id": "taint_growth", "weight": 20}],
    "flowers_blight": [{"id": "taint_growth", "weight": 55}, {"id": "taint_stalk", "weight": 25}, {"id": "self", "weight": 20}],
    "blight_logs": {"textures": {"*:block/*_log_top*": "thaumaturge:block/taint_log_top", "*:block/*_log*": "thaumaturge:block/taint_log_0"},
                    "recolor": ["blight_bark"]},
    "leaf_stain": {"color": "#3a1752", "coverage": 0.22, "strength": 0.5},
    "leaf_palettes": [["#1a0b24", "#331646", "#53246e", "#7a3a96", "#a35cbc"], ["#170d1f", "#2c1a3b", "#47295c", "#683e80", "#8d58a3"],
                      ["#200a1c", "#3b1434", "#5e2253", "#843574", "#ab4f96"]],
    "bark_palette": ["#120a18", "#22142c", "#352043", "#4b2e5c", "#634078"],
    "ground_stain": {"color": "#3b1a4f", "coverage": 0.12, "strength": 0.5},
    "soil_palette": ["#1b0f22", "#2e1a3a", "#462756", "#5f3672", "#7b4a90"],
    "decal": "taint",
    "decal_def": {"blocks": 16, "pixels": 16, "shades": ["#1c0a28", "#2f1242", "#4a1f63"], "coverage": 0.14, "patch_size": 3,
                  "opacity": 0.6, "drips": 0.35, "drip_min": 6, "drip_max": 30, "floor_coverage": 0.6},
    "atmosphere": {"grass": {"color": "#86699c", "amount": 0.32}, "foliage": {"color": "#7b5d93", "amount": 0.34},
                   "water": {"color": "#4a2a63", "amount": 0.45, "brightness": 0.9}, "sky": {"color": "#8f7ea8", "amount": 0.4},
                   "fog": {"color": "#7e6a96", "amount": 0.45}, "clouds": {"color": "#8b7aa3", "amount": 0.45},
                   "ambient_particles": [{"type": "minecraft:reverse_portal", "probability": 0.0016, "sky_only": True},
                                         {"type": "minecraft:witch", "probability": 0.0004, "sky_only": False}],
                   "fog_distance": 192},
    "grime": "#2a1a33",
}

SANGUINE = {
    "name": "Sanguine Rot", "description": "The blood you've spilled stays with you: it runs down stone and bark, the leaves "
    "rust red, and in places the earth itself is soaked through.",
    "grass": [{"id": "self", "weight": 80}, {"id": "minecraft:crimson_roots", "weight": 14}, {"id": "minecraft:dead_bush", "weight": 6}],
    "grass_blight": [{"id": "minecraft:crimson_roots", "weight": 50}, {"id": "minecraft:dead_bush", "weight": 25}, {"id": "self", "weight": 25}],
    "flowers": [{"id": "self", "weight": 82}, {"id": "minecraft:crimson_roots", "weight": 18}],
    "flowers_blight": [{"id": "minecraft:crimson_roots", "weight": 55}, {"id": "minecraft:dead_bush", "weight": 20}, {"id": "self", "weight": 25}],
    "blight_logs": {"recolor": ["blight_bark"]},
    "leaf_stain": {"color": "#4a0a0c", "coverage": 0.2, "strength": 0.48},
    "leaf_palettes": [["#1e0606", "#3a0d0b", "#5e1812", "#86281a", "#a8402a"], ["#22100c", "#3e1a12", "#62291a", "#8a3c24", "#ad5634"],
                      ["#1a0507", "#33090e", "#551218", "#7a1d22", "#9e2f30"]],
    "bark_palette": ["#120404", "#240909", "#3a100e", "#521a15", "#6b261c"],
    "ground_stain": {"color": "#3d0808", "coverage": 0.1, "strength": 0.5},
    "soil_palette": ["#1c0907", "#33120d", "#4d1d14", "#6a2a1c", "#8a3a26"],
    "decal": "blood",
    "decal_def": {"blocks": 16, "pixels": 16, "shades": ["#3a0204", "#5a070a", "#7a1012"], "coverage": 0.1, "patch_size": 2.5,
                  "opacity": 0.7, "drips": 0.9, "drip_min": 8, "drip_max": 48, "floor_coverage": 0.5},
    "atmosphere": {"grass": {"color": "#8c6252", "amount": 0.3}, "foliage": {"color": "#7d4e3f", "amount": 0.32},
                   "water": {"color": "#5a0c0c", "amount": 0.55, "brightness": 0.82}, "sky": {"color": "#a07068", "amount": 0.38},
                   "fog": {"color": "#8e5c54", "amount": 0.45}, "clouds": {"color": "#8e625c", "amount": 0.45},
                   "ambient_particles": [{"type": "minecraft:crimson_spore", "probability": 0.004, "sky_only": True}],
                   "fog_distance": 192},
    "grime": "#2a0e0c",
}

for vid, v in (("thaumic_taint", THAUMIC),):   # sanguine_rot: gen_i35.py (I-35)
    d = OUT / vid
    d.mkdir(parents=True, exist_ok=True)
    (d / "vision.json").write_text(json.dumps(vision(v), indent=2) + "\n")
    (d / "pack.mcmeta").write_text(json.dumps({"pack": {"pack_format": 34, "description": f"Wasteland Vision: {v['name']}"}}, indent=2) + "\n")
    print("wrote", d)
