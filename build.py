#!/usr/bin/env python3
"""Gearwright's Incursions build script. Needs only Python 3.8+ (no extra packages).

  python3 build.py [version]     check, then build dist/Gearwrights_Incursions_<version>.zip (CurseForge client pack)
                                 and dist/Gearwrights_Incursions_Server_<version>.zip (dedicated server)
  python3 build.py check         only run the checks
  python3 build.py data          rebuild the datapack from worldgen/ (generators' output + kubejs_base + user_overrides)
                                 and replace pack/overrides/kubejs/data with it
  python3 build.py add-mod URL   add or update a server mod from its CurseForge download URL
                                 (https://edge.forgecdn.net/files/1234/567/name.jar), with its SHA-1

<version> defaults to the "version" in pack/manifest.json. Quote versions with spaces: python3 build.py "1.0.7 Alpha"
"""
import hashlib, json, os, re, sys, urllib.request, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PACK = ROOT / "pack"
OVERRIDES = PACK / "overrides"
SERVER = ROOT / "server"
DIST = ROOT / "dist"

# CurseForge project IDs of mods that crash a dedicated server, so they're not in server/server-mods.txt
CLIENT_ONLY = {1422344: "Create JEI Compat", 1242344: "Easy Auto Cycler", 394468: "Sodium",
               511319: "Reese's Sodium Options", 1371053: "Saros Boosted Brightness", 557076: "Freecam",
               854213: "Colorful Hearts"}
# Files the game rewrites at runtime; never packed even if they exist locally
SKIP = re.compile(r"(^|/)\.bak\.|\.bak\.\d+$|^config/jei/world/|^config/wastelandvision/(\.generated/|mappings-)")
# Our structure namespaces (dying_world = Gearwright's Hollow era, reality_incursions = new work)
OWN_NS = ("dying_world", "reality_incursions")
# Folders of the client pack that the server zip also needs
SERVER_PARTS = ("config/", "defaultconfigs/", "kubejs/")


def manifest():
    return json.loads((PACK / "manifest.json").read_text(encoding="utf-8"))


def override_files():
    for f in sorted(OVERRIDES.rglob("*")):
        rel = f.relative_to(OVERRIDES).as_posix()
        if f.is_file() and not SKIP.search(rel):
            yield f, rel


# ------------------------------------------------------------------------------------------------ checks
def check_json(errs):
    n = 0
    for f, rel in override_files():
        if rel.startswith("kubejs/") and f.suffix in (".json", ".mcmeta"):   # (mod configs may be JSON5 with comments)
            n += 1
            try:
                json.loads(f.read_text(encoding="utf-8"))
            except Exception as e:
                errs.append(f"{rel}: invalid JSON ({e})")
    return n


def check_structures(errs):
    """Every structure our structure sets name must exist, with its biome tag."""
    data = OVERRIDES / "kubejs/data"
    for f in sorted(x for o in OWN_NS for x in (data / f"{o}/worldgen/structure_set").glob("*.json")):
        j = json.loads(f.read_text(encoding="utf-8"))
        for e in j.get("structures", []):
            ns, _, sid = e["structure"].partition(":")
            if ns not in OWN_NS:
                continue
            sf = data / ns / "worldgen/structure" / f"{sid}.json"
            if not sf.exists():
                errs.append(f"{f.name}: missing structure {e['structure']}")
                continue
            sj = json.loads(sf.read_text(encoding="utf-8")); sj = sj.get("delegate", sj)
            b = sj.get("biomes", "")
            if isinstance(b, str) and b.startswith("#") and b[1:].split(":")[0] in OWN_NS:
                bns, _, bp = b[1:].partition(":")
                if not (data / bns / "tags/worldgen/biome" / f"{bp}.json").exists():
                    errs.append(f"{sf.name}: missing biome tag {b}")
        pl = j.get("placement", {})
        if pl.get("spacing", 1) <= pl.get("separation", 0):
            errs.append(f"{f.name}: spacing must be greater than separation")


