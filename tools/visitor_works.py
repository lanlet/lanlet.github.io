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


def asset_link(site, item, label, lang, style="button"):
    rehearsal = (
        t("（本地演练）", " (local rehearsal)", lang)
        if site.args.preview_release_base
        else ""
    )
    return f'<a class="{style}" href="{esc(item["releaseUrl"])}">{esc(label + rehearsal)}</a>'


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


DESCRIPTIONS = {
    "pig-wash": (
        "把一只泥巴小猪洗得干干净净。",
        "Wash a muddy little pig, one patch at a time.",
    ),
    "gomoku": (
        "和身边的朋友来一局。",
        "Sit down with a friend and line up five in a row.",
    ),
    "file-album": (
        "手机和电脑之间，随手传个文件。",
        "Send a file from your phone to your computer.",
    ),
    "live-im": (
        "在同一个热点里聊天，无需连接互联网。",
        "Chat on a shared hotspot, even without Internet access.",
    ),
    "snake-solo": (
        "没有互联网，也能自己玩一局。",
        "Pick up a quick game of Snake, even offline.",
    ),
}

PLAY_TIPS = {
    "pig-wash": (
        "按住水枪，慢慢扫过小猪身上的泥巴。戴上耳机，还能听见水声。",
        "Hold the sprayer and follow each muddy patch. Put on headphones to hear the water.",
    ),
    "gomoku": (
        "在同一个 Wi-Fi 或热点上邀请朋友，轮流落子，先把五颗棋子连成一线的人获胜。",
        "Invite a friend on the same Wi-Fi or hotspot. Take turns placing stones and be the first to line up five.",
    ),
    "file-album": (
        "在一台设备上打开传送站，邀请同一网络中的另一台设备加入。选好文件，就能在对方的页面里取走。",
        "Open Transfer station on one device, then invite another on the same network. Choose a file on one and pick it up on the other.",
    ),
    "live-im": (
        "在同一个 Wi-Fi 或热点上开一个聊天室。朋友用浏览器打开邀请地址，就能加入对话。",
        "Start a room on your Wi-Fi or hotspot. A friend can join the conversation by opening the invitation in a browser.",
    ),
    "snake-solo": (
        "在手机上滑动，或在电脑上用方向键转弯，收集光点。",
        "Swipe on a phone or steer with the arrow keys on a computer to collect the glowing dots.",
    ),
}


def work_description(pack, lang):
    copy = DESCRIPTIONS.get(pack["id"])
    return t(*copy, lang) if copy else localized(pack["description"], lang)


def work_art(pack, lang, eager=False):
    name = esc(localized(pack["name"], lang))
    key = pack["id"]
    loading = 'fetchpriority="high"' if eager else 'loading="lazy"'
    if key == "pig-wash":
        frames = (
            ("mud", "小猪身上沾满泥巴", "The pig covered in mud"),
            (
                "rinse",
                "水枪冲开小猪背上的泥巴",
                "The water jet washing mud off the pig",
            ),
        )
        images = "".join(
            f'<img src="/media/pig-wash-1.0.2-{frame}.jpg" alt="{t(zh, en, lang)}" width="720" height="1280" {loading}>'
            for frame, zh, en in frames
        )
    else:
        images = f'<img src="{esc(pack["image"])}" alt="{t(name + "界面", name + " screenshot", lang)}" width="1000" height="800" {loading}>'
    return f'<div class="work-art art-{esc(key)}">{images}</div>'


