"""Visitor-facing works and downloads, resolved from each artifact's availability."""

from tools.site_text import esc, localized, t, url

PLATFORMS = (("android", "Android"), ("windows", "Windows x64"), ("linux", "Linux x64"))
DOUYIN_VIDEO = "https://www.iesdouyin.com/share/video/7714251799611698363/"

# Frozen handoff evidence: evidence/product-handoff.md; exact APK extraction,
# Windows library acceptance and Linux desktop/packs/preloads.json inspection.
# A new runtime or pack must be reviewed before it inherits this claim.
PREINSTALLED_CLIENTS = {
    "9af05cdb27ba139ccaabeb0ecff67a7a7499aa9554439a7e58667b2c4b96e23f",
    "f0ae5229dc9c234526440194a196f303e1d0332829c74ce14ce0e5d75da61f18",
    "1cd500e127f59c3bf56045b6e27b24da1f2a551b191c66ee9ebc4e391a652b47",
    "5ba61039bf0a0a36afe2c389822bbb55b1da22a797777a066351d70cd0318baf",
    "7d4a77692c9291f15ad7a67c29aba5dd55acfb689801152eefbf4929712be794",
    "7637a9527574f18f8b28db6478b67bb7303a114fa6bb2fdcbf1b2e4f74b67189",
}
PREINSTALLED_PACKS = {
    "52b6260ce9e02f2f4fa2f389a2d441d8dd16e289b91a49965e888b4befe029ba",
    "eec7e49508602c10c94dbf5da30f04adaf03a44cd81829f5efafe692918f5f56",
    "3a68e775e238145a2d118094211c972063c1d90cf5663551a6bf3874b20e9b04",
    "fcde5e334e4aa588b70a17e65a48ca7775c6ae59fbe21f1fbc6863510470c9ae",
    "1a4fbd1fd5a56ff966e9eafd26957ad2a99e461eee14a6b983313b79298e42df",
}


def preinstalled(site, client, pack):
    return bool(
        client
        and site.catalog.get("snapshot") == "2026-12-01-formal-launch-handoff-r2"
        and client.get("sha256") in PREINSTALLED_CLIENTS
        and pack.get("sha256") in PREINSTALLED_PACKS
    )


def link(path, fragment, label, lang, style="textlink"):
    return f'<a class="{style}" href="{url(path, lang)}#{esc(fragment)}">{label}</a>'


def asset_link(site, item, label, lang):
    rehearsal = (
        t("（本地演练）", " (local rehearsal)", lang)
        if site.args.preview_release_base
        else ""
    )
    return f'<a class="button light" href="{esc(item["releaseUrl"])}">{esc(label + rehearsal)}</a>'


def runtime_for(site, pack, platform):
    """Return the available artifact and route kind, or (None, None)."""
    downloads = {item["id"]: item for item in site.catalog["downloads"]}
    client = downloads.get(platform)
    bundle = downloads.get(platform + "-pig")
    cli = downloads.get(platform + "-cli")
    candidates = (
        ((bundle, "pig"), (client, "preinstalled"))
        if pack["id"] == "pig-wash"
        else ((client, "preinstalled"), (bundle, "pig"))
    )
    for item, kind in candidates:
        if item and item.get("releaseUrl") and preinstalled(site, item, pack):
            return item, kind
    if pack.get("releaseUrl"):
        for item, kind in ((client, "client"), (cli, "cli")):
            if item and item.get("releaseUrl"):
                return item, kind
    return None, None


def available_platforms(site, pack):
    return [
        label for platform, label in PLATFORMS if runtime_for(site, pack, platform)[0]
    ]


