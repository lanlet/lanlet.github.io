"""The Pages gate accepts only the files reviewed for this exact snapshot."""

import hashlib
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from tools.verify_release import read_json, required_assets, stage_batch, verified_map, verify


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        sample = b"release rehearsal"
        item = {
            "assetName": "example.zip",
            "bytes": len(sample),
            "sha256": hashlib.sha256(sample).hexdigest(),
        }
        self.catalog = {
            "downloads": [],
            "packages": [item],
            "notices": [],
            "noticeBundle": {**item, "assetName": "notices.zip"},
        }
        self.release = {
            "id": 1,
            "tag_name": "v1",
            "draft": False,
            "published_at": "2026-11-30",
            "body": "Notes",
        }
        self.rows = [
            {
                "name": name,
                "state": "uploaded",
                "size": size,
                "digest": "sha256:" + digest,
            }
            for name, (size, digest) in required_assets(self.catalog).items()
        ]

    def run_gate(self, rows):
        with patch("tools.verify_release.read_json", side_effect=[self.release, rows]):
            return verify("fixture/project", "v1", self.catalog)

    def test_accepts_published_matching_bytes(self):
        self.assertEqual(self.run_gate(self.rows), 3)

    def test_rejects_replaced_asset(self):
        self.rows[0]["digest"] = "sha256:" + "0" * 64
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            self.run_gate(self.rows)

    def test_requires_checksum_file(self):
        with self.assertRaisesRegex(ValueError, "SHA256SUMS"):
            self.run_gate(self.rows[:-1])

    def test_rejects_draft(self):
        self.release["draft"] = True
        with self.assertRaisesRegex(ValueError, "published release"):
            self.run_gate([])

    def test_partial_release_only_links_selected_asset(self):
        other = {**self.catalog["packages"][0], "assetName": "later.zip"}
        self.catalog["packages"].append(other)
        batch = {"repository": "fixture/project", "tag": "v1", "assets": ["example.zip"]}
        with patch("tools.verify_release.read_json", side_effect=[self.release, self.rows]):
            self.assertEqual(verified_map([batch], self.catalog), {
                "assets": {"example.zip": "https://github.com/fixture/project/releases/download/v1/example.zip"},
                "releases": ["https://github.com/fixture/project/releases/tag/v1"],
            })

    def test_batch_requires_a_known_asset_and_notices(self):
        for names in ([], ["typo.zip"], ["example.zip", "example.zip"], None):
            with self.subTest(names=names), self.assertRaises(ValueError):
                verified_map([{"repository": "fixture/project", "tag": "v1", "assets": names}], self.catalog)
        with patch("tools.verify_release.read_json", side_effect=[self.release, self.rows[:1]]):
            with self.assertRaisesRegex(ValueError, "notices"):
                verify("fixture/project", "v1", self.catalog, ["example.zip"])

    def test_staged_checksums_match_gate_and_failed_copy_stays_private(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ["example.zip", "notices.zip"]:
                (root / name).write_bytes(b"release rehearsal")
            batch = root / "batch"
            assets = ["example.zip"]
            stage_batch(self.catalog, assets, root, batch)
            sums = (batch / "SHA256SUMS.txt").read_bytes()
            expected = required_assets(self.catalog, assets)["SHA256SUMS.txt"]
            self.assertEqual(expected, (len(sums), hashlib.sha256(sums).hexdigest()))
            (root / "example.zip").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "differs"):
                stage_batch(self.catalog, assets, root, root / "incomplete")
            self.assertFalse((root / "incomplete").exists())

    def test_rate_limited_cli_fallback_only_reads_public_releases(self):
        url = "https://api.github.com/repos/fixture/project/releases/tags/v1"
        exhausted = HTTPError(url, 403, "quota", {"X-RateLimit-Remaining": "0"}, None)
        with patch("tools.verify_release.urlopen", side_effect=exhausted), patch(
            "tools.verify_release.shutil.which", return_value="gh"
        ):
            with patch("tools.verify_release.subprocess.check_output", return_value="true") as cli:
                with self.assertRaisesRegex(ValueError, "public repository"):
                    read_json(url)
                self.assertEqual(cli.call_count, 1)
            with patch("tools.verify_release.subprocess.check_output", side_effect=["false", b'{"id": 7}']):
                self.assertEqual(read_json(url), {"id": 7})
