#!/usr/bin/env python3
"""thaumic_zombies.py - Incursions pass I-72: Thaumaturge's zombies and Variants & Ventures' zombies wear our zombies.

usage: python3 -I thaumic_zombies.py <HollowDead.zip> <HumanEra.zip> <hallmarked.jar> <regions_unexplored.jar> <out.zip>

Kragnoth: Thaumaturge's zombie mobs should look like the pack's zombies (HollowDead combo skins), with the most organic
looking exposed brain / taint; curated subsets. Variants & Ventures' Gelid and Thicket zombies too.
- Thaumaturge draws brainy zombie/husk/drowned and the inhabited zombie with the vanilla zombie model layers, which
  HollowDead's CEM models give a 128x128 layout - so HollowDead skins fit them as they are.
  brainy_zombie (12), brainy_husk (6), brainy_drowned (6): curated by farthest-point colour sampling from HollowDead's
  curated ranges (1-40), each with an organic open skull: a torn, irregular wound over the crown (raw rim, bruised skin),
  a folded brain (gyri ramp + wet highlights) spilling 1-3 px down the back and sides, a lumpy bulge pushing through the
  hat/hood layers, violet taint veins creeping from the wound, plus marauders.corrupt('thaumic') (taint blotches,
  glowing violet eyes). Husk brains are dried, drowned brains pale and waterlogged.
  czombie (Inhabited Zombie, 6): split crown with dark eldritch chitin and a glowing eye, black void veins.
  Variant 1 of each = the base texture; the rest are ETF random skins (assets/thaumaturge/optifine/random/entity/).
  Emissives (_e, HollowDead's suffix) merge the source skin's own _e with the new glow.
- Variants & Ventures uses its own 64x64 model layers: Gelid/Thicket get 6 of our zombies each, cropped to the vanilla
  64x64 region (HollowDead's base parts sit there), tinted cold / mossy; V&V's own frost and vine overlays stay on top.
  Murk/Verdant (skeletons) untouched - the pack has no skeleton style to match.
- I-73: Windswept's Chilled (own 64x64 layer): 6 of our zombies, cropped + frost tint. Regions Unexplored's Ashen
  extends vanilla ZombieRenderer, so HollowDead's 128 model reads its 64x64 skin wrong: 6 of our zombies charred (ash
  grey, cinder cracks glowing), and its eyes layer re-laid onto the 128 canvas. Hallmarked's Mountebank profession had
  only a vanilla 64x64 overlay on Human Era's 128 villager model (Easy Villagers blocks show the base texture, no ETF
  pick): Human Era's traveller2 coat recoloured to the Mountebank's look (crimson coat, charcoal top hat, gold kept),
  for villager and zombie_villager (same layout in Human Era).
"""
import io, json, random, sys, zipfile
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import marauders as M  # noqa: E402

RND = "assets/minecraft/optifine/random/entity/zombie/"
HEAD, HOOD, HAT = (0, 0, 8, 8, 8), (96, 0, 8, 8, 8), (32, 0, 8, 8, 8)

BRAIN = {
    "zombie": {"dark": (118, 66, 80), "base": (176, 118, 128), "light": (212, 160, 162), "wet": (236, 204, 200)},
    "husk": {"dark": (104, 74, 56), "base": (160, 120, 92), "light": (190, 152, 116), "wet": (210, 184, 150)},
    "drowned": {"dark": (104, 104, 118), "base": (158, 146, 160), "light": (186, 178, 188), "wet": (206, 214, 204)},
}
RIM, BLOOD = (112, 30, 38), (74, 22, 28)
CHITIN = [(30, 20, 42), (52, 34, 72), (82, 58, 112), (112, 84, 150)]
VOID = (20, 14, 30)
EYE = (190, 130, 255)
TAINT_VEIN = [(96, 44, 128), (122, 62, 160), (150, 92, 196)]


def png(z, name):
    try: return Image.open(io.BytesIO(z.read(name))).convert("RGBA")
    except KeyError: return None


def faces(box):
    return M._faces(*box)


def wound_mask(r):
    """irregular blob over the 8x8 crown: value-noise threshold around an off-centre point"""
    cx, cy = r.uniform(2.8, 4.2), r.uniform(3.0, 4.6)
    n = M.noise((8, 8), r.randrange(1 << 30), 3)
    lim = .85
    while True:                                    # grow until it covers ~40-75% of the crown
        m = {(x, y) for y in range(8) for x in range(8)
             if ((x - cx) / 3.6) ** 2 + ((y - cy) / 3.4) ** 2 + (n[x, y] / 255 - .5) * .9 < lim}
        if len(m) >= 26 or lim > 3: return m
        lim += .15


