#!/usr/bin/env python3
"""Build the bilingual, dependency-free Lanlet Community site from a frozen catalog."""

import argparse
import json
import shutil
import re
import sys
from urllib.parse import quote, unquote
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__" and not __package__:
    sys.path.insert(0, str(ROOT))

from tools.site_text import esc, t, url
from tools.visitor_guides import agent, docs
from tools.visitor_home import home
from tools.visitor_works import downloads, packages, pig_wash

DOUYIN_VIDEO = "https://www.iesdouyin.com/share/video/7714251799611698363/"


def editorial(name):
    return (ROOT / "site" / "content" / (name + ".html")).read_text()


def valid_web_url(value):
    p = urlparse(value)
    if p.username or p.password or p.query or p.fragment or not p.hostname:
        raise ValueError(
            "URL must have a hostname and no credentials, query, or fragment"
        )
    if (
        p.scheme != "https"
        or p.path not in ("", "/")
        or not re.fullmatch(r"[a-zA-Z0-9.-]+(?::[0-9]{1,5})?", p.netloc)
    ):
        raise ValueError("Canonical URL must be an HTTPS origin")
    return value.rstrip("/")


def validate_deploy_output(output):
    """Keep unrelated local files out of the deployable Pages artifact."""
    if not output.exists():
        return
    manifest = output / "site-files.json"
    if manifest.is_symlink():
        raise ValueError(
            "Deployable output contains a symlink; choose a clean directory"
        )
    managed = json.loads(manifest.read_text()) if manifest.is_file() else []
    if not isinstance(managed, list) or any(
        not isinstance(name, str)
        or Path(name).is_absolute()
        or ".." in Path(name).parts
        for name in managed
    ):
        raise ValueError("Unsafe prior build manifest")
    allowed = set(managed) | {"site-files.json"}
    for prior in output.rglob("*"):
        if prior.is_symlink():
            raise ValueError(
                "Deployable output contains a symlink; choose a clean directory"
            )
        if prior.is_file() and prior.relative_to(output).as_posix() not in allowed:
            raise ValueError(
                "Deployable output contains an unmanaged file; choose a clean directory"
            )


def load_release_map(path, asset_names):
    """Load CI-verified per-asset GitHub Release links without widening them."""
    data = json.loads(Path(path).read_text())
    if set(data) != {"assets", "releases"} or not isinstance(
        data["assets"], dict
    ) or not isinstance(data["releases"], list):
        raise ValueError("Release map must contain only assets and releases")
    if any(not isinstance(value, str) for value in data["releases"]):
        raise ValueError("Release map releases must be URL strings")
    release_pages = set(data["releases"])
    page_pattern = re.compile(
        r"https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)/releases/tag/([^/?#]+)"
    )
    if any(not page_pattern.fullmatch(value) for value in release_pages):
        raise ValueError("Release map contains an invalid GitHub Release page")
    resolved = {}
    asset_pattern = re.compile(
        r"https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)/releases/download/([^/?#]+)/([^/?#]+)"
    )
    for asset_name, asset_url in data["assets"].items():
        if asset_name not in asset_names:
            raise ValueError("Release map names an unknown asset: " + str(asset_name))
        if not isinstance(asset_url, str):
            raise ValueError("Release map asset links must be URL strings")
        match = asset_pattern.fullmatch(asset_url)
        if not match or unquote(match.group(4)) != asset_name:
            raise ValueError("Release map URL does not match asset: " + asset_name)
        release_page = (
            f"https://github.com/{match.group(1)}/{match.group(2)}"
            f"/releases/tag/{match.group(3)}"
        )
        if release_page not in release_pages:
            raise ValueError("Release map omits the asset's Release page")
        resolved[asset_name] = (asset_url, release_page)
    return resolved, sorted(release_pages)


