"""Compact, visitor-first product and work picker."""

from tools.site_text import esc, localized, t, url
from tools.visitor_works import available_platforms


def _availability(site, pack, lang):
    """Summarize complete paths; work pages retain the exact file choices."""
    platforms = available_platforms(site, pack)

    rehearsal = bool(getattr(site.args, "preview_release_base", ""))
    if platforms:
        prefix = (
            t("本地演练", "Local rehearsal", lang)
            if rehearsal
            else t("可获取", "Available", lang)
        )
        return prefix + " · " + " / ".join(platforms), "is-ready", True
    if pack.get("releaseUrl"):
        prefix = (
            t("本地演练", "Local rehearsal", lang)
            if rehearsal
            else t("作品包可取得", "Pack available", lang)
        )
        return (
            prefix + t(" · 尚无完整设备组合", " · no complete device path", lang),
            "is-pending",
            False,
        )
    return t("尚无公开下载", "No public download yet", lang), "is-pending", False


def _work_item(site, pack, lang):
    status, state, available = _availability(site, pack, lang)
    return (
        available,
        f'''<a class="picker-work" href="{url("works/" + pack["id"], lang)}">
          <span><strong>{esc(localized(pack["name"], lang))}</strong><small>{esc(localized(pack["description"], lang))}</small></span>
          <span class="availability {state}"><i aria-hidden="true"></i>{esc(status)}</span>
          <b aria-hidden="true">→</b>
        </a>''',
    )


def home(site, lang):
    packages = {item["id"]: item for item in site.catalog["packages"]}
    pig = packages["pig-wash"]
    work_items = [_work_item(site, pack, lang) for pack in site.catalog["packages"]]
    works = "".join(
        markup for _, markup in sorted(work_items, key=lambda item: not item[0])
    )
    availability = {
        key: _availability(site, pack, lang) for key, pack in packages.items()
    }
    featured = next(
        (
            packages[key]
            for key in ("pig-wash", "gomoku", "file-album", "live-im", "snake-solo")
            if availability[key][2]
        ),
        pig,
    )
    featured_status, featured_state, _ = availability[featured["id"]]
    featured_image = (
        "/media/pig-wash-1.0.2-rinse.jpg"
        if featured["id"] == "pig-wash"
        else featured["image"]
    )
    featured_action = (
        t("看看玩法", "Watch the gameplay", lang)
        if featured["id"] == "pig-wash"
        else t("获取方式", "How to get it", lang)
    )

    content = f'''<div class="wrap product-front">
  <section class="product-picker" aria-labelledby="home-title">
    <div class="product-intro">
      <div class="eyebrow">LANLET</div>
      <h1 id="home-title">{t("打开并保留别人交给你的软件。", "Open and keep software someone gives you.", lang)}</h1>
      <p class="lead">{t("Lanlet 在 Android、Windows 和 Linux 上打开自包含作品文件。文件留在你的设备上，也可以完整转交给另一个人。", "Lanlet opens self-contained work files on Android, Windows and Linux. The file stays on your device and can be handed intact to someone else.", lang)}</p>
      <nav class="product-actions" aria-label="{t("选择任务", "Choose a task", lang)}">
        <a href="{url("docs#open", lang)}"><strong>{t("打开收到的文件", "Open a received file", lang)}</strong><span>{t("安装与打开步骤", "Install and open", lang)} →</span></a>
        <a href="{url("download", lang)}"><strong>{t("取得 Lanlet", "Get Lanlet", lang)}</strong><span>{t("查看设备与公开状态", "Devices and availability", lang)} →</span></a>
        <a href="{url("agent", lang)}"><strong>{t("为别人做一个", "Make one for someone", lang)}</strong><span>{t("从可运行示例开始", "Start from a working example", lang)} →</span></a>
      </nav>
    </div>
    <a class="featured-pick" href="{url("works/" + featured["id"], lang)}">
      <img src="{esc(featured_image)}" alt="{t("实际作品画面：", "Actual work screen: ", lang)}{esc(localized(featured["name"], lang))}" width="720" height="1280" fetchpriority="high">
      <span class="featured-pick-copy"><strong>{esc(localized(featured["name"], lang))}</strong><em class="availability {featured_state}"><i aria-hidden="true"></i>{esc(featured_status)}</em><b>{featured_action} →</b></span>
    </a>
  </section>

  <section class="work-picker" aria-labelledby="works-title">
    <div class="picker-head"><div><div class="eyebrow">{t("选择作品", "PICK A WORK", lang)}</div><h2 id="works-title">{t("现在想打开哪一个？", "What do you want to open?", lang)}</h2></div><a href="{url("packages", lang)}">{t("查看完整目录", "Full catalog", lang)} →</a></div>
    <div class="picker-list">{works}</div>
  </section>
</div>'''

    return site.page(
        "",
        t("打开、保留或创造一个作品", "Open, keep or create a work", lang),
        t(
            "用 Lanlet 打开别人交给你的作品文件，取得官方作品，或为另一个人创造可保留的软件。",
            "Open a work file someone gave you, get an official work, or create software another person can keep.",
            lang,
        ),
        content,
        lang,
    )
