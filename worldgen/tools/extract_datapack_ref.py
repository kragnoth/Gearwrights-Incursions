import argparse
import fnmatch
import io
import json
import os
import re
import shutil
import sys
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Set, Tuple


DEFAULT_DATA_PATTERNS = [
    # structure templates (raw NBT, not prettified) - jigsaw pools, loot tables and entities live in these
    "data/*/structure/**/*.nbt",
    "data/*/structures/**/*.nbt",
    # NeoForge / Lithostitched modifiers live outside worldgen/
    "data/*/neoforge/biome_modifier/**/*.json",
    "data/*/neoforge/structure_modifier/**/*.json",
    "data/*/neoforge/loot_modifiers/**/*.json",
    "data/*/neoforge/data_maps/**/*.json",
    "data/*/data_maps/**/*.json",
    "data/*/lithostitched/**/*.json",
    "data/*/worldgen/configured_carver/*.json",
    "data/*/worldgen/noise/*.json",
    "data/*/worldgen/multi_noise_biome_source_parameter_list/*.json",
    "data/*/worldgen/world_preset/*.json",
    "data/*/worldgen/flat_level_generator_preset/*.json",
    "data/*/enchantment/**/*.json",
    "data/*/enchantment_provider/**/*.json",
    "data/*/worldgen/biome/*.json",
    "data/*/worldgen/configured_feature/*.json",
    "data/*/worldgen/placed_feature/*.json",
    "data/*/worldgen/density_function/*.json",
    "data/*/worldgen/noise_settings/*.json",
    "data/*/worldgen/biome_modifier/*.json",
    "data/*/worldgen/structure/*.json",
    "data/*/worldgen/structure_set/*.json",
    "data/*/worldgen/processor_list/*.json",
    "data/*/worldgen/template_pool/*.json",
    "data/*/dimension/*.json",
    "data/*/dimension_type/*.json",
    "data/*/loot_table/**/*.json",
    "data/*/loot_tables/**/*.json",
    "data/*/recipe/**/*.json",
    "data/*/recipes/**/*.json",
    "data/*/tags/**/*.json",
    "data/*/advancement/**/*.json",
    "data/*/damage_type/*.json",
    "data/*/trim_material/*.json",
    "data/*/trim_pattern/*.json",
    "data/*/jukebox_song/*.json",
    "data/*/painting_variant/*.json",
    "data/*/wolf_variant/*.json",
]

# Bulk with little use for pack work; skipped unless --include-noise.
NOISE_PATTERNS = [
    "data/*/advancement/recipes/**",
    "data/*/advancements/recipes/**",
    "data/*/loot_table/blocks/**",
    "data/*/loot_tables/blocks/**",
]

DEFAULT_ASSET_PATTERNS = [
    "assets/*/models/**/*.json",
    "assets/*/blockstates/*.json",
    "assets/*/lang/*.json",
    "assets/*/particles/*.json",
]

DEFAULT_KUBEJS_PATTERNS = [
    "kubejs/data/**/*",
    "kubejs/assets/**/*",
    "kubejs/server_scripts/**/*",
    "kubejs/startup_scripts/**/*",
    "kubejs/client_scripts/**/*",
]

NS_REF_RE = re.compile(r"\b([a-z][a-z0-9_.-]{1,63}):([a-z0-9_./-]+)")


def match_any(path_posix: str, patterns: List[str]) -> bool:
    return any(fnmatch.fnmatchcase(path_posix, pat) for pat in patterns)


# Data can sit below a prefix inside a jar: pack.mcmeta overlay folders (e.g. Geophilic's biomes_1_21/data/...)
# and built-in packs (resourcepacks/<name>/data/...). Split such a path into (prefix, data/... path).
PREFIXED_RE = re.compile(r"^(.+?)/((?:data|assets)/.+)$")


def split_prefix(entry_posix: str) -> Tuple[str, str]:
    if entry_posix.startswith(("data/", "assets/")):
        return "", entry_posix
    m = PREFIXED_RE.match(entry_posix)
    return (m.group(1), m.group(2)) if m else ("", entry_posix)


def parse_mod_filter(raw_mods: Optional[str]) -> Optional[Set[str]]:
    if not raw_mods:
        return None
    return {m.strip().lower() for m in raw_mods.split(",") if m.strip()}


