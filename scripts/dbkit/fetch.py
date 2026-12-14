"""Download a published design-system package from the npm registry, check it and unpack its text files.

Only data is read from the package; nothing in it is ever run. Each download is checked against the
registry's sha512 integrity value, and the archive is unpacked with every path checked so no file can
land outside the cache folder.
"""

from __future__ import annotations

import base64
import hashlib
import io
import json
import tarfile
import time
import urllib.parse
import urllib.request
from pathlib import Path

from .paths import CACHE

REGISTRY = "https://registry.npmjs.org"
TEXT_SUFFIXES = (".css", ".scss", ".less", ".json", ".js", ".mjs", ".cjs", ".ts")
MAX_FILE = 4 * 1024 * 1024
USER_AGENT = "design-craft-research/1.0 (+https://github.com/Amrsh007/design-craft)"


def _get(url: str, timeout: int = 60) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json, */*"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 (https registry only)
        return resp.read()


def package_meta(name: str, version: str = "latest") -> dict:
    """Registry metadata of one published version (tarball URL, integrity, licence, homepage)."""
    quoted = urllib.parse.quote(name, safe="@")
    return json.loads(_get(f"{REGISTRY}/{quoted.replace('/', '%2F')}/{version}"))


def _check_integrity(blob: bytes, integrity: str) -> None:
    algo, _, digest = integrity.partition("-")
    if algo != "sha512":
        raise ValueError(f"unexpected integrity algorithm {algo}")
    if base64.b64encode(hashlib.sha512(blob).digest()).decode() != digest:
        raise ValueError("integrity check failed")


def _safe_members(tar: tarfile.TarFile, dest: Path):
    root = dest.resolve()
    for member in tar.getmembers():
        if not member.isfile() or member.size > MAX_FILE:
            continue
        if not member.name.lower().endswith(TEXT_SUFFIXES) or member.name.endswith(".map"):
            continue
        target = (dest / member.name).resolve()
        if root not in target.parents:
            continue
        yield member


def fetch(name: str, version: str = "latest", cache: Path = CACHE) -> dict:
    """Download, check and unpack one package. Returns the lock entry for it."""
    meta = package_meta(name, version)
    folder = cache / "packages" / f"{name.replace('/', '__')}@{meta['version']}"
    lock = {
        "package": name,
        "version": meta["version"],
        "tarball": meta["dist"]["tarball"],
        "integrity": meta["dist"].get("integrity", ""),
        "license": meta.get("license") if isinstance(meta.get("license"), str) else None,
        "homepage": meta.get("homepage"),
        "fetched": time.strftime("%Y-%m-%d"),
    }
    if not (folder / ".complete").exists():
        blob = _get(meta["dist"]["tarball"], timeout=180)
        if lock["integrity"]:
            _check_integrity(blob, lock["integrity"])
        folder.mkdir(parents=True, exist_ok=True)
        with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as tar:
            for member in _safe_members(tar, folder):
                data = tar.extractfile(member)
                if data is None:
                    continue
                out = folder / member.name
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(data.read())
        (folder / ".complete").write_text(json.dumps(lock), encoding="utf-8")
    lock["folder"] = str(folder)
    return lock