def work_actions(site, pack, lang):
    routes = []
    missing = []
    name = esc(localized(pack["name"], lang))
    for platform, label in PLATFORMS:
        runtime, kind = runtime_for(site, pack, platform)
        if not runtime:
            missing.append(label)
            continue
        if kind == "pig":
            action = t(f"下载 {label} 小猪版", f"Get Pig Wash for {label}", lang)
            note = {
                "android": t(
                    "测试签名。全新安装后打开小猪游戏。",
                    "Test-signed. A fresh install opens Pig Wash.",
                    lang,
                ),
                "windows": t(
                    "未签名。运行 EXE 打开小猪游戏。",
                    "Unsigned. Run the EXE to open Pig Wash.",
                    lang,
                ),
                "linux": t(
                    "解压并启动。首次使用时打开小猪游戏。",
                    "Extract and launch. A fresh profile opens Pig Wash.",
                    lang,
                ),
            }[platform]
            if pack["id"] != "pig-wash":
                note += t(
                    f" 返回作品库即可打开{name}。",
                    f" To open {name}, return to the library and select it.",
                    lang,
                )
        elif kind == "preinstalled":
            action = t(
                f"下载 {label} 版（内含作品）",
                f"Get {label} client (work included)",
                lang,
            )
            note = t(
                "在作品库里打开，无需另下作品包。",
                "Open it in the library; no separate pack needed.",
                lang,
            )
        else:
            action = (
                t(f"下载 {label} 命令行工具", f"Get {label} CLI", lang)
                if kind == "cli"
                else t(f"下载 {label} 客户端", f"Get the {label} app", lang)
            )
            note = (
                t(
                    "与作品包保存在同一文件夹。",
                    "Save it in the same folder as the pack.",
                    lang,
                )
                if kind == "cli"
                else t(
                    "安装后导入作品包。", "Install Lanlet, then import the pack.", lang
                )
            )
        if kind != "pig":
            if platform == "windows":
                note += t(" 此文件未签名。", " This file is unsigned.", lang)
            elif platform == "android":
                note += t(" 当前为测试签名。", " This build is test-signed.", lang)
        guide = (
            link(
                "works/" + pack["id"],
                "run-" + platform,
                t("运行命令", "Run commands", lang),
                lang,
            )
            if kind == "cli"
            else link(
                "docs",
                "open" if platform == "android" else "desktop",
                t("打开步骤", "How to open", lang),
                lang,
            )
        )
        routes.append(
            f"<li>{asset_link(site, runtime, action, lang, 'work-file-link')}<p>{note} {guide}</p></li>"
        )

    has_pack = bool(pack.get("releaseUrl"))
    has_routes = bool(routes)
    owner_help = link(
        "docs", "open", t("打开朋友发来的文件", "Open a file from a friend", lang), lang
    )
    if has_pack:
        primary = asset_link(site, pack, t("下载作品包", "Download pack", lang), lang)
        offer = f'<div class="work-cta">{primary}<span>{t("用 Lanlet 打开", "Opens in Lanlet", lang)}</span></div>'
    elif not has_routes:
        state = (
            t("游戏暂未开放下载。", "No public game download yet.", lang)
            if pack["id"] == "pig-wash"
            else t("作品暂未开放下载。", "No ready-to-run download yet.", lang)
        )
        offer = f'<p class="work-state">{state}</p>'
        if pack["id"] == "pig-wash":
            offer += f'<div class="work-cta"><a class="button secondary" href="#gameplay">{t("看玩法录像", "Watch gameplay", lang)}</a></div>'
    else:
        offer = ""

    if routes:
        summary = t("选择设备下载 Lanlet", "Choose a Lanlet download", lang)
        if missing:
            routes.append(
                '<li class="work-small">'
                + t("暂未开放下载", "Not yet available", lang)
                + " · "
                + " / ".join(missing)
                + "</li>"
            )
        if not has_pack:
            routes.append(
                '<li class="work-small">'
                + t(
                    "独立作品包暂未开放下载。",
                    "Standalone pack: no public download yet.",
                    lang,
                )
                + "</li>"
            )
        offer += f'<details class="work-devices" {"" if has_pack else "open"}><summary>{summary}</summary><ul>{"".join(routes)}</ul></details>'
    elif has_pack:
        offer += (
            '<p class="work-small">'
            + t(
                "需要已安装的 Lanlet。当前没有可公开下载的配套客户端。",
                "Requires an existing Lanlet installation. No ready-to-run download is available yet.",
                lang,
            )
            + "</p>"
        )

    return f'<div class="work-offer">{offer}<p class="work-help-link">{owner_help}</p></div>'


