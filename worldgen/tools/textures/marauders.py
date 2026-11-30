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
3. Skins whose recipe has no Human Era villager source at all (pure Human Era / Excalibur zombies: ribs, rot, bare
   skull) are dropped and the rest renumbered (the curated/baby range shrinks to match; marauders_manifest.csv in the
   pack maps old -> new). Skins whose HEAD came from a zombie-only source get a living face from one of their villager
   sources' twin, and the dead head moves onto the outer head layer (texture 96,0) as a hood/helmet; a bone-white one
   keeps its front too, as a skull mask.
4. Rough-and-tumble pass (grime): clothes a shade duller/darker, mud and dust in blotches rising from boots, hems,
   cuffs and hands, light soot on faces; placed with the .jem box UVs so it climbs from the feet. Seeded per skin.
5. Glowing-eye emissive textures (*_e, *_emit) are dropped. Models (.jem), random-texture .properties and file names are
   copied unchanged, so variant numbers match the combo pack. Clothes, tatters, kelp and dust stay.
"""
import colorsys, csv, io, re, sys, zipfile, zlib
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


def uv_map(jem_bytes):
    """texture pixel -> (part, t) where t = 0 at the top of that box face and 1 at its bottom (tops/bottoms: 0 / 1)."""
    import json
    j = json.loads(jem_bytes); m = {}
    def walk(node, part):
        for b in node.get("boxes", []):
            u, v = b["textureOffset"]; w, h, d = (int(round(x)) for x in b["coordinates"][3:6])
            for x in range(u + d, u + d + w):                      # top, bottom
                for y in range(v, v + d): m.setdefault((x, y), (part, 0.0)); m.setdefault((x + w, y), (part, 1.0))
            for x in range(u, u + 2 * (d + w)):                    # four sides
                for y in range(v + d, v + d + h): m.setdefault((x, y), (part, (y - v - d) / max(1, h - 1)))
        for sub in node.get("submodels", []): walk(sub, part)
    for node in j["models"]: walk(node, node.get("part", ""))
    return m


MUD = [(66, 50, 36), (54, 43, 33), (78, 60, 42)]          # on lighter cloth and skin: dark mud and soot
DUST = [(128, 108, 80), (112, 94, 70), (140, 122, 92)]     # on dark cloth: dried mud and road dust shows light


def noise(size, seed, scale):
    """Blotchy value noise in 0..1 (bilinear-upscaled random grid), so dirt comes in patches, not single pixels."""
    import random
    r = random.Random(seed)
    g = Image.new("L", (max(2, size[0] // scale), max(2, size[1] // scale)))
    g.putdata([r.randrange(256) for _ in range(g.size[0] * g.size[1])])
    return g.resize(size, Image.BILINEAR).load()


def grime(im, uv, seed):
    """A week living rough: clothes duller and darker, mud and dust in patches rising from the boots, grubby hems, cuffs
    and hands, smudges on the face. Dust shows light on dark cloth, mud dark on light cloth. Seeded per skin."""
    px = im.load(); W, H = im.size
    n1, n2 = noise(im.size, seed, 3), noise(im.size, seed * 7 + 1, 2)
    base = {"right_leg": .55, "left_leg": .55, "body": .3, "right_arm": .32, "left_arm": .32, "head": .1}
    rise = {"right_leg": .4, "left_leg": .4, "body": .3, "right_arm": .4, "left_arm": .4, "head": .12}
    for y in range(H):
        for x in range(W):
            c = px[x, y]
            if c[3] == 0: continue
            part, t = uv.get((x, y), ("body", .5))
            h_, l_, s_ = hls(c[:3])
            if l_ < .06: continue                                         # eyes, outlines
            skin = human_skin(c[:3])
            if not skin:                                                  # worn cloth: duller, darker
                rr, gg, bb = colorsys.hls_to_rgb(h_, l_ * .88, s_ * .7)
                c = (round(rr * 255), round(gg * 255), round(bb * 255), c[3])
            amt = base.get(part, .3) + rise.get(part, .3) * t
            blot = n1[x, y] / 255 * .65 + n2[x, y] / 255 * .35
            if blot < 1 - amt: px[x, y] = c; continue
            strength = min(.75, .3 + (blot - (1 - amt)) * 2.2) * (.5 if skin else 1)
            pal = DUST if (hls(c[:3])[1] < .3 and not skin) else MUD
            d = pal[(x * 7 + y * 13 + seed) % len(pal)]
            px[x, y] = tuple(round(c[i] * (1 - strength) + d[i] * strength) for i in range(3)) + (c[3],)
    return im


def classify(recipe):
    """keep | mask | remove, from the recipe's sources (Human Era zombie villagers have living twins; Human Era plain
    zombies and Excalibur zombies don't)."""
    toks = [t.strip() for t in recipe.split("|")]
    head = next((t.split(":", 1)[1] for t in toks if t.startswith("head:")),
                next((t.split(":", 1)[1] for t in toks if t.startswith("body:")), ""))
    living_src = [t.split(":", 1)[1] for t in toks if re.match(r"(body|head|right\+left|body\+right\+left):he_zv/", t)]
    if not living_src: return "remove", None
    if not head.startswith("he_zv/"): return "mask", living_src
    return "keep", None


