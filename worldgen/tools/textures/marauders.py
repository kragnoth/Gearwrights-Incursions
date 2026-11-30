#!/usr/bin/env python3
"""marauders.py - living-skinned versions of the Hollow Dead combo zombies, as the start of the Marauders pack.

usage: python3 -I worldgen/tools/textures/marauders.py <HollowDead_ZombieCombos.zip> <HumanEraVillagersIllagers3.91.6.zip> <out dir>
Writes <out dir>/Marauders.zip (resource pack) and <out dir>/marauders_preview.png (dead row above, living row below).
Both inputs are third-party/personal-use packs: keep them in worldgen/reference/ (gitignored), never in git.

How a dead combo becomes a living one:
1. skins_manifest.csv in the combo pack lists each skin's sources. Human Era ships every villager twice
   (zombie_villager/<x>.png and villager/<x>.png, same outfit, same UVs; also the type/ and profession/ overlays).
   For every pixel of a combo, if one of its zombie-villager sources has exactly that colour at that spot, the pixel takes
   the living villager's colour there. That undoes the dead skin without knowing how the combo was cut up.
2. Pixels from sources with no living twin (and any pallid/grey/teal/lilac pixel on spots that are skin on most Human
   Era villagers) (Human Era's plain zombies, Excalibur zombies, a few letter-named Human Era
   files) that are still zombie-coloured (green/grey-green skin) take a living skin tone of the same lightness, from the
   skin ramp learned in step 1 for that combo (or a default ramp).
3. Glowing-eye emissive textures (*_e, *_emit) are dropped. Models (.jem), random-texture .properties and file names are
   copied unchanged, so variant numbers match the combo pack. Clothes, tatters, kelp and dust stay.
"""
import colorsys, csv, io, re, sys, zipfile
from collections import Counter
from pathlib import Path
from PIL import Image

R = "assets/minecraft/optifine/random/entity/"


def load(z, name, size):
    try:
        im = Image.open(io.BytesIO(z.read(name))).convert("RGBA")
    except KeyError:
        return None
    return im if im.size == size else im.resize(size, Image.NEAREST)


def pairs_for(recipe, he, size):
    """(zombie source, living twin or None) images named in one recipe."""
    out = []
    for kind, f in re.findall(r"(he_zv|he_z)/(\S+?\.png)", recipe):
        if kind == "he_zv":
            out.append((load(he, R + "zombie_villager/" + f, size),
                        load(he, R + "villager/" + f.replace("zombie_villager", "villager"), size)))
        else:
            out.append((load(he, R + "zombie/" + f, size) or load(he, "assets/minecraft/textures/entity/zombie/" + f, size), None))
    for kind, f in re.findall(r"\b(type|prof):(\S+)", recipe):
        sub = "type" if kind == "type" else "profession"
        out.append((load(he, f"{R}zombie_villager/{sub}/{f}.png", size), load(he, f"{R}villager/{sub}/{f}.png", size)))
    return [(a, b) for a, b in out if a is not None]


def hls(c):
    return colorsys.rgb_to_hls(*(v / 255 for v in c))


def zombie_skin(c):
    h, l, s = hls(c)
    return .15 <= h <= .55 and s >= .08 and .1 <= l <= .85


def human_skin(c):
    h, l, s = hls(c)
    return (h <= .12 or h >= .97) and s >= .15 and .15 <= l <= .85


def unnatural(c):
    """Dead skin seen in the combos: green/teal/grey/blue-grey/lilac/pallid. Not eyes (very dark) or human tones."""
    h, l, s = hls(c)
    return not human_skin(c) and .14 <= l <= .9


def skin_mask(he, size, share=.5):
    """Texture spots that are skin on most Human Era villagers (zombie skin there, living skin in the twin)."""
    cnt, n = Counter(), 0
    names = set(he.namelist())
    for i in range(0, 200):
        a, b = f"{R}zombie_villager/zombie_villager{i}.png", f"{R}villager/villager{i}.png"
        if a not in names or b not in names: continue
        A, B = load(he, a, size).load(), load(he, b, size).load(); n += 1
        for y in range(size[1]):
            for x in range(size[0]):
                if A[x, y][3] and B[x, y][3] and A[x, y] != B[x, y] and zombie_skin(A[x, y][:3]) and human_skin(B[x, y][:3]):
                    cnt[(x, y)] += 1
    return {p for p, c in cnt.items() if c >= share * n}


DEFAULT_RAMP = [(0.3, (98, 66, 50)), (0.45, (140, 96, 72)), (0.6, (176, 128, 96)), (0.72, (198, 150, 116))]