def extract_namespace_from_entry(entry_posix: str) -> Optional[str]:
    parts = split_prefix(entry_posix)[1].split("/")
    if len(parts) >= 3 and parts[0] in ("data", "assets"):
        return parts[1].lower()
    return None


def parse_toml_mod_ids_and_deps(raw_text: str) -> Tuple[List[str], List[str]]:
    """Lightweight parser for mods.toml / neoforge.mods.toml modIds and [[dependencies.<modid>]]."""
    mod_ids: List[str] = []
    deps: List[str] = []
    versions: Dict[str, str] = {}
    current_dep_owner: Optional[str] = None
    in_mods_block = False

    for line in raw_text.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith("[[") and s.endswith("]]"):
            header = s[2:-2].strip()
            in_mods_block = header == "mods"
            current_dep_owner = None
            if header.startswith("dependencies."):
                parts = header.split(".")
                if len(parts) >= 2:
                    current_dep_owner = parts[1].strip().lower()
            continue

        if "=" in s:
            key, val = [x.strip() for x in s.split("=", 1)]
            clean_val = val.strip().strip('"').strip("'").lower()
            if in_mods_block and key == "modId" and clean_val:
                if clean_val not in mod_ids:
                    mod_ids.append(clean_val)
            elif in_mods_block and key == "version" and mod_ids:
                versions.setdefault(mod_ids[-1], val.strip().strip('"').strip("'"))
            elif current_dep_owner and key == "modId" and clean_val:
                if clean_val not in deps:
                    deps.append(clean_val)

    return mod_ids, deps, versions


def inspect_jar_metadata(zf: zipfile.ZipFile) -> Dict[str, Any]:
    names = set(zf.namelist())
    mod_ids: List[str] = []
    deps: List[str] = []
    versions: Dict[str, str] = {}
    impl_version = ""
    if "META-INF/MANIFEST.MF" in names:
        try:
            for line in zf.read("META-INF/MANIFEST.MF").decode("utf-8", errors="replace").splitlines():
                if line.startswith("Implementation-Version:"):
                    impl_version = line.split(":", 1)[1].strip()
        except Exception:
            pass
    jarjar_entries: Dict[str, str] = {}

    for toml_path in ("META-INF/neoforge.mods.toml", "META-INF/mods.toml"):
        if toml_path in names:
            try:
                txt = zf.read(toml_path).decode("utf-8", errors="replace")
                m_ids, m_deps, m_ver = parse_toml_mod_ids_and_deps(txt)
                for k, v in m_ver.items():
                    versions.setdefault(k, impl_version if "${" in v and impl_version else v)
                for mid in m_ids:
                    if mid not in mod_ids:
                        mod_ids.append(mid)
                for dep in m_deps:
                    if dep not in deps:
                        deps.append(dep)
            except Exception:
                pass

    if "fabric.mod.json" in names:
        try:
            data = json.loads(zf.read("fabric.mod.json").decode("utf-8", errors="replace"))
            if isinstance(data, dict):
                fid = data.get("id")
                if isinstance(fid, str) and fid.strip():
                    fid_l = fid.strip().lower()
                    if isinstance(data.get("version"), str):
                        versions.setdefault(fid_l, data["version"])
                    if fid_l not in mod_ids:
                        mod_ids.append(fid_l)
                for section in ("depends", "recommends", "suggests"):
                    sec = data.get(section)
                    if isinstance(sec, dict):
                        for dep_id in sec.keys():
                            d_l = str(dep_id).strip().lower()
                            if d_l and d_l != "minecraft" and d_l not in deps:
                                deps.append(d_l)
        except Exception:
            pass

    if "META-INF/jarjar/metadata.json" in names:
        try:
            jj = json.loads(zf.read("META-INF/jarjar/metadata.json").decode("utf-8", errors="replace"))
            for item in jj.get("jars", []):
                path_in_jar = item.get("path")
                ident = item.get("identifier", {})
                coord = None
                if isinstance(ident, dict):
                    g = ident.get("group")
                    a = ident.get("artifact")
                    if g and a:
                        coord = f"{g}:{a}"
                if path_in_jar:
                    jarjar_entries[path_in_jar.lstrip("./")] = coord or ""
        except Exception:
            pass

    return {
        "mod_ids": mod_ids,
        "versions": versions,
        "has_pack_overlays": "pack.mcmeta" in names and b'"overlays"' in zf.read("pack.mcmeta"),
        "dependencies": deps,
        "jarjar_coords": jarjar_entries,
    }


