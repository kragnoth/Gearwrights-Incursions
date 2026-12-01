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
4. Wear and madness: about a third of the skins lose a sleeve or a trouser leg below a ragged hem (skin shows, outer
   cloth layers cut away, feet keep their boots). A quarter of each mob's skins are duplicated twice more and appended
   after the normal range (adults only; babies keep the curated range): 'thaumic' (Thaumaturge taint: violet veins on
   the skin, taint stains, glowing violet eyes) and 'vitae' (NeoVitae: blood on hands and clothes, a ritual chest cut,
   glowing red eyes). Glowing bits go in <skin>_e.png emissive files (ETF).
   Drowned also get 24 deep sea marauders appended: standard dress divers (bell helmet with a front window the face
   shows through, side ports, corselet, chest weight, baggy suit, rubber gloves, lead boots) in varied metals, suit
   cloths, glass (clear, cracked, dark, abyssal = glowing eyes) and sea-wear (barnacles, kelp, salt).
5. Rough-and-tumble pass (grime): clothes a shade duller/darker, mud and dust in blotches rising from boots, hems,
   cuffs and hands, light soot on faces; placed with the .jem box UVs so it climbs from the feet. Seeded per skin.
6. The dead pack's glowing-eye emissive textures (*_e, *_emit) are dropped. Models (.jem), random-texture .properties and file names are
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
            outer = b.get("sizeAdd", 0) > 0
            for x in range(u + d, u + d + w):                      # top, bottom
                for y in range(v, v + d): m.setdefault((x, y), (part, 0.0, outer)); m.setdefault((x + w, y), (part, 1.0, outer))
            for x in range(u, u + 2 * (d + w)):                    # four sides
                for y in range(v + d, v + d + h): m.setdefault((x, y), (part, (y - v - d) / max(1, h - 1), outer))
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
            part, t, _ = uv.get((x, y), ("body", .5, False))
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