def work_actions(site, pack, lang):
    """Never infer an available pack from an available client (or vice versa)."""
    rows = []
    missing = []
    for platform, label in PLATFORMS:
        is_cli = False
        runtime, kind = runtime_for(site, pack, platform)
        if kind == "pig":
            action = asset_link(
                site,
                runtime,
                t(f"下载 {label} 小猪版", f"Get Pig Wash for {label}", lang),
                lang,
            )
            note = t(
                "已含游戏；安装后打开。", "Includes the game; install and open.", lang
            )
            if platform == "android":
                note = t(
                    "测试签名。全新安装后自动进入小猪；更新后从作品库打开。",
                    "Test-signed. Fresh installs open Pig Wash; after an update, open it from the library.",
                    lang,
                )
            elif platform == "windows":
                note = t(
                    "未签名。运行 EXE 即打开小猪。",
                    "Unsigned. Run the EXE to open Pig Wash.",
                    lang,
                )
            else:
                note = t(
                    "解压并启动。全新资料库首次进入小猪；之后从作品库打开。",
                    "Extract and launch. A fresh profile opens Pig Wash; later, open it from the library.",
                    lang,
                )
            if pack["id"] != "pig-wash":
                note += (
                    t(
                        " 此版本也已包含本作品；返回作品库，选择",
                        " This edition also includes this work; return to the library and select ",
                        lang,
                    )
                    + localized(pack["name"], lang)
                    + t("。", ".", lang)
                )
        elif kind == "preinstalled":
            action = asset_link(
                site,
                runtime,
                t(
                    f"下载 {label} 客户端（已含作品）",
                    f"Get {label} client (work included)",
                    lang,
                ),
                lang,
            )
            note = t(
                "安装后从作品库打开，无需另下作品包。",
                "Install and open the work from the library; no separate pack needed.",
                lang,
            )
            if platform == "android":
                note += t(
                    " 当前客户端使用测试签名。", " The client is test-signed.", lang
                )
            elif platform == "windows":
                note += t(" 当前文件未签名。", " The file is unsigned.", lang)
        elif kind in {"client", "cli"}:
            is_cli = kind == "cli"
            action = asset_link(
                site,
                runtime,
                t(
                    f"下载 {label}" + (" 命令行工具" if is_cli else " 客户端"),
                    f"Get {label}" + (" CLI" if is_cli else " client"),
                    lang,
                ),
                lang,
            )
            note = (
                t(
                    "下载上方作品包，按命令行步骤导入并运行。",
                    "Get the pack above, then import and run it with the CLI steps.",
                    lang,
                )
                if is_cli
                else t(
                    "下载上方作品包，导入客户端。",
                    "Get the pack above and import it into the client.",
                    lang,
                )
            )
            if platform == "android":
                note += t(
                    " 当前客户端使用测试签名。", " The client is test-signed.", lang
                )
            elif platform == "windows":
                note += t(" 当前文件未签名。", " The file is unsigned.", lang)
        else:
            missing.append(label)
            continue
        help_anchor = "open" if platform == "android" else "desktop"
        guide = link("docs", help_anchor, t("打开步骤", "Opening steps", lang), lang)
        if is_cli:
            guide = link(
                "works/" + pack["id"],
                "run-" + platform,
                t("此作品的运行命令", "Commands for this work", lang),
                lang,
            )
        rows.append(
            f'<div class="work-route">{action}<p class="fine">{note} {guide}</p></div>'
        )
    if not rows:
        unavailable = (
            t(
                "安卓、Windows 和 Linux 目前都没有公开游戏下载。",
                "No public game download is available for Android, Windows or Linux yet.",
                lang,
            )
            if pack["id"] == "pig-wash" and not pack.get("releaseUrl")
            else t(
                "Android、Windows 和 Linux 暂无可直接运行本作品的下载。",
                "No ready-to-run download is available for Android, Windows or Linux yet.",
                lang,
            )
        )
        rows.append('<p class="notice">' + unavailable + "</p>")
    elif missing:
        rows.append(
            '<p class="fine">'
            + t("暂无可直接运行的下载：", "No ready-to-run download for: ", lang)
            + ", ".join(missing)
            + "</p>"
        )
    if pack.get("releaseUrl"):
        pack_action = asset_link(
            site,
            pack,
            t("已有 Lanlet：下载作品包", "Have Lanlet? Get the pack", lang),
            lang,
        )
    else:
        pack_action = (
            '<p class="fine">'
            + t(
                "独立作品包：暂无公开下载。",
                "Standalone pack: no public download yet.",
                lang,
            )
            + "</p>"
        )
    existing = link(
        "docs", "open", t("打开收到的文件", "Open a file you received", lang), lang
    )
    library = t(
        "已安装带预装作品的 Lanlet？先在作品库中查找本作品。",
        "Already have Lanlet with preinstalled works? Look for this work in your library first.",
        lang,
    )
    pack_route = f'<div class="pack-route">{pack_action}<p>{existing}</p><p class="fine">{library}</p></div>'
    ordered = (
        pack_route + "".join(rows)
        if pack.get("releaseUrl")
        else "".join(rows) + pack_route
    )
    return '<div class="work-routes">' + ordered + "</div>"


