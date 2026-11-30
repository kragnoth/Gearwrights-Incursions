#!/usr/bin/env python3
"""Pass I-6: undo the Hollow's "dying world" biome look in kubejs_base.

One-shot migration of hand-made data in worldgen/kubejs_base (idempotent, not part of the regen order):
  1. every biome override gets its `effects` (sky/fog/water/grass/foliage colours, ash particle, music)
     restored from the biome it overrides (vanilla + Vanilla Backport + Geophilic overlay, or the mod jar);
  2. the 152 gearwrights:trees/* placed features lose their 20% "nothing" roll (same placement, same tree);
  3. tree features the Hollow dropped outright with no replacement are put back in their decoration step.
Spawners, temperature/downfall, ores and the RU-style tree sets in vanilla biomes are left alone.

usage: python3 -I worldgen/tools/gen_i6.py <instance mods dir> <vanilla server resources jar>
"""
import json, os, sys, glob, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, "kubejs_base", "data")
BIOME_MODS = ("atmospheric", "autumnity", "environmental", "regions-unexplored", "windswept")
# biome -> tree features removed with nothing in their place
RESTORE = {
    "minecraft/river": ["minecraft:trees_water"],
    "minecraft/frozen_river": ["minecraft:trees_water"],
    "minecraft/ice_spikes": ["minecraft:trees_snowy"],
    "minecraft/meadow": ["geophilic:meadow/trees"],
    "minecraft/mushroom_fields": ["minecraft:mushroom_island_vegetation"],
}


def read_biomes(z, prefix=""):
    out = {}
    for n in z.namelist():
        if not n.startswith(prefix + "data/") or "/worldgen/biome/" not in n or not n.endswith(".json"):
            continue
        rel = n[len(prefix) + 5:]
        ns, _, _, name = rel.split("/", 3)
        out[f"{ns}/{name[:-5]}"] = json.loads(z.read(n))
    return out


def save(f, j):
    """Write back in the file's own style (compact one-liners stay compact)."""
    pretty = "\n " in open(f).read(200)
    with open(f, "w") as fh:
        fh.write(json.dumps(j, indent=2) + "\n" if pretty else json.dumps(j, separators=(",", ":")))


def originals(mods, vanilla):
    base = {}
    with zipfile.ZipFile(vanilla) as z:
        base.update(read_biomes(z))
    jars = sorted(os.listdir(mods))
    def jar(prefix):
        return [os.path.join(mods, j) for j in jars if j.lower().startswith(prefix.lower()) and j.endswith(".jar")]
    for m in BIOME_MODS + ("VanillaBackport",):
        for j in jar(m):
            with zipfile.ZipFile(j) as z:
                base.update(read_biomes(z))
    for j in jar("Geophilic v"):  # root data, then the 1.21 (format 48) overlay
        with zipfile.ZipFile(j) as z:
            base.update(read_biomes(z))
            base.update(read_biomes(z, "biomes_1_21/"))
    for j in jar("GeophilicBackported"):
        with zipfile.ZipFile(j) as z:
            base.update(read_biomes(z, "resourcepacks/geophilic_backport/"))
    return base


def main():
    mods, vanilla = sys.argv[1], sys.argv[2]
    orig = originals(mods, vanilla)
    eff = restored = 0
    for f in sorted(glob.glob(f"{BASE}/*/worldgen/biome/*.json")):
        ns = f[len(BASE) + 1:].split("/")[0]
        key = f"{ns}/{os.path.basename(f)[:-5]}"
        if key not in orig:
            print("no original:", key)
            continue
        o, b = orig[key], json.load(open(f))
        changed = False
        if b.get("effects") != o.get("effects"):
            b["effects"] = o["effects"]
            eff += 1
            changed = True
        for feat in RESTORE.get(key, []):
            have = {x for st in b["features"] for x in st}
            if feat in have:
                continue
            step = next(i for i, st in enumerate(o["features"]) if feat in st)
            ost, bst = o["features"][step], b["features"][step]
            prev = [x for x in ost[:ost.index(feat)] if x in bst]
            bst.insert(bst.index(prev[-1]) + 1 if prev else 0, feat)
            restored += 1
            changed = True
        if changed:
            save(f, b)
    trees = 0
    for f in sorted(glob.glob(f"{BASE}/gearwrights/worldgen/placed_feature/trees/**/*.json", recursive=True)):
        j = json.load(open(f))
        feat = j["feature"]
        if (isinstance(feat, dict) and feat.get("type") == "minecraft:random_selector"
                and [x["feature"] for x in feat["config"]["features"]] == ["gearwrights:util/nothing"]):
            j["feature"] = feat["config"]["default"]["feature"]
            save(f, j)
            trees += 1
    print(f"effects restored: {eff}, tree features put back: {restored}, tree skips removed: {trees}")


if __name__ == "__main__":
    main()