def skin_of(im):
    """A typical skin colour for this skin: the median human-toned pixel of the face front."""
    px = im.load()
    sk = sorted((c[:3] for c in (px[x, y] for x in range(8, 16) for y in range(8, 16)) if c[3] and human_skin(c[:3])),
                key=lambda c: hls(c)[1])
    return sk[len(sk) // 2] if sk else (176, 128, 96)


def torn(im, uv, seed):
    """Rip one sleeve or one trouser leg off below a ragged line: outer cloth layers go, the base layer shows skin
    (a bit grubby), and the row at the tear is frayed."""
    import random
    r = random.Random(seed)
    part = r.choice(["right_arm", "left_arm", "right_leg", "left_leg"])
    cut = r.uniform(.3, .6)
    skin = skin_of(im); px = im.load()
    jag = {x: r.choice((-.09, -.05, 0, 0, .05, .09)) for x in range(im.size[0])}
    for (x, y), (p, t, outer) in uv.items():
        if p != part or x >= im.size[0] or y >= im.size[1]: continue
        c = px[x, y]
        if c[3] == 0: continue
        edge = cut + jag[x]
        if t < edge - .06: continue
        if t < edge + .02:                                          # frayed hem
            px[x, y] = tuple(min(255, round(v * 1.18 + 12)) for v in c[:3]) + (c[3],); continue
        if outer: px[x, y] = (0, 0, 0, 0)
        elif part.endswith("leg") and t > .9: continue              # boots/feet stay
        else:
            k = r.random() * .25
            px[x, y] = tuple(round(skin[i] * (1 - k) + (70, 54, 40)[i] * k) for i in range(3)) + (255,)
    return im, part


TAINT = {"veins": [(122, 58, 168), (92, 40, 132), (150, 86, 196)], "blot": [(58, 30, 78), (74, 38, 98)],
         "eye": (196, 120, 255), "sclera": (226, 206, 240)}
VITAE = {"veins": [(140, 26, 30), (110, 18, 24)], "blot": [(96, 14, 18), (122, 22, 26), (72, 10, 14)],
         "eye": (255, 60, 50), "sclera": (236, 214, 210)}


def eyes(im):
    """(sclera, pupil) pixel positions on the face front, if the skin has readable eyes."""
    px = im.load(); scl, pup = [], []
    for y in range(10, 15):
        for x in range(8, 16):
            c = px[x, y]
            if not c[3]: continue
            h_, l_, s_ = hls(c[:3])
            if l_ > .72 and s_ < .3 and not human_skin(c[:3]): scl.append((x, y))
    for x, y in scl:
        for dx in (-1, 1):
            q = (x + dx, y); c = px[q] if 8 <= q[0] < 16 else (0, 0, 0, 0)
            if c[3] and q not in scl and not human_skin(c[:3]) and hls(c[:3])[1] < .6: pup.append(q)
    return scl, sorted(set(pup))


def corrupt(im, uv, kind, seed):
    """Touches of madness. thaumic: violet taint veins on the skin, taint blotches on the clothes, glowing violet eyes.
    vitae (NeoVitae): blood on hands and clothes, a ritual cut across the chest, glowing red eyes. Returns (skin, emissive)."""
    import random
    r = random.Random(seed); pal = TAINT if kind == "thaumic" else VITAE
    px = im.load(); W, H = im.size
    em = Image.new("RGBA", im.size, (0, 0, 0, 0)); ep = em.load()
    skin_px = [(x, y) for (x, y), (p, t, outer) in uv.items() if x < W and y < H and px[x, y][3] and human_skin(px[x, y][:3])]
    # veins: short random walks over the skin
    for _ in range(r.randint(4, 9) if skin_px else 0):
        x, y = r.choice(skin_px)
        for _ in range(r.randint(3, 7)):
            if (x, y) in uv and px[x, y][3] and human_skin(px[x, y][:3]):
                px[x, y] = r.choice(pal["veins"]) + (255,)
                if kind == "thaumic" and r.random() < .3: ep[x, y] = pal["veins"][2] + (255,)
            x += r.choice((-1, 0, 1)); y += r.choice((-1, 0, 1))
    # blotches: taint stains / blood, more on hands and lower arms for vitae
    cloth = [(x, y) for (x, y), (p, t, outer) in uv.items() if x < W and y < H and px[x, y][3]
             and (kind == "thaumic" or (p.endswith("arm") and t > .5) or p == "body")]
    for _ in range(r.randint(3, 7) if cloth else 0):
        cx, cy = r.choice(cloth); rad = r.uniform(.8, 2.2)
        for x in range(cx - 3, cx + 4):
            for y in range(cy - 3, cy + 4):
                if (x - cx) ** 2 + (y - cy) ** 2 <= rad * rad + r.random() and 0 <= x < W and 0 <= y < H and px[x, y][3] \
                        and hls(px[x, y][:3])[1] > .06:
                    c = px[x, y]; d = r.choice(pal["blot"]); k = r.uniform(.55, .85)
                    px[x, y] = tuple(round(c[i] * (1 - k) + d[i] * k) for i in range(3)) + (c[3],)
    if kind == "vitae":                                           # a ritual cut across the chest (body front 20..28, 20..32)
        y0 = r.randint(22, 25)
        for i, x in enumerate(range(21, 27)):
            y = y0 + (i if r.random() < .5 else -i) // 2
            if px[x, y][3]: px[x, y] = VITAE["veins"][0] + (255,)
    scl, pup = eyes(im)
    for q in scl: px[q] = pal["sclera"] + (255,)
    for q in pup: px[q] = pal["eye"] + (255,); ep[q] = pal["eye"] + (255,)
    return im, (em if em.getbbox() else None)


# ---------------------------------------------------------------- deep sea marauders (standard dress divers)
def _faces(u, v, w, h, d):
    return {"top": (u + d, v, w, d), "bottom": (u + d + w, v, w, d), "right": (u, v + d, d, h),
            "front": (u + d, v + d, w, h), "left": (u + d + w, v + d, d, h), "back": (u + 2 * d + w, v + d, w, h)}


def _paint(px, box, fn):
    """fn(face, x, y, fw, fh) -> RGBA or None, over every face pixel of a box (u, v, w, h, d)."""
    for f, (x0, y0, fw, fh) in _faces(*box).items():
        for y in range(fh):
            for x in range(fw):
                c = fn(f, x, y, fw, fh)
                if c is not None: px[x0 + x, y0 + y] = c


def _clear(px, box): _paint(px, box, lambda *a: (0, 0, 0, 0))


def _mix(a, b, k): return tuple(round(a[i] * (1 - k) + b[i] * k) for i in range(3))


def _sh(c, f): return tuple(max(0, min(255, round(v * f))) for v in c[:3])


METALS = {"copper": (168, 96, 58), "brass": (178, 142, 72), "verdigris": (160, 92, 56), "rusted iron": (118, 74, 52),
          "blackened steel": (74, 76, 80), "tinned": (168, 170, 168)}
SUITS = {"canvas": (150, 128, 98), "grey twill": (126, 122, 114), "olive": (102, 102, 72), "rubber": (88, 70, 54),
         "navy": (68, 76, 96), "oxblood": (108, 60, 50)}
GLASS = ("clear", "clear", "cracked", "dark", "abyssal")


def diver(im, seed):
    """Standard dress (bell helmet) diving suit over a drowned marauder: copper/brass bell helmet with a round front
    window the face shows through, side ports and top grille; corselet and chest weight; baggy canvas suit on the outer
    layers; rubber cuffs and gloves; lead boots. Varied metal, suit cloth, glass and sea-wear. Returns (skin, emissive, desc)."""
    import random
    r = random.Random(seed); px = im.load()
    metal_k, suit_k, glass = r.choice(list(METALS)), r.choice(list(SUITS)), r.choice(GLASS)
    M, S = METALS[metal_k], SUITS[suit_k]
    if r.random() < .3: S = _sh(S, r.uniform(.8, 1.12))
    wear = [w for w in ("barnacles", "kelp", "salt") if r.random() < .45]
    nz = noise(im.size, seed, 2); nz2 = noise(im.size, seed * 3 + 7, 3)
    em = Image.new("RGBA", im.size, (0, 0, 0, 0)); ep = em.load()
    # wipe every outer layer (and the hat plane) so nothing pokes through the suit
    for b in [(96, 0, 8, 8, 8), (32, 0, 8, 8, 8), (16, 32, 8, 12, 4), (56, 32, 8, 12, 4), (80, 32, 8, 12, 4),
              (56, 16, 8, 12, 4), (100, 80, 3, 12, 4), (24, 80, 3, 12, 4), (96, 96, 4, 12, 4), (40, 32, 4, 12, 4),
              (114, 80, 3, 12, 4), (38, 80, 3, 12, 4), (112, 96, 4, 12, 4), (48, 48, 4, 12, 4), (0, 32, 4, 12, 4),
              (80, 16, 4, 12, 4), (0, 48, 4, 12, 4), (96, 16, 4, 12, 4)]: _clear(px, b)
    for x in range(112, 128):
        for y in range(36, 48): px[x, y] = (0, 0, 0, 0)
    for x in range(31, 65):
        for y in range(111, 128): px[x, y] = (0, 0, 0, 0)

    def metal(fx, fy, x, y, k=1.0):
        c = _sh(M, k * (1 + (nz[fx, fy] / 255 - .5) * .18))
        if metal_k == "verdigris" and nz2[fx, fy] > 150: c = _mix(c, (86, 150, 120), .75)
        if metal_k == "rusted iron" and nz2[fx, fy] > 160: c = _mix(c, (150, 78, 36), .6)
        return c + (255,)

    # ---- bell helmet on the outer head layer (32,0)
    win = {(x, y) for x in range(2, 6) for y in range(2, 6)} - {(2, 2), (5, 2), (2, 5), (5, 5)}
    rim = {(x + dx, y + dy) for x, y in win for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - win
    side = {(x, y) for x in range(3, 6) for y in range(2, 5)}
    sidr = {(x + dx, y + dy) for x, y in side for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - side
    faces = _faces(32, 0, 8, 8, 8)

    def helmet(f, x, y, fw, fh):
        fx, fy = faces[f][0] + x, faces[f][1] + y
        edge = min(x, fw - 1 - x, y, fh - 1 - y)
        dome = {0: .72, 1: .9}.get(edge, 1.05)
        if f == "top":
            if 3 <= x <= 4 and 3 <= y <= 4: return (34, 30, 28, 255) if (x + y) % 2 else metal(fx, fy, x, y, 1.25)  # grille
            return metal(fx, fy, x, y, dome * 1.08)
        if f == "bottom":
            return metal(fx, fy, x, y, .55) if edge == 0 else (26, 22, 20, 255)
        if f == "front":
            if (x, y) in win:
                if glass in ("dark", "abyssal"): return (28, 40, 44, 255) if (x, y) != (2, 3) else (120, 150, 150, 255)
                if glass == "cracked" and (x, y) in ((3, 2), (4, 3), (4, 4)): return (215, 225, 225, 255)
                return (0, 0, 0, 0) if (x, y) != (2, 3) or r.random() < .5 else (200, 220, 225, 255)
            if (x, y) in rim: return metal(fx, fy, x, y, 1.3 if y < 3 else 1.15)
            if y == 7 and x in (1, 6): return (60, 52, 44, 255)                     # bolts
            if y == 6 and x == 6: return metal(fx, fy, x, y, 1.45)                  # valve knob
            return metal(fx, fy, x, y, dome * (.92 if y > 5 else 1))
        if f in ("left", "right"):
            if (x, y) in side: return (32, 44, 48, 255) if (x, y) != (3, 2) else (130, 160, 160, 255)
            if (x, y) in sidr: return metal(fx, fy, x, y, 1.25)
            return metal(fx, fy, x, y, dome * .92)
        if f == "back":
            if 3 <= x <= 4 and 3 <= y <= 4: return (40, 34, 30, 255)              # air hose fitting
            if (2 <= x <= 5 and 2 <= y <= 5): return metal(fx, fy, x, y, 1.2)
            return metal(fx, fy, x, y, dome * .85)
    _clear(px, (64, 64, 8, 8, 8))                              # baby head inner overlay
    for hx, hy in ((32, 0), (96, 48)):                         # adult head .525 layer, then the baby head's
        faces = _faces(hx, hy, 8, 8, 8)
        _paint(px, (hx, hy, 8, 8, 8), helmet)
        if glass == "abyssal":
            fx, fy = faces["front"][:2]
            for q in ((fx + 2, fy + 3), (fx + 5, fy + 3)): px[q] = (90, 255, 220, 255); ep[q] = (90, 255, 220, 255)

    # ---- suit cloth helper (fold rows, seams, stains)
    def cloth(fx, fy, x, y, fw, fh, k=1.0):
        c = _sh(S, k * (1 + (nz[fx, fy] / 255 - .5) * .22))
        if y % 4 == 3: c = _sh(c, .86)                                            # folds
        if x in (0, fw - 1): c = _sh(c, .9)                                       # seams
        if "salt" in wear and nz2[fx, fy] > 200: c = _mix(c, (206, 200, 186), .25)
        if nz2[fx, fy] < 70: c = _sh(c, .8)                                       # sea water darkening
        return c + (255,)

    # ---- body: corselet + chest weight on (16,32), suit on (80,32)
    bf = _faces(80, 32, 8, 12, 4)
    _paint(px, (80, 32, 8, 12, 4), lambda f, x, y, fw, fh: cloth(bf[f][0] + x, bf[f][1] + y, x, y, fw, fh))
    cf = _faces(16, 32, 8, 12, 4); plate = r.random() < .8

    def corselet(f, x, y, fw, fh):
        fx, fy = cf[f][0] + x, cf[f][1] + y
        if f == "top": return metal(fx, fy, x, y, 1.1)
        if f == "bottom": return None
        if y <= 2: return metal(fx, fy, x, y, 1.0 if y < 2 else .85)
        if y == 3: return (52, 40, 32, 255)                                       # rubber gasket band
        if plate and f in ("front", "back") and 4 <= y <= 8 and 1 <= x <= 6:
            g = (92, 94, 100) if f == "front" else (84, 86, 92)
            return _sh(g, .75 if x in (1, 6) or y == 8 else 1) + (255,)
        if plate and f == "front" and 9 <= y <= 11 and 3 <= x <= 4: return (78, 56, 38, 255)   # crotch strap
        return None
    _paint(px, (16, 32, 8, 12, 4), corselet)
    if plate: px[cf["front"][0] + 3, cf["front"][1] + 1] = px[cf["front"][0] + 4, cf["front"][1] + 1] = _sh(M, 1.5) + (255,)
    if "kelp" in wear:
        for i in range(r.randint(2, 4)):
            x = r.randrange(8); f = r.choice(("front", "back"))
            for y in range(1, r.randint(4, 8)): px[cf[f][0] + x, cf[f][1] + y] = r.choice([(46, 96, 46), (60, 112, 52), (38, 78, 40)]) + (255,)

    # ---- arms: suit, rubber cuffs, gloves on the outer sleeve of whichever arm width this skin uses
    wide = not any(px[x, y][3] for x in range(24, 38) for y in range(68, 80))
    for box in ([(40, 32, 4, 12, 4), (48, 48, 4, 12, 4)] if wide else [(24, 80, 3, 12, 4), (38, 80, 3, 12, 4)]):
        af = _faces(*box)

        def arm(f, x, y, fw, fh, af=af):
            fx, fy = af[f][0] + x, af[f][1] + y
            if f == "bottom": return (34, 30, 28, 255)
            if f == "top": return cloth(fx, fy, x, 0, fw, fh)
            if y >= 9: return _sh((44, 38, 34), 1 + (nz[fx, fy] / 255 - .5) * .2) + (255,)   # gloves
            if y >= 7: return (70, 56, 44, 255) if y == 7 else (58, 46, 38, 255)           # cuffs
            return cloth(fx, fy, x, y, fw, fh)
        _paint(px, box, arm)

    # ---- legs: suit, lead-soled boots with brass toe caps and straps
    toe = _mix(M, (178, 142, 72), .5)
    for box in [(0, 32, 4, 12, 4), (0, 48, 4, 12, 4)]:
        lf = _faces(*box)

        def leg(f, x, y, fw, fh, lf=lf):
            fx, fy = lf[f][0] + x, lf[f][1] + y
            if f == "bottom": return (52, 54, 58, 255)
            if f == "top": return cloth(fx, fy, x, 0, fw, fh)
            if y >= 8:
                if y == 11: return (56, 58, 62, 255)                                    # lead sole
                if f == "front" and y == 10: return _sh(toe, 1.1) + (255,)
                if y == 9: return (120, 96, 60, 255) if x % 3 == 1 else (66, 50, 36, 255)  # strap + buckle
                return _sh((72, 54, 38), 1 + (nz[fx, fy] / 255 - .5) * .2) + (255,)
            if f == "front" and 4 <= y <= 5 and 1 <= x <= 2: return cloth(fx, fy, x, y, fw, fh, .8)  # knee patch
            return cloth(fx, fy, x, y, fw, fh)
        _paint(px, box, leg)

    if "barnacles" in wear:
        spots = [(x, y) for x in range(32, 64) for y in range(0, 16) if px[x, y][3] == 255] + \
                [(x, y) for b in [(0, 32), (0, 48)] for x in range(b[0], b[0] + 16) for y in range(b[1] + 4 + 8, b[1] + 4 + 11)]
        for _ in range(r.randint(4, 9)):
            x, y = r.choice(spots)
            if px[x, y][3]: px[x, y] = r.choice([(206, 204, 192), (178, 174, 160), (150, 146, 134)]) + (255,)
    desc = f"{metal_k} helmet, {suit_k} suit, {glass} glass" + (", " + "/".join(wear) if wear else "")
    return im, (em if em.getbbox() else None), desc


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
    # torn sleeves / trouser legs on about a third of the skins; corrupted duplicates appended after each mob's range
    import random
    extras = {m: [] for m in plan}
    for mob, (mp, total, curated) in plan.items():
        rr = random.Random(zlib.crc32(mob.encode()))
        olds = sorted(mp)
        for v in olds:
            if rr.random() < .33:
                n = RND + f"{mob}{v}.png"; done[n], _ = torn(done[n].copy(), uvs[mob], zlib.crc32(f"{mob}{v}torn".encode()))
                stats["torn"] += 1
        k = max(4, len(olds) // 4)
        for kind in ("thaumic", "vitae"):
            for v in rr.sample(olds, min(k, len(olds))):
                im, em = corrupt(done[RND + f"{mob}{v}.png"].copy(), uvs[mob], kind, zlib.crc32(f"{mob}{v}{kind}".encode()))
                if rr.random() < .4: im, _ = torn(im, uvs[mob], zlib.crc32(f"{mob}{v}{kind}torn".encode()))
                extras[mob].append((im, em, v, kind)); stats[kind] += 1
        if mob == "drowned":                                   # deep sea marauders: standard dress divers
            for i in range(24):
                v = rr.choice(olds)
                im, em, desc = diver(done[RND + f"drowned{v}.png"].copy(), zlib.crc32(f"diver{i}".encode()))
                extras[mob].append((im, em, v, "diver: " + desc)); stats["diver"] += 1
        plan[mob] = (mp, total + len(extras[mob]), curated)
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
        lines = ["texture,old_variant,new_variant,class"]
        for mob, lst in extras.items():
            first = plan[mob][1] - len(lst) + 1
            for i, (im, em, v, kind) in enumerate(lst):
                n = first + i
                b = io.BytesIO(); im.save(b, "PNG"); z.writestr(f"{RND}{mob}{n}.png", b.getvalue()); stats["textures"] += 1
                if em is not None:
                    b = io.BytesIO(); em.save(b, "PNG"); z.writestr(f"{RND}{mob}{n}_e.png", b.getvalue()); stats["emissive"] += 1
                lines.append(f"{mob},{v},{n},\"{kind}\"")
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
