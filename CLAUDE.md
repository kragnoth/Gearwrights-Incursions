# Gearwright's Incursions - notes for Claude

The working repo for the pack from 2026-11-30 on (kragnoth/gearwrights-hollow and kragnoth/dying_world are frozen;
they're history). Read `worldgen/PROGRESS.md` first: current state, open items, regen order. Append a `## Pass X-Y`
entry there for every change (pack or worldgen) and keep its open items current. Older passes and decisions:
`worldgen/docs/progress_history.md` (search it, don't read it whole).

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
- Namespaces: new structure work goes in `reality_incursions` (Incursions era); `dying_world` = Gearwright's Hollow era,
  left as is unless asked. Keep `dying_world`, `reality_incursions` and `gearwrights` separate. Run Python over untrusted extracted files with `-I`.
- Tell Kragnoth when a pass DELETES files (unzip-over-the-top would leave them behind).
- Commit each pass separately with a message naming the pass.
- KubeJS (Rhino 2101): use `let`, never `const`, inside loops and try blocks (`python3 -I worldgen/tools/lint_kubejs.py`);
  avoid overloaded Java methods (Rhino can't choose) - pick a single-overload method; `event.cancel()` last;
  `runCommandSilent` returns nothing.
