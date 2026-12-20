"""Check the reviewed text handoff and prepare editable source, never binaries."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


def verify(kit, archive=None, previous=None):
    sources = {}
    records = json.loads((kit / "creator-files.json").read_bytes())
    for item in records:
        name, file = item["path"], item["file"]
        for key in name, file:
            if not all(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*", part)
                       for part in key.split("/")):
                raise ValueError(f"Unexpected kit entry {key}")
        if file in sources:
            raise ValueError(f"Duplicate kit destination: {file}")
        data = (kit / name).read_bytes()
        if sha256(data).hexdigest() != item["sha256"]:
            raise ValueError(f"Creator resource changed: {name}")
        sources[file] = data.decode("utf-8")
        if archive and file.startswith(("scripts/", "examples/astro/", "spec/")):
            upstream = "lanlet-skill/" + file.replace("spec/", "references/")
            # The website documents the public CLI, not every candidate extension.
            if sha256(archive.read(upstream)).hexdigest() != item.get("upstreamSha256", item["sha256"]):
                raise ValueError(f"Skill mismatch: {file}")
        if previous and file.startswith("examples/astro-v1/"):
            if previous.read(file.removeprefix("examples/astro-v1/")) != data:
                raise ValueError(f"Previous example mismatch: {file}")
    for prefix, package in (("examples/astro-v1/", previous), ("", archive)):
        if package:
            actual = {s.removeprefix(prefix) for s in sources if s.startswith(prefix)}
            expected = {s.removeprefix("lanlet-skill/").replace("references/", "spec/")
                        for s in package.namelist()}
            if expected - actual:
                raise ValueError(f"Missing source files: {sorted(expected - actual)}")
    return sources


def score_files(kit):
    markdown = (kit / "example.md").read_text()
    return {
        name: markdown.split("## " + name, 1)[1].split("```" + lang, 1)[1].split("```", 1)[0].strip() + "\n"
        for name, lang in (("index.html", "html"), ("manifest.json", "json"))
    }


def build_sources(kit):
    sources = verify(kit)
    for name, value in score_files(kit).items():
        sources["examples/score/" + name] = value
    sources["examples/score/LICENSE.txt"] = sources["LICENSE.txt"]
    script = (ROOT / "site/get-kit.js").read_text()
    source = script.replace("__LANLET_SOURCE_FILES__", json.dumps(sources, indent=2, ensure_ascii=False))
    output = kit / "get-kit.js"
    output.write_bytes(source.encode())
    digest = sha256(output.read_bytes()).hexdigest()
    (kit / "get-kit.sha256.txt").write_text(f"{digest}  get-kit.js\n")


if __name__ == "__main__":
    from contextlib import ExitStack

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit", type=Path, default=ROOT / "public/kit")
    parser.add_argument("--skill", type=Path)
    parser.add_argument("--previous", type=Path)
    args = parser.parse_args()
    with ExitStack() as stack:
        inputs = [stack.enter_context(ZipFile(p)) if p else None for p in (args.skill, args.previous)]
        print(f"PASS: {len(verify(args.kit, *inputs))} reviewed creator resources")