def pack_details(pack, lang):
    return f"""<details class="work-spec"><summary>{t("版本与文件信息", "Version and file details", lang)}</summary>
<p>{esc(localized(pack.get("permissions"), lang))}</p>
<p>{t("版本", "Version", lang)} {esc(pack["version"])} · ID <code>{esc(pack["packageId"])}</code></p>
<p>{t("许可", "License", lang)} · {esc(localized(pack.get("license"), lang))}</p>
<p>SHA-256 <code class="work-digest">{esc(pack["sha256"])}</code></p>
<p><a href="/kit/distribution{".zh" if lang == "zh" else ""}.md">{t("兼容性说明", "Compatibility notes", lang)}</a></p></details>"""


def packages(site, lang):
    heading = t("官方作品", "Official works", lang)
    subtitle = t(
        "和朋友下一局棋、在同一个热点上开个聊天室，或留个游戏自己玩。选一个作品，看看怎么玩、怎样获取。",
        "Play a round of Gomoku, start a chat on a shared hotspot or keep a game for yourself. Choose an app to see how to use it and where to get it.",
        lang,
    )
    cards = []
    packs = {pack["id"]: pack for pack in site.catalog["packages"]}
    for index, key in enumerate(dict.fromkeys((*DESCRIPTIONS, *packs))):
        if key not in packs:
            continue
        pack = packs[key]
        dest = url("works/" + key, lang)
        title = esc(localized(pack["name"], lang))
        if pack.get("releaseUrl"):
            links = asset_link(
                site,
                pack,
                t("下载作品包", "Download pack", lang),
                lang,
                "work-file-link",
            )
        elif available_platforms(site, pack):
            links = f'<a class="work-file-link" href="{dest}">{t("下载内含作品的 Lanlet", "Get Lanlet with this work", lang)}</a>'
        else:
            links = f'<span class="work-small">{t("暂未开放下载", "Download not available yet", lang)}</span>'
        cards.append(f'''<article class="work-tile" data-package id="{esc(key)}">
            <a class="art-link" href="{dest}" aria-label="{title}">{work_art(pack, lang, index < 2)}</a>
            <h2><a href="{dest}">{title}</a></h2><p>{esc(work_description(pack, lang))}</p>
            <div class="tile-links"><a href="{dest}">{t("作品详情", "Details", lang)} <span aria-hidden="true">→</span></a>{links}</div>
        </article>''')
        if key != "pig-wash":
            work_page(site, pack, lang)
    content = f"""<div class="wrap work-catalog">
        <div class="works-intro"><h1>{heading}</h1><p>{subtitle}</p></div>
        <div class="work-collection">{"".join(cards)}</div></div>"""
    site.page("packages", heading, subtitle, content, lang)


def cli_steps(site, pack, lang):
    content = ""
    if not pack.get("releaseUrl"):
        return content
    for item in site.catalog["downloads"]:
        if item["id"] not in {"linux-cli", "windows-cli"} or not item.get("releaseUrl"):
            continue
        windows = item["id"] == "windows-cli"
        executable = (".\\" if windows else "./") + item["assetName"]
        commands = [] if windows else [f"chmod +x {executable}"]
        commands += [
            f"{executable} check {pack['assetName']}",
            f"{executable} --data ./lanlet-library install {pack['assetName']}",
            f"{executable} --data ./lanlet-library serve --port 0",
        ]
        sharing = ""
        if pack["id"] in {"gomoku", "live-im", "file-album"}:
            commands[-1] += " --share " + pack["packageId"]
            sharing = t(
                "最后一行开启共享，能连接的人可以下载原包并访问共享文件。请用可信网络，朋友打开终端中 LAN 行的地址。只在本机用时，删去 --share 及后面的作品 ID。",
                "The last line shares the pack, its download and shared files. On a trusted network, friends can open the LAN address. For local use, omit --share and the app ID after it.",
                lang,
            )
        platform = "windows" if windows else "linux"
        setup = link("download", platform, t("工具下载与校验", "Download and verify the CLI", lang), lang)
        content += (
            f'<section id="run-{platform}"><h3>{"Windows PowerShell" if windows else "Linux"}</h3>'
            f'<p>{setup} · {t("把工具和作品包放在同一文件夹，在这里打开终端。", "Open a terminal in the folder with both the CLI and the pack.", lang)}</p>'
            + (f"<p>{sharing}</p>" if sharing else "")
            + f'<pre><code>{esc(chr(10).join(commands))}</code></pre>'
            f'<p>{t("保持终端运行，在浏览器打开本机地址，选择", "Keep the terminal open, visit the local address in your browser and choose", lang)} '
            f'<strong>{esc(localized(pack["name"], lang))}</strong> · ID <code>{esc(pack["packageId"])}</code>. '
            f'{t("用完按 Ctrl+C 停止。", "Press Ctrl+C to stop.", lang)}</p></section>'
        )
    return (
        '<details class="work-spec"><summary>'
        + t("用命令行运行此作品", "Run this work with the CLI", lang)
        + "</summary>"
        + content
        + "</details>"
        if content
        else ""
    )


