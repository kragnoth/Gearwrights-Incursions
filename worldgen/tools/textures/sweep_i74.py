# sweep_i74.py - pass I-74: Excalibur-shape restyle of the post-9-38 stragglers (run after collect.py + analyze.py into /tmp/tx/out).
# Templates: the 9-38 kubejs restyles with the most shades (ingot/nugget) and Neo Vitae copper_dust; outputs to /tmp/sweep/assets + an approval sheet.
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
sys.argv = ["x", "/tmp/tx/out", "/tmp/sweep/assets"]
D = Path("/tmp/tx/out"); OUT = Path("/tmp/sweep/assets")
exec(open("/home/claude/gearwrights-incursions/worldgen/tools/textures/restyle.py").read().split("TPL = ")[0])  # load/lum/palette/recolor
def shades(fid):
    f = load(fid)[0]; op = f[..., 3] > 0; return len(np.unique(lum(f[..., :3].astype(float))[op]))
ingots = [k for k, r in rows.items() if r['cat'] == 'ingot' and r['src'] == 'kubejs/assets' and (r['bw'], r['bh']) == (12, 13)]
nuggets = [k for k, r in rows.items() if r['cat'] == 'nugget' and r['src'] == 'kubejs/assets' and (r['bw'], r['bh']) == (9, 7)]
TI = max(ingots, key=shades); TN = max(nuggets, key=shades)
print("templates:", TI, shades(TI), "|", TN, shades(TN))
# dust template straight from Neo Vitae's jar (the rich_dust template)
import zipfile
dz = zipfile.ZipFile(next(Path("/tmp/srv/mods").glob("neovitae-*.jar")))
TD = np.array(Image.open(__import__("io").BytesIO(dz.read("assets/neovitae/textures/item/copper_dust.png"))).convert("RGBA"))
# calcium_rich_powder isn't in the index (named 'powder'): load from its jar
az = zipfile.ZipFile(next(Path("/tmp/srv/mods").glob("create_aquatic_ambitions*.jar")))
CAL = np.array(Image.open(__import__("io").BytesIO(az.read("assets/create_aquatic_ambitions/textures/item/calcium_rich_powder.png"))).convert("RGBA"))
jobs = [("ingot", f"thaumaturge:{n}") for n in ("ingot_brass", "ingot_thaumium", "ingot_void")] + \
       [("nugget", f"thaumaturge:{n}") for n in ("nugget_brass", "nugget_thaumium", "nugget_void", "nugget_quicksilver", "nugget_quartz")] + \
       [("dust", "create_aquatic_ambitions:calcium_rich_powder")]
pairs = []
for c, fid in jobs:
    src = CAL if fid.endswith("calcium_rich_powder") else load(fid)[0]
    tpl = {"ingot": load(TI)[0], "nugget": load(TN)[0], "dust": TD}[c]
    new = recolor(tpl, src)
    ns, path = fid.split(":", 1); p = OUT / ns / "textures/item" / f"{path}.png"; p.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(new, "RGBA").save(p); pairs.append((fid, src, new))
# approval sheet: original | restyled, 8x, on a mid-grey slot background
S = 128; pad = 10; W = 3 * (2 * S + 3 * pad); rowsn = (len(pairs) + 2) // 3
sheet = Image.new("RGBA", (W, rowsn * (S + 34) + 40), (52, 52, 52, 255)); d = ImageDraw.Draw(sheet)
d.text((8, 8), "Excalibur shape sweep - left: in game now, right: proposed override (kubejs/assets)", fill=(230, 230, 230, 255))
for i, (fid, a, b) in enumerate(pairs):
    x0 = (i % 3) * (2 * S + 3 * pad) + pad; y0 = 40 + (i // 3) * (S + 34)
    for j, im in enumerate((a, b)):
        slot = Image.new("RGBA", (16, 16), (139, 139, 139, 255)); slot.alpha_composite(Image.fromarray(im[:16], "RGBA"))
        sheet.paste(slot.resize((S, S), Image.NEAREST), (x0 + j * (S + pad), y0))
    d.text((x0, y0 + S + 6), fid, fill=(255, 255, 255, 255))
sheet.save("/tmp/sweep/sheet.png"); print(len(pairs), "done")