def _strip_js(src):
    """Blank out comments and string literals, keeping offsets."""
    out, i, n = list(src), 0, len(src)
    while i < n:
        if src.startswith("//", i):
            j = src.find("\n", i); j = n if j < 0 else j
        elif src.startswith("/*", i):
            j = src.find("*/", i + 2); j = n if j < 0 else j + 2
        elif src[i] in "'\"`":
            j = i + 1
            while j < n and src[j] != src[i]:
                j += 2 if src[j] == "\\" else 1
            j += 1
        else:
            i += 1; continue
        out[i:j] = [c if c == "\n" else " " for c in src[i:j]]; i = j
    return "".join(out)


def _block(s, i):
    """Span of the body starting at or after i (a {...} block or a single line)."""
    while i < len(s) and s[i].isspace():
        i += 1
    if i < len(s) and s[i] == "{":
        d = 0
        for j in range(i, len(s)):
            d += {"{": 1, "}": -1}.get(s[j], 0)
            if d == 0:
                return i, j
    j = s.find("\n", i)
    return i, len(s) if j < 0 else j


def check_kubejs(errs):
    """Rhino (KubeJS 2101): `const` inside a loop or try block breaks at runtime. Use `let` there."""
    for f in sorted((OVERRIDES / "kubejs").rglob("*.js")):
        src = f.read_text(encoding="utf-8", errors="replace"); s = _strip_js(src)
        for m in re.finditer(r"\b(?:for|while)\s*\(|\btry\b", s):
            i = m.end()
            if m.group(0) != "try":                       # skip the loop header (...)
                d = 1
                while i < len(s) and d:
                    d += {"(": 1, ")": -1}.get(s[i], 0); i += 1
            a, b = _block(s, i)
            for c in re.finditer(r"\bconst\b", s[a:b]):
                line = src.count("\n", 0, a + c.start()) + 1
                errs.append(f"{f.relative_to(OVERRIDES).as_posix()}:{line}: use let, not const, inside loops/try")


def server_mods():
    """[(sha1, url, fileID)] from server/server-mods.txt"""
    out = []
    for line in (SERVER / "server-mods.txt").read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            sha, url = line.split()[:2]
            a, b = re.search(r"/files/(\d+)/(\d+)/", url).groups()
            out.append((sha, url, int(a) * 1000 + int(b)))
    return out


def check_server_mods(errs):
    """server-mods.txt = manifest minus CLIENT_ONLY minus resource packs (manifest projects modlist.html doesn't list)."""
    man = {f["fileID"]: f["projectID"] for f in manifest()["files"]}
    srv = {fid for _, _, fid in server_mods()}
    for fid in sorted(srv - set(man)):
        errs.append(f"server-mods.txt: file {fid} is not in pack/manifest.json (old version? run add-mod with the new URL)")
    listed = {int(p) for p in re.findall(r"curseforge\.com/projects/(\d+)", (PACK / "modlist.html").read_text(encoding="utf-8"))}
    packs = {p for p in man.values() if p not in listed}
    for fid in sorted(set(man) - srv):
        p = man[fid]
        if p not in CLIENT_ONLY and p not in packs:
            errs.append(f"server-mods.txt: project {p} file {fid} is missing (python3 build.py add-mod <its download URL>), "
                        "or add it to CLIENT_ONLY in build.py if it crashes a server")
    for fid in sorted(srv & set(man)):
        if man[fid] in CLIENT_ONLY:
            errs.append(f"server-mods.txt: {CLIENT_ONLY[man[fid]]} is client-only and crashes a server")
    return len(srv)