def pack_details(pack, lang):
    return f"""<details>
<summary>{t("版本、权限与校验值", "Version, permissions & checksum", lang)}</summary>
<p>{esc(localized(pack.get("permissions"), lang))}</p>
<p>{t("作品版本", "Work version", lang)}: {esc(pack["version"])} · ID: {esc(pack.get("packageId", pack["id"]))}</p>
<p>{t("维护者", "Maintainer", lang)}: {esc(localized(pack.get("creator"), lang))} · {t("许可", "License", lang)}: {esc(pack.get("license", ""))}</p>
<p class="hash">SHA-256: {esc(pack["sha256"])}</p>
<p>
<a href="/kit/distribution{".zh" if lang == "zh" else ""}.md">{t("测试环境与交付说明", "Test environments and distribution notes", lang)}</a>
</p>
</details>"""


def packages(site, lang):
    content = site.head(
        "OFFICIAL WORKS",
        t("选一个作品，带到自己的设备。", "Choose a work for your device.", lang),
        t(
            "游戏、传文件、小工具。每个作品都列出现在可用的获取方式。",
            "Games, file sharing and small tools. Each work shows its available download paths.",
            lang,
        ),
        lang,
    )
    content += (
        '<div class="wrap"><p>'
        + link(
            "docs",
            "open",
            t(
                "朋友已经发来文件？查看打开步骤",
                "Got a file from a friend? Open it",
                lang,
            ),
            lang,
        )
        + '</p><div class="grid catalog-grid">'
    )
    packs = sorted(
        site.catalog["packages"],
        key=lambda pack: (
            not bool(available_platforms(site, pack) or pack.get("releaseUrl")),
            pack["id"] != "pig-wash",
        ),
    )
    for pack in packs:
        destination = url("works/" + pack["id"], lang)
        action = (
            asset_link(site, pack, t("下载作品包", "Get the pack", lang), lang)
            if pack.get("releaseUrl")
            else '<p class="fine">'
            + t(
                "独立作品包尚无公开下载。",
                "Standalone pack not publicly available yet.",
                lang,
            )
            + "</p>"
        )
        detail_label = (
            t("选择设备并打开", "Choose a device and open", lang)
            if pack.get("releaseUrl")
            else t("获取方式", "Ways to get it", lang)
        )
        content += f'''<article class="card" data-package id="{esc(pack["id"])}">
<img src="{esc(pack["image"])}" alt="{esc(localized(pack["name"], lang))}" loading="lazy" width="640" height="400">
<div class="card-body">
<h2>
<a href="{destination}">{esc(localized(pack["name"], lang))}</a>
</h2>
<p>{esc(localized(pack["description"], lang))}</p>
{action}<p>
<a class="textlink" href="{destination}">{detail_label}</a>
</p>
</div>
</article>'''
        if pack["id"] != "pig-wash":
            work_page(site, pack, lang)
    content += (
        '</div><section class="section"><h2>'
        + t("想做自己的作品？", "Want to make your own?", lang)
        + "</h2>"
        + site.a(
            "agent",
            t("从一个示例开始", "Start with an example", lang),
            lang,
            "button light",
        )
        + "</section></div>"
    )
    site.page(
        "packages",
        t("官方作品", "Official works", lang),
        t(
            "选择官方作品，获取可用客户端和作品包，或打开已有文件。",
            "Choose an official work, get an available client and pack, or open a file you already have.",
            lang,
        ),
        content,
        lang,
    )


def cli_steps(site, pack, lang):
    content = ""
    if not pack.get("releaseUrl"):
        return content
    for item in site.catalog["downloads"]:
        if item["id"] not in {"linux-cli", "windows-cli"} or not item.get("releaseUrl"):
            continue
        windows = item["id"] == "windows-cli"
        executable = ".\\lanlet-windows-x64.exe" if windows else "./lanlet-linux-x64"
        commands = [] if windows else ["chmod +x ./lanlet-linux-x64"]
        commands += [
            f"{executable} check {pack['assetName']}",
            f"{executable} --data ./lanlet-library install {pack['assetName']}",
            f"{executable} --data ./lanlet-library serve --port 0",
        ]
        if pack["id"] in {"gomoku", "live-im", "file-album"}:
            commands[-1] += " --share " + pack["packageId"]
        content += f'<section id="run-{"windows" if windows else "linux"}"><h3>{"Windows PowerShell" if windows else "Linux"}</h3><p>{t("把命令行工具与上方作品包保存到同一文件夹，在该文件夹打开终端：", "Save the CLI and the pack above in the same folder, then open a terminal there:", lang)}</p><pre><code>{esc(chr(10).join(commands))}</code></pre><p>{t("保持终端运行，打开它打印的地址，从作品库选择", "Keep the terminal running, open the address it prints, and select", lang)} <strong>{esc(localized(pack["name"], lang))}</strong> · ID <code>{esc(pack["packageId"])}</code>.</p></section>'
    return (
        '<details class="section"><summary>'
        + t("用命令行运行此作品", "Run this work with the CLI", lang)
        + "</summary>"
        + content
        + "</details>"
        if content
        else ""
    )