def release_status(item, availability):
    """Keep verified/signing qualifiers while replacing the release state."""
    release_states = {
        "awaiting public release",
        "configured GitHub release",
        "local release rehearsal",
    }
    parts = [
        part.strip()
        for part in item.get("status", "verified handoff").split("·")
        if part.strip() and part.strip() not in release_states
    ]
    state = {
        "awaiting-public-release": "awaiting public release",
        "configured-github-release": "configured GitHub release",
        "local-release-rehearsal": "local release rehearsal",
    }[availability]
    return " · ".join(parts + [state])


class Site:
    def __init__(self, args):
        self.args = args
        self.catalog = json.loads((ROOT / "public/catalog.json").read_text())
        self.out = Path(args.output).resolve()
        if (
            self.out == ROOT
            or ROOT not in self.out.parents
            or self.out == ROOT / "public"
            or self.out == ROOT / "site"
        ):
            raise ValueError(
                "Output must be a build subdirectory inside the repository"
            )
        self.base = valid_web_url(args.base_url)
        self.community = (
            "https://github.com/" + args.github_repo if args.github_repo else ""
        )
        self.product_source = (
            "https://github.com/" + args.product_repo if args.product_repo else ""
        )
        self.release_base = (
            (
                "https://github.com/"
                + args.release_repo
                + "/releases/download/"
                + quote(args.release_tag, safe="")
            )
            if args.release_repo and args.release_tag
            else args.preview_release_base.rstrip("/")
        )
        self.catalog["releaseStatus"] = "awaiting-public-release"
        if self.release_base:
            release_page = None
            status = "local-release-rehearsal"
            if args.release_repo:
                release_page = f"https://github.com/{args.release_repo}/releases/tag/{quote(args.release_tag, safe='')}"
                status = "configured-github-release"
            self.catalog.update(releaseUrl=release_page, releaseStatus=status)
        all_items = self.catalog["downloads"] + self.catalog["packages"]
        mapped_assets, mapped_releases = ({}, [])
        if args.release_map:
            mapped_assets, mapped_releases = load_release_map(
                args.release_map, {item["assetName"] for item in all_items}
            )
            self.catalog.update(
                releaseUrl=mapped_releases[0] if len(mapped_releases) == 1 else None,
                releaseUrls=mapped_releases,
                releaseStatus="configured-partial-releases",
            )
        for item in all_items:
            mapped = mapped_assets.get(item["assetName"])
            item["releaseUrl"] = (
                mapped[0]
                if mapped
                else (
                    self.release_base + "/" + quote(item["assetName"], safe="")
                    if self.release_base
                    else None
                )
            )
            item["releasePage"] = (
                mapped[1]
                if mapped
                else (
                    self.catalog.get("releaseUrl")
                    if args.release_repo and not args.release_map
                    else None
                )
            )
            availability = (
                "local-release-rehearsal"
                if args.preview_release_base
                else (
                    "configured-github-release"
                    if item["releaseUrl"]
                    else "awaiting-public-release"
                )
            )
            item["availability"] = availability
            item["status"] = release_status(item, availability)
        self.routes = []
        self.generated = set()

    def download_control(self, item, lang):
        if item.get("releaseUrl"):
            label = (
                t("本地 Release 演练", "Local release rehearsal", lang)
                if self.args.preview_release_base
                else t("从 GitHub Release 获取", "Get from GitHub Release", lang)
            )
            notes = (
                f'<a class="release-notes" href="{esc(item["releasePage"])}">'
                + t("版本说明", "Release notes", lang)
                + "</a>"
                if item.get("releasePage") and not self.args.preview_release_base
                else ""
            )
            return f'<div class="release-actions"><a class="button light" href="{esc(item["releaseUrl"])}">{label}</a>{notes}</div>'
        return (
            '<p class="fine">'
            + t("等待官方 Release", "Official Release pending", lang)
            + "</p>"
        )

    def a(self, path, label, lang, style="button"):
        return f'<a class="{style}" href="{url(path, lang)}">{label}</a>'

    def video(self, lang):
        return f'<video controls playsinline preload="none" poster="/media/poster.webp" aria-label="{t("Lanlet 真实产品操作演示", "Lanlet real product walkthrough", lang)}"><source src="/media/demo.mp4" type="video/mp4"><track kind="captions" src="/media/demo-zh.vtt" srclang="zh" label="简体中文" {"default" if lang == "zh" else ""}><track kind="captions" src="/media/demo-en.vtt" srclang="en" label="English" {"default" if lang == "en" else ""}>{t("浏览器不支持视频。", "Your browser does not support video.", lang)} <a href="/media/demo.mp4">{t("下载视频", "Download video", lang)}</a></video>'

    def page(self, path, title, description, content, lang, article=False):
        nav = [
            ("packages", "找作品", "Works"),
            ("agent", "做工具", "Create"),
            ("docs", "使用帮助", "Help"),
        ]
        navhtml = "".join(
            f'<a href="{url(p, lang)}" {"aria-current=page" if path == p else ""}>{t(z, e, lang)}</a>'
            for p, z, e in nav
        )
        langlink = url(path, "en" if lang == "zh" else "zh")
        canonical = self.base + url(path, lang)
        structured = {
            "@context": "https://schema.org",
            "@type": "Article" if article else "WebPage",
            "name": title,
            "description": description,
            "url": canonical,
            "inLanguage": "zh-CN" if lang == "zh" else "en",
            "isPartOf": {
                "@type": "WebSite",
                "name": "Lanlet Community",
                "url": self.base,
            },
        }
        robots = "index,follow" if self.args.release else "noindex,nofollow"
        language = "zh-CN" if lang == "zh" else "en"
        alternate = "en" if lang == "zh" else "zh-CN"
        brand = f'''<a class="brand" href="{url("", lang)}" aria-label="Lanlet {t("首页", "home", lang)}">
          <picture class="identity-lockup"><source media="(prefers-color-scheme: dark)" srcset="/brand/identity/lockup-{lang}-dark.svg">
          <img src="/brand/identity/lockup-{lang}.svg" alt="" width="180" height="48"></picture></a>'''
        share_image = f"/brand/share-{lang}.png"
        if path.startswith("works/"):
            work = next((p for p in self.catalog["packages"] if path == "works/" + p["id"]), None)
            if work:
                share_image = work.get("image") or f"/media/{work['id']}.webp"
                if work["id"] == "pig-wash":
                    share_image = "/media/pig-wash-1.0.2-rinse.jpg"
        schema = json.dumps(structured, ensure_ascii=False).replace("<", "\\u003c")
        source_links = ""
        if self.community:
            source_links += f'<a href="{self.community}">{t("官网源码", "Website source", lang)}</a>'
        if self.product_source:
            source_links += f'<a href="{self.product_source}">{t("产品源码", "Product source", lang)}</a>'
        doc = f'''<!doctype html>
<html lang="{language}"><head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)} · Lanlet</title><meta name="description" content="{esc(description)}">
  <meta name="robots" content="{robots}"><link rel="canonical" href="{canonical}">
  <link rel="alternate" hreflang="zh-CN" href="{self.base + url(path, "zh")}">
  <link rel="alternate" hreflang="en" href="{self.base + url(path, "en")}">
  <link rel="alternate" hreflang="x-default" href="{self.base + url(path, "zh")}">
  <meta property="og:title" content="{esc(title)} · Lanlet"><meta property="og:description" content="{esc(description)}">
  <meta property="og:type" content="{"article" if article else "website"}"><meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{self.base}{esc(share_image)}"><meta name="twitter:card" content="summary_large_image">
  <meta name="theme-color" media="(prefers-color-scheme: light)" content="#f4f3fb">
  <meta name="theme-color" media="(prefers-color-scheme: dark)" content="#14152d">
  <link rel="icon" href="/brand/identity/favicon.ico" sizes="16x16 32x32 48x48">
  <link rel="icon" href="/brand/identity/favicon.png" type="image/png"><link rel="icon" href="/brand/identity/favicon.svg" type="image/svg+xml" sizes="any">
  <link rel="stylesheet" href="/brand/tokens.css"><link rel="stylesheet" href="/style.css">
  <script type="application/ld+json">{schema}</script>
</head><body>
<a class="skip" href="#main">{t("跳至内容", "Skip to content", lang)}</a>
<header><div class="wrap nav">{brand}
<nav class="navlinks" aria-label="{t("主导航", "Main navigation", lang)}">{navhtml}</nav>
<a class="lang" href="{langlink}" lang="{alternate}">{"EN" if lang == "zh" else "简体中文"}</a>
{self.a("download", t("下载 Lanlet", "Get Lanlet", lang), lang)}</div></header>
<main id="main">{content}</main>
<footer class="footer"><div class="wrap"><div class="footer-top">{brand}<div class="footer-links">
<a href="{url("community", lang)}">{t("提问与反馈", "Questions & feedback", lang)}</a>
<a href="{url("docs/contribute", lang)}">{t("参与建设", "Contribute", lang)}</a>
<a href="/llms.txt">llms.txt</a><a href="/catalog.json">{t("资源清单", "Catalog JSON", lang)}</a>
<a href="{url("docs/privacy", lang)}">{t("隐私与信任", "Privacy & trust", lang)}</a>{source_links}</div></div>
</div></footer></body></html>'''
        target = self.out / url(path, lang).lstrip("/") / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(doc)
        self.generated.add(str(target.relative_to(self.out)))
        self.routes.append(url(path, lang))

    def head(self, eyebrow, title, text, lang):
        return f'<div class="wrap"><div class="page-head"><div class="eyebrow">{eyebrow}</div><h1>{title}</h1><p class="lead">{text}</p></div></div>'

    def community_page(self, lang):
        title = t("提问与反馈", "Questions and feedback", lang)
        description = t("在 GitHub 上提问、报告故障或告诉我们你想完成什么。", "Ask a question, report a problem or describe something you want to do on GitHub.", lang)
        content = self.head("Lanlet", title, description, lang)
        if self.community:
            links = [
                ("discussions/categories/q-a", "问一个使用问题", "Ask a usage question", "说说你用什么设备，在哪一步卡住。", "Tell us your device and where you got stuck."),
                ("issues/new/choose", "报告可重现的故障", "Report a reproducible problem", "附上出错的页面或作品、操作步骤和看到的结果。", "Include the page or work, what you did and what happened."),
                ("discussions/categories/ideas", "说说你想完成的事", "Describe a need", "什么事让你来找工具？你现在怎么解决？", "What brought you here looking for a tool? How do you do it today?"),
                ("security", "私下报告安全问题", "Report a security issue privately", "请通过仓库的私密渠道联系维护者。", "Use the repository’s private channel to contact maintainers."),
            ]
            rows = "".join(
                f'<li><a href="{self.community}/{path}">{t(zh, en, lang)}</a><p>{t(description_zh, description_en, lang)}</p></li>'
                for path, zh, en, description_zh, description_en in links
            )
            content += f'<section class="wrap prose"><ul>{rows}</ul><p class="fine">{t("在 GitHub 发帖需要账号。", "Posting on GitHub requires an account.", lang)}</p></section>'
        else:
            content += f'<p class="wrap">{t("此版本尚未提供公开讨论地址。", "This edition has no public discussion address yet.", lang)}</p>'
        content += f'<p class="wrap">{self.a("docs", t("查看使用帮助", "Read the help guide", lang), lang, "textlink")}</p>'
        self.page("community", title, description, content, lang)

    def supporting_docs(self, lang):
        pages = [
            (
                "contribute",
                t("参与开发与贡献", "Contributing to Lanlet", lang),
                t(editorial("contribute-zh"), editorial("contribute-en"), lang),
            ),
            (
                "privacy",
                t("数据存在哪里？", "Where is my data stored?", lang),
                t(editorial("privacy-zh"), editorial("privacy-en"), lang),
            ),
        ]
        for path, title, body in pages:
            content = self.head(
                "LANLET / " + path.upper(),
                title,
                t(
                    "源码、许可与参与方式。" if path == "contribute" else "查看官网、作品存档和局域网分享的数据说明。",
                    "Source code, licensing and ways to contribute." if path == "contribute" else "Find out how this site, local saves and network sharing handle your data.",
                    lang,
                ),
                lang,
            )
            if path == "contribute" and self.community:
                content += (
                    '<div class="wrap prose"><p><a href="'
                    + self.community
                    + '">'
                    + t("社区官方仓库", "Community repository", lang)
                    + "</a></p></div>"
                )
            if path == "contribute":
                source_status = (
                    f'<p><a href="{self.product_source}">{t("产品源码仓库", "Product source repository", lang)}</a></p>'
                    if self.product_source
                    else "<p>"
                    + t(
                        "本次构建未配置产品源码入口；可直接访问 https://github.com/lanlet/lanlet。",
                        "This build did not configure its product-source navigation entry; visit https://github.com/lanlet/lanlet directly.",
                        lang,
                    )
                    + "</p>"
                )
                content += f'<div class="wrap notice">{source_status}</div>'
            if path == "privacy" and self.community:
                body += f'<p><a href="{self.community}/security">{t("在官方仓库私下报告安全问题", "Report a vulnerability privately from the repository Security tab", lang)}</a></p>'
            self.page(
                "docs/" + path,
                title,
                t(
                    "Lanlet 社区的参与方式、数据与信任说明。",
                    "Lanlet community participation, data and trust information.",
                    lang,
                ),
                content + f'<article class="wrap prose">{body}</article>',
                lang,
            )

    def blog(self, lang):
        # Keep old search and sharing links useful after retiring the story column.
        title = t("作品短片与创作笔记", "Film and creator notes", lang)
        intro = t("想看小猪比赛，或看看一个小工具怎样记住一件雨衣？", "Watch two players wash a pig, or see how a packing list remembers a rain jacket.", lang)
        film = t("人和 AI，谁能把小猪洗干净？", "Who washes the pig better, a person or an AI?", lang)
        experiment = t("更新清单，打过的勾还在吗？", "What happens to a checked item after an update?", lang)
        content = self.head("Lanlet", title, intro, lang)
        content += f"""<div class="wrap prose"><h2>{film}</h2>
<p>{t("约两分钟，先看 AI 拿水枪，再看人接手。中文版抖音短片。", "In this short film the AI takes the hose first, then a person takes over. In Chinese, on Douyin.", lang)}</p>
<p><a href="{DOUYIN_VIDEO}">{t("看比赛短片", "Watch the match", lang)}</a> · {self.a("works/pig-wash", t("获取《冲洗小猪》", "Get Pig Wash", lang), lang, "textlink")}</p>
<h2>{experiment}</h2><p>{t("用同一件雨衣试了两次：在自己的设备更新清单，再把程序交给另一个空资料库。", "An experiment with one rain jacket, an updated packing list, and a fresh library.", lang)}</p>
{self.a("blog/first-agent-test", t("读创作实验", "Read the experiment", lang), lang, "textlink")}</div>"""
        self.page("blog", title, intro, content, lang)

        title = t("两台 Android 手机间的文件交付记录", "File handoff between two Android phones", lang)
        summary = t("2026 年 11 月 30 日的测试记录。第一台手机保留了右手手套和六秒喷水进度，第二台收到游戏后从头开始。", "Test record, November 30, 2026. The first phone kept its right-hand glove and six seconds of play. The second started a fresh game.", lang)
        content = self.head(t("技术存档", "Technical archive", lang), title, summary, lang)
        content += f"""<article class="wrap prose"><p>{self.a("works/pig-wash", t("查看当前版本及获取方式", "Get the current game", lang), lang, "textlink")} ·
{self.a("docs#open", t("打开收到的文件", "Open a file you received", lang), lang, "textlink")}</p>
<details><summary>{t("查看当时的测试条件、录像与结果", "Read the original test conditions, footage and results", lang)}</summary>
{editorial("story-intro-" + lang)}{self.video(lang)}{editorial("story-" + lang)}</details></article>"""
        self.page("blog/software-as-a-file", title, summary, content, lang, True)

        intro = t("一次徒步清单实验：自己的勾选可以保留，转交程序后，新使用者从空白清单开始。", "In a packing list experiment, an update kept the check mark while a fresh recipient got an empty list.", lang)
        creator = self.head(t("创作实验", "Creator experiment", lang), experiment, intro, lang)
        creator += f'<article class="wrap prose">{self.a("agent", t("试用并制作一个小工具", "Try a small tool and make your own", lang), lang, "textlink")}{editorial("creator-notes-" + lang)}</article>'
        self.page("blog/first-agent-test", experiment, intro, creator, lang, True)

    def build(self):
        self.out.mkdir(parents=True, exist_ok=True)
        # Only remove files recorded by this builder; never recursively delete directories.
        manifest = self.out / "site-files.json"
        if manifest.exists():
            for name in json.loads(manifest.read_text()):
                prior = self.out / name
                if (
                    not isinstance(name, str)
                    or prior.is_symlink()
                    or self.out not in prior.resolve().parents
                ):
                    raise ValueError("Unsafe prior build manifest")
                if prior.is_file():
                    prior.unlink()
        identity_files = {
            "mark.svg",
            "mark-dark.svg",
            "lockup-en.svg",
            "lockup-zh.svg",
            "lockup-en-dark.svg",
            "lockup-zh-dark.svg",
            "favicon.svg",
            "favicon.png",
            "favicon.ico",
        }
        for source in (ROOT / "public").rglob("*"):
            if source.is_file():
                rel = source.relative_to(ROOT / "public")
                if (
                    (
                        rel.parts[:2] == ("brand", "identity")
                        and rel.name not in identity_files
                    )
                    or source.suffix.lower()
                    not in {
                        ".html",
                        ".css",
                        ".js",
                        ".json",
                        ".md",
                        ".txt",
                        ".svg",
                        ".png",
                        ".webp",
                        ".mp4",
                        ".vtt",
                        ".ico",
                        ".jpg",
                        ".jpeg",
                    }
                    or "downloads" in rel.parts
                ):
                    continue
                target = self.out / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
                self.generated.add(str(rel))
        shutil.copy2(ROOT / "site/style.css", self.out / "style.css")
        self.generated.add("style.css")
        for source in (ROOT / "brand/licenses").glob("*-LICENSE.txt"):
            rel = Path("brand/licenses") / source.name
            (self.out / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, self.out / rel)
            self.generated.add(rel.as_posix())
        catalog = json.loads(json.dumps(self.catalog))
        (self.out / "catalog.json").write_text(
            json.dumps(catalog, ensure_ascii=False, indent=2) + "\n"
        )
        for lang in ("zh", "en"):
            home(self, lang)
            packages(self, lang)
            pig_wash(self, lang)
            downloads(self, lang)
            self.community_page(lang)
            docs(self, lang)
            agent(self, lang)
            self.supporting_docs(lang)
            self.blog(lang)
        sitemap = (
            '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            + "".join(
                f"<url><loc>{self.base + route}</loc></url>" for route in self.routes
            )
            + "</urlset>"
        )
        (self.out / "sitemap.xml").write_text(sitemap)
        (self.out / "robots.txt").write_text(
            "User-agent: *\n"
            + (
                "Allow: /\nSitemap: " + self.base + "/sitemap.xml\n"
                if self.args.release
                else "Disallow: /\n"
            )
        )
        (self.out / "404.html").write_text(
            '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Page not found · Lanlet</title><meta name="theme-color" media="(prefers-color-scheme: light)" content="#f4f3fb"><meta name="theme-color" media="(prefers-color-scheme: dark)" content="#14152d"><link rel="icon" href="/brand/identity/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/brand/tokens.css"><link rel="stylesheet" href="/style.css"></head><body><main class="wrap section error-page"><picture class="identity-mark"><source media="(prefers-color-scheme: dark)" srcset="/brand/identity/mark-dark.svg"><img src="/brand/identity/mark.svg" alt="" width="72" height="72"></picture><h1>页面未找到<br>Page not found</h1><p><a href="/">中文首页</a> · <a href="/en/">English home</a></p></main></body></html>'
        )
        report = {
            "pages": len(self.routes),
            "routes": self.routes,
            "base_url": self.base,
            "community": self.community or None,
            "release": self.args.release,
            "release_base": self.release_base or None,
            "github_repo": self.args.github_repo or None,
            "snapshot": self.catalog.get("snapshot"),
        }
        (self.out / "build-info.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n"
        )
        self.generated.update(
            ("catalog.json", "sitemap.xml", "robots.txt", "404.html", "build-info.json")
        )
        (self.out / "site-files.json").write_text(
            json.dumps(sorted(self.generated), indent=2) + "\n"
        )
        print(
            json.dumps(
                {"output": str(self.out), **report}, ensure_ascii=False, indent=2
            )
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        default=str(ROOT / "dist"),
        help="dist or a child of build/ in this repository",
    )
    parser.add_argument(
        "--base-url",
        default="https://lanlet.org",
        help="Canonical HTTPS origin; no external publication occurs",
    )
    parser.add_argument(
        "--github-repo",
        default="",
        help="Verified official OWNER/REPO for Discussions and Issues",
    )
    parser.add_argument(
        "--product-repo",
        default="",
        help="Verified public product source OWNER/REPO; separate from this website",
    )
    parser.add_argument(
        "--release-repo",
        default="",
        help="Verified official OWNER/REPO for GitHub release files",
    )
    parser.add_argument("--release-tag", default="", help="Exact published release tag")
    parser.add_argument(
        "--release-map",
        default="",
        help="CI-verified JSON mapping exact asset names to phased Release URLs",
    )
    parser.add_argument(
        "--preview-release-base",
        default="",
        help="Loopback-only HTTP mirror for isolated local release rehearsal",
    )
    parser.add_argument(
        "--release",
        action="store_true",
        help="Enable search indexing for an already approved release; does not publish",
    )
    args = parser.parse_args()
    output = Path(args.output).resolve()
    if output != ROOT / "dist" and not (ROOT / "build" in output.parents):
        parser.error(
            "--output must be dist or a child of build/ inside this repository"
        )
    for repo in (args.github_repo, args.product_repo, args.release_repo):
        if repo and not re.fullmatch(
            r"[A-Za-z0-9][A-Za-z0-9_.-]*/[A-Za-z0-9][A-Za-z0-9_.-]*", repo
        ):
            parser.error("GitHub repositories must use OWNER/REPO")
    if bool(args.release_repo) != bool(args.release_tag):
        parser.error("--release-repo and --release-tag must be supplied together")
    if args.release_map and (args.release_repo or args.release_tag or args.preview_release_base):
        parser.error(
            "--release-map cannot be combined with full-tag or local rehearsal options"
        )
    if args.preview_release_base:
        parsed = urlparse(args.preview_release_base)
        if (
            parsed.scheme != "http"
            or parsed.hostname not in ("localhost", "127.0.0.1", "::1")
            or parsed.username
            or parsed.password
            or parsed.query
            or parsed.fragment
        ):
            parser.error(
                "--preview-release-base must be a loopback HTTP URL without credentials, query or fragment"
            )
        if args.release or args.release_repo or args.release_map or output == ROOT / "dist":
            parser.error(
                "Local rehearsal requires --output build/<name> and cannot use --release or --release-repo"
            )
    # Refuse dirty output trees rather than leave an old binary in a static artifact.
    if output.exists():
        for prior in output.rglob("*"):
            if prior.is_file() and (
                prior.suffix.lower()
                in {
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
                or not prior.suffix
                or "downloads" in prior.relative_to(output).parts
            ):
                parser.error(
                    "Output contains a software artifact; choose a clean output directory: "
                    + str(prior)
                )
    try:
        # build/* may contain intentional local review extras; dist is uploaded as-is.
        if output == ROOT / "dist":
            validate_deploy_output(output)
        Site(args).build()
    except (ValueError, KeyError, FileNotFoundError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