def brain_field(r):
    """two value-noise fields: sulci follow the 0.5 contour of the first (meandering folds), the second shades the gyri"""
    return M.noise((12, 12), r.randrange(1 << 30), 2), M.noise((12, 12), r.randrange(1 << 30), 3)


def brain_px(pal, x, y, r, field):
    a, b = field
    fa, fb = a[x + 2, y + 2] / 255, b[x + 2, y + 2] / 255
    if abs(fa - .5) < .075: c = pal["dark"]                       # a sulcus
    elif fb > .62: c = pal["light"]
    else: c = pal["base"]
    if c != pal["dark"] and r.random() < .06: c = pal["wet"]     # wet glint
    return c + (255,)


def open_skull(im, kind, r, eldritch=False):
    px = im.load()
    pal = BRAIN[kind]; field = brain_field(r)
    blob = wound_mask(r)
    fill = (lambda x, y: (r.choice(CHITIN[1:]) if r.random() > .15 else CHITIN[0]) + (255,)) if eldritch \
        else (lambda x, y: brain_px(pal, x, y, r, field))
    # crown (top face of the skull)
    tx, ty, tw, td = faces(HEAD)["top"]
    for (x, y) in blob: px[tx + x, ty + y] = fill(x, y)
    edge = {(x + dx, y + dy) for (x, y) in blob for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - blob
    for (x, y) in edge:
        if 0 <= x < 8 and 0 <= y < 8 and px[tx + x, ty + y][3]:
            px[tx + x, ty + y] = (RIM if r.random() < .6 else BLOOD) + (255,)
    # spill down the sides: where the blob reaches an edge, 1-3 rows of the matching face (front gets at most 1)
    f = faces(HEAD)
    spill = {"back": [(x, 0) for x in range(8) if (x, 0) in blob],          # top row y=0 meets the back face
             "front": [(x, 7) for x in range(8) if (x, 7) in blob],         # bottom row y=7 meets the front
             "right": [(0, y) for y in range(8) if (0, y) in blob],
             "left": [(7, y) for y in range(8) if (7, y) in blob]}
    for face, cells in spill.items():
        fx, fy, fw, fh = f[face]
        for (bx, by) in cells:
            col = {"back": 7 - bx, "front": bx, "right": by, "left": 7 - by}[face]
            depth = 1 if face == "front" else r.randint(1, 3)
            for d in range(depth):
                px[fx + col, fy + d] = fill(col, d)
            if fy + depth < fy + fh and px[fx + col, fy + depth][3]:
                px[fx + col, fy + depth] = RIM + (255,)
    # bruised skin ring one pixel further out on the crown
    for (x, y) in {(x + dx, y + dy) for (x, y) in edge for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - blob - edge:
        if 0 <= x < 8 and 0 <= y < 8 and px[tx + x, ty + y][3]:
            px[tx + x, ty + y] = M._sh(px[tx + x, ty + y], .78) + (255,)
    # bulge through the hat and hood layers: lumpy, organic, inside the wound only
    core = [(x, y) for (x, y) in blob if sum((x + dx, y + dy) in blob for dx in (-1, 0, 1) for dy in (-1, 0, 1)) >= 7]
    for box in (HAT, HOOD):
        hx, hy, _, _ = faces(box)["top"]
        for (x, y) in blob:                        # solid core, ragged edge: a lump, not a speckle
            if (x, y) in core or r.random() < .45: px[hx + x, hy + y] = fill(x, y)
    em = []
    if eldritch:                                   # one glowing eye in the chitin
        ex, ey = r.choice(core or sorted(blob))
        px[tx + ex, ty + ey] = EYE + (255,); em.append((tx + ex, ty + ey))
    return blob, em


def veins(im, r, colours, n, em=None, glow=.25):
    """creeping veins from the crown down the forehead, temples and back of the head"""
    px = im.load(); f = faces(HEAD)
    for _ in range(n):
        face = r.choice(("front", "front", "right", "left", "back"))
        fx, fy, fw, fh = f[face]
        x, y = r.randrange(1, 7), 0
        for _ in range(r.randint(3, 6)):
            if px[fx + x, fy + y][3]:
                c = r.choice(colours); px[fx + x, fy + y] = c + (255,)
                if em is not None and r.random() < glow: em.append((fx + x, fy + y))
            y += 1; x = max(0, min(7, x + r.choice((-1, 0, 0, 1))))
            if y >= fh or (face == "front" and y > 3): break


def pick(z, kind, n, rng=range(1, 41)):
    """farthest-point sampling on the mean colour of the body and head fronts"""
    cands = []
    for i in rng:
        im = png(z, f"{RND}{kind}{i}.png")
        if im is None: continue
        px = im.load(); s = [0, 0, 0]; c = 0
        for (x0, y0, w, h) in ((8, 8, 8, 8), (20, 20, 8, 12)):
            for y in range(y0, y0 + h):
                for x in range(x0, x0 + w):
                    if px[x, y][3]: s = [s[k] + px[x, y][k] for k in range(3)]; c += 1
        if c: cands.append((i, tuple(v / c for v in s)))
    chosen = [cands[0]]
    while len(chosen) < min(n, len(cands)):
        best = max((x for x in cands if x not in chosen),
                   key=lambda a: min(sum((a[1][k] - b[1][k]) ** 2 for k in range(3)) for b in chosen))
        chosen.append(best)
    return [i for i, _ in chosen]


def tint(im, colour, k):
    px = im.load()
    for y in range(im.size[1]):
        for x in range(im.size[0]):
            c = px[x, y]
            if c[3] and M.human_skin(c[:3]) or (c[3] and M.zombie_skin(c[:3])):
                px[x, y] = M._mix(c, colour, k) + (c[3],)
    return im


def recolour(im, pick_ramp):
    """map each pixel of a hue family onto a ramp by its lightness; pick_ramp(x, y, rgb) -> ramp or None"""
    px = im.load()
    for y in range(im.size[1]):
        for x in range(im.size[0]):
            c = px[x, y]
            if not c[3]: continue
            ramp = pick_ramp(x, y, c[:3])
            if ramp:
                l = M.hls(c[:3])[1]
                px[x, y] = ramp[min(len(ramp) - 1, int(l / .62 * len(ramp)))] + (c[3],)
    return im


CRIMSON = [(58, 14, 24), (70, 18, 30), (98, 28, 42), (124, 40, 56), (150, 58, 74)]
CHARCOAL = [(24, 22, 26), (30, 27, 32), (44, 40, 46), (62, 56, 64), (80, 72, 82)]
EMBER = [(255, 120, 40), (230, 84, 24), (255, 170, 70)]


def mountebank(he_zip):
    z = zipfile.ZipFile(he_zip)
    tr = Image.open(io.BytesIO(z.read("assets/non_wandering_trader/textures/entity/villager/profession/traveller2.png"))).convert("RGBA")
    def ramp(x, y, c):
        h, l, s = M.hls(c)
        if .52 <= h <= .72 and s > .2: return CHARCOAL if y < 16 else CRIMSON     # blue: hat (head rows) / coat
        if .2 <= h <= .4 and s > .12: return CHARCOAL                             # green waistcoat -> dark
        return None
    return recolour(tr, ramp)


def char(im, r):
    """ash-grey charring with glowing cinder cracks; returns (skin, emissive)"""
    px = im.load(); W, H = im.size
    em = Image.new("RGBA", im.size, (0, 0, 0, 0)); ep = em.load()
    for y in range(H):
        for x in range(W):
            c = px[x, y]
            if c[3]:
                g = sum(c[:3]) / 3
                px[x, y] = M._mix(c, (g * .55, g * .52, g * .5), .6) + (c[3],)
    opaque = [(x, y) for y in range(H) for x in range(W) if px[x, y][3] > 200]
    for _ in range(r.randint(10, 18)):
        x, y = r.choice(opaque)
        for _ in range(r.randint(2, 5)):
            if 0 <= x < W and 0 <= y < H and px[x, y][3] > 200:
                c = r.choice(EMBER); px[x, y] = c + (255,); ep[x, y] = c + (255,)
            x += r.choice((-1, 0, 1)); y += r.choice((-1, 0, 1))
    return im, em


def main(src, he_zip, hm_jar, ru_jar, out):
    z = zipfile.ZipFile(src)
    uv = {k: M.uv_map(z.read(f"assets/minecraft/optifine/cem/{k}.jem")) for k in ("zombie", "husk", "drowned")}
    files = {}

    def emit(path, im): b = io.BytesIO(); im.save(b, "PNG"); files[path] = b.getvalue()

    def series(target, kind, ids, seed, eldritch=False):
        made = 0
        for n, i in enumerate(ids, 1):
            r = random.Random(seed * 1000 + i)
            im = png(z, f"{RND}{kind}{i}.png"); e0 = png(z, f"{RND}{kind}{i}_e.png")
            _, em = open_skull(im, kind, r, eldritch)
            if eldritch: veins(im, r, [VOID, CHITIN[0], CHITIN[1]], r.randint(3, 5))
            else: veins(im, r, TAINT_VEIN, r.randint(2, 4), em)
            im, cem = M.corrupt(im, uv[kind], "thaumic", seed * 7 + i)
            glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
            if e0: glow.alpha_composite(e0)
            if cem: glow.alpha_composite(cem)
            gp = glow.load(); ip = im.load()
            for q in em: gp[q] = ip[q]
            base = f"assets/thaumaturge/textures/entity/{target}.png" if n == 1 else \
                f"assets/thaumaturge/optifine/random/entity/{target}{n}.png"
            emit(base, im)
            if glow.getbbox(): emit(base[:-4] + "_e.png", glow)
            made += 1
        files[f"assets/thaumaturge/optifine/random/entity/{target}.properties"] = \
            f"# Gearwright's Incursions - {target} wears the pack's zombies (thaumic_zombies.py)\nskins.1=1-{made}\n".encode()
        return made

    counts = {
        "brainy_zombie": series("brainy_zombie", "zombie", pick(z, "zombie", 12), 7201),
        "brainy_husk": series("brainy_husk", "husk", pick(z, "husk", 6), 7202),
        "brainy_drowned": series("brainy_drowned", "drowned", pick(z, "drowned", 6), 7203),
        "czombie": series("czombie", "zombie", pick(z, "zombie", 6, range(41, 201)), 7204, eldritch=True),
    }

    # Variants & Ventures zombies: our zombies cropped to the vanilla 64x64 layout, tinted
    vv_ids = pick(z, "zombie", 12, range(1, 201))
    for name, colour, k, ids in (("gelid", (150, 178, 204), .28, vv_ids[:6]), ("thicket", (92, 122, 62), .22, vv_ids[6:])):
        for n, i in enumerate(ids, 1):
            im = tint(png(z, f"{RND}zombie{i}.png").crop((0, 0, 64, 64)), colour, k)
            path = f"assets/variantsandventures/textures/entity/{name}/{name}.png" if n == 1 else \
                f"assets/variantsandventures/optifine/random/entity/{name}/{name}{n}.png"
            emit(path, im)
        files[f"assets/variantsandventures/optifine/random/entity/{name}/{name}.properties"] = \
            f"# Gearwright's Incursions - {name} wears the pack's zombies (thaumic_zombies.py)\nskins.1=1-{len(ids)}\n".encode()
        counts[name] = len(ids)

    # Windswept Chilled: own 64x64 layer -> crop + frost
    ch_ids = pick(z, "zombie", 18, range(1, 201))[12:]
    for n, i in enumerate(ch_ids, 1):
        im = tint(png(z, f"{RND}zombie{i}.png").crop((0, 0, 64, 64)), (176, 204, 226), .34)
        emit("assets/windswept/textures/entity/chilled.png" if n == 1 else
             f"assets/windswept/optifine/random/entity/chilled{n}.png", im)
    files["assets/windswept/optifine/random/entity/chilled.properties"] = \
        f"# Gearwright's Incursions - Chilled wears the pack's zombies (thaumic_zombies.py)\nskins.1=1-{len(ch_ids)}\n".encode()
    counts["chilled"] = len(ch_ids)

    # Regions Unexplored Ashen: vanilla zombie layer (HollowDead 128 model) -> charred 128 skins + eyes re-laid
    ash_ids = pick(z, "zombie", 24, range(41, 201))[18:]
    for n, i in enumerate(ash_ids, 1):
        r = random.Random(7300 + i)
        im, em = char(png(z, f"{RND}zombie{i}.png"), r)
        base = "assets/regions_unexplored/textures/entity/ashen/ashen.png" if n == 1 else \
            f"assets/regions_unexplored/optifine/random/entity/ashen/ashen{n}.png"
        emit(base, im); emit(base[:-4] + "_e.png", em)
    files["assets/regions_unexplored/optifine/random/entity/ashen/ashen.properties"] = \
        f"# Gearwright's Incursions - Ashen wears the pack's zombies, charred (thaumic_zombies.py)\nskins.1=1-{len(ash_ids)}\n".encode()
    ru = zipfile.ZipFile(ru_jar)
    eyes = Image.open(io.BytesIO(ru.read("assets/regions_unexplored/textures/entity/ashen/ashen_eyes.png"))).convert("RGBA")
    canvas = Image.new("RGBA", (128, 128), (0, 0, 0, 0)); canvas.paste(eyes, (0, 0))
    emit("assets/regions_unexplored/textures/entity/ashen/ashen_eyes.png", canvas)
    counts["ashen"] = len(ash_ids)

    # Hallmarked Mountebank in Human Era's 128 villager layout (villager + zombie villager)
    mb = mountebank(he_zip)
    for who in ("villager", "zombie_villager"):
        emit(f"assets/hallmarked/textures/entity/{who}/profession/mountebank.png", mb)
    counts["mountebank"] = 1

    files["pack.mcmeta"] = json.dumps({"pack": {"pack_format": 34, "description":
                                                "Gearwright's Incursions: modded zombies wear the pack's zombies; Human Era Mountebank"}},
                                      indent=2).encode()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as o:
        for k in sorted(files): o.writestr(k, files[k])
    print("thaumic zombies:", counts, "->", out)


if __name__ == "__main__":
    main(*sys.argv[1:6])
