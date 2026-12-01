#!/usr/bin/env python3
"""Pass I-17 (one-shot on pack/overrides/config/ftbquests/quests): 'Coke and Current' (Immersive Engineering +
Petroleum) becomes 'Coke and Steel' for Kragnoth's Creative Engineering, which replaces IE in place.

Quest ids are reused (so 'Steel' 197FA0167B33DAD3, which other chapters depend on, keeps its id); rewards are kept
unless they hand out IE/IP items (then 50 xp). Four IE-only quests (Petroleum, Railgun, Tesla Coil, Medium Voltage)
are dropped with their lang lines. Item ids checked against creativeengineering-0.30.2-alpha.jar. Safe to re-run.
"""
import re, zlib
from pathlib import Path

Q = Path(__file__).resolve().parents[3] / "pack/overrides/config/ftbquests/quests"
CH = Q / "chapters/123c69407b30874b.snbt"
CE = "creativeengineering:"
START = "5CC63310366E9AD5"   # Create chapter quest the old hammer quest hung off
DROP = ("1FFCC6EA199D201F", "13316C5626F88BC7", "63122C347D76CD65", "5EDE560AA6FB9B18")

# id, title, subtitle, desc lines, deps, tasks [(item, count) or ("adv", id)], x, y, extra
QUESTS = [
    ("512192F48B4F34D9", "Packed and Ready", "Creative Engineering",
     ["Creative Engineering is heavy industry the Create way: no wires, just rotation, heat and fluids.",
      "Compact iron ingots with coal (or coke) in a &ebasin under a Mechanical Press&r to pack them in carbon."],
     [START], [(CE + "carbon_packed_iron", 4)], 0.0, 0.0, {"shape": "hexagon", "size": "1.5d"}),
    ("1B713EA6423EAA9E", "Cementation", "",
     ["Blow carbon-packed iron through a &eBulk Blasting&r fan stream (fan through lava) and it bakes into blister steel.",
      "A vanilla blast furnace does it too, one at a time. Blister steel plates build the ovens and furnaces next."],
     ["512192F48B4F34D9"], [(CE + "blister_steel_ingot", 8)], 2.0, -0.875, {}),
    ("141E76CC209AFCBF", "Shear-Forged", "",
     ["Blister steel makes tools and armour a cut above iron. Forge any piece."],
     ["1B713EA6423EAA9E"], [("adv", "creativeengineering:shear_forged")], 4.0, -2.625, {}),
    ("12C59ECADC68FE65", "Coke Oven", "",
     ["Coke oven bricks placed together form an oven up to 3x3x3. Put heat under every column: fire or magma at half speed, "
      "a lit Blaze Burner at full speed.", "Feed coal in; coke and &ecreosote&r come out of any side. Every brick adds four slots."],
     ["1B713EA6423EAA9E"], [(CE + "coke_oven_bricks", 8), (CE + "coal_coke", 16)], 4.0, -0.875, {}),
    ("5189E5BA548B4584", "Treated Wood", "",
     ["Fill planks with creosote from the coke oven (a Spout, or a creosote bucket in the grid). Weather-proof timber for "
      "industrial builds."],
     ["12C59ECADC68FE65"], [(CE + "treated_planks", 16)], 6.0, -2.625, {}),
    ("134A31A62327D252", "Blast Furnace", "",
     ["Blast furnace bricks form a furnace 1-3 wide and up to 6 tall, every column on a lit Blaze Burner.",
      "Charge iron and coke through funnels on top: it makes &ecast iron&r, and sometimes slag."],
     ["12C59ECADC68FE65"], [(CE + "blast_furnace_bricks", 9), (CE + "cast_iron_ingot", 8)], 6.0, -0.875, {}),
    ("197FA0167B33DAD3", "Steel", "The second metal",
     ["Blow air into the blast furnace with an &eEncased Fan&r and it makes steel instead of cast iron. Each fan adds speed.",
      "A press turns steel into sheets; EnderIO's machine chassis needs them later."],
     ["134A31A62327D252"], [(CE + "steel_ingot", 16)], 8.0, -0.875, {}),
    ("1F376662908AD2CB", "Die Cast", "",
     ["Fit a die to a Mechanical Press (right-click it) and it shapes rods or gears instead of plates. Dies never wear out."],
     ["197FA0167B33DAD3"], [("adv", "creativeengineering:press_die")], 10.0, -2.625, {}),
    ("5AC23E278BB98153", "Steel Parts", "",
     ["Sheets from a plain press, rods and gears from a die press. Most of what comes next is built from these."],
     ["1F376662908AD2CB"], [(CE + "steel_sheet", 8), (CE + "steel_rod", 4), (CE + "steel_gear", 4)], 10.0, -0.875, {}),
    ("6540E65438CC404E", "Steel Mechanism", "",
     ["Gears, sheet and nuggets in the grid: the heavy cousin of the precision mechanism."],
     ["5AC23E278BB98153"], [(CE + "steel_mechanism", 4)], 12.0, -0.875, {}),
    ("1DB17218C17AF38C", "Gunsmith", "",
     ["An iron barrel, flint and a plank make a flintlock; powder and ball loads it. The arsenal goes a long way from here: "
      "rifles, shotguns, the field gun."],
     ["512192F48B4F34D9"], [(CE + "flintlock_pistol", 1), (CE + "powder_and_ball", 8)], 2.0, -2.625, {}),
    ("1EC077742EA87C36", "Something Brewing", "",
     ["A lidded vat made from a basin, copper and a fluid valve. Vats join up to 3x3x4. Heat below ferments fruit, grain "
      "and honey: a campfire works, a Blaze Burner is faster."],
     ["512192F48B4F34D9"], [(CE + "fermenting_vat", 1)], 2.0, 1.75, {}),
    ("1A9AC2EFB97DEFF6", "One for the Road", "",
     ["Bottle something you brewed and drink it."],
     ["1EC077742EA87C36"], [("adv", "creativeengineering:drink")], 4.0, 2.625, {}),
    ("10A3E568309AE8C3", "Distilling", "",
     ["Stack distilling tanks 2 to 8 high on heat. The bottom boils; each level above collects one fraction, heavier ones "
      "lower. Tap a level to draw it off.", "Spirits from brews now, fuels from crude oil later."],
     ["1EC077742EA87C36"], [(CE + "distilling_tank", 2)], 4.0, 1.75, {}),
    ("743A71B1064BEBFE", "Black Gold", "",
     ["Crude oil pools sit in the deserts. Bucket some.", "For a steady supply, a &eSeismic Probe&r finds oil veins underground."],
     ["10A3E568309AE8C3"], [(CE + "crude_oil_bucket", 1)], 6.0, 1.75, {}),
    ("7CC21D67AA058B66", "Paving the Way", "",
     ["Mix heavy oil from the still with sand and gravel (or blast furnace slag) into asphalt. Fast roads."],
     ["743A71B1064BEBFE"], [(CE + "asphalt", 16)], 8.0, 2.625, {}),
    ("6A9A2246C6E8E625", "Nodding Donkey", "",
     ["The Pumpjack crank gearbox turns a shaft into a pumping stroke. Ahead of it: a column of girders or industrial iron, "
      "a Walking Beam Bearing on top, and a &eWellhead&r on an oil vein.", "Right-click the gearbox with an empty hand to see "
      "where the parts go."],
     ["743A71B1064BEBFE", "5AC23E278BB98153"], [(CE + "pumpjack", 1), (CE + "wellhead", 1)], 12.0, 1.75, {}),
    ("2C724421DD6DBB58", "Refined Fuels", "",
     ["Crude oil in the distilling column splits into fuels. Diesel runs engines; gasoline and kerosene have their own uses."],
     ["6A9A2246C6E8E625"], [(CE + "diesel_bucket", 1), (CE + "gasoline_bucket", 1), (CE + "kerosene_bucket", 1)],
     14.0, 1.75, {}),
    ("1083FE0E6167893A", "Compression Ignition", "",
     ["Crankcases in a line form one engine; up to two cylinders lean out above each. Pipe diesel in at the side and turn the "
      "front with a Hand Crank to start it.", "A flywheel and drive chain step its 64 RPM up fourfold."],
     ["6540E65438CC404E", "2C724421DD6DBB58"],
     [(CE + "diesel_crankcase", 1), (CE + "diesel_cylinder", 2), (CE + "diesel_flywheel", 1)], 16.0, 0.0, {}),
    ("1D08C7212F053161", "Chief Engineer", "Creative Engineering's mid-game, complete",
     ["Steel, oil and diesel. The big machines are yours to build."],
     ["1083FE0E6167893A"], [(CE + "steel_mechanism", 8), (CE + "diesel_cylinder", 4), (CE + "steel_ingot", 32)],
     18.0, 0.0, {}),
]