def fit(ramp):
    """Living skin model for one combo from its (dead lightness, living colour) pairs: average hue/saturation, and a
    straight-line map from dead to living lightness, so the dead skin's shading and texture carry over."""
    hs = [hls(c) for _, c in ramp]
    h = sum(x[0] for x in hs) / len(hs); s = sum(x[2] for x in hs) / len(hs)
    dl = [d for d, _ in ramp]; ll = [x[1] for x in hs]
    md, ml = sum(dl) / len(dl), sum(ll) / len(ll)
    var = sum((d - md) ** 2 for d in dl)
    k = max(.35, min(.9, sum((d - md) * (l - ml) for d, l in zip(dl, ll)) / var)) if var > 1e-6 else .7
    return h, s, md, ml, k


def tone(model, l):
    h, s, md, ml, k = model
    r, g, b = colorsys.hls_to_rgb(h, max(.08, min(.85, ml + (l - md) * k)), s)
    return (round(r * 255), round(g * 255), round(b * 255))


def living(im, pairs, stats, mask):
    px = im.load(); W, H = im.size
    srcs = [(a.load(), b.load() if b else None) for a, b in pairs]
    ramp = []
    for y in range(H):
        for x in range(W):
            c = px[x, y]
            if c[3] == 0: continue
            for zp, lp in srcs:
                if zp[x, y] == c:
                    if lp and lp[x, y][3] > 0:
                        if lp[x, y] != c:
                            px[x, y] = lp[x, y]; stats["twin"] += 1
                            if zombie_skin(c[:3]) and not zombie_skin(lp[x, y][:3]): ramp.append((hls(c[:3])[1], lp[x, y][:3]))
                        break
                    break
            else:
                continue
    model = fit(ramp if len(ramp) >= 8 else DEFAULT_RAMP)
    for y in range(H):
        for x in range(W):
            c = px[x, y]
            if c[3] and (zombie_skin(c[:3]) or ((x, y) in mask and unnatural(c[:3]))):
                px[x, y] = tone(model, hls(c[:3])[1]) + (c[3],); stats["tone"] += 1
    return im


def main():
    combo, he, out = zipfile.ZipFile(sys.argv[1]), zipfile.ZipFile(sys.argv[2]), Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    recipes = {f"{r['texture']}{'' if r['variant'] == '1' else r['variant']}": r["recipe"]
               for r in csv.DictReader(io.StringIO(combo.read("skins_manifest.csv").decode()))}
    stats = Counter(); before, after = [], []; masks = {}
    zp = out / "Marauders.zip"
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("pack.mcmeta", '{\n  "pack": {\n    "pack_format": 34,\n    "description": "\\u00a76Marauders \\u00a77- living '
                   'skins for zombies (Gearwright\'s Incursions)"\n  }\n}\n')
        for n in combo.namelist():
            if n.endswith("/") or n in ("pack.mcmeta", "skins_manifest.csv"): continue
            if re.search(r"_e\.png$|_emit\.png$", n):
                stats["emissive_dropped"] += 1; continue
            if n.endswith(".png") and "/entity/zombie/" in n:
                im = Image.open(io.BytesIO(combo.read(n))).convert("RGBA")
                key = n.rsplit("/", 1)[1][:-4]
                pairs = pairs_for(recipes.get(key, ""), he, im.size)
                keep = len(before) < 10 and key in ("zombie2", "zombie7", "zombie12", "zombie60", "zombie150", "zombie33",
                                                     "husk3", "husk12", "drowned5", "drowned20")
                if keep: before.append(im.copy())
                if im.size not in masks: masks[im.size] = skin_mask(he, im.size)
                im = living(im, pairs, stats, masks[im.size])
                if keep: after.append(im.copy())
                b = io.BytesIO(); im.save(b, "PNG"); z.writestr(n, b.getvalue()); stats["textures"] += 1
            elif n.endswith(".properties"):
                z.writestr(n, combo.read(n).decode("utf-8", "replace").replace("Hollow Dead", "Marauders"))
            else:
                z.writestr(n, combo.read(n))
        z.writestr("skins_manifest.csv", combo.read("skins_manifest.csv"))
    sheet = Image.new("RGBA", (len(before) * 130, 262), (40, 40, 40, 255))
    for i, (a, b) in enumerate(zip(before, after)):
        sheet.paste(a, (i * 130, 0), a); sheet.paste(b, (i * 130, 132), b)
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(out / "marauders_preview.png")
    print(f"{dict(stats)}; wrote {zp}")


if __name__ == "__main__":
    main()
