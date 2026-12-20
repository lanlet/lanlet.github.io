"""Public creator handoff, editable source and reversible sharing."""

from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from tools.check_creator_kit import ROOT, build_sources, verify


class CreatorKitTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.kit = self.root / "kit"
        shutil.copytree(ROOT / "public/kit", self.kit)
        self.index = self.kit / "creator-files.json"

    def test_drift_and_unsafe_paths_fail_before_delivery(self):
        rows = json.loads(self.index.read_bytes())
        for field, value in (("file", "../outside"), ("path", "/absolute"),
                             ("file", "C:drive"), ("file", rows[1]["file"]),
                             ("sha256", "0" * 64)):
            with self.subTest(field=field, value=value):
                self.index.write_text(json.dumps([rows[0] | {field: value}, *rows[1:]]))
                with self.assertRaises(ValueError):
                    build_sources(self.kit)
                self.assertFalse((self.kit / "get-kit.js").exists())

    def test_delivery_inventory(self):
        sources = verify(self.kit)
        for name in ("SKILL.md", "LICENSE.txt", "scripts/deliver.js", "scripts/resources.js",
                     "scripts/runtime.js", "scripts/package.json", "scripts/package-lock.json",
                     "spec/host.md", "spec/pack.md", "spec/discovery.md", "spec/multiplayer.md",
                     "spec/delivery.md", "manifest.schema.json"):
            self.assertIn(name, sources)
        for scenario, keys in (("first", {"first", "recipient"}),
                               ("update", {"before", "updated", "recipient"})):
            steps = json.loads(sources[scenario + ".json"])
            self.assertEqual(set(steps), keys)
            for phase in keys:
                self.assertTrue(any("text" in step or "visible" in step for step in steps[phase]))
        for name, version in (("astro-v1", "1.0.0"), ("astro", "1.1.0")):
            prefix = "examples/" + name + "/"
            metadata = json.loads(sources[prefix + "manifest.json"])
            self.assertEqual((metadata["id"], metadata["version"]), ("demo.astro", version))
            self.assertIn(version, sources[prefix + metadata["entry"]])
            self.assertIn("astro.hits", sources[prefix + "assets/quiz.js"])
            self.assertEqual(sources["LICENSE.txt"], sources[prefix + "LICENSE.txt"])

    @unittest.skipUnless(shutil.which("node"), "Node.js is optional for a site-only build")
    def test_offline_source_download_preserves_bytes_and_refuses_overwrite(self):
        build_sources(self.kit)
        script = self.kit / "get-kit.js"
        checksum = (self.kit / "get-kit.sha256.txt").read_text()
        self.assertEqual(checksum.split(), [sha256(script.read_bytes()).hexdigest(), script.name])
        subprocess.run(["node", script], cwd=self.root, capture_output=True, check=True)
        output = self.root / "lanlet-kit"
        for row in json.loads(self.index.read_bytes()):
            self.assertEqual((output / row["file"]).read_bytes(), (self.kit / row["path"]).read_bytes())
        score = output / "examples/score"
        page = score / json.loads((score / "manifest.json").read_bytes())["entry"]
        self.assertIn('id="point"', page.read_text())
        page.write_text("local edits")
        self.assertNotEqual(subprocess.run(["node", script], cwd=self.root, capture_output=True).returncode, 0)
        self.assertEqual(page.read_text(), "local edits")


class CreatorJourneyTests(unittest.TestCase):
    def test_only_available_cli_is_offered_throughout_the_journey(self):
        (ROOT / "build").mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=ROOT / "build") as tmp:
            catalog = json.loads((ROOT / "public/catalog.json").read_bytes())
            cli = next(i for i in catalog["downloads"] if i["id"] == "windows-cli")
            release = "https://github.com/lanlet/lanlet.github.io/releases/"
            asset = release + "download/test/" + cli["assetName"]
            mapping = Path(tmp) / "verified.json"
            mapping.write_text(json.dumps({"assets": {cli["assetName"]: asset},
                                           "releases": [release + "tag/test"]}))
            subprocess.run(["python3", ROOT / "tools/build_site.py", "--output", Path(tmp) / "site",
                            "--release-map", mapping], check=True, capture_output=True)
            for lang in ("", "en"):
                root = Path(tmp) / "site" / lang
                home = (root / "index.html").read_text()
                self.assertIn("Windows x64 CLI", home)
                self.assertNotIn("Linux x64 CLI", home)
                for path in ("create", "agent", "docs"):
                    page = (root / path / "index.html").read_text()
                    self.assertIn(asset, page)
                    self.assertIn(cli["sha256"], page)
                    self.assertIn("未签名" if not lang else "Unsigned", page)
                    self.assertNotIn("./lanlet-linux-x64 ", page)
                    self.assertIn("--data my-library install", page)
                create = (root / "create/index.html").read_text()
                self.assertEqual(create.count("data-copy-prompt"), 4)
                self.assertEqual(create.count("https://lanlet.org/kit/SKILL.md"), 4)
                self.assertIn("serve --port 0 --share myclass.quiz", create)
                self.assertIn('href="/kit/SKILL.md" download="SKILL.md"', create)
                self.assertIn('href="/kit/get-kit.js" download', create)
                self.assertIn("export myclass.quiz", (root / "docs/index.html").read_text())
