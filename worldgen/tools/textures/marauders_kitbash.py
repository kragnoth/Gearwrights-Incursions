"""Marauders kitbashed from living Human Era villagers (I-27) - replaces converting the dead Hollow Dead combos.

  python3 -I worldgen/tools/textures/marauders_kitbash.py <HollowDead_ZombieCombos.zip> <HumanEraVillagersIllagers3.91.6.zip> <out>

Human Era's villager model (optifine/cem/villager.jem) and the Hollow Dead combo zombie/husk/drowned models share one
128x128 UV layout, so a marauder is plain layer compositing: a base villager (body, arms, legs; head swapped for another
villager's of the same build in ~30%), then a biome type outfit layer, then (usually) a profession layer, chosen by
weighted rules per marauder kind:
  zombie  - land raiders: plains/taiga/snow folk, some jungle/savanna/swamp; rough trades (leatherworker, weaponsmith,
            butcher, armorer, toolsmith, fletcher...), none of the bookish ones (librarian, cleric, cartographer).
  husk    - desert/savanna raiders: wraps and light clothes, leather and weapon trades.
  drowned - deep sea marauders: every one is a bell-helmet diver (marauders.diver) over a swamp/fisher villager, whose
            face shows through the helmet window; the helmet is on the baby head too.
No base villager repeats within a kind and no outfit combination repeats. Profession arm layers are refitted between
the 4-wide and 3-wide arm boxes to match the base. Then the marauders.py passes: grime on everything, torn sleeves/legs
on ~30%, a few thaumic / NeoVitae duplicates, divers. Babies (rule 1) use the first part of each range (the base
villagers' own child heads). The models (cem) come from the combos zip; its dead skins are not used.
rebreather() (mouthpiece mask + tanks/bladder) is kept but unused since I-29 (all drowned are divers).
sounds.json: zombie, husk and drowned ambient/hurt/death (and drowned's _water ones) play pillager/vindicator voices by
sound-event reference (no new audio; steps, door-breaking, swim and trident sounds stay); en_us.json renames the subtitles.
Writes Marauders.zip, marauders_manifest.csv (in the zip) and marauders_sheet.png (every variant, front view).
"""
import csv, io, random, re, sys, zipfile, zlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import marauders as M
from PIL import Image, ImageDraw

HV = "assets/minecraft/optifine/random/entity/villager/"
HT = "assets/minecraft/textures/entity/villager/"
RND = "assets/minecraft/optifine/random/entity/zombie/"
BASE = "assets/minecraft/textures/entity/zombie/"
KINDS = {  # adult variants, babies (first n), corrupted duplicates per kind, types, professions (weights)
    "zombie": dict(n=48, baby=16, corrupt=6,
                   types={"plains": 3, "taiga": 3, "snow": 2, "jungle": 1, "savanna": 1, "swamp": 1},
                   profs={None: 5, "leatherworker": 3, "weaponsmith": 3, "butcher": 2, "armorer": 2, "toolsmith": 2,
                          "fletcher": 2, "nitwit": 2, "mason": 1, "shepherd": 1, "farmer": 1}),
    "husk": dict(n=20, baby=8, corrupt=3, types={"desert": 4, "savanna": 2},
                 profs={None: 5, "leatherworker": 3, "butcher": 2, "weaponsmith": 2, "fletcher": 2, "shepherd": 1,
                        "nitwit": 1, "toolsmith": 1}),
    "drowned": dict(n=24, baby=8, corrupt=0, all_divers=True, types={"swamp": 4, "plains": 1, "taiga": 1, "jungle": 1},
                    profs={"fisherman": 6, None: 3, "leatherworker": 2, "butcher": 1, "nitwit": 1, "shepherd": 1}),
}
HEAD = [(0, 0, 64, 16), (96, 0, 128, 16), (64, 48, 128, 64), (64, 64, 96, 80), (31, 111, 65, 128)]
ARM4 = [(40, 16), (96, 96), (40, 32), (32, 48), (112, 96), (48, 48)]       # right base/.05/.25, left base/.05/.25
ARM3 = [(24, 64), (100, 80), (24, 80), (38, 64), (114, 80), (38, 80)]


def img(z, n):
    try: return Image.open(io.BytesIO(z.read(n))).convert("RGBA")
    except KeyError: return None


def layer(he, kind, name, var):
    """Type/profession layer variant 1 (textures/entity) or 2,3 (random)."""
    return img(he, f"{HT}{kind}/{name}.png") if var == 1 else img(he, f"{HV}{kind}/{name}{var}.png")


def slim(im):
    """True if the skin uses the 3-wide arms."""
    cnt = lambda r: sum(1 for p in im.crop(r).get_flattened_data() if p[3]) if hasattr(Image.Image, "get_flattened_data") \
        else sum(1 for p in im.crop(r).getdata() if p[3])
    return cnt((24, 64, 38, 80)) > cnt((40, 16, 56, 32))