def hexid(*parts):
    # top bit clear: FTB Quests parses ids with Long.parseLong(hex, 16), so an id starting 8-F breaks (I-55)
    return f"{zlib.crc32(('|'.join(parts)).encode()) & 0x7FFFFFFF:08X}{zlib.crc32(('#'.join(parts)).encode()):08X}"


def main():
    old = CH.read_text()
    blocks = {re.search(r'\n\t\t\tid: "(\w+)"', b).group(1): b for b in re.findall(r"\n\t\t\{\n.*?\n\t\t\}", old, re.S)}
    head = old[:old.index("\tquests: [")]
    head = re.sub(r'icon: \{\n\t\tid: "[^"]+"', f'icon: {{\n\t\tid: "{CE}steel_ingot"', head, count=1)
    out = []
    for qid, title, sub, desc, deps, tasks, x, y, extra in QUESTS:
        rew = re.search(r"\n\t\t\trewards: (\[\{.*?\n\t\t\t\}\]|\[\n.*?\n\t\t\t\])\n", blocks.get(qid, ""), re.S)
        rewards = rew.group(1) if rew and "immersive" not in rew.group(1) else \
            f'[{{\n\t\t\t\tid: "{hexid(qid, "xp")}"\n\t\t\t\ttype: "xp"\n\t\t\t\txp: 50\n\t\t\t}}]'
        icon = next((t[0] for t in tasks if t[0] != "adv"), CE + "steel_ingot")
        tl = []
        for t in tasks:
            if t[0] == "adv":
                tl.append(f'\t\t\t\t{{\n\t\t\t\t\tadvancement: "{t[1]}"\n\t\t\t\t\tcriterion: ""\n\t\t\t\t\tid: "{hexid(qid, t[1])}"\n'
                          f'\t\t\t\t\ttype: "advancement"\n\t\t\t\t}}')
            else:
                cnt = f"\t\t\t\t\tcount: {t[1]}L\n" if t[1] > 1 else ""
                tl.append(f'\t\t\t\t{{\n{cnt}\t\t\t\t\tid: "{hexid(qid, t[0])}"\n\t\t\t\t\titem: {{ count: 1, id: "{t[0]}" }}\n'
                          f'\t\t\t\t\ttype: "item"\n\t\t\t\t}}')
        dep = "dependencies: [" + "".join(f'"{d}"' for d in deps) + "]" if len(deps) == 1 else \
            "dependencies: [\n" + "".join(f'\t\t\t\t"{d}"\n' for d in deps) + "\t\t\t]"
        b = (f"\t\t{{\n\t\t\t{dep}\n\t\t\ticon: {{\n\t\t\t\tid: \"{icon}\"\n\t\t\t}}\n\t\t\tid: \"{qid}\"\n"
             f"\t\t\trewards: {rewards}\n")
        if "shape" in extra: b += f'\t\t\tshape: "{extra["shape"]}"\n\t\t\tsize: {extra["size"]}\n'
        elif qid == "1D08C7212F053161": b += '\t\t\tshape: "gear"\n\t\t\tsize: 1.6d\n'
        b += "\t\t\ttasks: [\n" + "\n".join(tl) + "\n\t\t\t]\n" + f"\t\t\tx: {x}d\n\t\t\ty: {y}d\n\t\t}}"
        out.append(b)
    CH.write_text(head + "\tquests: [\n" + "\n".join(out) + "\n\t]\n}\n")

    lang_p = Q / "lang/en_us.snbt"
    lines = lang_p.read_text().split("\n")
    ids = {q[0] for q in QUESTS} | set(DROP)
    keep = [l for l in lines if not any(f"quest.{i}." in l for i in ids)
            and not l.startswith("\tchapter.123C69407B30874B.")]
    at = next(i for i, l in enumerate(lines) if l.startswith("\tchapter.123C69407B30874B.") or any(f"quest.{q}." in l for q in ids))
    at = len([l for l in lines[:at] if l in keep])
    esc = lambda s: s.replace("\\", "\\\\").replace('"', '\\"')
    new = ['\tchapter.123C69407B30874B.title: "Coke and Steel"',
           '\tchapter.123C69407B30874B.chapter_subtitle: ["Creative Engineering"]']
    for qid, title, sub, desc, *_ in QUESTS:
        new.append(f'\tquest.{qid}.title: "{esc(title)}"')
        if sub: new.append(f'\tquest.{qid}.quest_subtitle: "{esc(sub)}"')
        new.append(f'\tquest.{qid}.quest_desc: [' + ", ".join(f'"{esc(d)}"' for d in desc) + "]")
    lang_p.write_text("\n".join(keep[:at] + new + keep[at:]))
    print(f"chapter rewritten: {len(QUESTS)} quests, dropped {len(DROP)}")


if __name__ == "__main__":
    main()
