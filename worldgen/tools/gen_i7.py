#!/usr/bin/env python3
"""Pass I-7: biome overrides back to base (Kragnoth: "reset to base").

One-shot migration of hand-made data in worldgen/kubejs_base (idempotent, not part of the regen order). Base = what the
override replaces: vanilla + Vanilla Backport + Geophilic (root + 1.21 overlay) + Geophilic Backport, or the mod jar.
  - every biome override: temperature, downfall, effects, spawners, spawn costs, creature_spawn_probability, carvers
    and features taken from base (Geophilic tree sets, ground cover, diamonds, mob spawns, climate);
  - KEEP: features the Hollow ADDED that are not trees/logs or desert/badlands cover (RU grass/flower/shrub patches,
    rocks, icicles, moss, beach fossils) stay in for now; they are listed for Kragnoth's approval;
  - overrides left identical to base are deleted, as are biome modifiers identical to the mod's own once their
    gearwrights:trees/* wrappers are unwrapped, and every gearwrights:trees/* wrapper nothing references any more.

usage: python3 -I worldgen/tools/gen_i7.py <instance mods dir> <vanilla server resources jar> [--strip-all]
(--strip-all = pass I-8: nothing kept, every override equal to base is deleted)
"""
import json, os, re, sys, glob, zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_i6 import originals, save  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, "kubejs_base", "data")
TREES = os.path.join(BASE, "gearwrights", "worldgen", "placed_feature", "trees")
WRAP = re.compile(r"gearwrights:trees/(?!ru_expansion/|geophilic/)([a-z0-9_]+)/")
DRY = {"desert", "badlands", "eroded_badlands", "wooded_badlands"}
MOD_JARS = ("atmospheric", "autumnity", "environmental", "regions-unexplored", "windswept")


def unwrap(text):
    return WRAP.sub(lambda m: m.group(1) + ":", text)


STRIP_ALL = "--strip-all" in sys.argv  # I-8: Kragnoth dropped the remaining additions too


def keep_added(feat, biome):
    if STRIP_ALL:
        return False
    if feat.startswith("minecraft:") and not feat.startswith("minecraft:fossil"):
        return False  # vanilla stand-ins for Geophilic's own patches
    if feat.startswith("gearwrights:trees/") or "/tree/" in "/" + feat.split(":", 1)[1] + "/":
        return False
    if biome in DRY:
        return False
    return True


def mod_files(mods, kind):
    out = {}
    for j in sorted(os.listdir(mods)):
        if not j.endswith(".jar") or not j.lower().startswith(MOD_JARS):
            continue
        with zipfile.ZipFile(os.path.join(mods, j)) as z:
            for n in z.namelist():
                if n.startswith("data/") and f"/{kind}/" in n and n.endswith(".json"):
                    out[n[5:]] = json.loads(z.read(n))
    return out


def main():
    mods, vanilla = sys.argv[1], sys.argv[2]
    orig = originals(mods, vanilla)
    deleted, kept_report = [], {}
    for f in sorted(glob.glob(f"{BASE}/*/worldgen/biome/*.json")):
        ns, name = f[len(BASE) + 1:].split("/")[0], os.path.basename(f)[:-5]
        key = f"{ns}/{name}"
        if key not in orig:
            print("no original:", key)
            continue
        o = orig[key]
        b = json.loads(unwrap(open(f).read()))
        new = json.loads(json.dumps(o))
        base_feats = {x for st in o["features"] for x in st}
        for i, st in enumerate(b["features"]):
            for feat in st:
                if feat not in base_feats and keep_added(feat, name):
                    while len(new["features"]) <= i:
                        new["features"].append([])
                    new["features"][i].append(feat)
                    kept_report.setdefault(feat, []).append(name if ns == "minecraft" else key)
        if new == o:
            os.remove(f)
            deleted.append(f[len(ROOT) + 1:])
        elif new != b or "gearwrights:trees/" in open(f).read():
            save(f, new)
    for kind in ("neoforge/biome_modifier", "lithostitched/worldgen_modifier"):
        jar = mod_files(mods, kind)
        for f in sorted(glob.glob(f"{BASE}/*/{kind}/**/*.json", recursive=True)):
            text = open(f).read()
            if "gearwrights:trees/" not in text:
                continue
            j = json.loads(unwrap(text))
            if jar.get(f[len(BASE) + 1:]) == j:
                os.remove(f)
                deleted.append(f[len(ROOT) + 1:])
            else:
                save(f, j)
    # wrappers nobody references any more
    refs = ""
    for d in ("kubejs_base", "datapack", "user_overrides"):
        for f in glob.glob(os.path.join(ROOT, d, "**", "*.json"), recursive=True):
            if not f.startswith(TREES) and not f.endswith("/util/nothing.json"):
                refs += open(f).read()
    for f in sorted(glob.glob(f"{TREES}/**/*.json", recursive=True)):
        rid = "gearwrights:trees/" + f[len(TREES) + 1:-5]
        if f'"{rid}"' not in refs:
            os.remove(f)
            deleted.append(f[len(ROOT) + 1:])
    nothing = os.path.join(BASE, "gearwrights", "worldgen", "placed_feature", "util", "nothing.json")
    if os.path.exists(nothing) and '"gearwrights:util/nothing"' not in refs:
        os.remove(nothing)
        deleted.append(nothing[len(ROOT) + 1:])
    for d, _, fs in sorted(os.walk(BASE, topdown=False)):
        if not fs and not os.listdir(d):
            os.rmdir(d)
    print(f"deleted {len(deleted)} files")
    with open("/tmp/i7_deleted.txt", "w") as fh:
        fh.write("\n".join(deleted) + "\n")
    with open("/tmp/i7_kept.json", "w") as fh:
        json.dump(kept_report, fh, indent=1)
    for feat, bs in sorted(kept_report.items()):
        print(f"kept {feat}: {', '.join(bs)}")


if __name__ == "__main__":
    main()
