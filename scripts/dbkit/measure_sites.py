"""Measure every site that has a published design-system package and write data/measurements/<id>.json."""

from __future__ import annotations

import json
import time
from pathlib import Path

from . import fetch as F
from .measure import measure_sources
from .paths import CACHE, MEASUREMENTS, SOURCES

METHOD = ("Downloaded the exact package version from the npm registry, checked its sha512 integrity, "
          "read the listed token files as text (never run), resolved references and computed every value. "
          "Colour roles are read from token names, so they are Inferred.")


def load_sources() -> dict:
    return json.loads((SOURCES / "design-systems.json").read_text(encoding="utf-8"))["sites"]


def load_lock() -> dict:
    path = SOURCES / "packages.lock.json"
    return json.loads(path.read_text(encoding="utf-8"))["packages"] if path.exists() else {}


def measure_site(site_id: str, specs: list[dict], lock: dict, update: bool = False, out_dir: Path = MEASUREMENTS) -> dict:
    sources, meta = [], []
    for spec in specs:
        pkg = spec["package"]
        version = "latest" if update or pkg not in lock else lock[pkg]["version"]
        entry = F.fetch(pkg, version, CACHE)
        if not update and pkg in lock and lock[pkg]["integrity"] and entry["integrity"] != lock[pkg]["integrity"]:
            raise RuntimeError(f"{pkg}@{version}: integrity differs from the lock file")
        lock[pkg] = {k: entry[k] for k in ("version", "tarball", "integrity", "license", "homepage", "fetched")}
        sources.append((Path(entry["folder"]), spec.get("include", []), spec.get("exclude", []), spec.get("scale")))
        meta.append({"package": pkg, "version": entry["version"], "integrity": entry["integrity"],
                     "tarball": entry["tarball"], "license": entry["license"], "homepage": entry["homepage"]})
    summary, used = measure_sources(sources)
    for m, files in zip(meta, used):
        m["files"] = files
    record = {
        "id": site_id,
        "confidence": "Measured",
        "measured_at": time.strftime("%Y-%m-%d"),
        "method": METHOD,
        "sources": meta,
        **summary,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{site_id}.json").write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return record


def measure_all(only: list[str] | None = None, update: bool = False) -> dict[str, str]:
    lock = load_lock()
    results = {}
    for site_id, specs in sorted(load_sources().items()):
        if only and site_id not in only:
            continue
        try:
            rec = measure_site(site_id, specs, lock, update)
            results[site_id] = f"ok: {rec['color']['unique']} colours, {rec['typography']['size_count']} type sizes"
        except Exception as exc:  # recorded, never hidden
            results[site_id] = f"failed: {exc}"
    path = SOURCES / "packages.lock.json"
    doc = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"_about": ""}
    doc["packages"] = dict(sorted(lock.items()))
    path.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return results
