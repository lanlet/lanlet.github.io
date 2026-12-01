"""Product home, with a real game, its file and the library that opens it."""

from tools.site_text import esc, localized, t, url
from tools.visitor_works import available_platforms, work_description


FEATURED_WORKS = ("pig-wash", "gomoku", "file-album", "live-im", "snake-solo")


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
    title = t("软件，也可以像文件一样分享。", "Share software like a file.", lang)
    title_lines = t(
        "软件，也可以<span>像文件一样分享。</span>",
        "Share software <span>like a file.</span>",
        lang,
    )
    subtitle = t(
        "用 AI 做个游戏、做个小工具，送给朋友，让他们在自己的设备上使用。",
        "Make a game or a little tool with AI. Send it to a friend to use on their own device.",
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
            "我想找点好玩的",
            "I want something fun",
            "浏览游戏和实用工具",
            "Browse games and tools",
        ),
        (
            "agent#share",
            "我想分享自己做的应用",
            "I made an app to share",
            "从 AI 创作到作品分享",
            "Create and share",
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
    content = f'''<div class="lanlet-home">
      <section class="wrap product-hero" aria-labelledby="product-title">
        <div class="hero-message">
          <h1 id="product-title">{title_lines}</h1>
          <p>{subtitle}</p>
          <div class="hero-actions">
            <a class="button" href="{url("download", lang)}">{t("下载 Lanlet", "Download Lanlet", lang)}</a>
            <a class="button secondary" href="{url("agent#share", lang)}">{t("分享我的创作", "Share my creation", lang)}</a>
          </div>
          <small class="hero-platforms" aria-label="{t("支持的平台", "Supported platforms", lang)}">Android <span>·</span> Windows <span>·</span> Linux</small>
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
        <h2 id="official-title">{t("小小的创意，大大的乐趣。", "Little ideas. A lot of fun.", lang)}</h2>
        <div class="official-grid">{tiles}</div>
      </section>
      <section class="make-invitation" aria-labelledby="creator-title">
        <div class="wrap make-inner">
          <div><h2 id="creator-title">{t("有个想法？把它做出来。", "Have an idea? Make it real.", lang)}</h2>
          <p>{t("给孩子做个小游戏，给朋友做个计分器，给自己做个顺手的小工具。有了 AI，创作软件不一定需要会编程。", "A game for your child. A score counter for a friend. A handy tool just for you. With AI, you can make software even if you’ve never written code.", lang)}</p></div>
          <a class="button" href="{url("agent", lang)}">{t("开始创作", "Start creating", lang)} <span aria-hidden="true">→</span></a>
        </div>
      </section>
    </div>'''
    site.page("", title, subtitle, content, lang)
