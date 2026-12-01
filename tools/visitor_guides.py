"""Release-aware receiver and creator deep landings."""

from pathlib import Path

from tools.site_text import esc, localized, t, url


ROOT = Path(__file__).resolve().parents[1]


def _content(name):
    return (ROOT / "site" / "content" / f"{name}.html").read_text()


def _score_source():
    """Embed the canonical example source without maintaining a second template."""
    markdown = (ROOT / "public" / "kit" / "example.md").read_text()
    section = markdown.split("## index.html", 1)[1]
    source = section.split("```html", 1)[1].split("```", 1)[0].strip() + "\n"
    return f"<template data-score-source>{esc(source)}</template>"


def _item(site, item_id):
    return next(
        item
        for item in site.catalog["downloads"] + site.catalog["packages"]
        if item["id"] == item_id
    )


def _asset_action(site, item, lang):
    """Name the exact verified asset even when it is not published yet."""
    facts = _asset_facts(item, lang)
    if item.get("releaseUrl"):
        return facts + site.download_control(item, lang)
    return (
        facts
        + '<p class="notice">'
        + t(
            "当前没有这个文件的公开下载。",
            "This file is not currently available for public download.",
            lang,
        )
        + "</p>"
    )


def _asset_facts(item, lang):
    name = esc(item["assetName"])
    return (
        f"<details><summary>{t('文件与校验值', 'File and checksum', lang)}: "
        f'<code>{name}</code></summary><p class="fine">'
        f"{esc(localized(item['name'], lang))} · "
        f"{t('版本', 'Version', lang)} {esc(item['version'])} · "
        f'SHA-256: <span class="hash">{esc(item["sha256"])}</span></p></details>'
    )


def _android_action(site, lang):
    standard = _item(site, "android")
    if standard.get("releaseUrl"):
        return _asset_action(site, standard, lang)
    bundled = _item(site, "android-pig")
    if bundled.get("releaseUrl"):
        return (
            "<p>"
            + t(
                "标准 Android 客户端暂不可下载；可以使用已预装《冲洗小猪》的官方 Android 文件，再导入收到的作品。",
                "The standard Android client is unavailable; use the official Android file bundled with Pig Wash, then import the work you received.",
                lang,
            )
            + "</p>"
            + _asset_action(site, bundled, lang)
        )
    return f'<p class="notice">{t("当前没有可公开下载的 Android 安装文件。", "No Android installer is currently available for public download.", lang)}</p>'


def _support(site, lang):
    if site.community:
        href = esc(site.community + "/discussions")
        label = t("到 GitHub Discussions 提问", "Ask in GitHub Discussions", lang)
    else:
        href = url("community", lang)
        label = t("查看官方社区入口", "Open the official community entry", lang)
    return f'<p><a class="button light" href="{href}">{label}</a></p>'


def _render_body(site, name, lang):
    body = _content(f"{name}-{lang}")
    return (
        body.replace("<!--ANDROID_ACTION-->", _android_action(site, lang))
        .replace(
            "<!--ANDROID_PIG_FACTS-->", _asset_facts(_item(site, "android-pig"), lang)
        )
        .replace(
            "<!--WINDOWS_PIG_FACTS-->", _asset_facts(_item(site, "windows-pig"), lang)
        )
        .replace(
            "<!--LINUX_ACTION-->", _asset_action(site, _item(site, "linux-cli"), lang)
        )
        .replace(
            "<!--WINDOWS_ACTION-->",
            _asset_action(site, _item(site, "windows-cli"), lang),
        )
        .replace("<!--SUPPORT_ACTION-->", _support(site, lang))
        .replace("<!--SCORE_SOURCE-->", _score_source())
    )


def docs(site, lang):
    content = site.head(
        "OPEN OR JOIN",
        t("收到作品后，从这里开始。", "Received an app? Start here.", lang),
        t(
            "先分清作品文件与邀请，再按自己的设备完成打开、安装或加入。",
            "Tell an app file from an invitation, then open, install or join on your device.",
            lang,
        ),
        lang,
    )
    content += f'<article class="wrap prose">{_render_body(site, "docs", lang)}<hr class="divider"><p><a href="{url("agent", lang)}">{t("用真实示例开始创作", "Create from a working example", lang)}</a> · <a href="{url("docs/contribute", lang)}">{t("贡献与开源准备", "Contributing and open-source readiness", lang)}</a></p></article>'
    site.page(
        "docs",
        t("打开作品或加入邀请", "Open an app or join an invitation", lang),
        t(
            "在 Android 打开 Lanlet 作品文件，加入局域网邀请，或在桌面使用准确的 CLI 文件与命令。",
            "Open a Lanlet app file on Android, join a local-network invitation, or use the exact desktop CLI files and commands.",
            lang,
        ),
        content,
        lang,
    )


def agent(site, lang):
    content = site.head(
        "MAKE ONE USEFUL THING",
        t("做一个自己的计分器", "Make a score counter", lang),
        t(
            "起个名字，试用并保存可编辑源码；需要时再打包成 Lanlet 作品。",
            "Name it, try it and save editable source; package it for Lanlet when you are ready.",
            lang,
        ),
        lang,
    )
    content += (
        f'<article class="wrap prose">{_render_body(site, "agent", lang)}</article>'
    )
    site.page(
        "agent",
        t("用示例和 Agent 创作", "Create with an example and an agent", lang),
        t(
            "试用官方计分按钮，复制两文件源码，并用公开指南或创作 CLI 打包与验证 Lanlet 作品。",
            "Try the official score button, copy its two-file source, and package and verify a Lanlet app with the public guide or creator CLI.",
            lang,
        ),
        content,
        lang,
    )
