#!/usr/bin/env python3
"""Verify published GitHub assets before emitting any website download URLs."""

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlsplit
from urllib.request import Request, urlopen

if __package__:
    from .release_inventory import checksum_text, release_records
else:
    from release_inventory import checksum_text, release_records


def read_json(url):
    request = Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "LanletCommunity-release-verification",
    })
    try:
        with urlopen(request, timeout=30) as response:
            return json.load(response)
    except HTTPError as error:
        if error.code != 403 or error.headers.get("X-RateLimit-Remaining") != "0" or not shutil.which("gh"):
            raise
        # A shared runner or proxy may have exhausted its anonymous API quota.
        # Check public visibility before using authenticated metadata.
        parsed = urlsplit(url)
        if parsed.hostname != "api.github.com":
            raise
        path = parsed.path.strip("/")
        repo_path = "/".join(path.split("/")[:3])
        public = subprocess.check_output(["gh", "api", repo_path, "--jq", ".private"], text=True)
        if public.strip() != "false":
            raise ValueError("A website release must belong to a public repository")
        endpoint = path + ("?" + parsed.query if parsed.query else "")
        return json.loads(subprocess.check_output(["gh", "api", endpoint]))


def selected_records(catalog, assets=None):
    if assets is None:
        return release_records(catalog)
    products = catalog["downloads"] + catalog["packages"]
    known = {record["assetName"] for record in products}
    if not isinstance(assets, list) or not assets or any(
        not isinstance(name, str) or name not in known for name in assets
    ) or len(assets) != len(set(assets)):
        raise ValueError("Batch must list distinct software assetName values from the catalog")
    selected = [record for record in products if record["assetName"] in assets]
    return selected + catalog["notices"] + [catalog["noticeBundle"]]


def required_assets(catalog, assets=None):
    records = selected_records(catalog, assets)
    expected = {record["assetName"]: (record["bytes"], record["sha256"]) for record in records}
    checksums = checksum_text(records).encode()
    expected["SHA256SUMS.txt"] = len(checksums), hashlib.sha256(checksums).hexdigest()
    return expected


def verify_assets(expected, uploaded):
    for name, (size, digest) in expected.items():
        asset = uploaded.get(name)
        if not asset or asset.get("state") != "uploaded":
            raise ValueError(f"Missing completed release asset: {name}")
        if asset["size"] != size or asset.get("digest") != f"sha256:{digest}":
            raise ValueError(f"GitHub size or SHA-256 differs from reviewed metadata: {name}")


def verify(repo, tag, catalog, assets=None):
    if not isinstance(repo, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*/[A-Za-z0-9][A-Za-z0-9_.-]*", repo):
        raise ValueError("Repository must be OWNER/REPO")
    if not isinstance(tag, str) or not tag.strip() or tag in {".", ".."}:
        raise ValueError("Missing or invalid release tag")
    expected = required_assets(catalog, assets)
    base = f"https://api.github.com/repos/{repo}/releases"
    release = read_json(f"{base}/tags/{quote(tag, safe='')}")
    if release["tag_name"] != tag or release["draft"] or not release["published_at"]:
        raise ValueError("GitHub has no published release for the selected tag")
    if not (release.get("body") or "").strip():
        raise ValueError("Release notes are empty")
    uploaded = {}
    page = 1
    while True:
        rows = read_json(f"{base}/{release['id']}/assets?per_page=100&page={page}")
        uploaded.update((row["name"], row) for row in rows)
        if len(rows) < 100:
            break
        page += 1
    verify_assets(expected, uploaded)
    return len(expected)


def verified_map(batches, catalog):
    if not isinstance(batches, list):
        raise ValueError("Release batches must be a JSON list")
    links = {}
    releases = []
    for batch in batches:
        if not isinstance(batch, dict) or set(batch) != {"repository", "tag", "assets"}:
            raise ValueError("Each batch must provide repository, tag and assets")
        repo, tag, names = batch["repository"], batch["tag"], batch["assets"]
        if names is None:
            raise ValueError("Select the software assets in each batch explicitly")
        verify(repo, tag, catalog, names)
        base = f"https://github.com/{repo}/releases"
        encoded_tag = quote(tag, safe="")
        release = f"{base}/tag/{encoded_tag}"
        if release in releases or any(name in links for name in names):
            raise ValueError("Duplicate release or asset in batch configuration")
        releases.append(release)
        links.update((name, f"{base}/download/{encoded_tag}/{quote(name, safe='')}") for name in names)
    return {"assets": links, "releases": releases}


def stage_batch(catalog, assets, source, output):
    records = selected_records(catalog, assets)
    if output.exists():
        raise ValueError("Use a new directory for a release batch")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as work:
        batch = Path(work) / "batch"
        batch.mkdir()
        for record in records:
            name = record["assetName"]
            path = source / name
            target = batch / name
            if Path(name).name != name or path.is_symlink():
                raise ValueError(f"Invalid staged asset: {name}")
            shutil.copyfile(path, target)
            with target.open("rb") as handle:
                digest = hashlib.file_digest(handle, "sha256").hexdigest()
            if digest != record["sha256"] or target.stat().st_size != record["bytes"]:
                raise ValueError(f"Staged file differs from the catalog: {name}")
        (batch / "SHA256SUMS.txt").write_bytes(checksum_text(records).encode())
        batch.rename(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", nargs="?")
    parser.add_argument("tag", nargs="?")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--batches", type=Path, help="JSON list of approved repositories, tags and software asset names")
    mode.add_argument("--stage-from", type=Path, help="Prepare a batch from a verified flat release inventory")
    parser.add_argument("--asset", action="append", help="Software assetName to stage; repeat for each asset")
    parser.add_argument("--output", type=Path, help="Verified map file, or a new batch directory when staging")
    args = parser.parse_args()
    catalog = json.loads((Path(__file__).resolve().parents[1] / "public/catalog.json").read_text())
    try:
        if args.batches and args.output and not (args.repository or args.tag or args.asset):
            result = verified_map(json.loads(args.batches.read_text()), catalog)
            args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
            print(f"Verified {len(result['assets'])} software assets in {len(result['releases'])} published releases")
        elif args.stage_from and args.output and args.asset and not (args.repository or args.tag):
            stage_batch(catalog, args.asset, args.stage_from, args.output)
            print(f"Prepared {len(args.asset)} software assets with notices and checksums in {args.output}")
        elif args.repository and args.tag and not (args.batches or args.stage_from or args.output or args.asset):
            count = verify(args.repository, args.tag, catalog)
            print(f"{args.repository} {args.tag}: verified {count} published assets against the site catalog")
        else:
            parser.error("Supply OWNER/REPO TAG, --batches FILE --output FILE, or --stage-from DIR --asset NAME --output DIR")
    except (URLError, OSError, KeyError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"Release verification failed: {error}")


if __name__ == "__main__":
    main()