def check_text(errs):
    """Text that only fails in game: a lone '%' in FTB Quests lang (it goes through String.format -> 'Format error'),
    and exponent notation (5e-05) in Pufferfish's Skills expressions (it reads '5e' as a variable)."""
    lang = OVERRIDES / "config/ftbquests/quests/lang/en_us.snbt"
    if lang.exists():
        for i, line in enumerate(lang.read_text(encoding="utf-8").split("\n"), 1):
            if re.search(r"%(?!%|\d*\$?[sd])", line.replace("%%", "")):
                errs.append(f"ftbquests lang line {i}: lone '%' (write %%)")
            if re.search(r"(?<!\\\\)&(?![0-9a-fk-orA-FK-OR#])", line):
                errs.append(f"ftbquests lang line {i}: literal '&' (write \\\\& in the snbt)")
    qdir = OVERRIDES / "config/ftbquests/quests"
    for f in sorted(qdir.rglob("*.snbt")):           # FTB Quests ids go through Long.parseLong(hex, 16): 0-7 first
        for m in sorted(set(re.findall(r'(?<![0-9A-Fa-f])[89A-F][0-9A-F]{15}(?![0-9A-Fa-f])', f.read_text(encoding="utf-8")))):
            errs.append(f"{f.relative_to(qdir)}: quest id {m} has its top bit set (FTB can't parse it)")
    for f in sorted((OVERRIDES / "kubejs/data").glob("*/puffish_skills/categories/*/experience.json")):
        for m in re.finditer(r'"(?:expression|experience)":\s*"([^"]*)"', f.read_text(encoding="utf-8")):
            if re.search(r"\d[eE][-+]?\d", m.group(1)):
                errs.append(f"{f.relative_to(OVERRIDES)}: exponent in expression '{m.group(1)}'")


def check_villagers(errs):
    """A villager in one of our structure templates must carry its trades ("Offers"): otherwise worldgen rolls them while
    saving the entity, and a map trade's structure search deadlocks chunk generation (I-56)."""
    sys.path.insert(0, str(ROOT / "worldgen/tools"))
    import nbtrw
    for o in OWN_NS:
        for f in sorted((OVERRIDES / "kubejs/data" / o).glob("structure/**/*.nbt")):
            try:
                ents = nbtrw.read(f.read_bytes())[1].get("entities")
            except Exception as e:
                errs.append(f"{f.name}: unreadable NBT ({e})"); continue
            for x in (ents[1][1] if ents else []):
                n = x.get("nbt", (10, {}))[1]
                if n.get("id", (8, ""))[1] == "minecraft:villager" and "Offers" not in n:
                    errs.append(f"{f.relative_to(OVERRIDES / 'kubejs/data')}: villager without Offers (worldgen deadlock risk)")


def known_items():
    """Item ids the mods really have, from the instance reference (worldgen/reference/datapack_workbench.zip):
    item models, item.* lang keys and ids named in recipes/loot/advancements. None if the reference is missing."""
    ref = ROOT / "worldgen/reference/datapack_workbench.zip"
    if not ref.exists():
        return None
    known = set()
    idre = re.compile(r'"(?:item|id|result)"\s*:\s*"([a-z0-9_.-]+:[a-z0-9_/.-]+)"')
    with zipfile.ZipFile(ref) as z:
        for n in z.namelist():
            m = re.search(r"/assets/([^/]+)/models/item/(.+)\.json$", n)
            if m:
                known.add(f"{m[1]}:{m[2]}"); continue
            if re.search(r"/assets/[^/]+/lang/en_us\.json$", n):
                try:
                    for k in json.loads(z.read(n)):
                        m = re.match(r"item\.([a-z0-9_]+)\.([a-z0-9_.]+)$", k)
                        if m: known.add(f"{m[1]}:{m[2]}")
                except Exception:
                    pass
            elif re.search(r"/data/[^/]+/(recipe|loot_table|advancement)s?/.*\.json$", n):
                known.update(idre.findall(z.read(n).decode("utf-8", "ignore")))
    mods = os.environ.get("GI_MODS_DIR")         # optional: a current mods folder, for mods updated since the reference
    if mods:
        import io
        def scan(z):
            for n in z.namelist():
                if n.startswith("META-INF/jarjar/") and n.endswith(".jar"):
                    try: scan(zipfile.ZipFile(io.BytesIO(z.read(n))))
                    except Exception: pass
                    continue
                m = re.match(r"assets/([^/]+)/models/item/(.+)\.json$", n)
                if m:
                    known.add(f"{m[1]}:{m[2]}")
                elif re.match(r"assets/[^/]+/lang/en_us\.json$", n):
                    try:
                        for k in json.loads(z.read(n)):
                            m = re.match(r"item\.([a-z0-9_]+)\.([a-z0-9_.]+)$", k)
                            if m: known.add(f"{m[1]}:{m[2]}")
                    except Exception:
                        pass
                elif re.match(r"data/[^/]+/(recipe|loot_table|advancement)s?/.*\.json$", n):
                    known.update(idre.findall(z.read(n).decode("utf-8", "ignore")))
        for j in sorted(Path(mods).glob("*.jar")):
            try: scan(zipfile.ZipFile(j))
            except Exception: pass
    return known


