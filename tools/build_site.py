#!/usr/bin/env python3
"""Build the bilingual, dependency-free Lanlet Community site from a frozen catalog."""

import argparse
import html
import json
import shutil
import re
from urllib.parse import quote, unquote
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DOUYIN_VIDEO = "https://www.iesdouyin.com/share/video/7714251799611698363/"


def editorial(name):
    return (ROOT / "site" / "content" / (name + ".html")).read_text()


def esc(value):
    return html.escape(str(value), quote=True)


def localized(value, lang):
    if isinstance(value, dict):
        return value.get(lang, value.get("en", value.get("zh", "")))
    return value or ""


def url(path, lang):
    return ("/en" if lang == "en" else "") + (
        "/" if not path else "/" + path.strip("/") + "/"
    )


def t(zh, en, lang):
    return en if lang == "en" else zh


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
        self.has_public_release = bool(
            not args.preview_release_base
            and any(item.get("releaseUrl") for item in all_items)
        )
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
            ("packages", "官方作品", "Official works"),
            ("docs", "文档", "Docs"),
            ("community", "社区", "Community"),
            ("blog", "故事", "Stories"),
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
        preview_label = ""
        availability = (
            t(
                "官方 Release 尚未公布；页面上的版本、校验值和签名状态明确记录了当前可验证边界。",
                "The official Release is not yet published. Versions, checksums and signing status on this site state the current verifiable boundary.",
                lang,
            )
            if not self.has_public_release
            else t(
                "官方软件通过 GitHub Releases 或客户端预装交付；版本与兼容性见下载页。",
                "Official software is delivered through GitHub Releases or bundled in the client. See Downloads for versions and compatibility.",
                lang,
            )
        )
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
  <meta property="og:image" content="{self.base}/brand/share-{lang}.png"><meta name="twitter:card" content="summary_large_image">
  <meta name="theme-color" media="(prefers-color-scheme: light)" content="#f4f3fb">
  <meta name="theme-color" media="(prefers-color-scheme: dark)" content="#14152d">
  <link rel="icon" href="/brand/identity/favicon.ico" sizes="16x16 32x32 48x48">
  <link rel="icon" href="/brand/identity/favicon.png" type="image/png"><link rel="icon" href="/brand/identity/favicon.svg" type="image/svg+xml" sizes="any">
  <link rel="stylesheet" href="/brand/tokens.css"><link rel="stylesheet" href="/style.css">
  <script type="application/ld+json">{schema}</script>