def work_page(site, pack, lang):
    name = localized(pack["name"], lang)
    content = site.head(
        "OFFICIAL WORK · " + esc(pack["version"]),
        esc(name),
        esc(localized(pack["description"], lang)),
        lang,
    )
    content += (
        '<div class="wrap"><div class="work-hero"><div>'
        + work_actions(site, pack, lang)
        + pack_details(pack, lang)
        + "</div>"
        + f'<img class="work-cover" src="{esc(pack["image"])}" alt="{esc(name)}" width="640" height="400"></div>'
        + cli_steps(site, pack, lang)
    )
    if pack["id"] in {"gomoku", "live-im", "file-album"}:
        content += (
            "<p>"
            + t(
                "与同一网络的朋友使用时，开启分享并发送 Lanlet 显示的实际地址；不要发送 localhost 地址。",
                "To use it with someone on the same network, enable sharing and send the actual address Lanlet shows; do not send a localhost address.",
                lang,
            )
            + "</p>"
        )
    content += (
        "<p>"
        + site.a("packages", t("查看其他作品", "More works", lang), lang, "textlink")
        + "</p></div>"
    )
    site.page(
        "works/" + pack["id"], name, localized(pack["description"], lang), content, lang
    )


def pig_wash(site, lang):
    pig = next(pack for pack in site.catalog["packages"] if pack["id"] == "pig-wash")
    content = f'''<div class="wrap work-hero">
<div>
<div class="eyebrow">{t("官方作品", "OFFICIAL WORK", lang)} · {esc(pig["version"])}</div>
<h1>{t("冲洗小猪", "Pig Wash ASMR", lang)}</h1>
<p class="lead">{t("拖动水枪，把泥巴慢慢洗掉。戴上耳机，听水流和小猪的声音。", "Drag the spray and wash the mud away. Put on headphones and listen to the water and the pig.", lang)}</p>
<h2>{t("在你的设备上玩", "Play on your device", lang)}</h2>{work_actions(site, pig, lang)}{pack_details(pig, lang)}</div>
<img class="work-cover" src="/media/pig-wash-1.0.2-rest.jpg" alt="{t("《冲洗小猪》真实游戏画面", "Actual Pig Wash gameplay", lang)}" width="720" height="1280">
</div>
<section class="wrap section">
<h2>{t("先看看玩法", "See the gameplay", lang)}</h2>
<p>{t("以下是玩法录像，不是在线游戏。Windows Chrome 实际操作，未经剪辑、加速或状态注入。", "This is a gameplay recording, not an online game. Actual play in Windows Chrome, without cuts, acceleration or state injection.", lang)}</p>
<div class="work-film">
<video controls playsinline preload="none" poster="/media/pig-wash-1.0.2-rinse.jpg" aria-label="{t("冲洗小猪 1.0.2 真实玩法", "Pig Wash 1.0.2 actual gameplay", lang)}">
<source src="/media/pig-wash-1.0.2-gameplay.mp4" type="video/mp4">
</video>
<div>
<a href="{DOUYIN_VIDEO}">{t("观看 AI 与人同台的短片（抖音）", "Watch the AI-and-human film on Douyin", lang)}</a>
<p class="fine">{t("AI 与人共同演出的创作短片；上方另附真实游戏操作录像。", "A creative film featuring AI and a human; the separate recording above shows actual gameplay.", lang)}</p>
</div>
</div>
<details>
<summary>{t("更多画面与分享说明", "More screens and sharing", lang)}</summary>
<div class="work-gallery">'''
    for frame, zh, en in (
        ("mud", "冲洗开始前", "Before washing"),
        ("rinse", "拖动水枪冲掉泥巴", "Drag the spray to rinse away mud"),
        ("rest", "小猪在围栏中休息", "The pig resting in its pen"),
    ):
        content += f'<figure><img src="/media/pig-wash-1.0.2-{frame}.jpg" alt="{t(zh, en, lang)}" loading="lazy" width="720" height="1280"><figcaption>{t(zh, en, lang)}</figcaption></figure>'
    content += (
        "</div><p>"
        + t(
            "导出后可以把完整作品文件交给朋友；你的浏览器进度不会随文件转移，朋友从自己的进度开始。",
            "Export the complete work and pass the file to a friend. Your browser progress stays with you; your friend starts with their own progress.",
            lang,
        )
        + "</p></details>"
        + cli_steps(site, pig, lang)
        + "</section>"
    )
    site.page(
        "works/pig-wash",
        t("冲洗小猪", "Pig Wash ASMR", lang),
        t(
            "获取冲洗小猪，打开已有文件，或查看真实玩法。",
            "Get Pig Wash, open a file you already have, or watch actual gameplay.",
            lang,
        ),
        content,
        lang,
    )