def check_items(errs):
    """Items named by the skill trees, our advancements and the quest book exist (an unknown item stops Pufferfish's
    Skills loading the whole kskills pack)."""
    known = known_items()
    if known is None:
        return False
    # Without GI_MODS_DIR the reference may predate a mod update, so unknowns are warnings, not failures.
    strict = bool(os.environ.get("GI_MODS_DIR"))
    data = OVERRIDES / "kubejs/data"
    warned = set()
    def chk(i, where):
        if i and ":" in i and i not in known and not i.startswith("#"):
            if strict:
                errs.append(f"{where}: unknown item {i}")
            elif (where, i) not in warned:
                warned.add((where, i)); print(f"warning: {where}: item {i} not in the reference (stale reference, or a typo?)")
    for f in sorted(data.glob("*/puffish_skills/**/*.json")):
        for m in re.findall(r'"item":\s*"([a-z0-9_]+:[a-z0-9_/]+)"', f.read_text(encoding="utf-8")):
            chk(m, f.relative_to(data))
    for o in OWN_NS + ("kskills",):
        for f in sorted((data / o).glob("advancement/**/*.json")):
            for m in re.findall(r'"(?:id|items)":\s*"([a-z0-9_]+:[a-z0-9_/]+)"', f.read_text(encoding="utf-8")):
                chk(m, f.relative_to(data))
    for f in sorted((OVERRIDES / "config/ftbquests/quests/chapters").glob("*.snbt")):
        for m in re.findall(r'\bid: "([a-z0-9_]+:[a-z0-9_/]+)"', f.read_text(encoding="utf-8")):
            chk(m, f"quests/{f.name}")
    return True


def check():
    errs = []
    nj = check_json(errs)
    check_structures(errs)
    check_kubejs(errs)
    ns = check_server_mods(errs)
    check_text(errs)
    check_villagers(errs)
    items = check_items(errs)
    print(f"checked {nj} JSON files, KubeJS scripts, structure sets, {ns} server mods, quest/skill text"
          + ((", item ids" + (" (GI_MODS_DIR)" if os.environ.get("GI_MODS_DIR") else " (reference only: warnings)"))
             if items else " (no reference zip: item ids not checked)"))
    if errs:
        print("\n".join(errs))
        sys.exit(f"{len(errs)} problem(s) found")
    print("OK")