def work_page(site, pack, lang):
    key = pack["id"]
    name = esc(localized(pack["name"], lang))
    description = work_description(pack, lang)
    previous = url("packages", lang)
    content = f'''<div class="wrap product-detail">
        <a class="work-back" href="{previous}">← {t("所有作品", "All works", lang)}</a>
        <div class="detail-lead"><div class="detail-copy">
            <h1>{name}</h1><p class="detail-summary">{esc(description)}</p>
            {work_actions(site, pack, lang)}
        </div>{work_art(pack, lang, eager=True)}</div>'''
    if key == "pig-wash":
        tip = t(*PLAY_TIPS[key], lang)
        content += f'''<section class="pig-film" id="gameplay">
            <div><h2>{t("听，水枪打开了。", "Turn on the water.", lang)}</h2><p>{tip}</p>
            <a href="{DOUYIN_VIDEO}">{t("看人和 AI 的洗猪比赛（抖音）", "Watch the AI-and-human film on Douyin", lang)} →</a></div>
            <video controls playsinline preload="none" poster="/media/pig-wash-1.0.2-rest.jpg" aria-label="{t("冲洗小猪实录", "Pig Wash gameplay", lang)}">
            <source src="/media/pig-wash-1.0.2-gameplay.mp4" type="video/mp4"></video>
        </section><details class="work-spec"><summary>{t("更多游戏画面", "More gameplay screens", lang)}</summary>
        <div class="pig-frames">'''
        for frame, zh, en in (
            ("mud", "冲洗之前", "Before the wash"),
            ("rinse", "冲掉泥巴", "Rinsing off the mud"),
            ("rest", "歇一会儿", "Taking a break"),
        ):
            content += f'<figure><img src="/media/pig-wash-1.0.2-{frame}.jpg" width="720" height="1280" alt="{t(zh, en, lang)}" loading="lazy"><figcaption>{t(zh, en, lang)}</figcaption></figure>'
        content += "</div></details>"
    else:
        tip = PLAY_TIPS.get(key)
        if tip:
            content += f'<section class="detail-instructions"><h2>{t("怎么玩", "How to play", lang) if key in ("snake-solo", "gomoku") else t("怎么用", "How to use it", lang)}</h2><p>{t(*tip, lang)}</p></section>'
    content += cli_steps(site, pack, lang) + pack_details(pack, lang) + "</div>"
    site.page("works/" + key, name, description, content, lang)


def pig_wash(site, lang):
    pig = next(pack for pack in site.catalog["packages"] if pack["id"] == "pig-wash")
    work_page(site, pig, lang)


