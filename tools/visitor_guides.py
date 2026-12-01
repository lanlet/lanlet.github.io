"""Bilingual help and creation pages with downloads from the resolved catalog."""

from pathlib import Path

from tools.site_text import esc, localized, t, url


ROOT = Path(__file__).resolve().parents[1]


def _content(name, lang):
    return (ROOT / "site" / "content" / f"{name}-{lang}.html").read_text()


def _score_source():
    markdown = (ROOT / "public" / "kit" / "example.md").read_text()
    section = markdown.split("## index.html", 1)[1]
    source = section.split("```html", 1)[1].split("```", 1)[0].strip() + "\n"
    return f"<template data-score-source>{esc(source)}</template>"


def _file_details(item, lang):
    return (
        f'<details class="guide-file"><summary>{t("文件信息", "File details", lang)}</summary>'
        f"<p>{esc(item['assetName'])} · {esc(item['version'])}</p>"
        f"<p>SHA-256 <code>{esc(item['sha256'])}</code></p></details>"
    )


def _download(site, item, lang):
    if not item.get("releaseUrl"):
        return f'<p class="guide-note">{t("这个文件还没有公开下载。", "There is no public download for this file yet.", lang)}</p>'
    label = (
        t("本地发行演练", "Local release rehearsal", lang)
        if site.args.preview_release_base
        else t("下载", "Download", lang)
    )
    name = localized(item["name"], lang)
    return (
        f'<p><a href="{esc(item["releaseUrl"])}">{label} {esc(name)}</a></p>'
        + _file_details(item, lang)
    )


def _command_folds(site, files, lang, *, pack):
    folds = []
    for platform in ("windows", "linux"):
        item = files[platform + "-cli"]
        windows = platform == "windows"
        executable = (".\\" if windows else "./") + item["assetName"]
        commands = [] if windows else [f"chmod +x {executable}"]
        if pack:
            commands.extend(
                [
                    f"{executable} pack app my-app.lanlet",
                    f"{executable} check my-app.lanlet",
                    f"{executable} --data test-library install my-app.lanlet",
                    f"{executable} --data test-library serve --port 0",
                ]
            )
        else:
            commands.extend(
                [
                    f"{executable} install received-work.lanlet",
                    f"{executable} serve --port 0",
                ]
            )
        label = "Windows x64 · PowerShell" if windows else "Linux x64"
        code = esc("\n".join(commands))
        folds.append(
            f'<details class="guide-fold"><summary>{label}</summary>'
            f"{_download(site, item, lang)}<pre><code>{code}</code></pre></details>"
        )
    return "".join(folds)


def docs(site, lang):
    files = {item["id"]: item for item in site.catalog["downloads"]}
    android = files["android"]
    if not android.get("releaseUrl") and files["android-pig"].get("releaseUrl"):
        android = files["android-pig"]
    if android.get("releaseUrl"):
        android_action = _download(site, android, lang)
    else:
        android_action = f'<p class="guide-note">{t("Android 客户端暂未开放下载。", "The Android client is not available for public download yet.", lang)}</p>'

    support_url = (
        (site.community + "/discussions/categories/q-a")
        if site.community
        else url("community", lang)
    )
    support = f'<p><a href="{esc(support_url)}">{t("到社区提问", "Ask the community", lang)} →</a></p>'
    content = (
        _content("docs", lang)
        .replace("<!--ANDROID_ACTION-->", android_action)
        .replace("<!--ANDROID_PIG_FACTS-->", _file_details(files["android-pig"], lang))
        .replace("<!--WINDOWS_PIG_FACTS-->", _file_details(files["windows-pig"], lang))
        .replace("<!--OPEN_COMMANDS-->", _command_folds(site, files, lang, pack=False))
        .replace("<!--SUPPORT_ACTION-->", support)
    )
    site.page(
        "docs",
        t("使用帮助", "Help", lang),
        t(
            "打开朋友发来的文件，加入邀请，或在电脑上运行作品。",
            "Open a file from a friend, join an invitation or run an app on your computer.",
            lang,
        ),
        content,
        lang,
    )


def agent(site, lang):
    files = {item["id"]: item for item in site.catalog["downloads"]}
    content = (
        _content("agent", lang)
        .replace("<!--SCORE_SOURCE-->", _score_source())
        .replace("<!--PACK_COMMANDS-->", _command_folds(site, files, lang, pack=True))
    )
    site.page(
        "agent",
        t("创作与分享", "Create and share", lang),
        t(
            "做一个自己的计分器，给 AI 一个想法，或把做好的网页打包送给朋友。",
            "Make a score counter, try an idea with AI or package a web app to send to a friend.",
            lang,
        ),
        content,
        lang,
    )