def extract_referenced_namespaces(raw_bytes: bytes, own_ns: Optional[str]) -> List[str]:
    """Find external mod namespaces referenced inside JSON strings."""
    try:
        text = raw_bytes.decode("utf-8", errors="ignore")
        parsed = json.loads(text)
    except Exception:
        return []

    found: Set[str] = set()

    def walk(node: Any) -> None:
        if isinstance(node, str):
            for m in NS_REF_RE.finditer(node):
                ns = m.group(1).lower()
                if ns not in ("minecraft", "c", "forge", "neoforge", "fabric") and ns != own_ns:
                    found.add(ns)
        elif isinstance(node, list):
            for item in node:
                walk(item)
        elif isinstance(node, dict):
            for k, v in node.items():
                if isinstance(k, str):
                    for m in NS_REF_RE.finditer(k):
                        ns = m.group(1).lower()
                        if ns not in ("minecraft", "c", "forge", "neoforge", "fabric") and ns != own_ns:
                            found.add(ns)
                walk(v)

    walk(parsed)
    return sorted(found)


def classify_provenance(
    nesting_depth: int,
    origin_chain: List[str],
    jar_meta: Dict[str, Any],
    file_ns: Optional[str],
    referenced_ns: List[str],
) -> Tuple[str, List[str]]:
    """
    Returns (role, signals) to help an LLM distinguish base mods, bundled sub-jars,
    libraries, and cross-compat content.
    """
    signals: List[str] = []
    mod_ids: List[str] = jar_meta.get("mod_ids", [])
    deps: List[str] = jar_meta.get("dependencies", [])
    inner_name = Path(origin_chain[-1]).name.lower() if origin_chain else ""
    root_name = Path(origin_chain[0]).name.lower() if origin_chain else ""

    compat_tokens = ("compat", "integration", "addon", "bridge", "interop", "jei", "rei", "emi", "jade", "top")
    has_compat_token = any(tok in inner_name for tok in compat_tokens) or (
        nesting_depth > 0 and any(tok in root_name for tok in compat_tokens)
    )

    if file_ns and mod_ids and file_ns not in mod_ids:
        signals.append(f"namespace '{file_ns}' differs from jar mod_ids {mod_ids}")
    if referenced_ns:
        signals.append(f"references external namespaces: {referenced_ns}")
    if has_compat_token:
        signals.append("compat/integration keyword in jar filename")

    if nesting_depth == 0:
        if file_ns and mod_ids and file_ns not in mod_ids:
            return "cross_compat_or_override_in_base_jar", signals
        return "base_mod", signals

    # Nested JAR (jar-in-jar / jar-in-jar-in-jar)
    if has_compat_token or (file_ns and mod_ids and file_ns not in mod_ids and any(d in referenced_ns for d in deps)):
        return "cross_compat_nested_jar", signals
    if mod_ids:
        return "nested_mod_or_addon_jar", signals
    return "nested_library_jar", signals