def download_item(site, item, lang):
    signing = (
        t("当前文件：测试签名", "Current file: test-signed", lang)
        if item.get("platform") == "Android"
        else t("当前文件：未签名", "Current file: unsigned", lang)
        if "Windows" in item.get("platform", "")
        else ""
    )
    action = site.download_control(item, lang)
    if not item.get("releaseUrl"):
        action = (
            '<p class="fine">'
            + t("暂无公开下载。", "No public download yet.", lang)
            + "</p>"
        )
    variant = ""
    if item["id"].endswith("-pig"):
        variant = t(
            "已含冲洗小猪。Android 全新安装、Linux 全新资料库首次启动进入小猪；Windows 每次显式启动进入小猪。",
            "Includes Pig Wash. Android fresh installs and Linux fresh profiles open the game on first use; Windows opens it on every explicit launch.",
            lang,
        )
    elif item["id"] in {"android", "windows", "linux"}:
        variant = t(
            "进入作品库，可导入已有的作品文件。",
            "Opens your library; import a work file you already have.",
            lang,
        )
    return f'<article class="download-box"><h3>{esc(localized(item["name"], lang))}</h3><p>{esc(item["version"])} · {item["bytes"] / 1048576:.1f} MiB</p><p>{variant}</p><p class="fine">{signing}</p>{action}<details><summary>{t("文件与 SHA-256", "File & SHA-256", lang)}</summary><p>{esc(item["assetName"])}</p><p class="hash">{esc(item["sha256"])}</p></details></article>'


def downloads(site, lang):
    content = site.head(
        "GET LANLET",
        t("选择你的设备。", "Choose your device.", lang),
        t(
            "这里列出当前能取得的客户端与命令行工具；已有文件可直接查看打开步骤。",
            "Find available clients and command-line tools, or go straight to opening a file you already have.",
            lang,
        ),
        lang,
    )
    content += (
        '<div class="wrap"><nav class="actions" aria-label="'
        + t("选择平台", "Choose a platform", lang)
        + '">'
        + "".join(
            link("download", platform, label, lang, "button light")
            for platform, label in PLATFORMS
        )
        + "</nav><p>"
        + link(
            "docs",
            "open",
            t(
                "已下载或朋友发来文件？查看打开步骤",
                "Downloaded or received a file? See how to open it",
                lang,
            ),
            lang,
        )
        + '</p><p class="fine">'
        + t(
            "macOS / iOS 暂无客户端。没有按钮的文件暂无公开下载。",
            "No macOS or iOS client is available yet. Entries without a button have no public download.",
            lang,
        )
        + "</p>"
    )
    for platform, label in PLATFORMS:
        items = [
            item
            for item in site.catalog["downloads"]
            if item["id"] in {platform, platform + "-pig", platform + "-cli"}
        ]
        available = [item for item in items if item.get("releaseUrl")]
        pending = [item for item in items if not item.get("releaseUrl")]
        content += f'<section class="section" id="{platform}"><h2>{label}</h2>'
        if available:
            content += (
                '<div class="download-grid">'
                + "".join(download_item(site, item, lang) for item in available)
                + "</div>"
            )
            if any(item["id"].endswith("-cli") for item in available):
                content += (
                    "<p>"
                    + t(
                        "命令行工具需要另取作品包。选择一个作品，页面会给出对应的下载和运行命令。",
                        "The CLI needs a separate pack. Choose a work for its downloads and exact run commands.",
                        lang,
                    )
                    + " "
                    + site.a(
                        "packages",
                        t("选择作品", "Choose a work", lang),
                        lang,
                        "textlink",
                    )
                    + "</p>"
                )
        if pending:
            names = ", ".join(localized(item["name"], lang) for item in pending)
            content += (
                '<p class="fine">'
                + t("暂无公开下载：", "Not publicly available yet: ", lang)
                + esc(names)
                + "</p>"
            )
            content += (
                "<details><summary>"
                + t(
                    "查看待发布文件的版本与校验值",
                    "Versions and checksums of pending files",
                    lang,
                )
                + '</summary><div class="download-grid">'
                + "".join(download_item(site, item, lang) for item in pending)
                + "</div></details>"
            )
        content += (
            "<p>"
            + link(
                "docs",
                "open" if platform == "android" else "desktop",
                t("安装和打开步骤", "Installation and opening steps", lang),
                lang,
            )
            + "</p></section>"
        )
    content += (
        '<section class="section" id="creator-tools"><h2>'
        + t("创作素材", "Creator resources", lang)
        + "</h2><p>"
        + site.a(
            "agent", t("制作第一个作品", "Make your first work", lang), lang, "textlink"
        )
        + "</p><details><summary>"
        + t("Agent Skill 与源代码示例", "Agent Skill and source examples", lang)
        + '</summary><div class="download-grid">'
    )
    content += "".join(
        download_item(site, item, lang)
        for item in site.catalog["downloads"]
        if item["id"]
        not in {
            platform + suffix
            for platform, _ in PLATFORMS
            for suffix in ("", "-pig", "-cli")
        }
    )
    content += "</div></details></section>" + evidence(lang) + "</div>"
    site.page(
        "download",
        t("下载 Lanlet", "Download Lanlet", lang),
        t(
            "按设备获取 Lanlet 客户端，核对签名和校验值，查看安装步骤。",
            "Get a Lanlet client for your device, check signing and checksums, and find installation steps.",
            lang,
        ),
        content,
        lang,
    )