def cli_setup(item, lang, digest):
    windows = item["id"] == "windows-cli"
    name = item["assetName"]
    terminal = "PowerShell" if windows else t("终端", "a terminal", lang)
    checksum = f"Get-FileHash .\\{name} -Algorithm SHA256" if windows else f"sha256sum ./{name}"
    start = f".\\{name} version" if windows else f"chmod +x ./{name}\n./{name} version"
    return (
        f'<details class="cli-setup"><summary>{t("校验与首次运行", "Verify and run the CLI", lang)}</summary>'
        f'<p>{t(f"无需安装。打开下载文件夹，在这里启动 {terminal}，先运行", f"No installer needed. Open {terminal} in your download folder and run", lang)}</p>'
        f'<pre><code>{esc(checksum)}</code></pre>'
        f'{digest}<p>{t("逐位比对上面的校验值。确认一致后再运行", "Compare the result with the checksum above. Only if it matches, run", lang)}</p>'
        f'<pre><code>{esc(start)}</code></pre>'
        f'<p>{t("看到版本号", "Look for version", lang)} {esc(item["version"])} · '
        f'{link("docs", "desktop", t("导入并打开作品", "Import and open an app", lang), lang)}</p>'
    )


def download_item(site, item, lang, published=True):
    platform = item.get("platform", "")
    name = localized(item["name"], lang)
    if item["id"].endswith("-cli"):
        name = t("命令行工具", "Command-line tool", lang)
    signing = (
        t("测试签名", "Test-signed", lang)
        if platform == "Android"
        else t("未签名", "Unsigned", lang)
        if "Windows" in platform
        else ""
    )
    size = item["bytes"] / 1048576
    size_label = f"{size:.1f} MiB" if size >= 1 else f"{item['bytes'] / 1024:.1f} KiB"
    extension = item["assetName"].rsplit(".", 1)[-1].upper()
    label = t("下载", "Download", lang)
    if item["id"].endswith("-cli"):
        label = t("下载命令行工具", "Download CLI", lang)
    elif extension in {"APK", "EXE"}:
        label += " " + extension
    action = asset_link(site, item, label, lang) if published else ""
    digest = f'<p>SHA-256 <code class="work-digest">{esc(item["sha256"])}</code></p>'
    if published and item["id"].endswith("-cli"):
        details = cli_setup(item, lang, digest)
    else:
        details = (
            f'<details><summary>{t("文件与校验值", "File and checksum", lang)}</summary>'
            f'<p><code>{esc(item["assetName"])}</code></p>{digest}'
        )
    facts = " · ".join(filter(None, (esc(item["version"]), size_label, signing)))
    notes = ""
    if item.get("releasePage"):
        notes = f'<p><a href="{esc(item["releasePage"])}">{t("版本说明", "Release notes", lang)}</a></p>'
    return f"""<article class="platform-file">
        <h3>{esc(name)}</h3><p class="file-meta">{facts}</p>{action}
        {details}{notes}</details>
    </article>"""


def pack_downloads(site, lang):
    rows = []
    for pack in site.catalog["packages"]:
        if not pack.get("releaseUrl"):
            continue
        title = esc(localized(pack["name"], lang))
        guide = url("works/" + pack["id"], lang)
        rows.append(
            f'<li><a href="{guide}">{title}</a> <small>{esc(pack["version"])}</small>'
            f'{asset_link(site, pack, t("下载", "Download", lang) + " " + pack["assetName"], lang, "work-file-link")}</li>'
        )
    if not rows:
        return ""
    return (
        f'<section id="packs"><h2>{t("官方作品包", "Official app packs", lang)}</h2>'
        f'<p>{t("先下载对应系统的 Lanlet，再选作品包。保留原文件，无需解压。点作品名查看运行命令、许可和校验值。", "Get Lanlet for your system, then choose a pack. Leave it zipped. Open the app name for commands, licensing and checksums.", lang)}</p>'
        f'<ul>{"".join(rows)}</ul></section>'
    )