def refit(src, s0, d0, sw, dw):
    """Copy one arm box (u,v at s0, width sw) into another (d0, width dw), resampling the width columns."""
    out = Image.new("RGBA", src.size, (0, 0, 0, 0))
    S, D = M._faces(*s0, sw, 12, 4), M._faces(*d0, dw, 12, 4)
    for f in S:
        sx, sy, fw, fh = S[f]; dx, dy, gw, gh = D[f]
        for y in range(gh):
            for x in range(gw):
                out.putpixel((dx + x, dy + y), src.getpixel((sx + min(fw - 1, x * fw // gw), sy + min(fh - 1, y * fh // gh))))
    return out


def fit_arms(lay, to_slim):
    """Move a layer's arm pixels onto the arm boxes the base uses, then drop the other set."""
    out = lay.copy()
    src, dst, sw, dw = (ARM4, ARM3, 4, 3) if to_slim else (ARM3, ARM4, 3, 4)
    for s, d in zip(src, dst):
        part = refit(lay, s, d, sw, dw)
        dbox = (d[0], d[1], d[0] + 2 * (4 + dw), d[1] + 16)
        if part.crop(dbox).getbbox(): out.paste(part.crop(dbox), dbox[:2], part.crop(dbox))
        out.paste((0, 0, 0, 0), (s[0], s[1], s[0] + 2 * (4 + sw), s[1] + 16))
    return out


RUBBER = [(38, 34, 32), (58, 42, 30)]          # black rubber, brown leather
FITTING = [(178, 142, 72), (168, 96, 58), (120, 122, 126)]   # brass, copper, iron
RIGS = ("tank", "bladder", "twin tanks")


def rebreather(im, seed):
    """Every drowned marauder breathes somehow: a mouthpiece mask strapped round the head (adult and baby head outer
    layers), fed by a hose from a back tank, a leather air bladder on the chest, or twin back tanks. Returns (im, desc)."""
    r = random.Random(seed); px = im.load()
    rub, fit, rig = r.choice(RUBBER), r.choice(FITTING), r.choice(RIGS)
    sh = lambda c, k: tuple(max(0, min(255, round(v * k))) for v in c) + (255,)
    for hx, hy in ((32, 0), (96, 48)):                       # adult head .525 layer, baby head .525 layer
        F = M._faces(hx, hy, 8, 8, 8)
        fx, fy = F["front"][:2]
        for x in range(1, 7): px[fx + x, fy + 5] = sh(rub, 1)
        for x in range(2, 6): px[fx + x, fy + 6] = sh(rub, .85)
        for x in (3, 4): px[fx + x, fy + 6] = sh(fit, 1.1); px[fx + x, fy + 7] = sh(fit, .9)
        px[fx + 3, fy + 7] = sh(fit, .6)                                         # intake vent
        for f in ("left", "right", "back"):                                       # head strap
            x0, y0, w, _ = F[f]
            for x in range(w): px[x0 + x, y0 + 5] = sh(rub, .9)
    B = M._faces(16, 32, 8, 12, 4)                                                # body .28 layer
    (fx, fy), (bx, by) = B["front"][:2], B["back"][:2]
    leather = (112, 84, 56)
    if rig == "bladder":
        for y in range(0, 4): px[fx + 4, fy + y] = sh(rub, 1)                     # hose down to the chest
        for x in range(2, 7):
            for y in range(4, 8): px[fx + x, fy + y] = sh(leather, 1.15 if y == 4 else (.8 if x in (2, 6) or y == 7 else 1))
        for x in (3, 5): px[fx + x, fy + 6] = sh(leather, .65)                    # stitching
        for x in range(8): px[fx + x, fy + 8] = sh(leather, .7); px[bx + x, by + 8] = sh(leather, .7)
    else:
        for y in range(0, 9): px[fx + 1, fy + y] = sh(leather, .8); px[fx + 6, fy + y] = sh(leather, .8)   # harness
        for y in range(0, 2): px[bx + 5, by + y] = sh(rub, 1)                     # hose over the shoulder
        cols = [(2, 5)] if rig == "tank" else [(1, 2), (5, 6)]
        for a, b in cols:
            for x in range(a, b + 1):
                for y in range(2, 10):
                    k = 1.25 if x == a else (.75 if x == b else 1)
                    px[bx + x, by + y] = sh(fit, k * (1.15 if y == 2 else .8 if y == 9 else 1))
        for x in range(1, 7): px[bx + x, by + 5] = sh(leather, .7)                # tank strap
    return im, f"{rig} rebreather, {['rubber', 'leather'][RUBBER.index(rub)]} mask"


SOUNDS = {  # marauders talk like people: zombie/husk/drowned voices -> illager voices (vanilla events, no new audio)
    "zombie": ("pillager", "vindicator", 1.0, 1.0),
    "husk": ("vindicator", "pillager", .92, 1.0),
    "drowned": ("pillager", "vindicator", .85, 1.0),
}


def sounds_json():
    def ev(names, pitch, vol): return [{"name": f"entity.{n}", "type": "event", "pitch": pitch, "volume": vol} for n in names]
    out = {}
    for mob, (a, b, pitch, vol) in SOUNDS.items():
        for s in ("ambient", "hurt", "death"):
            out[f"entity.{mob}.{s}"] = {"replace": True, "subtitle": f"subtitles.entity.{mob}.{s}",
                                        "sounds": ev([f"{a}.{s}", f"{b}.{s}"], pitch, vol)}
    for s in ("ambient", "hurt", "death"):                    # drowned underwater: same voices, muffled and lower
        out[f"entity.drowned.{s}_water"] = {"replace": True, "subtitle": f"subtitles.entity.drowned.{s}_water",
                                            "sounds": ev([f"pillager.{s}", f"vindicator.{s}"], .75, .6)}
    return out


SUBTITLES = {
    "entity.minecraft.zombie": "Marauder", "entity.minecraft.husk": "Desert Marauder",
    "entity.minecraft.drowned": "Sea Marauder", "item.minecraft.zombie_spawn_egg": "Marauder Spawn Egg",
    "item.minecraft.husk_spawn_egg": "Desert Marauder Spawn Egg", "item.minecraft.drowned_spawn_egg": "Sea Marauder Spawn Egg",
    "subtitles.entity.zombie.ambient": "Marauder mutters", "subtitles.entity.zombie.hurt": "Marauder hurts",
    "subtitles.entity.zombie.death": "Marauder dies",
    "subtitles.entity.husk.ambient": "Desert marauder mutters", "subtitles.entity.husk.hurt": "Desert marauder hurts",
    "subtitles.entity.husk.death": "Desert marauder dies",
    "subtitles.entity.drowned.ambient": "Sea marauder mutters", "subtitles.entity.drowned.hurt": "Sea marauder hurts",
    "subtitles.entity.drowned.death": "Sea marauder dies",
    "subtitles.entity.drowned.ambient_water": "Sea marauder gurgles through a mask",
    "subtitles.entity.drowned.hurt_water": "Sea marauder hurts", "subtitles.entity.drowned.death_water": "Sea marauder dies",
}


def pick(r, weights):
    k = list(weights); return r.choices(k, [weights[x] for x in k])[0]


def main():
    combo, he, out = zipfile.ZipFile(sys.argv[1]), zipfile.ZipFile(sys.argv[2]), Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    vill = {int(m.group(1)): img(he, n) for n in he.namelist() if (m := re.match(re.escape(HV) + r"villager(\d+)\.png$", n))}
    vslim = {v: slim(im) for v, im in vill.items()}
    files, rows, sheet = {}, ["texture,variant,recipe"], []
    for mob, K in KINDS.items():
        r = random.Random(zlib.crc32(("kitbash" + mob).encode()))
        uv = M.uv_map(combo.read(f"assets/minecraft/optifine/cem/{mob}.jem"))
        bases = list(vill); r.shuffle(bases); heads = set(); seen = set(); skins = []
        for b in bases:
            if len(skins) == K["n"]: break
            for _ in range(20):
                t, tv = pick(r, K["types"]), r.randint(1, 3)
                p = pick(r, K["profs"]); pv = r.randint(1, 3)
                key = (t, tv, p, pv if p else 0)
                if key not in seen: break
            seen.add(key)
            hd = b
            if r.random() < .3:
                pool = [v for v in vill if vslim[v] == vslim[b] and v != b and v not in heads]
                if pool: hd = r.choice(pool)
            heads.add(hd)
            im = vill[b].copy()
            if hd != b:
                for box in HEAD: im.paste((0, 0, 0, 0), box); im.paste(vill[hd].crop(box), box[:2])
            for lay in (layer(he, "type", t, tv), layer(he, "profession", p, pv) if p else None):
                if lay is None: continue
                im.alpha_composite(fit_arms(lay, vslim[b]))
            for s, w in ((ARM4, 4) if vslim[b] else (ARM3, 3),):      # clear the unused arm set
                for u, v in s: im.paste((0, 0, 0, 0), (u, v, u + 2 * (4 + w), v + 16))
            seed = zlib.crc32(f"{mob}{b}{key}".encode())
            im = M.grime(im, uv, seed)
            recipe = f"villager{b}" + (f" + head villager{hd}" if hd != b else "") + f" + {t}{tv if tv > 1 else ''}" \
                     + (f" + {p}{pv if pv > 1 else ''}" if p else "")
            if len(skins) >= K["baby"] and r.random() < .3:
                im, part = M.torn(im, uv, seed + 1); recipe += f" + torn {part}"
            if K.get("all_divers"):                                   # every drowned is a deep sea diver
                im, em, desc = M.diver(im, seed + 3); recipe = f"diver: {desc} (over {recipe})"
                skins.append((im, em, recipe)); continue
            skins.append((im, None, recipe))
        n_adult = len(skins)
        for kind in ("thaumic", "vitae"):
            for i in r.sample(range(n_adult), K["corrupt"]):
                im, em = M.corrupt(skins[i][0].copy(), uv, kind, zlib.crc32(f"{mob}{i}{kind}".encode()))
                skins.append((im, em, f"{kind} of {mob}{i + 1 if i else ''} ({skins[i][2]})"))
        for i in range(K.get("divers", 0)):
            j = r.randrange(n_adult)
            im, em, desc = M.diver(skins[j][0].copy(), zlib.crc32(f"kbdiver{i}".encode()))
            skins.append((im, em, f"diver: {desc} (over {mob}{j + 1 if j else ''})"))
        for i, (im, em, recipe) in enumerate(skins):
            name = f"{BASE}{mob}.png" if i == 0 else f"{RND}{mob}{i + 1}.png"
            files[name] = im
            if em is not None: files[name[:-4] + "_e.png"] = em
            rows.append(f'{mob},{i + 1},"{recipe}"'); sheet.append((f"{mob}{i + 1}", im))
        files[f"{RND}{mob}.properties"] = (f"# Marauders ({mob}): kitbashed Human Era villagers. Babies use the first {K['baby']}.\n"
                                            f"skins.1=1-{K['baby']}\nbaby.1=true\n\nskins.2=1-{len(skins)}\n")
    # models + the drowned outer layers from the combos zip (no dead skins, no emissives)
    for n in combo.namelist():
        if "/optifine/cem/" in n and n.endswith(".jem") or n.endswith(("drowned_outer_layer.png", "drowned_outer.png")) \
                or n == "pack.mcmeta":
            files[n] = combo.read(n)
    files["pack.mcmeta"] = b'{"pack":{"pack_format":34,"supported_formats":[15,99],"description":"Marauders - living raiders kitbashed from Human Era villagers"}}'
    import json
    files["assets/minecraft/sounds.json"] = json.dumps(sounds_json(), indent=1)
    files["assets/minecraft/lang/en_us.json"] = json.dumps(SUBTITLES, indent=1)
    files["marauders_manifest.csv"] = "\n".join(rows) + "\n"
    with zipfile.ZipFile(out / "Marauders.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for n, d in sorted(files.items()):
            if isinstance(d, Image.Image):
                b = io.BytesIO(); d.save(b, "PNG"); d = b.getvalue()
            z.writestr(n, d)
    # contact sheet: front view of every variant
    sc, cols = 4, 16; cw, ch = 16 * sc + 4, 32 * sc + 14
    S = Image.new("RGBA", (cols * cw, ((len(sheet) + cols - 1) // cols) * ch), (58, 58, 58, 255)); d = ImageDraw.Draw(S)
    for i, (label, im) in enumerate(sheet):
        x, y = (i % cols) * cw, (i // cols) * ch
        S.alpha_composite(front(im).resize((16 * sc, 32 * sc), Image.NEAREST), (x + 2, y + 12)); d.text((x + 2, y), label, fill=(255, 255, 255, 255))
    S.save(out / "marauders_sheet.png")
    print({m: sum(1 for l, _ in sheet if re.fullmatch(m + r"\d+", l)) for m in KINDS}, "files", len(files))


def front(im):
    def fc(u, v, w, h, d): return im.crop((u + d, v + d, u + d + w, v + d + h))
    def st(lst, w, h, d):
        L = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        for u, v in lst: L.alpha_composite(fc(u, v, w, h, d))
        return L
    o = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    o.alpha_composite(st([(0, 0), (96, 0), (32, 0)], 8, 8, 8), (4, 0))
    o.alpha_composite(st([(16, 16), (56, 16), (80, 32), (56, 32), (16, 32)], 8, 12, 4), (4, 8))
    o.alpha_composite(st([(40, 16), (96, 96), (40, 32)], 4, 12, 4), (0, 8)); o.alpha_composite(st([(24, 64), (100, 80), (24, 80)], 3, 12, 4), (1, 8))
    o.alpha_composite(st([(32, 48), (112, 96), (48, 48)], 4, 12, 4), (12, 8)); o.alpha_composite(st([(38, 64), (114, 80), (38, 80)], 3, 12, 4), (12, 8))
    o.alpha_composite(st([(0, 16), (80, 16), (0, 32)], 4, 12, 4), (4, 20)); o.alpha_composite(st([(16, 48), (96, 16), (0, 48)], 4, 12, 4), (8, 20))
    return o


if __name__ == "__main__":
    main()