def evidence(lang):
    """Keep exact evidence accessible without putting galleries before downloads."""
    shots = (
        (
            "lanlet-android-0.4.5-library.png",
            "Android 0.4.5+15 · API 35 模拟器 / WSL2 · 2026-12-01",
            "Android 0.4.5+15 · API 35 emulator / WSL2 · 2026-12-01",
        ),
        (
            "lanlet-windows-0.4.7-library.png",
            "Windows 0.4.7 · Windows 11 26H2（build 26300.9974）· Chrome 158.0.8127.38 一次性无头档案 · 网络共享已关闭",
            "Windows 0.4.7 · Windows 11 26H2 (build 26300.9974) · Chrome 158.0.8127.38 one-time headless profile · network sharing off",
        ),
        (
            "lanlet-linux-0.4.3-home.png",
            "Linux / WSL2 · 0.4.2 四页布局 / 0.4.3 细节调整",
            "Linux / WSL2 · 0.4.2 four-page layout / 0.4.3 refinement",
        ),
        (
            "lanlet-android-0.4.5-pig-wash.png",
            "Android 0.4.5+15 · Pig Wash 1.0.2 · Redmi K50 · 保留的 9 级进度",
            "Android 0.4.5+15 · Pig Wash 1.0.2 · Redmi K50 · retained level-9 session",
        ),
        (
            "lanlet-windows-0.4.5-pig-wash.png",
            "Windows 0.4.5 · Pig Wash · 原生 Windows + Chrome 首次启动",
            "Windows 0.4.5 · Pig Wash · native Windows + Chrome first launch",
        ),
        (
            "lanlet-linux-0.4.7-settings.png",
            "Linux 0.4.7 · Chromium · 隔离的用户 systemd，已开启登录启动",
            "Linux 0.4.7 · Chromium · isolated user systemd with login startup enabled",
        ),
    )
    content = (
        '<section class="section"><details><summary>'
        + t(
            "查看实际产品画面与测试环境",
            "View actual product screens and test environments",
            lang,
        )
        + "</summary><p>"
        + t(
            "截图版本单独标注；当前下载文件的版本和 SHA-256 以上方为准。",
            "Each screenshot identifies its version; the current download versions and SHA-256 values are listed above.",
            lang,
        )
        + '</p><div class="platform-gallery">'
    )
    content += "".join(
        f'<figure><img src="/media/{name}" alt="{esc(t(zh, en, lang))}" loading="lazy"><figcaption>{t(zh, en, lang)}</figcaption></figure>'
        for name, zh, en in shots
    )
    return (
        content
        + '</div><p><a href="/kit/distribution'
        + (".zh" if lang == "zh" else "")
        + '.md">'
        + t(
            "阅读完整交付组合、签名与平台边界",
            "Read distribution composition, signing and platform limits",
            lang,
        )
        + "</a></p></details></section>"
    )