def masked(dead, live, sources, he):
    """Dead head -> hood/helmet (or skull mask) on the outer head layer (96,0); living face from a source's twin below."""
    size = live.size
    twin = None
    for src in sources:
        f = src.split("/", 1)[1]
        twin = load(he, R + "villager/" + f.replace("zombie_villager", "villager"), size)
        if twin: break
    if twin is None: return None
    out = live.copy()
    out.paste(twin.crop((0, 0, 32, 16)), (0, 0))
    d, o = dead.load(), out.load()
    front = [d[x, y] for x in range(8, 16) for y in range(8, 16) if d[x, y][3]]
    skull = front and sum(hls(c[:3])[2] for c in front) / len(front) < .15 and sum(hls(c[:3])[1] for c in front) / len(front) > .55
    for x in range(32):
        for y in range(16):
            if o[96 + x, y][3]: continue                     # the combo already has something on that layer
            in_front_face = 8 <= x < 16 and y >= 8 + 2
            if in_front_face and not skull: continue           # hood: the living face shows below the brow
            o[96 + x, y] = d[x, y]
    return out


def renumber(kept, base):
    """kept = sorted old variant numbers (2..N) still in the pack; variant 1 is the base texture."""
    return {old: i + 2 for i, old in enumerate(kept)}


def main():
    combo, he, out = zipfile.ZipFile(sys.argv[1]), zipfile.ZipFile(sys.argv[2]), Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    recipes = {f"{r['texture']}{'' if r['variant'] == '1' else r['variant']}": r["recipe"]
               for r in csv.DictReader(io.StringIO(combo.read("skins_manifest.csv").decode()))}
    stats = Counter(); masks = {}; done = {}; cls = {}; uvs = {}
    RND = "assets/minecraft/optifine/random/entity/zombie/"
    BASE = "assets/minecraft/textures/entity/zombie/"
    for n in combo.namelist():
        if not (n.endswith(".png") and "/entity/zombie/" in n) or re.search(r"_e\.png$|_emit\.png$", n): continue
        key = n.rsplit("/", 1)[1][:-4]
        recipe = recipes.get(key)
        dead = Image.open(io.BytesIO(combo.read(n))).convert("RGBA")
        if recipe is None:                                     # not a combo skin (outer layers etc): copy as is
            done[n] = dead; continue
        if dead.size not in masks: masks[dead.size] = skin_mask(he, dead.size)
        live = living(dead.copy(), pairs_for(recipe, he, dead.size), stats, masks[dead.size])
        c, srcs = classify(recipe)
        if c == "mask":
            m = masked(dead, live, srcs, he)
            if m is None: c = "remove"
            else: live = m
        cls[key] = c; stats[c] += 1
        if c != "remove":
            mob = re.match(r"[a-z]+", key).group(0)
            if mob not in uvs: uvs[mob] = uv_map(combo.read(f"assets/minecraft/optifine/cem/{mob}.jem"))
            done[n] = grime(live, uvs[mob], zlib.crc32(key.encode()))
    # renumber each mob's variants so the kept ones stay consecutive; the base (variant 1) is refilled if removed
    plan = {}
    for mob in ("zombie", "husk", "drowned"):
        nums = sorted(int(k[len(mob):]) for k in recipes if re.fullmatch(mob + r"\d+", k))
        kept = [v for v in nums if cls.get(f"{mob}{v}") != "remove"]
        base_ok = cls.get(mob) != "remove"
        if not base_ok:                                        # promote the first kept variant to the base texture
            first = kept.pop(0); done[BASE + mob + ".png"] = done[RND + f"{mob}{first}.png"]
        mp = {old: i + 2 for i, old in enumerate(kept)}
        curated_old = 40
        plan[mob] = (mp, len(kept) + 1, sum(1 for v in kept if v <= curated_old) + 1)
    stats.update({f"{m}_variants": plan[m][1] for m in plan})
    before = [Image.open(io.BytesIO(combo.read(RND + k + ".png"))).convert("RGBA") for k in
              ("zombie7", "zombie12", "zombie60", "zombie108", "zombie14", "zombie150", "husk3", "drowned5")]
    after = [done.get(RND + k + ".png", Image.new("RGBA", (128, 128))) for k in
             ("zombie7", "zombie12", "zombie60", "zombie108", "zombie14", "zombie150", "husk3", "drowned5")]
    zp = out / "Marauders.zip"
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("pack.mcmeta", '{\n  "pack": {\n    "pack_format": 34,\n    "description": "\\u00a76Marauders \\u00a77- living '
                   'skins for zombies (Gearwright\'s Incursions)"\n  }\n}\n')
        for n in combo.namelist():
            if n.endswith("/") or n in ("pack.mcmeta", "skins_manifest.csv"): continue
            if re.search(r"_e\.png$|_emit\.png$", n):
                stats["emissive_dropped"] += 1; continue
            m = re.match(re.escape(RND) + r"(zombie|husk|drowned)(\d+)\.png$", n)
            if m:
                mob, v = m.group(1), int(m.group(2))
                if v not in plan[mob][0]: continue
                im = done[n]; n = f"{RND}{mob}{plan[mob][0][v]}.png"
            elif n.endswith(".png") and n in done or n.startswith(BASE) and n in done:
                im = done[n]
            elif n.endswith(".properties"):
                mob = n.rsplit("/", 1)[1][:-11]
                t = combo.read(n).decode("utf-8", "replace").replace("Hollow Dead", "Marauders")
                if mob in plan:
                    _, total, curated = plan[mob]
                    t = t.replace("skins.1=1-40", f"skins.1=1-{curated}").replace("skins.2=1-200", f"skins.2=1-{total}")
                z.writestr(n, t); continue
            else:
                z.writestr(n, combo.read(n)); continue
            b = io.BytesIO(); im.save(b, "PNG"); z.writestr(n, b.getvalue()); stats["textures"] += 1
        if BASE + "zombie.png" in done and BASE + "zombie.png" not in combo.namelist(): pass
        lines = ["texture,old_variant,new_variant,class"]
        for k, c in sorted(cls.items()):
            mm = re.fullmatch(r"(zombie|husk|drowned)(\d*)", k)
            if not mm: continue
            mob, v = mm.group(1), int(mm.group(2) or 1)
            nv = 1 if v == 1 else plan[mob][0].get(v, "-")
            lines.append(f"{mob},{v},{nv},{c}")
        z.writestr("marauders_manifest.csv", "\n".join(lines) + "\n")
        z.writestr("skins_manifest.csv", combo.read("skins_manifest.csv"))
    sheet = Image.new("RGBA", (len(before) * 130, 262), (40, 40, 40, 255))
    for i, (a, b) in enumerate(zip(before, after)):
        sheet.paste(a, (i * 130, 0), a); sheet.paste(b, (i * 130, 132), b)
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(out / "marauders_preview.png")
    print(f"{dict(stats)}; wrote {zp}")


if __name__ == "__main__":
    main()