def prettify_bytes_if_json(raw_bytes: bytes, suffix: str) -> bytes:
    if suffix.lower() != ".json":
        return raw_bytes
    try:
        parsed = json.loads(raw_bytes.decode("utf-8"))
        return (json.dumps(parsed, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    except Exception:
        return raw_bytes


def safe_write_bytes(dest_file: Path, data: bytes) -> None:
    dest_file.parent.mkdir(parents=True, exist_ok=True)
    with open(dest_file, "wb") as f:
        f.write(data)


def build_provenance_slug(origin_chain: List[str]) -> str:
    """Create a readable, collision-safe folder name encoding the full jar-in-jar chain."""
    parts = []
    for idx, hop in enumerate(origin_chain):
        stem = re.sub(r"[^A-Za-z0-9._-]+", "_", Path(hop).stem)
        parts.append(f"d{idx}_{stem}")
    return "__".join(parts)


def scan_zip_recursive(
    zf: zipfile.ZipFile,
    origin_chain: List[str],
    root: Path,
    out_dir: Path,
    patterns: List[str],
    mod_filter: Optional[Set[str]],
    max_nested_depth: int,
    stats: Dict[str, Any],
    index_entries: List[Dict[str, Any]],
    skip_patterns: Optional[List[str]] = None,
    jar_index: Optional[List[Dict[str, Any]]] = None,
) -> int:
    nesting_depth = len(origin_chain) - 1
    jar_meta = inspect_jar_metadata(zf)
    prov_slug = build_provenance_slug(origin_chain)
    extracted_count = 0

    for member in zf.infolist():
        if member.is_dir():
            continue

        entry_posix = member.filename.lstrip("./").replace("\\", "/")
        if not entry_posix or ".." in entry_posix.split("/"):
            continue

        # 1. Check if this entry is a nested JAR (jar-in-jar / jar-in-jar-in-jar)
        if entry_posix.lower().endswith(".jar"):
            if nesting_depth >= max_nested_depth:
                stats["nested_jars_skipped_depth"] += 1
                continue

            nested_chain = origin_chain + [entry_posix]
            nested_depth = len(nested_chain) - 1
            stats["nested_jars_found"] += 1
            stats["max_depth_seen"] = max(stats["max_depth_seen"], nested_depth)

            try:
                nested_bytes = zf.read(member)
                with zipfile.ZipFile(io.BytesIO(nested_bytes), "r") as nested_zf:
                    sub_extracted = scan_zip_recursive(
                        zf=nested_zf,
                        origin_chain=nested_chain,
                        root=root,
                        out_dir=out_dir,
                        patterns=patterns,
                        mod_filter=mod_filter,
                        max_nested_depth=max_nested_depth,
                        stats=stats,
                        index_entries=index_entries,
                        skip_patterns=skip_patterns,
                        jar_index=jar_index,
                    )
                    if sub_extracted > 0:
                        stats["nested_jars_with_matches"] += 1
                    extracted_count += sub_extracted
            except zipfile.BadZipFile:
                stats["corrupt_nested_jars"].append({
                    "origin_chain": nested_chain,
                    "depth": nested_depth,
                })
            except Exception as exc:
                stats["jar_read_errors"].append({
                    "origin_chain": nested_chain,
                    "error": str(exc),
                })
            continue

        # 2. Check if this entry matches datapack/asset/custom glob patterns (also below an overlay / built-in pack prefix)
        prefix, data_path = split_prefix(entry_posix)
        if not match_any(data_path, patterns):
            continue
        if skip_patterns and match_any(data_path, skip_patterns):
            stats["noise_skipped"] += 1
            continue

        file_ns = extract_namespace_from_entry(entry_posix)
        if mod_filter and file_ns and file_ns not in mod_filter:
            continue

        raw_bytes = zf.read(member)
        dest_file = Path(out_dir) / "extracted_by_origin" / prov_slug / entry_posix
        formatted_bytes = prettify_bytes_if_json(raw_bytes, dest_file.suffix)   # .nbt and others stay raw
        safe_write_bytes(dest_file, formatted_bytes)

        ref_ns = extract_referenced_namespaces(raw_bytes, file_ns)
        role, signals = classify_provenance(
            nesting_depth=nesting_depth,
            origin_chain=origin_chain,
            jar_meta=jar_meta,
            file_ns=file_ns,
            referenced_ns=ref_ns,
        )

        extracted_count += 1
        stats["jar_files_extracted"] += 1
        stats["by_depth"][nesting_depth] += 1
        stats["by_role"][role] += 1
        top_kind = data_path.split("/")[0] if "/" in data_path else "other"
        stats["by_top_folder"][top_kind] += 1
        if file_ns:
            stats["by_namespace"][file_ns] += 1

        index_entries.append({
            "source": "jar",
            "nesting_depth": nesting_depth,
            "is_nested_jar": nesting_depth > 0,
            "origin_chain": origin_chain,
            "top_jar": origin_chain[0],
            "immediate_jar": origin_chain[-1],
            "jar_mod_ids": jar_meta["mod_ids"],
            "jar_dependencies": jar_meta["dependencies"],
            "jarjar_coord": jar_meta["jarjar_coords"].get(entry_posix, ""),
            "overlay_prefix": prefix,
            "provenance_role": role,
            "provenance_signals": signals,
            "entry": entry_posix,
            "namespace": file_ns,
            "referenced_namespaces": ref_ns,
            "output": dest_file.relative_to(out_dir).as_posix(),
        })

    if jar_index is not None:
        jar_index.append({
            "origin_chain": origin_chain,
            "depth": nesting_depth,
            "mod_ids": jar_meta["mod_ids"],
            "versions": jar_meta["versions"],
            "dependencies": jar_meta["dependencies"],
            "has_pack_overlays": jar_meta["has_pack_overlays"],
            "files_extracted": extracted_count,
            "output_folder": f"extracted_by_origin/{prov_slug}" if extracted_count else "",
        })
    return extracted_count


def scan_kubejs(
    root: Path,
    out_dir: Path,
    patterns: List[str],
    mod_filter: Optional[Set[str]],
    stats: Dict[str, Any],
    index_entries: List[Dict[str, Any]],
) -> None:
    kubejs_dir = root / "kubejs"
    if not kubejs_dir.is_dir():
        return

    for dirpath, _, filenames in os.walk(kubejs_dir):
        for fname in filenames:
            full_path = Path(dirpath) / fname
            rel_posix = full_path.relative_to(root).as_posix()

            ns = None
            rel_parts = full_path.relative_to(kubejs_dir).parts
            if len(rel_parts) >= 2 and rel_parts[0] in ("data", "assets"):
                ns = rel_parts[1].lower()

            if mod_filter and ns and ns not in mod_filter:
                continue

            if not match_any(rel_posix, patterns):
                continue

            raw_bytes = full_path.read_bytes()
            target_path = out_dir / "kubejs_snapshot" / full_path.relative_to(kubejs_dir)
            safe_write_bytes(target_path, prettify_bytes_if_json(raw_bytes, target_path.suffix))

            ref_ns = extract_referenced_namespaces(raw_bytes, ns)
            stats["kubejs_copied"] += 1
            stats["by_top_folder"]["kubejs"] += 1
            stats["by_role"]["kubejs_user_override_or_script"] += 1
            if ns:
                stats["by_namespace"][ns] += 1

            index_entries.append({
                "source": "kubejs",
                "nesting_depth": None,
                "is_nested_jar": False,
                "origin_chain": [rel_posix],
                "top_jar": None,
                "immediate_jar": None,
                "jar_mod_ids": [],
                "jar_dependencies": [],
                "jarjar_coord": "",
                "overlay_prefix": "",
                "provenance_role": "kubejs_user_override_or_script",
                "provenance_signals": ["located under kubejs/"],
                "entry": rel_posix,
                "namespace": ns,
                "referenced_namespaces": ref_ns,
                "output": target_path.relative_to(out_dir).as_posix(),
            })


def scan_jars(
    root: Path,
    out_dir: Path,
    patterns: List[str],
    mod_filter: Optional[Set[str]],
    max_jar_mb: float,
    max_nested_depth: int,
    stats: Dict[str, Any],
    index_entries: List[Dict[str, Any]],
    skip_patterns: Optional[List[str]] = None,
    jar_index: Optional[List[Dict[str, Any]]] = None,
    extra_jars: Optional[List[str]] = None,
) -> None:
    mods_dir = root / "mods"
    jar_files = sorted(
        p for p in mods_dir.rglob("*") if p.is_file() and p.suffix.lower() == ".jar"
    ) if mods_dir.is_dir() else []
    jar_files += [Path(j).expanduser().resolve() for j in (extra_jars or [])]
    stats["jars_found"] = len(jar_files)

    for jar_path in jar_files:
        try:
            size_mb = jar_path.stat().st_size / (1024 * 1024)
        except OSError:
            continue

        if max_jar_mb > 0 and size_mb > max_jar_mb:
            stats["jars_skipped_size"].append({
                "jar": jar_path.relative_to(root).as_posix(),
                "size_mb": round(size_mb, 2),
            })
            continue

        try:
            jar_rel = jar_path.relative_to(root).as_posix()
        except ValueError:                       # --extra-jar outside the instance (vanilla / NeoForge jar)
            jar_rel = "extra/" + jar_path.name
        try:
            with zipfile.ZipFile(jar_path, "r") as zf:
                found_in_tree = scan_zip_recursive(
                    zf=zf,
                    origin_chain=[jar_rel],
                    root=root,
                    out_dir=out_dir,
                    patterns=patterns,
                    mod_filter=mod_filter,
                    max_nested_depth=max_nested_depth,
                    stats=stats,
                    index_entries=index_entries,
                    skip_patterns=skip_patterns,
                    jar_index=jar_index,
                )
                if found_in_tree > 0:
                    stats["jars_with_matches"] += 1
        except zipfile.BadZipFile:
            stats["corrupt_jars"].append(jar_rel)
        except OSError as exc:
            stats["jar_read_errors"].append({"jar": jar_rel, "error": str(exc)})


def write_reports(out_dir: Path, stats: Dict[str, Any], index_entries: List[Dict[str, Any]],
                  jar_index: Optional[List[Dict[str, Any]]] = None) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    if jar_index is not None:
        # one row per jar (incl. jar-in-jar): mod ids, versions, deps, where its files went
        (out_dir / "_jars.json").write_text(json.dumps(jar_index, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    # 1. Full JSON index
    (out_dir / "_index.json").write_text(
        json.dumps(
            {
                "generated_at_utc": datetime.now(timezone.utc).isoformat(),
                "total_records": len(index_entries),
                "stats": {
                    **{k: v for k, v in stats.items() if not isinstance(v, Counter)},
                    "by_depth": dict(stats["by_depth"]),
                    "by_role": dict(stats["by_role"]),
                    "by_top_folder": dict(stats["by_top_folder"]),
                    "by_namespace": dict(stats["by_namespace"].most_common()),
                },
                "entries": index_entries,
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )

    # 2. LLM-friendly JSONL manifest (one record per line for easy grepping/streaming)
    with open(out_dir / "_llm_manifest.jsonl", "w", encoding="utf-8") as f:
        for row in index_entries:
            compact = {
                "output": row["output"],
                "namespace": row["namespace"],
                "entry": row["entry"],
                "role": row["provenance_role"],
                "overlay": row.get("overlay_prefix", ""),
                "depth": row["nesting_depth"],
                "origin_chain": row["origin_chain"],
                "jar_mod_ids": row["jar_mod_ids"],
                "refs_namespaces": row["referenced_namespaces"],
                "signals": row["provenance_signals"],
            }
            f.write(json.dumps(compact, ensure_ascii=False) + "\n")

    # 3. Human & LLM summary
    lines = [
        "# Minecraft Datapack & KubeJS Provenance Summary",
        "",
        f"- **Generated (UTC):** {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')}",
        f"- **Total files collected:** {len(index_entries)}",
        f"- **KubeJS files copied:** {stats['kubejs_copied']}",
        f"- **Top-level JARs scanned:** {stats['jars_found']} (matched in {stats['jars_with_matches']})",
        f"- **Nested JARs inspected:** {stats['nested_jars_found']} (matched in {stats['nested_jars_with_matches']}, max depth: {stats['max_depth_seen']})",
        f"- **Total files extracted from JARs:** {stats['jar_files_extracted']}",
        f"- **Skipped as noise (recipe advancements, block loot):** {stats['noise_skipped']}",
        "",
        "## Provenance Roles",
        "",
    ]
    for role, cnt in sorted(stats["by_role"].items(), key=lambda x: (-x[1], x[0])):
        lines.append(f"- `{role}`: {cnt}")

    lines.extend(["", "## Nesting Depth Breakdown (JAR Entries)", ""])
    for depth, cnt in sorted(stats["by_depth"].items(), key=lambda x: int(x[0])):
        label = "base jar" if depth == 0 else f"nested jar depth {depth}"
        lines.append(f"- Depth `{depth}` ({label}): {cnt}")

    lines.extend(["", "## Top Namespaces", ""])
    for ns, cnt in stats["by_namespace"].most_common(40):
        lines.append(f"- `{ns}`: {cnt}")

    if stats["corrupt_nested_jars"]:
        lines.extend(["", "## Corrupt / Unreadable Nested JARs", ""])
        for item in stats["corrupt_nested_jars"]:
            lines.append(f"- Depth `{item['depth']}`: `{' -> '.join(item['origin_chain'])}`")

    (out_dir / "_SUMMARY.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: Optional[Iterable[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Recursively extract datapack/worldgen/asset JSONs and KubeJS files with Jar-in-Jar provenance."
    )
    parser.add_argument("--root", default=".", help="Base Minecraft instance directory (default: .)")
    parser.add_argument("--out", default="_datapack_workbench", help="Output folder inside --root")
    parser.add_argument("--mods", default=None, help="Comma-separated namespaces to keep")
    parser.add_argument("--include-assets", action="store_true", help="Also extract resource pack JSONs")
    parser.add_argument("--pattern", action="append", default=[], help="Extra glob pattern(s) to match")
    parser.add_argument("--max-jar-mb", type=float, default=250.0, help="Skip top-level JARs above MB (0 = unlimited)")
    parser.add_argument("--max-nested-depth", type=int, default=6, help="Max Jar-in-Jar nesting depth (default: 6)")
    parser.add_argument("--clean", action="store_true", help="Remove existing output folder first")
    parser.add_argument("--include-noise", action="store_true",
                        help="Also extract recipe advancements and block loot tables (skipped by default)")
    parser.add_argument("--extra-jar", action="append", default=[],
                        help="Extra jar(s) outside mods/ to scan, e.g. the vanilla client jar or the NeoForge universal jar")
    parser.add_argument("--include-config", action="store_true",
                        help="Also copy the instance's config/ and defaultconfigs/ into config_snapshot/")

    args = parser.parse_args(list(argv) if argv is not None else None)
    root = Path(args.root).resolve()
    out_dir = (root / args.out).resolve()

    if args.clean and out_dir.exists():
        shutil.rmtree(out_dir)

    patterns = list(DEFAULT_DATA_PATTERNS)
    if args.include_assets:
        patterns.extend(DEFAULT_ASSET_PATTERNS)
    patterns.extend(args.pattern)

    mod_filter = parse_mod_filter(args.mods)

    stats: Dict[str, Any] = {
        "kubejs_copied": 0,
        "jars_found": 0,
        "jars_with_matches": 0,
        "nested_jars_found": 0,
        "nested_jars_with_matches": 0,
        "nested_jars_skipped_depth": 0,
        "max_depth_seen": 0,
        "jar_files_extracted": 0,
        "noise_skipped": 0,
        "jars_skipped_size": [],
        "corrupt_jars": [],
        "corrupt_nested_jars": [],
        "jar_read_errors": [],
        "by_depth": Counter(),
        "by_role": Counter(),
        "by_top_folder": Counter(),
        "by_namespace": Counter(),
    }
    index_entries: List[Dict[str, Any]] = []
    jar_index: List[Dict[str, Any]] = []
    skip_patterns = [] if args.include_noise else NOISE_PATTERNS

    scan_kubejs(
        root=root,
        out_dir=out_dir,
        patterns=DEFAULT_KUBEJS_PATTERNS,
        mod_filter=mod_filter,
        stats=stats,
        index_entries=index_entries,
    )
    scan_jars(
        root=root,
        out_dir=out_dir,
        patterns=patterns,
        mod_filter=mod_filter,
        max_jar_mb=args.max_jar_mb,
        max_nested_depth=args.max_nested_depth,
        stats=stats,
        index_entries=index_entries,
        skip_patterns=skip_patterns,
        jar_index=jar_index,
        extra_jars=args.extra_jar,
    )
    if args.include_config:
        for d in ("config", "defaultconfigs"):
            src = root / d
            if src.is_dir():
                shutil.copytree(src, out_dir / "config_snapshot" / d, dirs_exist_ok=True,
                                ignore=shutil.ignore_patterns("*.bak*", "world", ".generated"))
    write_reports(out_dir=out_dir, stats=stats, index_entries=index_entries, jar_index=jar_index)

    print(f"Done. Extracted {len(index_entries)} files into: {out_dir}")
    print(f"LLM manifest: {out_dir / '_llm_manifest.jsonl'}")
    print(f"Full index:   {out_dir / '_index.json'}")
    print(f"Summary:      {out_dir / '_SUMMARY.md'}")
    print(f"Jar index:    {out_dir / '_jars.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
