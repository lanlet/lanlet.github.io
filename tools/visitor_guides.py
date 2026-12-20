"""Bilingual help and creation pages with downloads from the resolved catalog."""

from pathlib import Path

from tools.check_creator_kit import score_files
from tools.site_text import esc, localized, t, url


ROOT = Path(__file__).resolve().parents[1]


def _content(name, lang):
    return (ROOT / "site" / "content" / f"{name}-{lang}.html").read_text()


def _score_source():
    source = score_files(ROOT / "public/kit")["index.html"]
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
    signing = ""
    if "unsigned" in item["status"]:
        signing = t(" · 未签名，保留系统防护", " · Unsigned, keep system protections on", lang)
    elif item["id"].startswith("android"):
        signing = t(" · 测试签名", " · Test-signed", lang)
    return (
        f'<p><a href="{esc(item["releaseUrl"])}">{label} {esc(name)} {esc(item["version"])}</a>{signing}</p>'
        + _file_details(item, lang)
    )


def _library_note(lang):
    return t(
        "新用户可以直接使用下方的 my-library。更新或转发时，在原工作目录运行，保留原来的 --data 路径（例如 test-library 或 lanlet-library）。之前用默认库的，删去每条命令中的 --data my-library。",
        "New users can use my-library below. For updates and forwarding, work in the original folder and keep your previous --data path (such as test-library or lanlet-library). If you used the default library, remove --data my-library from each command.",
        lang,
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
                    f"{executable} --data my-library install my-app.lanlet",
                    f"{executable} --data my-library serve --port 0",
                ]
            )
        else:
            commands.extend(
                [
                    f"{executable} check received-work.lanlet",
                    f"{executable} --data my-library install received-work.lanlet",
                    f"{executable} --data my-library serve --port 0",
                ]
            )
        label = "Windows x64 · PowerShell" if windows else "Linux x64"
        code = esc("\n".join(commands))
        folds.append(
            f'<details class="guide-fold"><summary>{label}</summary>'
            f"{_download(site, item, lang)}"
            + (f"<pre><code>{code}</code></pre>" if item.get("releaseUrl") else "")
            + "</details>"
        )
    note = f'<p class="guide-note">{_library_note(lang)}</p>' if any(
        files[p + "-cli"].get("releaseUrl") for p in ("windows", "linux")
    ) else ""
    return "".join(folds) + note


def _library_commands(files, lang, *, share):
    instructions = t(
        "把 myclass.quiz 换成 check 显示的实际 ID。沿用导入时的目录，先用 Ctrl+C 停止原服务。",
        "Replace myclass.quiz with the ID printed by check. Use your original library and stop its server with Ctrl+C first.",
        lang,
    )
    lines = [f'<p>{instructions}</p><p class="guide-note">{_library_note(lang)}</p>']
    for platform in ("windows", "linux"):
        item = files[platform + "-cli"]
        if not item.get("releaseUrl"):
            continue
        windows = platform == "windows"
        executable = (".\\" if windows else "./") + item["assetName"]
        command = f"{executable} --data my-library "
        if share:
            command += "serve --port 0 --share myclass.quiz"
        else:
            command += f"export myclass.quiz for-friend.lanlet\n{executable} check for-friend.lanlet"
        label = "Windows · PowerShell" if windows else "Linux"
        lines.append(f"<p>{label}</p><pre><code>{esc(command)}</code></pre>")
    if len(lines) == 1:
        return f'<p>{t("暂无公开命令行下载。", "No public CLI download yet.", lang)}</p>'
    if share:
        lines.append(t("<p>手机不能用电脑的 127.0.0.1。用完按 Ctrl+C 停止共享。</p>",
                       "<p>127.0.0.1 points to the phone itself. Press Ctrl+C to stop sharing.</p>", lang))
    return "".join(lines)


def create(site, lang):
    files = {item["id"]: item for item in site.catalog["downloads"]}
    copy = t("复制提示词", "Copy prompt", lang)
    done = t("已复制", "Copied", lang)
    fallback = t("已选中文字，请用系统复制操作。", "Text selected. Use your device’s Copy command.", lang)
    def controls(guide=False):
        download = ""
        if guide:
            label = t("下载指南给助手", "Download guide for your agent", lang)
            download = f'<a href="/kit/SKILL.md" download="SKILL.md">{label}</a>'
        return (
            f'<div class="copy-actions"><button type="button" hidden data-copy-prompt>{copy}</button>'
            f'{download}<span role="status" data-copy-status data-copied="{done}" data-selected="{fallback}"></span></div>'
        )

    content = (
        _content("create", lang)
        .replace("<!--COPY_GUIDE-->", controls(guide=True))
        .replace("<!--COPY-->", controls())
        .replace("<!--OPEN_COMMANDS-->", _command_folds(site, files, lang, pack=False))
        .replace("<!--SHARE_COMMANDS-->", _library_commands(files, lang, share=True))
    )
    site.page(
        "create",
        t("用 AI 交付自己的网页作品", "Deliver your web app with AI", lang),
        t("从现有 HTML 或 Web 工程开始，检查图片和按钮，在手机上试用，分享文件并保留更新前的进度。",
          "Start with your own HTML or web project, try it on a phone, share a file and keep progress across updates.", lang),
        content,
        lang,
    )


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
        .replace("<!--RELAY_COMMANDS-->", _library_commands(files, lang, share=False))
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
