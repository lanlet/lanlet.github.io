#!/usr/bin/env python3
"""Restore hash-pinned private GitHub Release staging, never website downloads.

Usage: import-distribution.py ../Lanlet
       import-distribution.py /path/to/frozen/release-assets --frozen-root
       import-distribution.py --verify
       import-distribution.py --verify-metadata  # needs no binaries
"""

import argparse
import hashlib
import io
import json
from pathlib import Path
import os
import shutil
import tempfile
import zipfile

from release_inventory import checksum_text, release_records

ROOT = Path(__file__).resolve().parents[1]
STAGING_ROOT = ROOT / ".preview/releases"
SOURCES = {
    "android": "build/apk/Lanlet-standard-0.4.5+15.apk",
    "android-pig": "build/apk/Lanlet-Pig-Wash-0.4.5+15.apk",
    "windows": "build/portable/0.4.7/Lanlet-Windows-x64.exe",
    "windows-pig": "build/portable/0.4.7/Lanlet-PigWash-Windows-x64.exe",
    "linux": "build/portable/0.4.7/Lanlet-Linux-x64.tar.gz",
    "linux-pig": "build/portable/0.4.7/Lanlet-PigWash-Linux-x64.tar.gz",
    "linux-cli": "build/portable/0.4.7/legacy/lanlet",
    "windows-cli": "build/portable/0.4.7/legacy/lanlet.exe",
    "agent-skill": "build/site/downloads/lanlet-skill.zip",
    "developer-examples": "build/site/downloads/developer-examples.zip",
}
PRELOADS = {"file-album": 0, "gomoku": 1, "live-im": 2, "snake-solo": 3, "pig-wash": 4}


def validate(data, record):
    if (
        len(data) != record["bytes"]
        or hashlib.sha256(data).hexdigest() != record["sha256"]
    ):
        raise ValueError("Snapshot mismatch: " + record["assetName"])


def validate_metadata(catalog, records):
    names = set()
    for record in records:
        name = record["assetName"]
        if not name or Path(name).name != name or name in {".", ".."} or name in names:
            raise ValueError("Release asset names must be unique flat filenames")
        names.add(name)
        if "url" in record:
            raise ValueError("Legacy website download URL in metadata")
    for record in catalog["notices"]:
        path = record["webPath"]
        if not path.startswith("/notices/") or ".." in Path(path).parts:
            raise ValueError("Notice path must remain inside public/notices")
        validate((ROOT / "public" / path.lstrip("/")).read_bytes(), record)
    for record in catalog["downloads"] + catalog["packages"]:
        if not record.get("official"):
            raise ValueError("Only official works belong in this catalog")
        url = record.get("releaseUrl")
        if url is not None and not url.startswith("https://github.com/"):
            raise ValueError("Download destinations must be authorized GitHub URLs")
    if catalog.get("distribution") != "github-releases-only":
        raise ValueError("Unsupported distribution policy")
    for path in (ROOT / "public").rglob("*"):
        if path.is_file() and (
            path.suffix.lower()
            in {".apk", ".zip", ".lanlet", ".exe", ".gz", ".deb", ".rpm"}
            or path.name == "lanlet-linux-x64"
        ):
            raise ValueError(
                "Binary distribution is prohibited in public/: " + str(path)
            )


def build_notice_bundle(catalog):
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_STORED) as archive:
        for record in catalog["notices"]:
            relative = record["webPath"].removeprefix("/notices/")
            entry = zipfile.ZipInfo(relative, date_time=(1980, 1, 1, 0, 0, 0))
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, (ROOT / "public/notices" / relative).read_bytes())
    return output.getvalue()


def destination_for(catalog):
    snapshot = catalog.get("snapshot")
    if not isinstance(snapshot, str) or not snapshot or Path(snapshot).name != snapshot:
        raise ValueError("Snapshot must be one safe directory name")
    return STAGING_ROOT / snapshot


def validate_staging(destination, records):
    expected = {record["assetName"] for record in records} | {"SHA256SUMS.txt"}
    if not destination.is_dir():
        raise ValueError("Missing staged snapshot: " + str(destination))
    actual = {path.name for path in destination.iterdir() if path.is_file()}
    nonfiles = [path.name for path in destination.iterdir() if not path.is_file()]
    if actual != expected or nonfiles:
        missing = sorted(expected - actual)
        extra = sorted(actual - expected) + sorted(nonfiles)
        raise ValueError(f"Staged snapshot file set differs; missing={missing}, extra={extra}")
    for record in records:
        validate((destination / record["assetName"]).read_bytes(), record)
    if (destination / "SHA256SUMS.txt").read_text() != checksum_text(records):
        raise ValueError("Release checksum manifest differs from catalog")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="?", type=Path)
    parser.add_argument("--frozen-root", action="store_true")
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--verify-metadata", action="store_true")
    args = parser.parse_args()
    catalog = json.loads((ROOT / "public/catalog.json").read_text())
    records = release_records(catalog)
    destination = destination_for(catalog)
    validate_metadata(catalog, records)
    validate(build_notice_bundle(catalog), catalog["noticeBundle"])
    if args.verify_metadata:
        print(
            "PASS: official metadata and notice hashes; public/ has no release binaries"
        )
        return
    if args.verify:
        validate_staging(destination, records)
        print(f"PASS: {len(records)} staged files and checksum manifest verified at {destination}")
        return
    if args.source is None:
        parser.error("Supply product checkout or frozen release-assets directory")

    # Preflight all bytes before changing staging. A product build may move
    # concurrently; the in-memory payloads preserve the reviewed input bytes.
    payloads = {}
    apk = None
    for record in records:
        name = record["assetName"]
        if args.frozen_root:
            data = (args.source / name).read_bytes()
        elif name == catalog["noticeBundle"]["assetName"]:
            data = build_notice_bundle(catalog)
        elif record.get("id") in SOURCES:
            data = (args.source / SOURCES[record["id"]]).read_bytes()
        elif record.get("id") in PRELOADS:
            if apk is None:
                apk = zipfile.ZipFile(io.BytesIO((args.source / SOURCES["android-pig"]).read_bytes()))
            index = PRELOADS[record["id"]]
            data = apk.read(f"assets/flutter_assets/assets/packs/{index:03}.zip")
        else:
            # Legal texts are reviewed, checked-in content; upstream drift must
            # not silently replace them when reproducing this frozen snapshot.
            data = (ROOT / "public" / record["webPath"].lstrip("/")).read_bytes()
        validate(data, record)
        payloads[name] = data
    payloads["SHA256SUMS.txt"] = checksum_text(records).encode()
    STAGING_ROOT.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        validate_staging(destination, records)
        print(f"Reused exact staged snapshot at {destination}. Nothing published.")
        return
    temporary_path = Path(tempfile.mkdtemp(prefix="." + catalog["snapshot"] + "-", dir=STAGING_ROOT))
    try:
        for name, data in payloads.items():
            path = temporary_path / name
            path.write_bytes(data)
            path.chmod(0o755 if name == "lanlet-linux-x64" else 0o644)
        validate_staging(temporary_path, records)
        os.replace(temporary_path, destination)
    except Exception:
        shutil.rmtree(temporary_path, ignore_errors=True)
        raise
    print(f"Staged {len(records)} verified files plus checksums at {destination}. Nothing published.")


if __name__ == "__main__":
    main()