def downloads(site, lang):
    title = t("下载 Lanlet", "Download Lanlet", lang)
    description = t(
        "按设备查看正式下载、校验值和运行步骤。已有作品文件也可以直接导入 Lanlet。",
        "Find the available downloads, checksums and setup steps for your device, or open a pack you already have.",
        lang,
    )
    sections = []
    choices = []
    items = site.catalog["downloads"]
    for platform, label in (
        ("windows", "Windows"),
        ("linux", "Linux"),
        ("android", "Android"),
    ):
        variants = [
            item
            for item in items
            if item["id"] in {platform, platform + "-cli", platform + "-pig"}
        ]
        public = [item for item in variants if item.get("releaseUrl")]
        pending = [item for item in variants if not item.get("releaseUrl")]
        choices.append(link("download", platform, label, lang, "platform-jump"))
        title_line = (
            f"<h2>{label}{' <small>x64</small>' if platform != 'android' else ''}</h2>"
        )
        files = "".join(download_item(site, item, lang) for item in public)
        if public and all(item["id"].endswith("-cli") for item in public):
            status = t(
                "可使用命令行工具运行作品，图形客户端暂未开放下载。",
                "Run works from the command line. The desktop app is not available yet.",
                lang,
            )
        elif public:
            status = t(
                "下载后按系统提示打开。", "Download a file below to get started.", lang
            )
        else:
            status = t(
                "客户端暂未开放下载。",
                "The app is not available to download yet.",
                lang,
            )
        if pending:
            files += f'<details class="pending-files"><summary>{t("查看未发布文件信息", "Unreleased file details", lang)}</summary>'
            files += (
                "".join(download_item(site, item, lang, False) for item in pending)
                + "</details>"
            )
        help_link = link(
            "docs",
            "open" if platform == "android" else "desktop",
            t("已有文件？查看打开方法", "Already have a file? Open it", lang),
            lang,
        )
        uninstall = link("docs", "uninstall", t("备份与卸载", "Backup and removal", lang), lang)
        sections.append(
            f'<section class="device-panel" id="{platform}">{title_line}<p class="device-status">{status}</p>{files}<p class="device-help">{help_link} · {uninstall}</p></section>'
        )
    packs = pack_downloads(site, lang)
    if packs:
        choices.append(link("download", "packs", t("作品包", "App packs", lang), lang, "platform-jump"))
    other_items = [
        item for item in items if item["id"] in ("agent-skill", "developer-examples")
    ]
    creator_files = ""
    for item in other_items:
        published = bool(item.get("releaseUrl"))
        if not published:
            creator_files += f'<p class="work-small">{esc(localized(item["name"], lang))} · {t("暂未开放下载", "Not available yet", lang)}</p>'
        creator_files += download_item(site, item, lang, published)
    content = f'''<div class="wrap client-download">
        <div class="works-intro"><h1>{title}</h1><p>{description}</p></div>
        <nav class="platform-nav" aria-label="{t("跳转到设备", "Jump to device", lang)}">{"".join(choices)}</nav>
        <div class="device-list">{"".join(sections)}</div>
        <p class="system-footnote">{t("iPhone、iPad 和 Mac 暂无 Lanlet 客户端。", "Lanlet is not available for iPhone, iPad or Mac yet.", lang)}</p>
        {packs}
        <div class="download-resources"><h2>{t("创作与帮助", "Create and explore", lang)}</h2>
        <div class="resource-links">
        <a href="{url("create", lang)}">{t("打包自己的网页", "Package your web app", lang)} →</a>
        <a href="{url("agent", lang)}">{t("做一个自己的小工具", "Make your own tool", lang)} →</a>
        <a href="{url("packages", lang)}">{t("浏览官方作品", "Browse official works", lang)} →</a></div>
        <p><a href="/kit/SKILL.md">{t("在线 Agent 指南", "Online agent guide", lang)}</a> · <a href="{url("create#examples", lang)}">{t("可运行的源码和升级示例", "Editable examples and upgrade tests", lang)}</a></p>
        <details id="creator-tools"><summary>{t("另行发行的工具与示例 ZIP", "Separately packaged tools and ZIP examples", lang)}</summary>{creator_files}</details>
        {evidence(lang)}</div></div>'''
    site.page("download", title, description, content, lang)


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
        '<section class="download-evidence"><details><summary>'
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
        + '</p><div class="evidence-shots">'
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
