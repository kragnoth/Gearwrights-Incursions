# Gearwright's Incursions

A Minecraft 1.21.1 NeoForge modpack by Kragnoth, the continuation of Gearwright's Hollow. This repo holds everything:
the pack exactly as the instance has it, and the worldgen workshop (Dying World structures, generators and audits) that
builds its datapack. Building the pack itself needs nothing but Python.

## Layout

| Path | What it is |
|---|---|
| `pack/manifest.json`, `pack/modlist.html` | The mod list, exactly as a CurseForge export writes it |
| `pack/overrides/` | Everything that goes into the instance folder: `config/`, `defaultconfigs/`, `kubejs/` (scripts, assets and the built datapack in `kubejs/data/`), `resourcepacks/`, `options.txt` |
| `server/` | Dedicated-server files: start scripts, `server-mods.txt` (SHA-1 + CurseForge URL per mod), README |
| `build.py` | Checks the pack, builds both zips, rebuilds the datapack, adds server mods |
| `PROGRESS.md` | Aim, current state, open items, regen order and the pass log (I-1, I-2, ...) |
| `worldgen/` | Datapack sources and tools (was kragnoth/dying_world): `datapack/` (generator output), `kubejs_base/` (hand-made pack data), `user_overrides/` (hand edits laid over generator output, plus `removed.txt`), `datapack_imported/`, `tools/` (generators: `gen_pass*.py` from Gearwright's Hollow, `gen_i*.py` for Incursions; audits; `build.py`), `docs/hollow/` (the previous pack's log, CurseForge page and logo) |

## Build

Needs Python 3.8 or newer, nothing else.

```sh
python3 build.py                  # version from pack/manifest.json
python3 build.py "1.0.8 Alpha"    # or name it
```

The zips land in `dist/`:

- `Gearwrights_Incursions_<version>.zip`: the client pack. Import it into CurseForge, Prism or another launcher, or upload it to CurseForge.
- `Gearwrights_Incursions_Server_<version>.zip`: the server. Unzip it and run `start.sh` or `start.bat`. It downloads the mods and NeoForge itself.

`python3 build.py check` runs only the checks:
- the datapack JSON is valid;
- every Dying World structure exists;
- the KubeJS scripts have no `const` inside loops or `try` blocks, which breaks Rhino;
- `server-mods.txt` matches the manifest.

No Python? Open the repo's **Actions** tab, pick **build**, then **Run workflow**. It makes a GitHub release with both zips attached.

## Changing the pack

**Configs, scripts and assets.** Edit the files under `pack/overrides/`, or copy them over from your test instance (Prism: `instances/<name>/minecraft/`). The folders line up one to one.

**Datapack (`kubejs/data`).** Don't edit `pack/overrides/kubejs/data` directly: it is rebuilt from `worldgen/`.
- Hand edits to generated files go in `worldgen/user_overrides/data/` (same paths); deletions of generated files go in `worldgen/user_overrides/removed.txt`.
- Hand-made pack data (skill tree, Mob Rules, recipes...) lives in `worldgen/kubejs_base/data/`.
- Structure changes are made by generator scripts in `worldgen/tools/` (new work in the `reality_incursions` namespace), re-run in the order in `PROGRESS.md`.
- Then `python3 build.py data` rebuilds and replaces `pack/overrides/kubejs/data`, listing anything it removed.

**Adding, removing or updating mods.**
1. Change the mods in your launcher instance and export it for CurseForge.
2. Copy the export's `manifest.json` and `modlist.html` into `pack/` (keep the pack name).
3. For each new or updated mod, find its file on CurseForge, copy the download link (`https://edge.forgecdn.net/files/…/….jar`) and run:
   ```sh
   python3 build.py add-mod https://edge.forgecdn.net/files/9828/689/cultivar-0.2.16.jar
   ```
   This adds the mod to `server/server-mods.txt` with its SHA-1 and drops the version it replaces.
4. For a removed mod, delete its line from `server/server-mods.txt`.
5. Run `python3 build.py check`. It names anything still missing.

A mod that crashes a dedicated server goes into `CLIENT_ONLY` at the top of `build.py` instead. Resource packs never go into `server-mods.txt`; the check tells them apart by their absence from `modlist.html`.

Jars that aren't on CurseForge go in `pack/overrides/mods/`. They ship in both zips.

## License

MIT (see `LICENSE`) for Kragnoth's own work in this repo: the build script, datapack, generators, scripts, quests and pack
configuration. The mods themselves are downloaded from CurseForge and keep their own licences; third-party assets and
resource packs bundled under `pack/overrides/` stay under their authors' terms.
