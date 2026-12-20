"""Product home, with a shared board, its app file and the library that opens it."""

from tools.site_text import esc, localized, t, url
from tools.visitor_works import available_platforms, work_description


FEATURED_WORKS = ("gomoku", "file-album", "live-im", "pig-wash", "snake-solo")


def work_tile(site, pack, lang):
    work_id = pack["id"]
    name = esc(localized(pack["name"], lang))
    image = "/media/pig-wash-1.0.2-rest.jpg" if work_id == "pig-wash" else pack["image"]
    available = bool(pack.get("releaseUrl") or available_platforms(site, pack))
    if site.args.preview_release_base and available:
        status = t("本地发行演练", "Local release preview", lang)
    elif not available:
        status = t("尚未开放下载", "Download not available yet", lang)
    else:
        status = ""
    availability = f'<small class="work-release">{status}</small>' if status else ""
    return f'''<a class="official-work work-{work_id}" href="{url("works/" + work_id, lang)}">
      <span class="work-art" aria-hidden="true"><img src="{esc(image)}" alt="" decoding="async"></span>
      <span class="work-name"><strong>{name}</strong><span aria-hidden="true">↗</span></span>
      <span class="work-description">{esc(work_description(pack, lang))}</span>{availability}
    </a>'''


def home(site, lang):
    first_line = t("数字生活，", "Digital life ", lang)
    second_line = t("不止于互联网。", "beyond the Internet.", lang)
    subtitle = t(
        "用 Lanlet 邻站打开朋友发来的应用，或在电脑上开一局五子棋、传文件、建聊天室。朋友连上同一热点，用浏览器访问你的电脑，没有互联网也能一起用。",
        "Open an app a friend sent you, or host Gomoku, a file exchange or a chat on your computer. Friends on the same hotspot can join in a browser while your computer is reachable, even without internet.",
        lang,
    )
    purposes = (
        (
            "docs#open",
            "朋友发给我一个作品",
            "A friend sent me an app",
            "看看怎么打开",
            "See how to open it",
        ),
        (
            "packages",
            "我想和朋友一起用",
            "I want to try this with a friend",
            "挑一个作品",
            "Choose an app",
        ),
        (
            "create",
            "我想分享自己做的应用",
            "I made an app to share",
            "打包和分享网页",
            "Package a web app",
        ),
    )
    shortcuts = "".join(
        f'<a href="{url(path, lang)}"><strong>{t(zh, en, lang)}</strong>'
        f'<span>{t(action_zh, action_en, lang)}&nbsp;<i aria-hidden="true">→</i></span></a>'
        for path, zh, en, action_zh, action_en in purposes
    )
    packages = {pack["id"]: pack for pack in site.catalog["packages"]}
    tiles = "".join(
        work_tile(site, packages[key], lang)
        for key in FEATURED_WORKS
        if key in packages
    )
    platforms = []
    released = {item["id"] for item in site.catalog["downloads"] if item.get("releaseUrl")}
    for platform, label in (("windows", "Windows"), ("linux", "Linux"), ("android", "Android")):
        if platform in released:
            platforms.append(label)
        elif platform + "-cli" in released:
            platforms.append(label + " x64 CLI")
    platform_hint = " <span>·</span> ".join(platforms) or t("查看各平台开放情况", "Check platform availability", lang)
    content = f'''<div class="lanlet-home">
      <section class="wrap product-hero" aria-labelledby="product-title">
        <div class="hero-message">
          <h1 id="product-title">{first_line}<span>{second_line}</span></h1>
          <p>{subtitle}</p>
          <div class="hero-actions">
            <a class="button" href="{url("download", lang)}">{t("下载 Lanlet", "Download Lanlet", lang)}</a>
            <a class="button secondary" href="{url("packages", lang)}">{t("浏览官方作品", "Explore apps", lang)}</a>
          </div>
          <small class="hero-platforms" aria-label="{t("支持的平台", "Supported platforms", lang)}">{platform_hint}</small>
        </div>
        <figure class="product-object" role="img" aria-label="{t("电脑上的双人五子棋、gomoku.zip 作品文件和手机中的 Lanlet 作品库", "Gomoku on a computer, the gomoku.zip app file, and the Lanlet library on a phone", lang)}">
          <div class="object-set" aria-hidden="true">
            <div class="display-shadow"></div>
            <div class="desktop-unit">
              <div class="desktop-screen"><img src="/media/gomoku.webp" width="1000" height="800" alt="" fetchpriority="high"></div>
              <div class="desktop-base"></div>
            </div>
            <div class="phone-unit"><img src="/media/lanlet-android-0.4.5-library.png" width="720" height="1280" alt=""></div>
            <div class="file-unit"><div class="file-paper"><img src="/brand/identity/mark.svg" width="48" height="48" alt=""><span>gomoku.zip</span></div></div>
          </div>
        </figure>
      </section>
      <nav class="wrap visitor-shortcuts" aria-label="{t("按用途浏览", "Find your way", lang)}">{shortcuts}</nav>
      <section class="wrap works-collection" aria-labelledby="official-title">
        <h2 id="official-title">{t("从一个作品开始", "Choose an app to try", lang)}</h2>
        <div class="official-grid">{tiles}</div>
      </section>
      <section class="make-invitation" aria-labelledby="creator-title">
        <div class="wrap make-inner">
          <div><h2 id="creator-title">{t("有个想法？把它做出来。", "Have an idea? Make it real.", lang)}</h2>
          <p>{t("下次打球，用自己做的计分器。先试试示例，再自己改，或者请 AI 按你们的规则改。做好就可以把文件交给一起打球的人。", "Make a score counter for your next match. Try the example, then change the rules yourself or ask AI to help. Pass the finished file to the people you play with.", lang)}</p></div>
          <a class="button" href="{url("agent", lang)}">{t("开始创作", "Start creating", lang)} <span aria-hidden="true">→</span></a>
        </div>
      </section>
    </div>'''
    title = t("局域网共享与离线应用", "Local network sharing and offline apps", lang)
    site.page("", title, subtitle, content, lang)
