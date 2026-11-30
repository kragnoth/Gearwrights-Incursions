#!/usr/bin/env python3
"""Pass I-14 (one-shot on pack/overrides/config/ftbquests/quests): the Gearwright's Hollow questline goes.

- deletes the chapters The Incursion (6e5c1a7d0b9f4a21) and Master of the Hollow (047b3beda87cb20d);
- removes the Hollow-structure quests from Wilds & Ruins and Into the Depths (by title);
- re-links dependants of a removed quest to that quest's own dependencies (dropping links into deleted chapters), and every lang line of a removed chapter/quest/task/reward.
Lore lines in the kept quests are rewritten separately (by hand, same pass). Safe to re-run.
"""
import re
from pathlib import Path

Q = Path(__file__).resolve().parents[3] / "pack/overrides/config/ftbquests/quests"
DROP_CHAPTERS = ("6e5c1a7d0b9f4a21", "047b3beda87cb20d")
DROP_TITLES = {
    "10e207a2a56a7ab6": ("Gone Quiet", "Landmarks", "Ruined Chapel", "The Plague House", "Collapsed Minehead",
                         "Proving Grounds", "Pathfinder"),
    "6a3d5b7fcab349ba": ("The Foundry", "Fortified Hold"),
}
QUEST = re.compile(r"\n\t\t\{\n.*?\n\t\t\}", re.S)


def main():
    lang_p = Q / "lang/en_us.snbt"
    lang = lang_p.read_text()
    gone_ids = set()
    via = {}   # removed quest -> its own dependencies (dependants are re-linked through it)
    for c in DROP_CHAPTERS:
        p = Q / f"chapters/{c}.snbt"
        if p.exists():
            gone_ids |= set(re.findall(r'\bid: "([0-9A-F]{16})"', p.read_text()))
            p.unlink()
    for c, titles in DROP_TITLES.items():
        p = Q / f"chapters/{c}.snbt"
        t = p.read_text()
        for blk in QUEST.findall(t):
            qid = re.search(r'\n\t\t\tid: "([0-9A-F]{16})"', blk)
            if not qid: continue
            m = re.search(rf'quest\.{qid.group(1)}\.title: "(.*)"', lang)
            if m and m.group(1) in titles:
                gone_ids |= set(re.findall(r'\bid: "([0-9A-F]{16})"', blk))
                dm = re.search(r"dependencies: \[([^\]]*)\]", blk)
                via[qid.group(1)] = re.findall(r'"([0-9A-F]{16})"', dm.group(1)) if dm else []
                t = t.replace(blk, "", 1)
        t = re.sub(r"\[\s*\]\s*\n(?=\t\t\{)", "[\n", t)
        p.write_text(t)
    # dependencies on removed quests
    for p in (Q / "chapters").glob("*.snbt"):
        t = p.read_text()
        def fix(m):
            ids = []
            todo = re.findall(r'"([0-9A-F]{16})"', m.group(1))
            while todo:
                i = todo.pop(0)
                if i in via: todo = via[i] + todo
                elif i not in gone_ids and i not in ids: ids.append(i)
            if ids == re.findall(r'"([0-9A-F]{16})"', m.group(1)): return m.group(0)
            if len(ids) > 1:
                ind = re.search(r"\n(\t+)\S", m.group(1))
                ind = ind.group(1) if ind else "\t\t\t\t"
                return "dependencies: [\n" + "".join(f'{ind}"{i}"\n' for i in ids) + ind[:-1] + "]"
            return "dependencies: [" + " ".join(f'"{i}"' for i in ids) + "]"
        t2 = re.sub(r"dependencies: \[([^\]]*)\]", fix, t)
        if t2 != t: p.write_text(t2)
    lines = [l for l in lang.split("\n")
             if not any(f".{i}." in l for i in gone_ids)]
    lang_p.write_text("\n".join(lines))
    print(f"removed {len(gone_ids)} ids")


if __name__ == "__main__":
    main()
