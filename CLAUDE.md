# Gearwright's Incursions - notes for Claude

Gearwright's Incursions is the sequel/prequel to Gearwright's Hollow; this is its working repo (kragnoth/gearwrights-hollow
and kragnoth/dying_world are frozen history). Read `PROGRESS.md` (repo root) first: aim, current state, open items, regen
order. Passes are numbered I-1, I-2, ...: append a `## Pass I-<n>` entry there for every change (pack or worldgen), keep its
open items current, and name a pass's generator `worldgen/tools/gen_i<n>.py`. The previous pack's log (passes 1 to 9-96,
decisions and reasoning) is `worldgen/docs/hollow/` (search it, don't read it whole).

- Owner: Kragnoth. Prefers efficient, direct answers; shell commands for him in fish syntax; don't launch the game
  headless unless asked. When he gives a specific instruction (where a file goes, how something loads), do exactly that;
  if it looks wrong, ask whether he's tried it and offer the alternative, don't substitute it.
- Pack = `pack/` (manifest, modlist, overrides = the instance folder 1:1) + `server/`. `python3 build.py <version>` makes
  both zips in dist/; `python3 build.py check`; `python3 build.py add-mod <forgecdn url>` for server-mods.txt.
- Datapack = `pack/overrides/kubejs/data`, BUILT from `worldgen/` by `python3 build.py data` (never edit it directly):
  generators write `worldgen/datapack/`; `worldgen/kubejs_base/` = hand-made pack data; `worldgen/user_overrides/data/` =
  Kragnoth's hand edits copied over the generator output (change those files there, never only in a generator);
  `worldgen/user_overrides/removed.txt` = generated files he deleted.
- Merging an instance export: diff its overrides against `pack/overrides`, take intentional changes, ask about the rest;
  its kubejs/data changes go to user_overrides / kubejs_base / removed.txt, not straight into pack/.
- Generators that read `worldgen/reference/*.zip` need those extractions locally (not in git; `worldgen/tools/make_reference.py`).
- Mod data reference: `worldgen/reference/datapack_workbench.zip` (not in git) = Kragnoth's instance run of
  `worldgen/tools/extract_datapack_ref.py` (every mod jar + vanilla client + NeoForge: worldgen JSON, structure .nbt,
  biome/Lithostitched modifiers, overlay data, tags, loot, recipes; `_jars.json` = mod ids + versions; config_snapshot/,
  kubejs_snapshot/). Use it for "original" files instead of hunting jars; ask him to rerun it after mod changes.
  An unzipped, committed copy lives in `worldgen/reference/workbench/` (extracted_by_origin/<jar>/: all data/, assets
  en_us lang + models + blockstates; _jars.json, _SUMMARY.md) - search it directly; refresh it from each new run.
- Namespaces: new structure work goes in `reality_incursions` (Incursions era); `dying_world` = Gearwright's Hollow era,
  left as is unless asked. Keep `dying_world`, `reality_incursions` and `gearwrights` separate. Run Python over untrusted extracted files with `-I`.
- New/changed structure templates: run `python3 -I worldgen/tools/check_templates.py <dir>` (lint) and, for jigsaw
  structures, `python3 -I worldgen/tools/sim_jigsaw.py <ns:structure> 300` (assembly) before shipping.
- Tell Kragnoth when a pass DELETES files (unzip-over-the-top would leave them behind).
- Commit each pass separately with a message naming the pass.
- KubeJS (Rhino 2101): use `let`, never `const`, inside loops and try blocks (`python3 -I worldgen/tools/lint_kubejs.py`);
  avoid overloaded Java methods (Rhino can't choose) - pick a single-overload method; `event.cancel()` last;
  `runCommandSilent` returns nothing.