# ------------------------------------------------------------------------------------------------ build
def build(version):
    check()
    DIST.mkdir(exist_ok=True)
    tag = version.replace(" ", "_")
    man = manifest(); man["version"] = version
    client = DIST / f"Gearwrights_Incursions_{tag}.zip"
    with zipfile.ZipFile(client, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json", json.dumps(man, indent=2) + "\n")
        z.write(PACK / "modlist.html", "modlist.html")
        files = list(override_files())
        for f, rel in files:
            z.write(f, "overrides/" + rel)
    print(f"wrote {client} ({len(files)} override files)")

    server = DIST / f"Gearwrights_Incursions_Server_{tag}.zip"
    n = 0
    with zipfile.ZipFile(server, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(SERVER.iterdir()):
            if not f.is_file():
                continue
            if f.name == "README.txt":                    # "server files (x.y.z)" -> this version
                z.writestr(f.name, re.sub(r"\(\d[^)]*\)", f"({version})", f.read_text(encoding="utf-8"), count=1))
            else:
                info = zipfile.ZipInfo(f.name, (1980, 1, 1, 0, 0, 0))
                info.external_attr = (0o755 if f.suffix == ".sh" else 0o644) << 16   # start.sh stays executable
                z.writestr(info, f.read_bytes(), zipfile.ZIP_DEFLATED)
            n += 1
        for f, rel in override_files():
            # jars in overrides/mods are mods that aren't on CurseForge; the server needs them too
            if rel.startswith(SERVER_PARTS) or (rel.startswith("mods/") and rel.endswith(".jar")):
                z.write(f, rel); n += 1
    print(f"wrote {server} ({n} files)")


def data():
    """worldgen/tools/build.py -> worldgen/dist/kubejs_data.zip -> pack/overrides/kubejs/data (replaced whole)."""
    import shutil, subprocess
    wg = ROOT / "worldgen"
    if subprocess.call([sys.executable, str(wg / "tools/build.py")]):
        sys.exit("worldgen build failed")
    target = OVERRIDES / "kubejs/data"
    before = {p.relative_to(target).as_posix() for p in target.rglob("*") if p.is_file()} if target.exists() else set()
    shutil.rmtree(target, ignore_errors=True)
    with zipfile.ZipFile(wg / "dist/kubejs_data.zip") as z:
        names = [n for n in z.namelist() if n.startswith("data/") and not n.endswith("/")]
        for n in names:
            out = target / n[5:]; out.parent.mkdir(parents=True, exist_ok=True); out.write_bytes(z.read(n))
    after = {n[5:] for n in names}
    gone = sorted(before - after)
    print(f"pack/overrides/kubejs/data: {len(after)} files ({len(after - before)} new, {len(gone)} removed)")
    for g in gone[:50]:
        print("  removed", g)


def add_mod(url):
    m = re.match(r"https://edge\.forgecdn\.net/files/(\d+)/(\d+)/([^/]+\.jar)$", url)
    if not m:
        sys.exit("expected https://edge.forgecdn.net/files/<first digits>/<last 3 digits>/<file>.jar")
    fid = int(m.group(1)) * 1000 + int(m.group(2))
    print(f"downloading {m.group(3)} ...")
    with urllib.request.urlopen(url) as r:
        sha = hashlib.sha1(r.read()).hexdigest()
    projects = {f["fileID"]: f["projectID"] for f in manifest()["files"]}
    if fid not in projects:
        print("note: this file ID is not in pack/manifest.json yet; copy in the manifest.json from your CurseForge export first")
    rows = []
    for s, u, f in server_mods():
        if u == url:
            continue
        if fid in projects and f not in projects:        # manifest moved on: an old version of this or another mod
            print(f"removed old entry {u.rsplit('/', 1)[1]} (not in pack/manifest.json)")
            continue
        rows.append((s, u))
    rows.append((sha, url))
    rows.sort(key=lambda r: r[1].rsplit("/", 1)[1].lower())
    head = [l + "\n" for l in (SERVER / "server-mods.txt").read_text(encoding="utf-8").splitlines() if l.startswith("#")]
    (SERVER / "server-mods.txt").write_text("".join(head) + "".join(f"{s} {u}\n" for s, u in rows), encoding="utf-8")
    print(f"server-mods.txt: {m.group(3)} {sha}")


if __name__ == "__main__":
    os.chdir(ROOT)
    args = sys.argv[1:]
    if args[:1] == ["check"]:
        check()
    elif args[:1] == ["data"]:
        data()
    elif args[:1] == ["add-mod"] and len(args) == 2:
        add_mod(args[1])
    elif len(args) <= 1 and not (args and args[0].startswith("-")):
        build(args[0] if args else manifest().get("version", "dev"))
    else:
        print(__doc__); sys.exit(1)