</head><body>
<a class="skip" href="#main">{t("跳至内容", "Skip to content", lang)}</a>
<header><div class="wrap nav">{brand}{preview_label}
<nav class="navlinks" aria-label="{t("主导航", "Main navigation", lang)}">{navhtml}</nav>
<a class="lang" href="{langlink}" lang="{alternate}">{"EN" if lang == "zh" else "简体中文"}</a>
{self.a("download", t("下载 Lanlet", "Get Lanlet", lang), lang)}</div></header>
<main id="main">{content}</main>
<footer class="footer"><div class="wrap"><div class="footer-top">{brand}<div class="footer-links">
<a href="{url("agent", lang)}">{t("交给 AI 创造", "Create with AI", lang)}</a>
<a href="{url("docs/contribute", lang)}">{t("参与建设", "Contribute", lang)}</a>
<a href="/llms.txt">llms.txt</a><a href="/catalog.json">{t("资源清单", "Catalog JSON", lang)}</a>
<a href="{url("docs/privacy", lang)}">{t("隐私与信任", "Privacy & trust", lang)}</a>{source_links}</div></div>
<p>{t("离开官网后，已取得的自包含作品仍可在 Lanlet 中运行。", "Self-contained apps you already have can run in Lanlet without this website.", lang)}</p>
<p>{availability}</p></div></footer></body></html>'''
        target = self.out / url(path, lang).lstrip("/") / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(doc)
        self.generated.add(str(target.relative_to(self.out)))
        self.routes.append(url(path, lang))

    def head(self, eyebrow, title, text, lang):
        return f'<div class="wrap"><div class="page-head"><div class="eyebrow">{eyebrow}</div><h1>{title}</h1><p class="lead">{text}</p></div></div>'

    def package(self, pack, lang):
        name, desc = localized(pack["name"], lang), localized(pack["description"], lang)
        info = t("版本", "Version", lang) + " " + esc(pack["version"])
        image = pack.get("image", f"/media/{pack['id']}.webp")
        details = f'<details><summary>{t("兼容性、权限与校验值", "Compatibility, permissions & checksum", lang)}</summary><p>{esc(localized(pack.get("compatibility"), lang))}</p><p>{esc(localized(pack.get("permissions"), lang))}</p><p>ID: {esc(pack.get("packageId", pack["id"]))}</p><p>{t("许可", "License", lang)}: {esc(localized(pack.get("license"), lang))}</p><p class="hash">SHA-256: {esc(pack["sha256"])}</p></details>'
        feature = (
            self.a(
                "works/pig-wash",
                t("认识这款作品", "Explore this work", lang),
                lang,
                "button light",
            )
            if pack["id"] == "pig-wash"
            else ""
        )
        return f'<article class="card" data-package><img src="{esc(image)}" alt="{esc(name)} {t("真实界面", "actual interface", lang)}" loading="lazy" width="640" height="400"><div class="card-body"><div class="card-meta"><span>{info}</span><span class="tag">LANLET PACK</span></div><h3>{esc(name)}</h3><p>{esc(desc)}</p><p class="fine">{t("维护者", "Maintained by", lang)}: {esc(localized(pack.get("creator", "Lanlet product project"), lang))}</p>{feature}{self.download_control(pack, lang)}{details}</div></article>'

    def home(self, lang):
        pig = next(pack for pack in self.catalog["packages"] if pack["id"] == "pig-wash")
        get_label = t("查看下载状态", "Check downloads", lang)
        content = f'''<div class="wrap"><section class="hero lanlet-hero"><div><div class="eyebrow">LANLET</div><h1>{t("把网页游戏和小工具，<br>带到自己的设备。", "Keep web games and small tools<br>on your own device.", lang)}</h1><p class="lead">{t("Lanlet 在 Android、Windows 和 Linux 上打开、保存和分享自包含网页作品。你已取得的作品不依赖本网站运行。", "Lanlet opens, keeps and shares self-contained web works on Android, Windows and Linux. Works you already have do not depend on this website to run.", lang)}</p><div class="actions">{self.a("download", get_label, lang)}{self.a("docs", t("阅读使用指南", "Read the user guide", lang), lang, "button light")}</div><p class="fine">{t("Android 当前使用测试签名 · Windows 当前未签名 · 以下载页实际状态为准", "Android is currently test-signed · Windows is currently unsigned · See Downloads for the current availability", lang)}</p></div><div class="hero-visual"><img src="/media/pig-wash-1.0.2-rinse.jpg" alt="{t("《冲洗小猪》1.0.2 真实游戏画面", "Actual Pig Wash 1.0.2 gameplay", lang)}" width="720" height="1280" fetchpriority="high"><div class="visual-caption"><span>{t("冲洗小猪", "Pig Wash ASMR", lang)} · {esc(pig["version"])}</span><a href="{url("works/pig-wash", lang)}">{t("认识这款作品", "Explore the game", lang)}</a></div></div></section><div class="strip"><span><b>Android</b></span><span><b>Windows</b></span><span><b>Linux</b></span><span>{t("文件随时可导出与转交", "Export and pass on complete app files", lang)}</span></div><section class="section featured-work"><div><div class="eyebrow">{t("本期作品", "FEATURED WORK", lang)}</div><h2>{t("戴上耳机，给小猪洗个澡。", "Put on headphones. Wash a little pig.", lang)}</h2><p class="lead">{t("拖动水枪，听水流和小猪的声音，照自己的节奏把泥巴洗掉。进度留在你的设备上；导出后，朋友从自己的进度开始。", "Drag the spray, listen to the water and the pig, and clean away the mud at your own pace. Progress stays on your device; a friend who receives the game starts with their own progress.", lang)}</p><div class="actions">{self.a("works/pig-wash", t("看完整玩法与画面", "Watch and see the full game", lang), lang)}{self.a("blog/software-as-a-file", t("阅读两台手机的交付记录", "Read the two-phone handoff", lang), lang, "button light")}</div></div><video controls playsinline preload="metadata" poster="/media/pig-wash-1.0.2-rest.jpg" aria-label="{t("冲洗小猪 1.0.2 完整玩法片段", "Pig Wash 1.0.2 gameplay", lang)}"><source src="/media/pig-wash-1.0.2-gameplay.mp4" type="video/mp4">{t("浏览器不支持视频。", "Your browser does not support video.", lang)}</video></section><section class="section"><div class="section-head"><div><div class="eyebrow">{t("更多官方作品", "MORE OFFICIAL WORKS", lang)}</div><h2>{t("游戏之外，还有小工具。", "Small tools, too.", lang)}</h2><p class="muted">{t("传送文字和文件，在同一网络中下棋或聊天。这些示例作为次要作品收录在官方目录。", "Move text and files, or play and chat on the same network. These smaller examples remain available in the official catalog.", lang)}</p></div>{self.a("packages", t("浏览官方作品", "Browse official works", lang), lang, "textlink")}</div></section></div>'''
        self.page(
            "",
            t("在自己的设备上运行作品", "Apps on your own device", lang),
            t("Lanlet 在 Android、Windows 和 Linux 上打开、保存与分享自包含网页作品。体验官方游戏《冲洗小猪》。", "Open, keep and share self-contained web works with Lanlet on Android, Windows and Linux. Meet the official game Pig Wash.", lang),
            content,
            lang,
        )

    def packages(self, lang):
        content = self.head(
            "OFFICIAL LANLET WORKS",
            t(
                "官方作品，具体的可能。",
                "Official works. Concrete possibilities.",
                lang,
            ),
            t(
                "仅展示 Lanlet 官方维护的功能包与示例。软件通过官方 GitHub Releases 或客户端预装提供。",
                "Only Lanlet-maintained packs and examples. Software is available through official GitHub Releases or preinstalled in the client.",
                lang,
            ),
            lang,
        )
        content += (
            '<div class="wrap"><div class="notice">'
            + t(
                "本站只提供静态介绍与操作指南，不托管软件文件，不接受或汇集第三方功能包。尚未公布的 Release 不会显示下载按钮。",
                "This static site provides descriptions and guides. It does not host software files or accept or aggregate third-party packs. Download buttons appear only when a Release is configured.",
                lang,
            )
            + '</div><div class="grid catalog-grid">'
        )
        content += "".join(self.package(p, lang) for p in self.catalog["packages"])
        content += (
            '</div><section class="section"><h2>'
            + t(
                "理解一种做法，创造自己的工具。",
                "Learn a method. Make your own tool.",
                lang,
            )
            + '</h2><p class="muted">'
            + t(
                "创作指南讲解自包含网页与功能包规范。社区讨论使用方法和工程贡献，不提供第三方作品分发或目录服务。",
                "The creation guide explains self-contained web apps and pack specifications. Community discussion covers methods and engineering contributions, not third-party distribution or listings.",
                lang,
            )
            + "</p>"
            + self.a(
                "agent",
                t("阅读创作方法", "Read the creation guide", lang),
                lang,
                "button light",
            )
            + "</section></div>"
        )
        self.page(
            "packages",
            t("官方作品", "Official works", lang),
            t(
                "查看 Lanlet 官方维护的游戏、工具和示例；软件仅由官方 Releases 或客户端预装提供。",
                "Explore Lanlet-maintained games, tools and examples, available only from official Releases or client preinstallation.",
                lang,
            ),
            content,
            lang,
        )

    def pig_wash(self, lang):
        pig = next(pack for pack in self.catalog["packages"] if pack["id"] == "pig-wash")
        release = self.download_control(pig, lang)
        shots = (
            ("mud", "泥巴小猪：冲洗开始前", "The muddy pig before washing"),
            ("rinse", "拖动水枪冲掉泥巴", "Drag the spray to rinse away mud"),
            ("rest", "冲洗后的小猪在围栏中休息", "The clean pig resting in its pen"),
        )
        gallery = "".join(
            f'<figure><img src="/media/pig-wash-1.0.2-{name}.jpg" alt="{t(zh, en, lang)}" loading="lazy" width="720" height="1280"><figcaption>{t(zh, en, lang)}</figcaption></figure>'
            for name, zh, en in shots
        )
        content = f'''<div class="wrap work-hero"><div><div class="eyebrow">{t("官方作品", "OFFICIAL WORK", lang)}</div><h1>{t("冲洗小猪", "Pig Wash ASMR", lang)}</h1><p class="lead">{t("拖动水枪，看泥巴从一只小猪身上慢慢退去。戴上耳机，听水流和小猪的声音，照自己的节奏把它洗干净。", "Drag the spray and watch the mud slowly leave a little pig. Put on headphones, listen to the water and the pig, and clean it at your own pace.", lang)}</p><div class="actions">{release}{self.a("docs", t("安装、运行与分享", "Install, run and share", lang), lang, "button light")}<a class="button signal" href="{DOUYIN_VIDEO}">{t("观看官方抖音视频", "Watch the official video on Douyin", lang)}</a></div><p class="fine">{t("#养猪人发大财 · 2026-12-01 16:36 · 抖音视频仅用于观看，不是游戏或下载入口", "#养猪人发大财 · Published 2026-12-01 16:36 · The Douyin video is for viewing, not a game or download", lang)}<br>{t(f"作品 {pig['version']} · ID {pig['packageId']} · 官方 Release 未配置时不提供下载链接", f"Work {pig['version']} · ID {pig['packageId']} · No download link appears until an official Release is configured", lang)}</p></div><img class="work-cover" src="/media/pig-wash-1.0.2-rest.jpg" alt="{t("《冲洗小猪》真实游戏画面", "Actual Pig Wash gameplay", lang)}" width="720" height="1280"></div><section class="wrap work-film"><div><div class="eyebrow">{t("真实玩法", "REAL GAMEPLAY", lang)}</div><h2>{t("一镜到底，听见水声。", "One continuous take, with the game audio.", lang)}</h2><p>{t("录像来自 Windows Chrome 的实际操作，无剪辑、无加速、无状态注入。画面对应《冲洗小猪》1.0.2 的制作版本。", "Recorded from actual play in Windows Chrome, with no cuts, acceleration or state injection. The footage corresponds to the production commit for Pig Wash 1.0.2.", lang)}</p></div><video controls playsinline preload="metadata" poster="/media/pig-wash-1.0.2-rinse.jpg" aria-label="{t("冲洗小猪 1.0.2 真实玩法实录", "Pig Wash 1.0.2 real gameplay", lang)}"><source src="/media/pig-wash-1.0.2-gameplay.mp4" type="video/mp4">{t("浏览器不支持视频。", "Your browser does not support video.", lang)}</video></section><section class="wrap section"><div class="section-head"><div><div class="eyebrow">{t("真实画面", "ACTUAL SCREENS", lang)}</div><h2>{t("从满身泥巴到干干净净。", "From muddy to clean.", lang)}</h2></div></div><div class="work-gallery">{gallery}</div></section><section class="wrap section"><h2>{t("开始玩", "Start playing", lang)}</h2><div class="steps"><article><div class="step-icon">1</div><h3>{t("取得 Lanlet", "Get Lanlet", lang)}</h3><p>{t("从 Android、Windows 或 Linux 中选择自己的设备。如果还没有公开下载，下载页会直接说明。", "Choose your Android, Windows or Linux device. If no public download is available yet, Downloads says so plainly.", lang)}</p>{self.a("download", t("查看客户端", "Check clients", lang), lang, "textlink")}</article><article><div class="step-icon">2</div><h3>{t("安装并打开", "Install and open", lang)}</h3><p>{t("取得功能包后，用 Lanlet 打开并核对名称和版本。也可使用已预装小猪的官方客户端发行物。", "Open the pack with Lanlet and check its name and version, or use an official client release that already bundles Pig Wash.", lang)}</p>{self.a("docs", t("阅读使用步骤", "Read the user steps", lang), lang, "textlink")}</article><article><div class="step-icon">3</div><h3>{t("导出后交给朋友", "Export and pass it on", lang)}</h3><p>{t("导出的是完整程序，不是你的浏览器进度。接收者从自己的进度开始。", "The complete program travels, not your browser progress. The recipient starts with their own progress.", lang)}</p>{self.a("blog/software-as-a-file", t("看两台手机的实测", "See the two-phone test", lang), lang, "textlink")}</article></div></section>'''
        self.page(
            "works/pig-wash",
            t("冲洗小猪", "Pig Wash ASMR", lang),
            t("真实画面、完整玩法录像，以及在 Lanlet 中取得、运行和分享《冲洗小猪》的路径。", "Actual screens, continuous gameplay, and the path to get, run and share Pig Wash with Lanlet.", lang),
            content,
            lang,
        )

    def downloads(self, lang):
        content = self.head(
            "GET LANLET",
            t("从你的设备开始。", "Start on your own device.", lang),
            t(
                "Android 上直接导入作品；桌面 Host 用于命令行运行、打包和同一网络分享。",
                "Import packs on Android. Use the desktop Host for command-line hosting, packaging and sharing on your network.",
                lang,
            ),
            lang,
        )
        content += (
            '<div class="wrap"><div class="notice">'
            + t(
                "没有按钮的文件暂无公开下载。已发布的官方 Release 文件会直接链接到 GitHub。Android 当前使用测试签名；版本和 SHA-256 以下方清单为准。macOS / iOS 暂无客户端。",
                "Entries without a button have no public download yet. Published official Release files link directly to GitHub. Android currently uses a test signing certificate. Versions and SHA-256 values below identify the exact files. No macOS or iOS client is available yet.",
                lang,
            )
            + '</div><div class="platform-gallery">'
            + "".join(
                f'<figure><img src="/media/{image}" alt="{t(zh, en, lang)}" loading="lazy"><figcaption>{label} · {t(caption_zh, caption_en, lang)}</figcaption></figure>'
                for image, label, zh, en, caption_zh, caption_en in (
                    ("lanlet-android-0.4.5-library.png", "Android", "Lanlet Android 已安装作品库", "Lanlet Android installed-app library", "0.4.5+15 实际产品界面 · 5 个已安装官方作品 · API 35 模拟器 / WSL2 · 2026-12-01", "actual 0.4.5+15 product UI · five installed official works · API 35 emulator / WSL2 · 2026-12-01"),
                    ("lanlet-windows-0.4.7-library.png", "Windows 11", "Lanlet Desktop 0.4.7 本机作品库", "Lanlet Desktop 0.4.7 local app library", "Windows 11 26H2（build 26300.9974）实际“本机”页 · 原生 Chrome 158.0.8127.38 一次性无头档案 · 网络共享已关闭", "actual local-device page on Windows 11 26H2 (build 26300.9974) · native Chrome 158.0.8127.38 one-time headless profile · network sharing off"),
                    ("lanlet-linux-0.4.3-home.png", "Linux / WSL2", "Lanlet Linux 深色首页", "Lanlet Linux dark home screen", "实际产品界面（0.4.2 四页布局 / 0.4.3 细节调整）", "actual product UI (0.4.2 four-page layout / 0.4.3 refinement)"),
                )
            )
            + '</div><p class="fine">'
            + t(
                "上图展示 Android 与 Windows 11 作品库，以及 Linux / WSL2 中的产品首页。下方文件清单另行标注当前版本与校验值。",
                "These show the Android and Windows 11 app libraries and the product home screen on Linux / WSL2. The file list below separately identifies current versions and checksums.",
                lang,
            )
            + '</p><h2 class="evidence-title">'
            + t("指定版本的使用画面", "Version-specific use", lang)
            + '</h2><div class="platform-gallery acceptance-gallery">'
            + f'<figure><img src="/media/lanlet-android-0.4.5-pig-wash.png" alt="{t("Redmi K50 上 Lanlet Android 中的冲洗小猪进度", "Pig Wash progress in Lanlet Android on a Redmi K50", lang)}" loading="lazy"><figcaption>Android 0.4.5+15 · Pig Wash 1.0.2 · Redmi K50 · {t("保留的 9 级进度", "retained level-9 session", lang)}</figcaption></figure>'
            + f'<figure><img src="/media/lanlet-windows-0.4.5-pig-wash.png" alt="{t("Windows 中 Lanlet 便携版首次打开冲洗小猪", "Pig Wash first launch from portable Lanlet on Windows", lang)}" loading="lazy"><figcaption>Windows 0.4.5 · Pig Wash · {t("原生 Windows + Chrome 首次启动", "native Windows + Chrome first launch", lang)}</figcaption></figure>'
            + f'<figure><img src="/media/lanlet-linux-0.4.7-settings.png" alt="{t("Lanlet Linux 0.4.7 登录启动设置", "Lanlet Linux 0.4.7 login startup settings", lang)}" loading="lazy"><figcaption>Linux 0.4.7 · Chromium · {t("隔离的用户 systemd，已开启登录启动", "isolated user systemd with login startup enabled", lang)}</figcaption></figure>'
            + '</div><p class="fine"><a href="'
            + ("/kit/distribution.zh.md" if lang == "zh" else "/kit/distribution.md")
            + '">'
            + t("阅读完整交付组合、签名与平台边界", "Read distribution composition, signing and platform limits", lang)
            + '</a></p><div class="download-grid">'
        )
        for item in self.catalog["downloads"]:
            signing = ""
            if item.get("platform") == "Android":
                signing = t("当前文件：测试签名", "Current file: test-signed", lang)
            elif "Windows" in item.get("platform", ""):
                signing = t("当前文件：未签名", "Current file: unsigned", lang)
            signing_html = f'<p class="fine">{signing}</p>' if signing else ""
            content += f'<article class="download-box"><span class="eyebrow">{esc(item.get("platform", ""))}</span><h3>{esc(localized(item["name"], lang))}</h3><p>{esc(item.get("version", ""))} · {item["bytes"] / 1048576:.1f} MiB</p>{signing_html}{self.download_control(item, lang)}<details><summary>SHA-256</summary><p class="hash">{esc(item["sha256"])}</p></details></article>'
        content += f'</div><section class="section"><h2>{t("装好以后，做点什么？", "Ready for your first app?", lang)}</h2><div class="topic-grid"><article class="topic"><h3>{t("手机：导入一个作品", "Phone: import a pack", lang)}</h3><p>{t("取得功能包后选择「用 Lanlet 打开」，核对名称与版本并确认。若系统没有列出 Lanlet，先保存文件，再从「我的应用」选择导入。", "Open a pack with Lanlet, check its name and version, then confirm. If Lanlet does not appear in the file handler, save the file and import it from My apps.", lang)}</p>{self.a("packages", t("选择功能包", "Choose a pack", lang), lang, "textlink")}</article><article class="topic"><h3>{t("电脑：开启本地 Host", "Desktop: start a local Host", lang)}</h3><p>{t("Linux 先赋予执行权限；Windows 用 PowerShell 运行 exe。导入包后启动分享，使用终端打印的实际地址。", "On Linux, make the binary executable. On Windows, run the exe in PowerShell. Install a pack and serve it using the address printed by the CLI.", lang)}</p>{self.a("docs", t("阅读操作步骤", "Read the steps", lang), lang, "textlink")}</article></div></section></div>'
        if self.args.release_repo:
            release_notes = (
                "https://github.com/"
                + self.args.release_repo
                + "/releases/tag/"
                + quote(self.args.release_tag, safe="")
            )
            content += (
                '<div class="wrap"><p><a href="'
                + release_notes
                + '">'
                + t("查看本次 Release 说明", "Read the Release notes", lang)
                + "</a></p></div>"
            )
        self.page(
            "download",
            t("下载 Lanlet", "Download Lanlet", lang),
            t(
                "查看 Lanlet Android、Linux 和 Windows 的实际发行状态、版本及 SHA-256 校验值。",
                "Check the actual release state, versions and SHA-256 checksums for Lanlet on Android, Linux and Windows.",
                lang,
            ),
            content,
            lang,
        )

    def community_page(self, lang):
        content = self.head(
            "LANLET COMMUNITY",
            t(
                "分享方法，一起把产品做好。",
                "Share methods. Improve the product.",
                lang,
            ),
            t(
                "统一的社区入口：使用问答、想法交流、创作方法、开源贡献与问题反馈。",
                "One community entry point for usage questions, ideas, creation methods, open-source contributions and feedback.",
                lang,
            ),
            lang,
        )
        content += '<div class="wrap">'
        if self.community:
            content += (
                '<div class="actions"><a class="button" href="'
                + self.community
                + '/discussions">GitHub Discussions</a><a class="button light" href="'
                + self.community
                + '/issues">GitHub Issues</a></div><p class="fine">'
                + t(
                    "讨论与反馈在 GitHub 中进行，参与通常需要 GitHub 账号。移动端或客户端 WebView 可从此页面进入。",
                    "Discussions and feedback take place on GitHub; participation usually requires a GitHub account. This page is also the entry point for mobile browsers and client WebViews.",
                    lang,
                )
                + "</p>"
            )
        else:
            content += (
                '<div class="notice">'
                + t(
                    "官方 GitHub Discussions 和 Issues 地址尚未公布。当前可先阅读文档与创作方法，准备具体问题。",
                    "The official GitHub Discussions and Issues addresses are not yet announced. Read the guides and prepare specific questions meanwhile.",
                    lang,
                )
                + "</div>"
            )
        topics = [
            (
                "使用问答",
                "Usage Q&A",
                "说明设备、版本和遇到的步骤，交流已验证的使用经验。",
                "Include your device, version and the step where you got stuck.",
            ),
            (
                "想法与需求",
                "Ideas and needs",
                "描述真实情境和期望结果，不用先设计完整解决方案。",
                "Describe a real situation and the result you need.",
            ),
            (
                "创作方法",
                "Creation methods",
                "交流自包含网页、测试、打包和离线设计的方法；不发布第三方作品目录或下载附件。",
                "Discuss self-contained web apps, testing, packaging and offline design; do not publish third-party listings or downloads.",
            ),
            (
                "贡献与反馈",
                "Contributions and feedback",
                "提供可复现的问题、文档修正或代码贡献。产品缺陷使用 Issues，方法讨论使用 Discussions。",
                "Bring reproducible issues, documentation corrections or code contributions. Use Issues for defects and Discussions for methods.",
            ),
        ]
        content += (
            '<div class="topic-grid">'
            + "".join(
                f'<article class="topic"><h3>{t(z, e, lang)}</h3><p>{t(zd, ed, lang)}</p></article>'
                for z, e, zd, ed in topics
            )
            + '</div><section class="section"><h2>'
            + t("清楚的社区边界", "Clear community boundaries", lang)
            + '</h2><p class="lead">'
            + t(
                "尊重不同经验和语言的参与者。不攻击个人、不冒充官方、不泄露私密信息。社区不接受第三方功能包展示、目录、上传、下载附件、评审或认证；请勿把帖子变成变相软件分发入口。官方软件只通过官方 GitHub Releases 或客户端预装分发。",
                "Respect participants across experience levels and languages. No personal attacks, impersonation or private information. The community does not accept third-party pack showcases, listings, uploads, binary attachments, reviews or certification. Do not turn posts into an indirect software distribution service. Official software is distributed only through official GitHub Releases or client preinstallation.",
                lang,
            )
            + "</p>"
            + self.a(
                "docs/contribute",
                t("阅读贡献指南", "Read the contribution guide", lang),
                lang,
                "button light",
            )
            + "</section></div>"
        )
        self.page(
            "community",
            t("社区", "Community", lang),
            t(
                "Lanlet 官方 GitHub Discussions 与 Issues 统一入口：问答、方法、贡献和反馈。",
                "The unified entry point for Lanlet GitHub Discussions and Issues: questions, methods, contributions and feedback.",
                lang,
            ),
            content,
            lang,
        )

    def docs(self, lang):
        title = t("第一次使用，跟着做就好。", "Your first app, step by step.", lang)
        content = self.head(
            "LANLET DOCS",
            title,
            t(
                "先在自己的设备上跑通，再尝试与身边的人一起使用。",
                "Start on your own device, then try sharing with someone nearby.",
                lang,
            ),
            lang,
        )
        if lang == "zh":
            body = editorial("docs-zh")
        else:
            body = editorial("docs-en")
        content += f'<article class="wrap prose">{body}<hr class="divider"><p><a href="{url("agent", lang)}">{t("创作者与 Agent 指南", "Creator and agent guide", lang)}</a> · <a href="{url("docs/contribute", lang)}">{t("贡献与开源准备", "Contributing and open-source readiness", lang)}</a></p></article>'
        self.page(
            "docs",
            t("使用文档", "Documentation", lang),
            t(
                "Lanlet 的 Android 导入、更新、导出、桌面 Host 与局域网使用步骤。",
                "Lanlet Android import, update and export instructions, desktop hosting and local-network troubleshooting.",
                lang,
            ),
            content,
            lang,
        )

    def agent(self, lang):
        content = self.head(
            "FOR PEOPLE + AGENTS",
            t(
                "给 AI 一个入口，<br>给自己一个作品。",
                "Give your AI a starting point.<br>Get a real app back.",
                lang,
            ),
            t(
                "从自包含网页到可导入功能包。以公开规范、示例与校验结果完成交付。",
                "From a self-contained web app to an importable pack. Deliver against public instructions, examples and validation results.",
                lang,
            ),
            lang,
        )
        body = t(editorial("agent-zh"), editorial("agent-en"), lang)
        self.page(
            "agent",
            t("AI Agent 创作入口", "Create with an AI agent", lang),
            t(
                "让 AI Agent 阅读规范、创造网页应用、打包并验证 Lanlet 功能包。",
                "Give your AI agent a public starting point for building, packaging and validating a Lanlet app.",
                lang,
            ),
            content + f'<article class="wrap prose">{body}</article>',
            lang,
        )

    def supporting_docs(self, lang):
        pages = [
            (
                "contribute",
                t("一起建设开放的 Lanlet。", "Build an open Lanlet together.", lang),
                t(editorial("contribute-zh"), editorial("contribute-en"), lang),
            ),
            (
                "privacy",
                t("你使用的软件，你掌握的数据。", "Your software. Your data.", lang),
                t(editorial("privacy-zh"), editorial("privacy-en"), lang),
            ),
        ]
        for path, title, body in pages:
            content = self.head(
                "LANLET / " + path.upper(),
                title,
                t(
                    "公开状态、来源与边界，清楚地写在这里。",
                    "Public status, provenance and practical boundaries.",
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
        title = t(
            "软件可以像照片一样传递吗？", "Can software travel like a photo?", lang
        )
        description = t(
            "两台 Android 手机，一个游戏文件：导入、离线运行、更新，再交给下一个人。",
            "Two Android phones and one game file: import, play offline, update, then pass it on.",
            lang,
        )
        card = f'<article class="card"><img src="/media/poster.webp" alt="{t("冲洗小猪与贪吃蛇实录画面", "Pig Wash and Snake capture", lang)}" width="1280" height="800"><div class="card-body"><div class="eyebrow">{t("实测手记 · 2026年11月30日", "FIELD NOTES · NOVEMBER 30, 2026", lang)}</div><h2>{title}</h2><p>{description}</p>{self.a("blog/software-as-a-file", t("阅读案例", "Read the story", lang), lang, "button light")}</div></article>'
        card += f'<article class="topic"><div class="eyebrow">{t("官方视频 · 2026年12月1日", "OFFICIAL VIDEO · DECEMBER 1, 2026", lang)}</div><h2>{t("看《冲洗小猪》的官方抖音视频", "Watch the official Pig Wash video on Douyin", lang)}</h2><p>#养猪人发大财 · 16:36 · {t("观看页，不是游戏或下载入口", "Viewing page, not a game or download", lang)}</p><a class="textlink" href="{DOUYIN_VIDEO}">{t("观看官方抖音视频", "Watch the official video on Douyin", lang)}</a></article>'
        creator_title = t(
            "只给 AI 官网地址，它能交付一个离线工具吗？",
            "Could a first-time agent deliver an offline app from the site alone?",
            lang,
        )
        creator_intro = t(
            "从一件勾选过的雨衣，验证程序更新和文件转交。",
            "A checked rain jacket put updates, offline use and file delivery to the test.",
            lang,
        )
        creator_link = self.a(
            "blog/first-agent-test",
            t("阅读创作实验", "Read the creator experiment", lang),
            lang,
            "textlink",
        )
        card += f'<article class="topic"><h2>{creator_title}</h2><p>{creator_intro}</p>{creator_link}</article>'
        self.page(
            "blog",
            t("故事与项目动态", "Stories and project notes", lang),
            description,
            self.head(
                "LANLET STORIES",
                t("让真实的使用说话。", "Let real use tell the story.", lang),
                t(
                    "记录已发生的操作、保留下来的证据，以及还没有解决的问题。",
                    "Record what happened, the evidence it left, and what remains unresolved.",
                    lang,
                ),
                lang,
            )
            + f'<div class="wrap prose">{card}</div>',
            lang,
        )
        article = f'<div class="wrap article-head page-head"><div class="eyebrow">{t("实测手记", "FIELD NOTES", lang)}</div><h1>{title}</h1><p class="lead">{description}</p><p class="article-meta">Lanlet Community · 2026-11-30 · {t("约 5 分钟", "5 min read", lang)}</p></div><article class="wrap prose">'
        article += t(editorial("story-intro-zh"), editorial("story-intro-en"), lang)
        article += self.video(lang)
        article += t(editorial("story-zh"), editorial("story-en"), lang)
        article += f'<div class="actions">{self.a("download", t("下载 Lanlet", "Get Lanlet", lang), lang)}{self.a("packages", t("获取作品", "Get a pack", lang), lang, "button light")}</div></article>'
        self.page("blog/software-as-a-file", title, description, article, lang, True)

        creator = self.head(
            t("创作手记", "CREATOR NOTES", lang), creator_title, creator_intro, lang
        )
        creator += f'<article class="wrap prose">{editorial("creator-notes-" + lang)}</article>'
        self.page(
            "blog/first-agent-test", creator_title, creator_intro, creator, lang, True
        )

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
            self.home(lang)
            self.packages(lang)
            self.pig_wash(lang)
            self.downloads(lang)
            self.community_page(lang)
            self.docs(lang)
            self.agent(lang)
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
