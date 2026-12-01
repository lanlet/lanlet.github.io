"""Distribution boundaries and bilingual static link regression tests."""

import json
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import tempfile
import unittest
from urllib.parse import quote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "tools/build_site.py"


class References(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key == "id" and value:
                self.ids.add(value)
            if key in ("href", "src", "poster") and value and value.startswith(("/", "#")):
                self.refs.append(value)


class SiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (ROOT / "build").mkdir(exist_ok=True)
        cls.temp = tempfile.TemporaryDirectory(dir=ROOT / "build", prefix="site-test-")
        cls.output = Path(cls.temp.name)
        subprocess.run(
            ["python3", str(BUILD), "--output", str(cls.output)],
            check=True,
            capture_output=True,
        )

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_pages_and_local_links(self):
        info = json.loads((self.output / "build-info.json").read_text())
        self.assertIn("/blog/first-agent-test/", info["routes"])
        self.assertIn("/works/pig-wash/", info["routes"])
        chinese = {path for path in info["routes"] if not path.startswith("/en/")}
        self.assertEqual(
            {"/en" + path for path in chinese}, set(info["routes"]) - chinese
        )
        pages = {}
        for page in self.output.rglob("*.html"):
            document = References()
            document.feed(page.read_text())
            pages[page] = document
        for page, document in pages.items():
            for ref in document.refs:
                parsed = urlsplit(ref)
                path, anchor = parsed.path, parsed.fragment
                target = (self.output / path.lstrip("/")) if path else page
                if target.is_dir():
                    target = target / "index.html"
                self.assertTrue(target.is_file(), (page, ref))
                if anchor and target in pages:
                    self.assertIn(anchor, pages[target].ids, (page, ref))

    def test_home_narrative_and_share_destinations(self):
        for prefix, title, works, create in (
            ("", "软件，也可以像文件一样分享。", "小小的创意，大大的乐趣。", "有个想法？把它做出来。"),
            ("/en", "Share software like a file.", "Little ideas. A lot of fun.", "Have an idea? Make it real."),
        ):
            home = (self.output / prefix.strip("/") / "index.html").read_text()
            main = home.split('<main id="main">', 1)[1].split("</main>", 1)[0]
            self.assertIn(title, main.replace("<span>", "").replace("</span>", ""))
            self.assertLess(main.index("hero-actions"), main.index("visitor-shortcuts"))
            self.assertLess(main.index("visitor-shortcuts"), main.index(works))
            self.assertLess(main.index(works), main.index(create))
            self.assertEqual(main.count(f'href="{prefix}/agent/#share"'), 2)
            self.assertIn(f'href="{prefix}/agent/"', main[main.index(create):])

    def test_no_software_artifacts_or_download_links(self):
        forbidden = {
            ".apk",
            ".exe",
            ".zip",
            ".lanlet",
            ".gz",
            ".tar",
            ".deb",
            ".rpm",
            ".dmg",
            ".msi",
            ".aab",
            ".wasm",
        }
        for file in self.output.rglob("*"):
            if file.is_file():
                self.assertNotIn(file.suffix.lower(), forbidden)
        data = json.loads((self.output / "catalog.json").read_text())
        for item in data["downloads"] + data["packages"]:
            self.assertIsNone(item["releaseUrl"])
            self.assertIsNone(item["releasePage"])
            self.assertEqual(item["availability"], "awaiting-public-release")
            self.assertTrue(item["status"].endswith("awaiting public release"))
            self.assertNotIn("url", item)
            self.assertIn("assetName", item)
        home = (self.output / "index.html").read_text()
        self.assertIn("noindex,nofollow", home)
        self.assertNotIn("data-package-search", home)

    def test_deployed_identity_is_complete_and_review_assets_are_private(self):
        identity = self.output / "brand/identity"
        self.assertEqual(
            {path.name for path in identity.iterdir() if path.is_file()},
            {
                "mark.svg",
                "mark-dark.svg",
                "lockup-en.svg",
                "lockup-zh.svg",
                "lockup-en-dark.svg",
                "lockup-zh-dark.svg",
                "favicon.svg",
                "favicon.png",
                "favicon.ico",
            },
        )
        self.assertTrue((self.output / "brand/tokens.css").is_file())
        for name in ("DejaVu-LICENSE.txt", "Noto-CJK-LICENSE.txt"):
            self.assertEqual(
                (self.output / "brand/licenses" / name).read_bytes(),
                (ROOT / "brand/licenses" / name).read_bytes(),
            )
        for page in self.output.rglob("*.html"):
            html = page.read_text()
            self.assertNotIn("/logo.svg", html)
            self.assertNotIn("candidate-", html)
        self.assertFalse((self.output / "logo.svg").exists())
        home_zh = (self.output / "index.html").read_text()
        home_en = (self.output / "en/index.html").read_text()
        for page, prefix in ((home_zh, ""), (home_en, "/en")):
            for work in ("pig-wash", "file-album", "gomoku", "snake-solo", "live-im"):
                self.assertIn(f'href="{prefix}/works/{work}/"', page)
            for route in ("docs/#open", "download/", "agent/"):
                self.assertIn(f'href="{prefix}/{route}"', page)
            self.assertNotIn("/blog/software-as-a-file/", page)
        self.assertNotIn("/media/hero.webp", home_zh + home_en)
        self.assertNotIn("/media/demo.mp4", home_zh + home_en)
        for extra in (
            "软件在你手中",
            "SOFTWARE IN YOUR HANDS",
            "REAL SOFTWARE",
            "一份文件，一点快乐",
            "A little file. A little joy.",
        ):
            self.assertNotIn(extra, home_zh + home_en)
        self.assertIn("prefers-color-scheme: dark", home_zh)
        pig_zh = (self.output / "works/pig-wash/index.html").read_text()
        pig_en = (self.output / "en/works/pig-wash/index.html").read_text()
        for marker in (
            "/media/pig-wash-1.0.2-gameplay.mp4",
            "/media/pig-wash-1.0.2-mud.jpg",
            "/media/pig-wash-1.0.2-rinse.jpg",
            "/media/pig-wash-1.0.2-rest.jpg",
        ):
            self.assertIn(marker, pig_zh)
            self.assertIn(marker, pig_en)
        douyin = "https://www.iesdouyin.com/share/video/7714251799611698363/"
        for page in (pig_zh, pig_en):
            self.assertIn(f'href="{douyin}"', page)
            self.assertNotIn("/blog/software-as-a-file/", page)
        for blog in (
            (self.output / "blog/index.html").read_text(),
            (self.output / "en/blog/index.html").read_text(),
        ):
            self.assertIn(douyin, blog)
        downloads = (self.output / "download/index.html").read_text()
        for image in (
            "lanlet-android-0.4.5-library.png",
            "lanlet-windows-0.4.7-library.png",
            "lanlet-linux-0.4.3-home.png",
        ):
            self.assertIn(f"/media/{image}", downloads)
        self.assertNotIn("/media/lanlet-android-0.4.3-home.png", downloads)
        self.assertNotIn("/media/lanlet-windows-0.4.3-home.png", downloads)
        self.assertIn("API 35 模拟器 / WSL2", downloads)
        self.assertIn("Windows 11 26H2（build 26300.9974）", downloads)
        self.assertIn("network sharing off", (self.output / "en/download/index.html").read_text())
        for image in (
            "lanlet-android-0.4.5-pig-wash.png",
            "lanlet-windows-0.4.5-pig-wash.png",
            "lanlet-linux-0.4.7-settings.png",
        ):
            self.assertIn("/media/" + image, downloads)
        self.assertIn('/kit/distribution.zh.md', downloads)
        self.assertIn(
            '/kit/distribution.md',
            (self.output / "en/download/index.html").read_text(),
        )
        contribute = (self.output / "docs/contribute/index.html").read_text()
        self.assertIn('href="/llms.txt"', contribute)
        self.assertIn("https://github.com/lanlet/lanlet", contribute)
        privacy_zh = (self.output / "docs/privacy/index.html").read_text()
        privacy_en = (self.output / "en/docs/privacy/index.html").read_text()
        for privacy in (privacy_zh, privacy_en):
            self.assertIn("https://developers.google.com/ml-kit/terms", privacy)
            self.assertIn(
                "https://developers.google.com/ml-kit/android-data-disclosure",
                privacy,
            )

    def test_guardrails(self):
        for args in (
            ["--output", str(ROOT / "site")],
            ["--output", str(ROOT / "backlog")],
            ["--preview-release-base", "https://evil.example"],
            ["--preview-release-base", "http://127.0.0.1:8000"],
            ["--release-repo", "owner/repo"],
            ["--release-map", "missing.json"],
        ):
            result = subprocess.run(["python3", str(BUILD), *args], capture_output=True)
            self.assertNotEqual(result.returncode, 0, args)

    def test_deployable_output_refuses_unmanaged_files_and_symlinks(self):
        from tools import build_site as builder
        # A complete previous build is safe to rebuild.
        builder.validate_deploy_output(self.output)
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            unrelated = output / "private-notes.txt"
            unrelated.write_text("local notes must remain private")
            with self.assertRaisesRegex(ValueError, "unmanaged"):
                builder.validate_deploy_output(output)
            self.assertEqual(unrelated.read_text(), "local notes must remain private")
            (output / "site-files.json").write_text(json.dumps([unrelated.name]))
            link = output / "review-link"
            link.symlink_to(unrelated)
            with self.assertRaisesRegex(ValueError, "symlink"):
                builder.validate_deploy_output(output)
            self.assertTrue(link.is_symlink())

    def test_github_resolution_and_local_rehearsal(self):
        for flags, expected, availability, release_page in (
            (
                ["--release-repo", "test-owner/test-repo", "--release-tag", "v1.0"],
                "https://github.com/test-owner/test-repo/releases/download/v1.0/",
                "configured-github-release",
                "https://github.com/test-owner/test-repo/releases/tag/v1.0",
            ),
            (
                ["--preview-release-base", "http://127.0.0.1:19452"],
                "http://127.0.0.1:19452/",
                "local-release-rehearsal",
                None,
            ),
        ):
            with tempfile.TemporaryDirectory(
                dir=ROOT / "build", prefix="site-resolution-"
            ) as directory:
                subprocess.run(
                    ["python3", str(BUILD), "--output", directory, *flags],
                    check=True,
                    capture_output=True,
                )
                data = json.loads((Path(directory) / "catalog.json").read_text())
                for item in data["downloads"] + data["packages"]:
                    self.assertTrue(item["releaseUrl"].startswith(expected))
                    self.assertEqual(item["releasePage"], release_page)
                    self.assertEqual(item["availability"], availability)
                    expected_status = {
                        "configured-github-release": "configured GitHub release",
                        "local-release-rehearsal": "local release rehearsal",
                    }[availability]
                    self.assertTrue(item["status"].endswith(expected_status))
                self.assertFalse((Path(directory) / "downloads").exists())

    def test_phased_release_map_and_separate_product_source(self):
        catalog = json.loads((ROOT / "public/catalog.json").read_text())
        published = catalog["downloads"][:6]
        tags = ("android-v0.4.5", "desktop-v0.4.7")
        release_pages = [
            f"https://github.com/lanlet/product/releases/tag/{tag}" for tag in tags
        ]
        item_pages = {
            item["assetName"]: release_pages[0 if index < 2 else 1]
            for index, item in enumerate(published)
        }
        mapping = {
            "assets": {
                item["assetName"]: (
                    "https://github.com/lanlet/product/releases/download/"
                    + tags[0 if index < 2 else 1]
                    + "/"
                    + quote(item["assetName"], safe="")
                )
                for index, item in enumerate(published)
            },
            "releases": release_pages,
        }
        with tempfile.TemporaryDirectory(
            dir=ROOT / "build", prefix="site-map-"
        ) as directory:
            release_map = Path(directory) / "release-map.json"
            release_map.write_text(json.dumps(mapping))
            output = Path(directory) / "site"
            subprocess.run(
                [
                    "python3",
                    str(BUILD),
                    "--output",
                    str(output),
                    "--release-map",
                    str(release_map),
                    "--github-repo",
                    "lanlet/community-site",
                    "--product-repo",
                    "lanlet/lanlet",
                ],
                check=True,
                capture_output=True,
            )
            data = json.loads((output / "catalog.json").read_text())
            by_name = {
                item["assetName"]: item
                for item in data["downloads"] + data["packages"]
            }
            for item in published:
                self.assertEqual(
                    by_name[item["assetName"]]["releaseUrl"],
                    mapping["assets"][item["assetName"]],
                )
                self.assertEqual(
                    by_name[item["assetName"]]["releasePage"],
                    item_pages[item["assetName"]],
                )
                self.assertEqual(
                    by_name[item["assetName"]]["availability"],
                    "configured-github-release",
                )
                self.assertTrue(
                    by_name[item["assetName"]]["status"].endswith(
                        "configured GitHub release"
                    )
                )
            unpublished = set(by_name) - set(mapping["assets"])
            self.assertTrue(unpublished)
            self.assertTrue(
                all(by_name[name]["releaseUrl"] is None for name in unpublished)
            )
            self.assertTrue(
                all(by_name[name]["releasePage"] is None for name in unpublished)
            )
            self.assertTrue(
                all(
                    by_name[name]["status"].endswith("awaiting public release")
                    for name in unpublished
                )
            )
            home = (output / "index.html").read_text()
            self.assertIn('href="/docs/contribute/"', home)
            self.assertIn("开源项目", home)
            self.assertNotIn('href="/catalog.json"', home)
            self.assertNotIn("官方 Release 尚未公布", home)
            home_en = (output / "en/index.html").read_text()
            self.assertIn('href="/en/works/pig-wash/"', home_en)
            self.assertIn('href="/en/download/"', home_en)
            self.assertNotIn("查看下载状态", home_en)
            contribute = (output / "docs/contribute/index.html").read_text()
            contribute_en = (output / "en/docs/contribute/index.html").read_text()
            self.assertIn("https://github.com/lanlet/lanlet", contribute)
            self.assertIn("https://github.com/lanlet/lanlet", contribute_en)
            self.assertIn("https://github.com/lanlet/community-site", contribute)
            self.assertIn("产品源码仓库", contribute)
            self.assertIn("Product source repository", contribute_en)
            downloads = (output / "download/index.html").read_text()
            for item in published:
                self.assertIn(mapping["assets"][item["assetName"]], downloads)
            for release_page in release_pages:
                self.assertIn(release_page, downloads)

    def test_public_source_guides_point_to_real_repository(self):
        source = "https://github.com/lanlet/lanlet"
        clone = "git clone https://github.com/lanlet/lanlet.git"
        for relative in (
            "llms.txt",
            "kit/SKILL.md",
            "kit/start.md",
            "kit/start.zh.md",
            "kit/distribution.md",
            "kit/distribution.zh.md",
        ):
            text = (self.output / relative).read_text()
            self.assertIn(source, text, relative)
        for relative in (
            "llms.txt",
            "kit/start.md",
            "kit/start.zh.md",
            "kit/distribution.md",
            "kit/distribution.zh.md",
        ):
            self.assertIn(clone, (self.output / relative).read_text(), relative)
        self.assertIn(
            "4a4e1358a31a3a16094988f28541b7228e2d05ec",
            (self.output / "llms.txt").read_text(),
        )
        stale = (
            "product source is not released",
            "Until the product source repository is public",
            "产品源码仓库公开前",
            "本站不公开未核准的产品实现源码",
        )
        for relative in (
            "llms.txt",
            "kit/SKILL.md",
            "kit/distribution.md",
            "kit/distribution.zh.md",
        ):
            text = (self.output / relative).read_text()
            for phrase in stale:
                self.assertNotIn(phrase, text, relative)

    def test_release_map_rejects_unverified_or_mismatched_links(self):
        asset = json.loads((ROOT / "public/catalog.json").read_text())["downloads"][0][
            "assetName"
        ]
        invalid_maps = (
            {"assets": {asset: "https://example.com/file"}, "releases": []},
            {
                "assets": {
                    asset: "https://github.com/o/r/releases/download/v1/wrong.apk"
                },
                "releases": ["https://github.com/o/r/releases/tag/v1"],
            },
        )
        for index, mapping in enumerate(invalid_maps):
            with tempfile.TemporaryDirectory(
                dir=ROOT / "build", prefix=f"site-bad-map-{index}-"
            ) as directory:
                release_map = Path(directory) / "map.json"
                release_map.write_text(json.dumps(mapping))
                result = subprocess.run(
                    [
                        "python3",
                        str(BUILD),
                        "--output",
                        str(Path(directory) / "site"),
                        "--release-map",
                        str(release_map),
                    ],
                    capture_output=True,
                )
                self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
