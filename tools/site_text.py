"""Shared text and local links for the bilingual static pages."""

import html


def esc(value):
    return html.escape(str(value), quote=True)


def localized(value, lang):
    if isinstance(value, dict):
        return value.get(lang, value.get("en", value.get("zh", "")))
    return value or ""


def url(path, lang):
    route, separator, fragment = path.partition("#")
    prefix = "/en" if lang == "en" else ""
    route = route.strip("/")
    return prefix + (f"/{route}/" if route else "/") + separator + fragment


def t(zh, en, lang):
    return en if lang == "en" else zh
