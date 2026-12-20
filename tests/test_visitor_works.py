"""Acceptance of partial-release visitor journeys, without imaginary binaries."""

import json
from pathlib import Path
from types import SimpleNamespace
import unittest

ROOT = Path(__file__).resolve().parents[1]
from tools.visitor_works import downloads, packages, pig_wash, work_actions


class SiteFixture:
    def __init__(self, published=()):
        self.catalog = json.loads((ROOT / "public/catalog.json").read_text())
        self.args = SimpleNamespace(preview_release_base="")
        self.pages = {}
        for item in self.catalog["downloads"] + self.catalog["packages"]:
            item["releaseUrl"] = (
                "https://github.com/owner/repo/releases/download/v1/"
                + item["assetName"]
                if item["id"] in published
                else None
            )

    def page(self, path, title, description, content, lang):
        self.pages[(path, lang)] = content

    def head(self, eyebrow, title, description, lang):
        return f"<h1>{title}</h1><p>{description}</p>"

    def a(self, path, label, lang, style="button"):
        return f'<a href="/{"en/" if lang == "en" else ""}{path}/">{label}</a>'

    def download_control(self, item, lang):
        return (
            f'<a href="{item["releaseUrl"]}">Download</a>'
            if item.get("releaseUrl")
            else "<p>Pending</p>"
        )

    def pack(self, identifier):
        return next(
            pack for pack in self.catalog["packages"] if pack["id"] == identifier
        )


class WorkJourneyTests(unittest.TestCase):
    def test_no_release_keeps_file_owner_path_and_honest_conclusion(self):
        site = SiteFixture()
        for lang in ("zh", "en"):
            html = work_actions(site, site.pack("pig-wash"), lang)
            self.assertNotIn("/releases/download/", html)
            self.assertIn(("/en" if lang == "en" else "") + "/docs/#open", html)
            self.assertIn(
                "No public game download" if lang == "en" else "游戏暂未开放下载",
                html,
            )

    def test_pig_bundle_is_usable_without_separate_pack(self):
        for platform in ("android", "windows", "linux"):
            with self.subTest(platform=platform):
                site = SiteFixture([platform + "-pig"])
                html = work_actions(site, site.pack("pig-wash"), "en")
                self.assertIn(
                    next(
                        item["releaseUrl"]
                        for item in site.catalog["downloads"]
                        if item["id"] == platform + "-pig"
                    ),
                    html,
                )
                self.assertNotIn("No public game download", html)
                self.assertIn("Standalone pack: no public download yet", html)

    def test_pinned_standard_preinstall_does_not_require_pack_release(self):
        site = SiteFixture(["windows"])
        for pack in site.catalog["packages"]:
            html = work_actions(site, pack, "en")
            self.assertIn("work included", html)
            self.assertIn("no separate pack needed", html)
        next(item for item in site.catalog["downloads"] if item["id"] == "windows")[
            "sha256"
        ] = "future-client"
        self.assertIn(
            "No ready-to-run download", work_actions(site, site.pack("gomoku"), "en")
        )

    def test_pig_only_client_also_opens_other_verified_preinstalls(self):
        for platform in ("android", "windows", "linux"):
            site = SiteFixture([platform + "-pig"])
            for pack in site.catalog["packages"]:
                html = work_actions(site, pack, "en")
                self.assertIn("/releases/download/", html)
                self.assertNotIn("No ready-to-run download is available for Android, Windows or Linux", html)
                if pack["id"] != "pig-wash":
                    self.assertIn("return to the library and select", html)

    def test_new_pack_does_not_inherit_old_preinstall_claim(self):
        site = SiteFixture(["android"])
        site.pack("gomoku")["sha256"] = "new-pack"
        self.assertIn(
            "No ready-to-run download", work_actions(site, site.pack("gomoku"), "en")
        )

    def test_cli_and_pack_are_independent_and_commands_match_selected_work(self):
        for published in (["linux-cli"], ["gomoku"]):
            site = SiteFixture(published)
            html = work_actions(site, site.pack("gomoku"), "en")
            self.assertIn("No ready-to-run download", html)
            self.assertNotIn("Get Linux x64 CLI", html)
        site = SiteFixture(["linux-cli", "windows-cli", "gomoku"])
        packages(site, "en")
        html = site.pages[("works/gomoku", "en")]
        self.assertLess(
            html.index("Download pack"), html.index("Get Linux x64 CLI")
        )
        self.assertIn("/en/works/gomoku/#run-linux", html)
        self.assertIn("install gomoku.zip", html)
        self.assertIn("check gomoku.zip", html)
        self.assertIn("ID <code>gomoku</code>", html)
        self.assertIn("--share gomoku", html)
        self.assertIn(".\\lanlet-windows-x64.exe check gomoku.zip", html)
        self.assertNotIn("friends.score", html)

    def test_live_cli_downloads_are_visible_in_platform_sections(self):
        site = SiteFixture(["linux-cli", "windows-cli"])
        downloads(site, "en")
        html = site.pages[("download", "en")]
        for platform in ("windows", "linux"):
            section = html.split(f'id="{platform}"', 1)[1].split("</section>", 1)[0]
            asset = next(
                item["assetName"]
                for item in site.catalog["downloads"]
                if item["id"] == platform + "-cli"
            )
            self.assertIn(
                "/releases/download/v1/" + asset, section.split("<details>", 1)[0]
            )
        packages(site, "en")
        self.assertNotIn("work-routes", site.pages[("packages", "en")])

    def test_download_page_follows_verified_assets_and_explains_first_run(self):
        site = SiteFixture(["windows-cli", "linux-cli", "gomoku"])
        for lang, prefix in (("zh", ""), ("en", "/en")):
            downloads(site, lang)
            html = site.pages[("download", lang)]
            self.assertIn(f'href="{prefix}/download/#packs"', html)
            self.assertIn(f'href="{prefix}/works/gomoku/"', html)
            self.assertIn(site.pack("gomoku")["releaseUrl"], html)
            self.assertNotIn("/download/v1/file-album.zip", html)
            for exe, check in (("./lanlet-linux-x64", "sha256sum"), (".\\lanlet-windows-x64.exe", "Get-FileHash")):
                self.assertLess(html.index(f"{check} {exe}"), html.index(f"{exe} version"))
            empty = SiteFixture()
            downloads(empty, lang)
            self.assertNotIn("#packs", empty.pages[("download", lang)])
            self.assertNotIn('class="cli-setup"', empty.pages[("download", lang)])

    def test_unavailable_detail_has_one_conclusion_and_no_old_story_promotion(self):
        site = SiteFixture()
        pig_wash(site, "en")
        html = site.pages[("works/pig-wash", "en")]
        self.assertEqual(html.count("No public game download"), 1)
        self.assertNotIn("blog/software-as-a-file", html)
        self.assertIn("AI-and-human film", html)

    def test_catalog_shares_and_bilingual_download_anchors(self):
        site = SiteFixture()
        for lang in ("zh", "en"):
            packages(site, lang)
            pig_wash(site, lang)
            downloads(site, lang)
            catalog = site.pages[("packages", lang)]
            for pack in site.catalog["packages"]:
                self.assertIn('id="' + pack["id"] + '"', catalog)
                self.assertIn(("works/" + pack["id"], lang), site.pages)
                self.assertIn(pack["sha256"], site.pages[("works/" + pack["id"], lang)])
            page = site.pages[("download", lang)]
            for platform in ("android", "windows", "linux"):
                self.assertIn('id="' + platform + '"', page)
            for item in site.catalog["downloads"]:
                self.assertIn(item["sha256"], page)


if __name__ == "__main__":
    unittest.main()
