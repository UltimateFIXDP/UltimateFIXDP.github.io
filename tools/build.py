# -*- coding: utf-8 -*-
# Builds the home page in both languages and the sitemap:
#   index.html     English, the address "/"
#   uk/index.html  Ukrainian, the address "/uk/"
# One landing for both games. Both games' parts are in the page; body[data-game] says whose part is shown,
# and landing.js switches it (the tabs in the top bar, the two tiles under the main buttons, the address #dp2).
# Without scripts both parts simply follow one another.
# Every text is written here once per language: t("English", "Українська").
# Run from the site's root after any change:  python3 tools/build.py
import datetime, io, json, os, re

V1, V2 = "1.0.0", "0.12.5"          # shown until landing.js reads the newest release from GitHub
ASSET = "1002"                       # ?v= of landing.css and landing.js; raise it when either changes
SITE = "https://ultimatefixdp.github.io/"
R1 = "https://github.com/LittleBitUA/UltimateFIXDP"
R2 = "https://github.com/LittleBitUA/UltimateFIXDP2"
BG, PANEL, LINE, TEXT, MUTED = "#0b0d10", "#13161b", "#262b33", "#f2f4f6", "#b4bcc7"
HEAD = "'Unbounded', 'Inter', system-ui, sans-serif"
BODY = "'Inter', system-ui, 'Segoe UI', sans-serif"
PAD = "clamp(20px, 5vw, 72px)"
FONTS = "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&amp;family=Unbounded:wght@600;700&amp;display=swap"

LANG = "en"
ROOT = ""                            # "" for the English page, "../" for the Ukrainian one


def t(en, uk):
    return uk if LANG == "uk" else en


def ver(game):
    return '<span data-version="%s">%s</span>' % (game, V1 if game == "dp1" else V2)


# key: (the picture shown in the page, the full picture a click opens)
IMG = {
    "river": ("screenshots/web/river-water.jpg", "screenshots/river-water.jpg"),
    "prologue": ("screenshots/web/scene-camera-prologue.jpg", "screenshots/scene-camera-prologue.jpg"),
    "mhome": ("screenshots/web/f10-home.jpg", "screenshots/f10-home.jpg"),
    "mgraphics": ("screenshots/web/f10-graphics.jpg", "screenshots/f10-graphics.jpg"),
    "mcontrols": ("screenshots/web/f10-controls.jpg", "screenshots/f10-controls.jpg"),
    "mmods": ("screenshots/web/f10-mods.jpg", "screenshots/f10-mods.jpg"),
    "online": ("screenshots/web/online.jpg", "screenshots/online.jpg"),
    "mmulti": ("screenshots/web/f10-multiplayer.jpg", "screenshots/f10-multiplayer.jpg"),
    "emily": ("screenshots/web/photo-emily.jpg", "photo-emily.jpg"),
    "hero1": ("screenshots/web/hero-emily.jpg", "photo-emily.jpg"),   # the same shot cut so that the figure stands right of the text
    "d2keys": ("screenshots/web/dp2-keyboard-prompts.jpg", "screenshots/dp2-keyboard-prompts.jpg"),
    "d2hub": ("screenshots/web/dp2-menu-hub.jpg", "screenshots/dp2-menu-hub.jpg"),
    "d2screen": ("screenshots/web/dp2-menu-screen.jpg", "screenshots/dp2-menu-screen.jpg"),
}


def img(key):
    return ROOT + IMG[key][0]


def svg(body, size=20):
    return ('<svg aria-hidden="true" width="%d" height="%d" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            'stroke-linecap="round" stroke-linejoin="round" style="flex: none">%s</svg>' % (size, size, body))


I_DOWN = '<path d="M12 4v12"></path><path d="M6.500 11.500l5.500 5.500 5.500-5.500"></path><path d="M5 21h14"></path>'
I_CHECK = '<path d="M5 12.500l4.500 4.500L19 7"></path>'
I_OUT = '<path d="M8 16l8-8"></path><path d="M9 8h7v7"></path>'
ICONS = {
    "camera": '<path d="M4 8h3l2-3h6l2 3h3v11H4z"></path><circle cx="12" cy="13" r="3.500"></circle>',
    "layers": '<path d="M12 3l9 5-9 5-9-5z"></path><path d="M3 13l9 5 9-5"></path>',
    "users": '<circle cx="9" cy="8" r="3.500"></circle><path d="M2.500 20c.600-3.600 3.200-5.500 6.500-5.500s5.900 1.900 6.500 5.500"></path><circle cx="17.500" cy="9" r="2.500"></circle><path d="M18 14.500c2.200.300 3.500 1.700 3.800 4"></path>',
    "pencil": '<path d="M4 20l1-4.500L16.500 4 20 7.500 8.500 19z"></path><path d="M14 6.500l3.500 3.500"></path>',
    "film": '<rect x="3" y="5" width="18" height="14" rx="2"></rect><path d="M10 9.500v5l4.500-2.500z"></path>',
    "screen": '<rect x="3" y="5" width="18" height="12" rx="2"></rect><path d="M9 21h6"></path><path d="M12 17v4"></path>',
    "pad": '<rect x="3" y="7" width="18" height="10" rx="5"></rect><path d="M8 10.500v3"></path><path d="M6.500 12h3"></path><circle cx="16" cy="12" r="1"></circle>',
    "globe": '<circle cx="12" cy="12" r="9"></circle><path d="M3 12h18"></path><path d="M12 3c3 3.200 3 14.800 0 18"></path><path d="M12 3c-3 3.200-3 14.800 0 18"></path>',
    "tool": '<path d="M14.500 5.500a4 4 0 0 0 5 5L11 19l-4 1 1-4z"></path>',
}


def kicker(text):
    return ('<div style="display: flex; align-items: center; gap: 12px; font-size: 13px; font-weight: 600; letter-spacing: 0.14em; text-transform: uppercase; color: %s">'
            '<span aria-hidden="true" style="width: 28px; height: 3px; background: var(--accent)"></span><span>%s</span></div>' % (MUTED, text))


def h2(text):
    return '<h2 style="margin: 0; font-family: %s; font-weight: 600; font-size: clamp(26px, 2.9vw, 42px); line-height: 1.15; letter-spacing: -0.01em; text-wrap: balance">%s</h2>' % (HEAD, text)


def section_head(k, title, lead=None):
    s = '<div style="display: flex; flex-direction: column; gap: 16px; max-width: 760px">\n%s\n%s\n' % (kicker(k), h2(title))
    if lead:
        s += '<p style="margin: 0; font-size: 18px; line-height: 1.6; color: %s">%s</p>\n' % (MUTED, lead)
    return s + "</div>"


def shot(key, alt):
    return ('<a class="zoom" href="%s" style="display: block"><img src="%s" alt="%s" width="1440" height="810" loading="lazy" decoding="async" '
            'style="display: block; width: 100%%; height: auto; aspect-ratio: 16 / 9; object-fit: cover; border-radius: 14px; border: 1px solid %s; background: %s"></a>'
            % (ROOT + IMG[key][1], img(key), alt, LINE, PANEL))


def feature_row(key, alt, title, text, bullets, flip):
    lis = "\n".join('<li style="display: flex; gap: 12px; align-items: flex-start"><span style="display: flex; color: var(--accent-text); margin-top: 3px">%s</span><span>%s</span></li>'
                    % (svg(I_CHECK, 18), b) for b in bullets)
    return '''<div style="display: flex; flex-wrap: wrap; flex-direction: %s; align-items: center; gap: clamp(24px, 4.4vw, 64px)">
<div style="flex: 1.35 1 440px; min-width: 0">
%s
</div>
<div style="flex: 1 1 340px; min-width: 0; display: flex; flex-direction: column; gap: 16px">
<h3 style="margin: 0; font-family: %s; font-weight: 600; font-size: clamp(21px, 1.95vw, 28px); line-height: 1.2">%s</h3>
<p style="margin: 0; font-size: 17px; line-height: 1.6; color: %s">%s</p>
<ul style="margin: 0; padding: 0; list-style: none; display: flex; flex-direction: column; gap: 10px; font-size: 16px; line-height: 1.5">
%s
</ul>
</div>
</div>''' % ("row-reverse" if flip else "row", shot(key, alt), HEAD, title, MUTED, text, lis)


def card(icon, title, text, tag=None):
    chip = ('<span style="font-size: 12px; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; color: %s; border: 1px solid %s; border-radius: 999px; padding: 3px 10px">%s</span>' % (MUTED, LINE, tag)) if tag else ""
    return '''<div style="background: %s; border: 1px solid %s; border-radius: 14px; padding: 24px; display: flex; flex-direction: column; gap: 12px; min-width: 0">
<div style="display: flex; align-items: center; justify-content: space-between; gap: 12px"><span style="display: flex; color: var(--accent-text)">%s</span>%s</div>
<h3 style="margin: 0; font-size: 18px; font-weight: 600; line-height: 1.3">%s</h3>
<p style="margin: 0; font-size: 15px; line-height: 1.55; color: %s">%s</p>
</div>''' % (PANEL, LINE, svg(ICONS[icon], 26), chip, title, MUTED, text)


def grid(items, minw=300):
    return ('<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(%dpx, 100%%), 1fr)); gap: 20px">\n%s\n</div>' % (minw, "\n".join(items)))


def fact(big, small):
    return ('<div style="flex: 1 1 180px; min-width: 0; display: flex; flex-direction: column; gap: 6px; padding: 22px 0">'
            '<span style="font-family: %s; font-weight: 600; font-size: clamp(24px, 2.25vw, 32px); line-height: 1.1">%s</span>'
            '<span style="font-size: 14px; line-height: 1.45; color: %s">%s</span></div>' % (HEAD, big, MUTED, small))


def step(n, title, text):
    return '''<li style="background: %s; border: 1px solid %s; border-radius: 14px; padding: 24px; display: flex; flex-direction: column; gap: 10px; min-width: 0">
<span style="font-family: %s; font-weight: 600; font-size: 15px; color: var(--accent-text)">0%d</span>
<h3 style="margin: 0; font-size: 19px; font-weight: 600">%s</h3>
<p style="margin: 0; font-size: 15px; line-height: 1.55; color: %s">%s</p>
</li>''' % (PANEL, LINE, HEAD, n, title, MUTED, text)


FAQ = []                             # (question, answer) of the page being built, for the search engines' data


def qa(q, a):
    FAQ.append((q, a))
    return '''<div style="border-top: 1px solid %s; padding: 22px 0 6px; display: flex; flex-direction: column; gap: 8px; min-width: 0">
<h3 style="margin: 0; font-size: 18px; font-weight: 600; line-height: 1.35">%s</h3>
<p style="margin: 0; font-size: 16px; line-height: 1.6; color: %s">%s</p>
</div>''' % (LINE, q, MUTED, a)


def code(text):
    return '<code style="font-family: ui-monospace, Menlo, Consolas, monospace; font-size: 0.92em; background: #1c2027; border-radius: 5px; padding: 1px 6px; overflow-wrap: anywhere">%s</code>' % text


def button(href, label, primary=True, icon=I_DOWN, extra=""):
    if primary:
        st = "background: var(--accent); color: #ffffff; border: 1px solid var(--accent)"
    else:
        st = "background: rgba(11, 13, 16, 0.55); color: %s; border: 1px solid #5a6370" % TEXT
    return ('<a class="btn" href="%s"%s style="display: inline-flex; align-items: center; justify-content: center; gap: 12px; min-height: 56px; box-sizing: border-box; padding: 0 28px; border-radius: 10px; '
            'font-size: 17px; font-weight: 600; text-decoration: none; %s">%s<span>%s</span></a>' % (href, extra, st, svg(icon, 20), label))


def download(game):
    return button((R1 if game == "dp1" else R2) + "/releases/latest", t("Download ", "Завантажити ") + ver(game), extra=' data-download="%s"' % game)


def gtile(game, thumb, part, name):
    return ('''<button type="button" class="tile" data-pick="%(game)s" aria-pressed="%(on)s" style="flex: 1 1 340px; min-width: 0; display: flex; align-items: center; gap: clamp(10px, 1.100vw, 16px); padding: 12px; border-radius: 14px; background: rgba(11, 13, 16, 0.8); color: %(text)s; font-family: inherit; text-align: left; cursor: pointer">
<img src="%(img)s" alt="" width="280" height="158" style="flex: none; width: clamp(84px, 9.200vw, 132px); height: auto; aspect-ratio: 16 / 9; object-fit: cover; border-radius: 8px">
<span style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 4px">
<span style="font-size: 13px; line-height: 1.3; color: #d0d6dd">%(part)s</span>
<span style="font-family: %(head)s; font-weight: 600; font-size: clamp(14px, 1.150vw, 16px); line-height: 1.25">%(name)s</span>
</span>
<span class="chip" style="flex: none; display: inline-flex; align-items: center; min-height: 38px; padding: 0 16px; border-radius: 999px; font-size: 14px; font-weight: 600"><span class="on">%(chosen)s</span><span class="off">%(open)s</span></span>
</button>''' % dict(game=game, on="true" if game == "dp1" else "false", text=TEXT, img=ROOT + thumb, part=part, name=name, head=HEAD,
                    chosen=t("Chosen", "Обрано"), open=t("Open", "Відкрити")))


def picker():
    return ('''<div class="needs-js" style="display: flex; flex-direction: column; gap: 12px; margin-top: 18px">
<span style="font-size: 15px; font-weight: 600">%s</span>
<div role="group" aria-label="%s" style="display: flex; flex-wrap: wrap; gap: 14px">
%s
%s
</div>
</div>''' % (t("The fix exists for both games. Choose yours:", "Фікс є для обох ігор. Оберіть свою:"), t("Choose the game", "Оберіть гру"),
             gtile("dp1", "screenshots/web/thumb-dp1.jpg", t("First game · stable version ", "Перша частина · стабільна версія ") + ver("dp1"), "Deadly Premonition: The Director's Cut"),
             gtile("dp2", "screenshots/web/thumb-dp2.jpg", t("Second game · public test ", "Друга частина · публічний тест ") + ver("dp2"), "Deadly Premonition 2: A Blessing in Disguise")))


def hero(g, first):
    facts = "\n".join(fact(a, b) for a, b in g["facts"])
    load = 'fetchpriority="high"' if first else 'loading="lazy"'
    return '''<header style="position: relative; display: flex; flex-direction: column; justify-content: flex-end; min-height: 780px; overflow: hidden">
<img src="%(img)s" alt="%(alt)s" width="1920" height="1080" %(load)s style="position: absolute; left: 0; top: %(top)s; width: 100%%; height: %(hh)s; object-fit: cover; object-position: %(pos)s">
<div aria-hidden="true" style="position: absolute; inset: 0; background: linear-gradient(90deg, rgba(11, 13, 16, 0.66) 0, rgba(11, 13, 16, 0.66) 520px, rgba(11, 13, 16, 0) 1150px), linear-gradient(180deg, rgba(11, 13, 16, 0.88) 0%%, rgba(11, 13, 16, 0.4) 24%%, rgba(11, 13, 16, 0.6) 58%%, %(bg)s 96%%)"></div>
<div style="position: relative; width: 100%%; max-width: 1344px; margin: 0 auto; box-sizing: border-box; padding: max(150px, calc(360px - 20vw)) %(pad)s 0; display: flex; flex-direction: column; gap: 22px">
<div style="align-self: flex-start; display: flex; align-items: center; gap: 10px; background: rgba(11, 13, 16, 0.7); border: 1px solid #4a525e; border-radius: 999px; padding: 8px 16px; font-size: 14px; font-weight: 500">
<span aria-hidden="true" style="flex: none; width: 8px; height: 8px; border-radius: 50%%; background: var(--accent)"></span><span>%(pill)s</span>
</div>
<h1 style="margin: 0; max-width: 16em; font-family: %(head)s; font-weight: 700; font-size: clamp(32px, 4.6vw, 66px); line-height: 1.08; letter-spacing: -0.015em; text-wrap: balance">%(h1)s</h1>
<p style="margin: 0; max-width: 34em; font-size: clamp(17px, 1.4vw, 20px); line-height: 1.55; color: #e3e7ec">%(lead)s</p>
<div style="display: flex; flex-wrap: wrap; gap: 14px; padding-top: 6px">
%(b1)s
%(b2)s
</div>
<p style="margin: 0; font-size: 14px; color: #d0d6dd">%(meta)s</p>
%(picker)s
<div style="display: flex; flex-wrap: wrap; gap: 0 32px; margin-top: 18px; border-top: 1px solid rgba(242, 244, 246, 0.22)">
%(facts)s
</div>
</div>
</header>''' % dict(img=img(g["hero"]), alt=g["heroAlt"], load=load, pos=g.get("pos", "center"), top=g.get("top", "0"), hh=g.get("hh", "100%"), bg=BG, pad=PAD,
                    pill=g["pill"], head=HEAD, h1=g["h1"], lead=g["lead"], b1=download(g["game"]),
                    b2=button(g["repo"], t("Source on GitHub", "Код на GitHub") if g["game"] == "dp1" else t("Page on GitHub", "Сторінка на GitHub"), False, I_OUT), meta=g["meta"], facts=facts, picker=picker())


def wrap(inner, sid=None, gap=44):
    return ('<section%s style="width: 100%%; max-width: 1344px; margin: 0 auto; box-sizing: border-box; padding: clamp(56px, 6.700vw, 96px) %s 0; display: flex; flex-direction: column; gap: %dpx">\n%s\n</section>'
            % ((' id="%s"' % sid) if sid else "", PAD, gap, inner))


def gallery(items, note=None):
    figs = "\n".join('<figure style="margin: 0; display: flex; flex-direction: column; gap: 10px">%s<figcaption style="font-size: 14px; color: %s">%s</figcaption></figure>'
                     % (shot(key, alt), MUTED, cap) for key, alt, cap in items)
    s = '<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(min(320px, 100%%), 1fr)); gap: 20px">\n%s\n</div>' % figs
    if note:
        s += '\n<p style="margin: 0; font-size: 14px; color: %s">%s</p>' % (MUTED, note)
    return s


def steps(items):
    return ('<ol style="margin: 0; padding: 0; list-style: none; display: grid; grid-template-columns: repeat(auto-fit, minmax(min(280px, 100%), 1fr)); gap: 20px">\n'
            + "\n".join(step(n, a, b) for n, (a, b) in enumerate(items, 1)) + "\n</ol>")


def after_steps(game, note):
    return ('<div style="display: flex; flex-wrap: wrap; align-items: center; gap: 16px 28px">%s<span style="font-size: 15px; color: %s; max-width: 40em">%s</span></div>'
            % (download(game), MUTED, note))


def rows(items):
    return '<div style="display: flex; flex-direction: column; gap: clamp(40px, 5vw, 72px)">\n' + "\n".join(items) + "\n</div>"


def game_dp1():
    g = dict(game="dp1", hero="hero1", heroAlt=t("Emily in a shot taken with the photo mode", "Емілі в кадрі, зробленому у фоторежимі"), pos="70% 18%", repo=R1,
             pill=t("Version ", "Версія ") + ver("dp1") + t(" · stable · Steam and GOG", " · стабільна · Steam і GOG"),
             h1=t("Deadly Premonition as it should have been", "Deadly Premonition, якою вона мала бути"),
             lead=t("One archive in the game's folder instead of five separate mods. Stability, up to 180 frames a second, your monitor's resolution and a full settings menu on F10.",
                    "Один архів у теці гри замість п'яти окремих модів. Стабільність, до 180 кадрів за секунду, роздільність вашого монітора й повне меню налаштувань на F10."),
             meta=t("Windows, Steam Deck and Linux · game version 1.01b · free, open source (MIT)",
                    "Windows, Steam Deck і Linux · версія гри 1.01b · безкоштовно, відкритий код (MIT)"),
             facts=[("180", t("frames a second, with the game at its right speed", "кадрів за секунду, з правильною швидкістю гри")),
                    ("F10", t("every setting right inside the game", "усі налаштування просто у грі")),
                    (t("Steam and GOG", "Steam і GOG"), t("the fix recognises your version by itself", "фікс сам розпізнає вашу версію")),
                    ("UA · EN", t("the menu in Ukrainian and English", "меню українською й англійською"))])
    feats = rows([
        feature_row("prologue", t("The game with its counter: 180 frames a second", "Гра з лічильником: 180 кадрів за секунду"),
                    t("Stable and smooth", "Стабільно і плавно"),
                    t("The known crashes and freezes of the PC version are fixed. Physics, animation and timers are made ready for a high frame rate, so the game does not speed up.",
                      "Виправлено відомі вильоти й зависання ПК-версії. Фізика, анімації й таймери розраховані на високу частоту кадрів, тож гра не прискорюється."),
                    [t("Crashes and freezes", "Вильоти й зависання"), t("Up to 180 frames a second", "До 180 кадрів за секунду"),
                     t("A counter of frames and frame time", "Лічильник кадрів і часу кадру")], False),
        feature_row("mhome", t("The first page of the new F10 menu", "Головна сторінка нового меню F10"),
                    t("A new menu on F10", "Нове меню на F10"),
                    t("Drawn anew for version 1.0: every setting is over the game itself, with a plain description beside it. Most of the graphics change at once.",
                      "Намальоване наново для версії 1.0: усі налаштування просто поверх гри, поруч із кожним зрозумілий опис. Більшість графіки змінюється одразу."),
                    [t("Eight sections, search on Ctrl+F", "Вісім розділів, пошук на Ctrl+F"), t("Basic, all or only changed settings", "Основні, усі або лише змінені налаштування"),
                     t("Mouse, keyboard and gamepad", "Миша, клавіатура й ґеймпад")], True),
        feature_row("mgraphics", t("The graphics section of the menu", "Розділ меню з графікою"),
                    t("A picture for your monitor", "Картинка під ваш монітор"),
                    t("Any resolution, a borderless window with instant Alt+Tab, sharp distant textures without shimmer.",
                      "Будь-яка роздільність, вікно без рамки з миттєвим Alt+Tab, чіткі далекі текстури без мерехтіння."),
                    [t("Your monitor's resolution, a borderless window", "Роздільність монітора, вікно без рамки"), t("HBAO, SMAA, sharpening", "HBAO, SMAA, різкість"),
                     t("The look and the scene cameras of the Xbox 360", "Вигляд і камери сцен, як на Xbox 360")], False),
        feature_row("mcontrols", t("The Controls section of the menu", "Розділ меню «Керування»"),
                    t("Controls that listen", "Керування, яке слухається"),
                    t("The game switches between keyboard and gamepad by itself, and the layout can be tuned to your taste.",
                      "Гра сама перемикається між клавіатурою й ґеймпадом, а розкладку можна підлаштувати під себе."),
                    [t("Xbox, DualSense and DualShock gamepads", "Ґеймпади Xbox, DualSense і DualShock"), t("Aim on L2, fire on R2", "Приціл на L2, постріл на R2"),
                     t("Vibration and stick settings", "Вібрація й налаштування стіків")], True),
        feature_row("mmods", t("The Mods section of the menu", "Розділ меню «Моди»"),
                    t("Mods without touching the game's files", "Моди, які не чіпають файлів гри"),
                    t("Every folder in UltimateFix\\mods becomes a mod: translations, textures, game files. Texture mods switch on and off without restarting the game.",
                      "Кожна тека в UltimateFix\\mods стає модом: переклади, текстури, файли гри. Моди з текстурами вмикаються й вимикаються без перезапуску гри."),
                    [t("Order, pictures and descriptions", "Порядок, картинки й описи"), t("Only game files: programs and scripts are refused", "Лише файли гри: програми й скрипти відхиляються"),
                     t("Updates from the mod's GitHub page", "Оновлення зі сторінки мода на GitHub")], False),
        feature_row("online", t("Online: York and another player on the road", "Онлайн: Йорк та інший гравець на дорозі"),
                    t("Greenvale for up to four", "Ґрінвейл до чотирьох гравців"),
                    t("An experiment we are testing now. Start a server or join by address: everyone sees the others nearby, in their suits and in their cars. The shared story is off until you turn it on.",
                      "Експеримент, який зараз тестуємо. Створіть сервер або приєднайтеся за адресою: інших видно поруч, у їхніх костюмах і машинах. Спільна історія вимкнена, доки ви її не ввімкнете."),
                    [t("The story together, with a save of its own", "Історія разом, з окремим збереженням"), t("Rides, races, friendly fire", "Поїздки, перегони, вогонь по своїх"),
                     t("Only numbers and chat text go between the games", "Між іграми йдуть лише числа й текст чату")], True),
    ])
    more = grid([
        card("camera", t("Photo mode", "Фоторежим"),
             t("A free camera, tilt and field of view for a shot of your own from Greenvale.", "Вільна камера, нахил і поле зору, щоб зробити власний кадр із Ґрінвейла.")),
        card("globe", t("A world that does not vanish round the corner", "Світ, який не зникає за рогом"),
             t("The draw distance of buildings, objects and models is set with sliders, and the change shows at once.",
               "Дальність промальовування будівель, предметів і моделей налаштовується повзунками, і зміни видно одразу.")),
        card("tool", t("A panel of statistics", "Панель статистики"),
             t("Frames a second, frame time and its graph. Place, size and look are yours to choose.", "Кадри за секунду, час кадру і його графік. Місце, розмір і вигляд обираєте ви.")),
        card("pencil", t("Quest editor", "Редактор завдань"),
             t("Your own quests as data files, with no third-party code.", "Власні завдання як файли даних, без чужого коду.")),
        card("film", t("Scene cameras of the Xbox 360", "Камери сцен з Xbox 360"),
             t("Scenes get back the camera angles of the console version.", "У сценах повернулися ракурси консольної версії."), t("experimental", "експеримент")),
        card("screen", t("Steam Deck and Linux", "Steam Deck і Linux"),
             t("Works through Proton just as on Windows.", "Працює через Proton так само, як на Windows.")),
    ])
    shots = gallery([
        ("emily", t("A shot from the photo mode", "Кадр із фоторежиму"), t("Photo mode: a shot taken in the game", "Фоторежим: кадр, зроблений у грі")),
        ("mhome", t("The first page of the F10 menu", "Головна сторінка меню F10"), t("The new F10 menu, version 1.0", "Нове меню F10, версія 1.0")),
        ("mmulti", t("The lobby of the multiplayer", "Лобі мультиплеєра"), t("The multiplayer's lobby (experimental)", "Лобі мультиплеєра (експеримент)")),
    ])
    inst = steps([
        (t("Download", "Завантажте"), t("Take the newest UltimateFIXDP archive and make a copy of ", "Візьміть найновіший архів UltimateFIXDP і зробіть копію ") + code("savedata\\dp.sav") + "."),
        (t("Copy", "Скопіюйте"), t("Put ", "Покладіть ") + code("X3DAudio1_7.dll") + t(" and the ", " і теку ") + code("UltimateFix") + t(" folder next to ", " поруч із ") + code("DP.exe") + "."),
        (t("Play", "Грайте"), t("Start the game as usual and press F10: every setting is there.", "Запустіть гру як завжди й натисніть F10: там усі налаштування.")),
    ])
    faq = grid([
        qa(t("Which version of the game do I need?", "Яка версія гри потрібна?"),
           t("1.01b from Steam or GOG. The fix recognises which one you have.", "1.01b зі Steam або GOG. Фікс сам розпізнає, яка з них у вас.")),
        qa(t("Do I need DPfix or other fixes?", "Чи потрібні DPfix та інші фікси?"),
           t("No. Do not combine it with DPfix or DPStabilityFix: UltimateFIXDP replaces them.", "Ні. Не поєднуйте з DPfix і DPStabilityFix: UltimateFIXDP їх замінює.")),
        qa(t("What happens to my saves?", "Що буде зі збереженнями?"),
           t("They stay yours and keep working. Before the first start, make a copy of ", "Вони лишаються вашими й працюють далі. Перед першим запуском зробіть копію ") + code("savedata\\dp.sav") + "."),
        qa(t("How do I remove the fix?", "Як прибрати фікс?"),
           t("Delete ", "Видаліть ") + code("X3DAudio1_7.dll") + t(" from the game's folder. The fix does not change the game's files.", " з теки гри. Файлів гри фікс не змінює.")),
    ], 420)
    return "\n".join([
        hero(g, True),
        wrap(section_head(t("Features", "Можливості"), t("Everything the PC version lacked", "Усе, чого бракувало ПК-версії"),
                          t("Every fix was made after reading the game's code and comparing it with the Xbox 360 original.",
                            "Кожне виправлення зроблене після розбору коду гри й порівняння з оригіналом для Xbox 360.")) + "\n" + feats, "features"),
        wrap(section_head(t("And more", "А ще"), t("More than fixes", "Більше, ніж виправлення")) + "\n" + more),
        wrap(section_head(t("Screenshots", "Знімки"), t("How it looks in the game", "Так це виглядає у грі")) + "\n" + shots, "shots"),
        wrap(section_head(t("Install", "Встановлення"), t("A minute, and you can play", "Хвилина, і можна грати")) + "\n" + inst + "\n" +
             after_steps("dp1", t("For DualSense, turn Steam Input off for the game.", "Для DualSense вимкніть Steam Input для гри.")), "install"),
        wrap(section_head(t("Questions", "Питання"), t("The main things in brief", "Коротко про головне")) + "\n" + faq, "faq", 28),
        other("dp2", "d2hub", t("The menu of Deadly Premonition 2 with the UltimateFIX section", "Меню Deadly Premonition 2 з розділом UltimateFIX"),
              t("There is a fix for Deadly Premonition 2 too", "Є фікс і для Deadly Premonition 2"),
              t("Keyboard and mouse, display settings, world fixes. A public test, version ", "Клавіатура й миша, налаштування екрана, виправлення світу. Публічний тест, версія ") + ver("dp2") + ".",
              t("Show the second game", "Показати другу гру")),
    ])


def status(label, text, dot):
    return '''<div style="background: %s; border: 1px solid %s; border-radius: 14px; padding: 24px; display: flex; flex-direction: column; gap: 12px; min-width: 0">
<div style="display: flex; align-items: center; gap: 10px; font-size: 16px; font-weight: 600"><span aria-hidden="true" style="flex: none; width: 10px; height: 10px; border-radius: 50%%; %s"></span><span>%s</span></div>
<p style="margin: 0; font-size: 15px; line-height: 1.6; color: %s">%s</p>
</div>''' % (PANEL, LINE, dot, label, MUTED, text)


def game_dp2():
    g = dict(game="dp2", hero="d2keys", heroAlt=t("Playing from the keyboard: the prompt shows your key", "Гра з клавіатури: підказка показує вашу клавішу"),
             pos="center", top="-16%", hh="116%", repo=R2,
             pill=t("Version ", "Версія ") + ver("dp2") + t(" · public test · Steam", " · публічний тест · Steam"),
             h1=t("Deadly Premonition 2 with keyboard and mouse", "Deadly Premonition 2 з клавіатурою й мишею"),
             lead=t("One archive extracted into the game's folder. Keyboard controls, resolution and a frame limit, world fixes, and every setting lives in the game's own menu.",
                    "Один архів, розпакований у теку гри. Керування з клавіатури, роздільність і ліміт кадрів, виправлення світу, а всі налаштування живуть у меню самої гри."),
             meta=t("Windows, Steam · free · the fix does not change the game's files", "Windows, Steam · безкоштовно · файлів гри фікс не змінює"),
             facts=[("WASD", t("keyboard and mouse without a gamepad", "клавіатура й миша без ґеймпада")),
                    ("F4", t("photo mode with a free camera", "фоторежим із вільною камерою")),
                    ("F8", t("compare the picture with the original", "порівняння картинки з оригінальною")),
                    ("UA · EN", t("the fix's texts in two languages", "тексти фіксу двома мовами"))])
    feats = rows([
        feature_row("d2hub", t("The UltimateFIX diamond in the game's settings", "Ромб UltimateFIX у налаштуваннях гри"),
                    t("Settings in the game's own menu", "Налаштування в меню самої гри"),
                    t("The fix adds a section of its own to the game's settings: six pages of native rows, with no separate windows.",
                      "Фікс додає власний розділ до налаштувань гри: шість сторінок рідними рядками, без окремих вікон."),
                    [t("Six sections in the game's menu", "Шість розділів у меню гри"), t("Presets of settings", "Набори налаштувань"),
                     t("An update check that downloads nothing by itself", "Перевірка оновлень, яка сама нічого не завантажує")], False),
        feature_row("d2screen", t("The Display and graphics section in the game", "Розділ «Екран і графіка» у грі"),
                    t("Display and graphics", "Екран і графіка"),
                    t("The port gives almost no picture settings. Now they are there.", "Порт майже не дає налаштувань картинки. Тепер вони є."),
                    [t("Resolution and window mode with a confirmation", "Роздільність і режим вікна з підтвердженням"),
                     t("Frame limit, V-Sync, field of view", "Ліміт кадрів, V-Sync, поле зору"),
                     t("Anti-aliasing, shadows, filtering, reflections", "Згладжування, тіні, фільтрація, відбиття")], True),
    ])
    more = grid([
        card("pad", t("Controls", "Керування"),
             t("Every key can be rebound; the game's prompts show what you really press: keyboard, Xbox, PlayStation or Switch. DualSense with adaptive triggers.",
               "Кожну клавішу можна перепризначити; підказки гри показують те, що ви справді тиснете: клавіатура, Xbox, PlayStation чи Switch. DualSense з адаптивними тригерами.")),
        card("globe", t("World and game", "Світ і гра"),
             t("Shadows of buildings, power lines between poles that no longer vanish, corrected terrain, dialogue text speed, skipping the logos.",
               "Тіні від будівель, дроти між стовпами не зникають, виправлений рельєф, швидкість тексту діалогів, пропуск логотипів.")),
        card("tool", t("More than a fix", "Більше, ніж фікс"),
             t("Photo mode on F4, your own quests with an editor in the menu, and data-only mods: texts and pictures, with no third-party code.",
               "Фоторежим на F4, власні завдання з редактором у меню і моди лише з даних: тексти й картинки, без чужого коду."), t("partly experimental", "частково експеримент")),
        card("users", t("Multiplayer", "Мультиплеєр"),
             t("Your own server for Windows or Linux, shared time and weather, a role-play mode. An early test: copy your saves first.",
               "Власний сервер для Windows або Linux, спільні час і погода, рольовий режим. Рання проба: спершу скопіюйте збереження."), t("experimental", "експеримент")),
    ], 260)
    st = grid([
        status(t("Seen in the game", "Бачено у грі"),
               t("Starting with the fix, keyboard and mouse, button pictures, the UltimateFIX menu, DualSense and adaptive triggers, photo mode filters, the performance panel, lamp shadows, save copies.",
                 "Запуск із фіксом, клавіатура й миша, зображення кнопок, меню UltimateFIX, DualSense й адаптивні тригери, фільтри фоторежиму, панель продуктивності, тіні ламп, копії збережень."),
               "background: #f2f4f6"),
        status(t("Not yet seen in the game", "Ще не бачено у грі"),
               t("Picture effects (sun rays, bloom, auto exposure), tree detail, custom quests. Everything new since 0.12.1: the short graphics menu, quests in the game's journal, the new multiplayer. Its server passed automatic tests, but two people have not tried it in the game.",
                 "Ефекти картинки (промені сонця, відблиски, автоекспозиція), деталізація дерев, власні завдання. Усе нове після 0.12.1: коротке меню графіки, завдання в журналі гри, новий мультиплеєр. Його сервер пройшов автоматичні тести, але вдвох у грі його ще не пробували."),
               "background: #7d8693"),
        status(t("Nobody has tried", "Ніхто не пробував"),
               t("Steam Deck and Proton; AMD graphics cards. There are no reports, good or bad.", "Steam Deck і Proton; відеокарти AMD. Звітів немає: ні добрих, ні поганих."),
               "border: 2px solid #7d8693; box-sizing: border-box"),
    ])
    shots = gallery([
        ("d2keys", t("Playing from the keyboard", "Гра з клавіатури"), t("Prompts show the keys you press", "Підказки показують клавіші, які ви тиснете")),
        ("d2hub", t("The fix's menu in the game's settings", "Меню фіксу в налаштуваннях гри"), t("The UltimateFIX diamond in the game's settings", "Ромб UltimateFIX у налаштуваннях гри")),
        ("d2screen", t("The Display and graphics section", "Розділ «Екран і графіка»"), t("Display and graphics in the game's native rows", "Екран і графіка рідними рядками гри")),
    ], t("The game in the screenshots runs with a Ukrainian fan translation; the fix's own texts come in English and Ukrainian.",
         "Гра на знімках з українським фанатським перекладом; тексти самого фіксу є англійською й українською."))
    inst = steps([
        (t("Download", "Завантажте"), t("Take the newest UltimateFIXDP2 archive. The mod loader is already inside.", "Візьміть найновіший архів UltimateFIXDP2. Завантажувач модів уже всередині.")),
        (t("Extract", "Розпакуйте"), t("Everything into the game's folder, where ", "Усе в теку гри, де лежить ") + code("DeadlyPremonition2.exe") + t(" is, and agree to replace files.", ", і погодьтеся на заміну файлів.")),
        (t("Play", "Грайте"), t("The first start takes a few minutes. Then: the game's menu, Settings, the UltimateFIX diamond.", "Перший запуск триває кілька хвилин. Далі: меню гри, Налаштування, ромб UltimateFIX.")),
    ])
    faq = grid([
        qa(t("What does \"public test\" mean?", "Що означає «публічний тест»?"),
           t("Part of the features has been seen in the game, part has not yet. The list above is honest, and a report from your system helps to shorten it.",
             "Частину можливостей уже бачено у грі, частину ще ні. Перелік вище чесний, а звіт із вашої системи допоможе його скоротити.")),
        qa(t("I had Sui's hack installed", "У мене стояв Sui's hack"),
           t("Delete ", "Видаліть ") + code("BepInEx\\plugins\\SuisHack.dll") + t(": the two fixes steer the same things.", ": два фікси керують тим самим.")),
        qa(t("A black screen at the first start", "Чорний екран на першому запуску"),
           t("That is expected: the first start takes a few minutes while the mod loader prepares its files.", "Так і має бути: перший запуск триває кілька хвилин, поки завантажувач модів готує файли.")),
        qa(t("Something went wrong", "Щось пішло не так"),
           t("Start the game holding the left Shift: the fix is off for that start. To remove it, delete ", "Запустіть гру, тримаючи лівий Shift: фікс на цей запуск вимкнеться. Щоб прибрати його, видаліть ") + code("BepInEx\\plugins\\UltimateFIXDP2") + "."),
        qa(t("How do we play together?", "Як грати разом?"),
           t("One person runs the server (a separate archive, ", "Хтось один запускає сервер (окремий архів ") + code("DP2MPServer") + t(", on the ", " на ")
           + '<a href="%s/releases/latest" target="_blank" rel="noopener">%s</a>' % (R2, t("release page", "сторінці релізу"))
           + t("); everybody installs the same version of the fix and connects by address: title menu, MULTIPLAYER.", "); усі ставлять ту саму версію фіксу й підключаються за адресою: головне меню, МУЛЬТИПЛЕЄР.")),
        qa(t("Can another player send me a virus?", "Чи може інший гравець передати мені вірус?"),
           t("The multiplayer has no way to pass files or programs: the server accepts only known kinds of messages and checks each one, and the connection is encrypted. The server's owner does receive the password you sign in with there, so use one you use nowhere else.",
             "Мультиплеєр не має способу передавати файли чи програми: сервер приймає лише відомі типи повідомлень і перевіряє кожне, а з'єднання шифрується. Пароль, з яким ви входите на сервер, його власник отримує, тож візьміть такий, якого більше ніде не використовуєте.")),
    ], 420)
    return "\n".join([
        hero(g, False),
        wrap(section_head(t("Features", "Можливості"), t("Four areas, one archive", "Чотири напрями, один архів"),
                          t("Everything is switched on in the game's own settings menu. Cheats and experimental parts are off by default.",
                            "Усе вмикається у власному меню налаштувань гри. Чити й експериментальні частини типово вимкнені.")) + "\n" + feats + "\n" + more, "dp2-features"),
        wrap(section_head(t("Honestly", "Чесно"), t("What has been seen in the game and what has not", "Що бачено у грі, а що ні"),
                          t("\"Seen in the game\" means a person saw it in the running game. Everything else needs checking; that is what the test is for.",
                            "«Бачено у грі» означає, що людина бачила це в запущеній грі. Усе інше треба перевірити; для цього й потрібен тест.")) + "\n" + st),
        wrap(section_head(t("Screenshots", "Знімки"), t("How it looks in the game", "Так це виглядає у грі")) + "\n" + shots, "dp2-shots"),
        wrap(section_head(t("Install", "Встановлення"), t("Extract one archive", "Розпакуйте один архів")) + "\n" + inst + "\n" +
             after_steps("dp2", t("To remove the fix, delete one folder.", "Щоб прибрати фікс, видаліть одну теку.")), "dp2-install"),
        wrap(section_head(t("Questions", "Питання"), t("The main things in brief", "Коротко про головне")) + "\n" + faq, "dp2-faq", 28),
        other("dp1", "emily", t("A shot from the photo mode of the first game", "Кадр із фоторежиму першої гри"),
              t("There is a fix for the first Deadly Premonition too", "Є фікс і для першої Deadly Premonition"),
              t("Stability, up to 180 frames a second, your monitor's resolution. Stable version ", "Стабільність, до 180 кадрів за секунду, роздільність вашого монітора. Стабільна версія ") + ver("dp1") + ".",
              t("Show the first game", "Показати першу гру")),
    ])


def other(game, key, alt, name, line, label):
    return '''<section class="needs-js" style="width: 100%%; max-width: 1344px; margin: 0 auto; box-sizing: border-box; padding: clamp(56px, 6.700vw, 96px) %s 0">
<div style="background: %s; border: 1px solid %s; border-radius: 18px; overflow: hidden; display: flex; flex-wrap: wrap; align-items: stretch">
<img src="%s" alt="%s" width="1440" height="810" loading="lazy" decoding="async" style="flex: 1 1 360px; min-width: 0; width: 100%%; height: auto; max-height: 300px; object-fit: cover; display: block">
<div style="flex: 1.200 1 380px; min-width: 0; box-sizing: border-box; padding: clamp(24px, 3.300vw, 48px); display: flex; flex-direction: column; justify-content: center; gap: 14px">
%s
<h2 style="margin: 0; font-family: %s; font-weight: 600; font-size: clamp(22px, 2.100vw, 30px); line-height: 1.2">%s</h2>
<p style="margin: 0; font-size: 16px; line-height: 1.6; color: %s">%s</p>
<button type="button" class="btn" data-pick="%s" data-go="top" style="align-self: flex-start; min-height: 50px; padding: 0 24px; border-radius: 10px; border: 1px solid #5a6370; background: transparent; color: %s; font-family: inherit; font-size: 16px; font-weight: 600; cursor: pointer">%s</button>
</div>
</div>
</section>''' % (PAD, PANEL, LINE, img(key), alt, kicker(t("One project, both games", "Один проєкт, обидві гри")), HEAD, name, MUTED, line, game, TEXT, label)


def tab(game, label, sub):
    return ('<button type="button" class="tab" data-pick="%s" aria-pressed="%s" style="display: flex; flex-direction: column; align-items: flex-start; gap: 2px; min-height: 48px; box-sizing: border-box; padding: 7px 18px; '
            'border-radius: 9px; border: 0; cursor: pointer; font-family: inherit; text-align: left">'
            '<span style="font-size: 15px; font-weight: 600; line-height: 1.2">%s</span><span style="font-size: 12px; line-height: 1.2; opacity: 0.86">%s</span></button>'
            % (game, "true" if game == "dp1" else "false", label, sub))


def nav():
    def link(sec, text):
        return '<a href="#%s" data-sec="%s" style="color: %s; text-decoration: none; font-size: 15px; font-weight: 500; padding: 12px 2px">%s</a>' % (sec, sec, TEXT, text)
    if LANG == "uk":
        langs = 'UA · <a href="../" data-lang-link="en" hreflang="en" lang="en" style="color: %s">EN</a>' % TEXT
    else:
        langs = '<a href="uk/" data-lang-link="uk" hreflang="uk" lang="uk" style="color: %s">UA</a> · EN' % TEXT
    return '''<nav aria-label="%s" style="position: absolute; top: 0; left: 0; right: 0; z-index: 2">
<div style="max-width: 1344px; margin: 0 auto; box-sizing: border-box; padding: 18px %s; display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px 28px">
<a href="#top" style="display: flex; align-items: center; gap: 12px; color: %s; text-decoration: none"><img src="%slogo.png" alt="" width="40" height="40" style="width: 40px; height: 40px; border-radius: 9px"><span style="font-family: %s; font-weight: 700; font-size: 18px">UltimateFIX</span></a>
<div class="needs-js" role="group" aria-label="%s" style="display: flex; gap: 4px; padding: 4px; border-radius: 13px; background: rgba(11, 13, 16, 0.72); border: 1px solid #4a525e">
%s
%s
</div>
<div style="display: flex; flex-wrap: wrap; align-items: center; gap: 4px 24px">
%s
%s
%s
%s
<span style="font-size: 14px; font-weight: 600; color: %s; padding-left: 6px">%s</span>
</div>
</div>
</nav>''' % (t("Main navigation", "Головна навігація"), PAD, TEXT, ROOT, HEAD, t("The game this page shows", "Гра, яку показує сторінка"),
             tab("dp1", "Deadly Premonition", "The Director's Cut"), tab("dp2", "Deadly Premonition 2", "A Blessing in Disguise"),
             link("features", t("Features", "Можливості")), link("shots", t("Screenshots", "Знімки")),
             link("install", t("Install", "Встановлення")), link("faq", t("Questions", "Питання")), TEXT, langs)


def footer():
    flag = ('<svg role="img" aria-label="%s" width="24" height="16" viewBox="0 0 24 16" style="flex: none; border-radius: 2px">'
            '<rect width="24" height="8" fill="#0057b7"></rect><rect y="8" width="24" height="8" fill="#ffd700"></rect></svg>' % t("Flag of Ukraine", "Прапор України"))
    ext = ' target="_blank" rel="noopener"'
    return '''<footer style="margin-top: clamp(64px, 7.800vw, 112px); border-top: 1px solid %(line)s">
<div style="max-width: 1344px; margin: 0 auto; box-sizing: border-box; padding: 36px %(pad)s 44px; display: flex; flex-wrap: wrap; justify-content: space-between; gap: 20px 48px; font-size: 14px; color: %(muted)s">
<div style="display: flex; flex-direction: column; gap: 12px; min-width: 0">
<div style="display: flex; align-items: center; gap: 12px; color: %(text)s; font-weight: 600">%(flag)s<span>%(made)s</span></div>
<div style="display: flex; flex-wrap: wrap; gap: 8px 24px"><a href="%(r1)s"%(ext)s>%(g1)s</a><a href="%(r2)s"%(ext)s>%(g2)s</a><a href="%(root)sanalysis.html">%(an)s</a></div>
<div style="display: flex; flex-wrap: wrap; gap: 8px 24px"><a href="https://t.me/LittleBitUA"%(ext)s>Telegram</a><a href="https://www.youtube.com/@UA_LittleBit"%(ext)s>YouTube</a><a href="https://github.com/LittleBitUA"%(ext)s>GitHub</a></div>
</div>
<p style="margin: 0; max-width: 46em; line-height: 1.6">%(legal)s</p>
</div>
</footer>''' % dict(line=LINE, pad=PAD, muted=MUTED, text=TEXT, flag=flag, ext=ext, r1=R1, r2=R2, root=ROOT,
                    made=t("Made in Ukraine · by «Little Bit»", "Made in Ukraine · спілка «Little Bit»"),
                    g1=t("UltimateFIXDP on GitHub", "UltimateFIXDP на GitHub"), g2=t("UltimateFIXDP2 on GitHub", "UltimateFIXDP2 на GitHub"),
                    an=t("How the first game was fixed: the analysis", "Як виправлялася перша гра: аналіз"),
                    legal=t("You need your own copy of each game. A fan project, not affiliated with Access Games, Toybox Inc., White Owls Inc. or Rising Star Games; all rights to the games belong to their owners. "
                            "The first game's fix is under the MIT licence; the second game's archive carries other authors' files under their own licences.",
                            "Потрібна ваша власна копія кожної гри. Проєкт фанатський і не пов'язаний з Access Games, Toybox Inc., White Owls Inc. та Rising Star Games; усі права на ігри належать їхнім власникам. "
                            "Фікс першої частини поширюється за ліцензією MIT; архів для другої частини містить файли інших авторів під їхніми ліцензіями."))


META = {
    "en": dict(
        url=SITE, locale="en_US", other="uk_UA",
        title="Deadly Premonition 1 and 2 PC fixes: crashes, resolution, FPS, controls | UltimateFIX",
        desc="Free fixes for both Deadly Premonition games on PC. The Director's Cut (Steam and GOG): crashes, resolution, frame rate, controller. Deadly Premonition 2 (Steam): keyboard and mouse, display settings, world fixes; a public test.",
        social="Both Deadly Premonition games, repaired for the PC",
        desc2="A free mod for Deadly Premonition 2: A Blessing in Disguise on PC (Steam): keyboard and mouse controls, resolution and frame limit, world fixes, settings inside the game's own menu. A public test version.",
        alt1="Deadly Premonition PC fix", alt2="Deadly Premonition 2 PC fix",
        keywords="Deadly Premonition PC fix, Deadly Premonition Director's Cut fix, Deadly Premonition crash fix, Deadly Premonition resolution fix, Deadly Premonition 60 fps, Deadly Premonition widescreen, Deadly Premonition controller fix, Deadly Premonition DualSense, Deadly Premonition Steam Deck, Deadly Premonition GOG fix, Deadly Premonition mod, Deadly Premonition multiplayer, DPfix alternative, Deadly Premonition 2 PC fix, Deadly Premonition 2 keyboard and mouse, Deadly Premonition 2 mod, A Blessing in Disguise fix, UltimateFIXDP, UltimateFIXDP2, UltimateFIX, Greenvale, Little Bit"),
    "uk": dict(
        url=SITE + "uk/", locale="uk_UA", other="en_US",
        title="Фікси Deadly Premonition 1 і 2 для ПК: вильоти, роздільність, FPS, керування | UltimateFIX",
        desc="Безкоштовні фікси обох Deadly Premonition на ПК. The Director's Cut (Steam і GOG): вильоти, роздільність, частота кадрів, ґеймпад. Deadly Premonition 2 (Steam): клавіатура й миша, налаштування екрана, виправлення світу; публічний тест.",
        social="Обидві Deadly Premonition, полагоджені для ПК",
        desc2="Безкоштовний мод для Deadly Premonition 2: A Blessing in Disguise на ПК (Steam): керування клавіатурою й мишею, роздільність і ліміт кадрів, виправлення світу, налаштування в меню самої гри. Публічна тестова версія.",
        alt1="Фікс Deadly Premonition для ПК", alt2="Фікс Deadly Premonition 2 для ПК",
        keywords="фікс Deadly Premonition, Deadly Premonition виліт, Deadly Premonition не запускається, Deadly Premonition роздільність, Deadly Premonition 60 fps, Deadly Premonition геймпад, Deadly Premonition DualSense, Deadly Premonition Steam Deck, Deadly Premonition GOG, Deadly Premonition українізатор, Deadly Premonition мультиплеєр, моди Deadly Premonition, фікс Deadly Premonition 2, Deadly Premonition 2 клавіатура й миша, мод Deadly Premonition 2, UltimateFIXDP, UltimateFIXDP2, UltimateFIX, Ґрінвейл, Little Bit"),
}


def esc(s):
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")


def plain(s):
    return re.sub(r"<[^>]+>", "", s)


def ld(obj):
    return '<script type="application/ld+json">%s</script>' % json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def head():
    m = META[LANG]
    image = SITE + "og-image.jpg?v=0931"

    def app(name, alt, desc, url, repo, version, game, mit):
        d = {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": name, "alternateName": alt, "description": desc,
             "applicationCategory": "GameApplication", "applicationSubCategory": "Game mod", "operatingSystem": "Windows, SteamOS, Linux (Proton)",
             "url": url, "inLanguage": LANG, "downloadUrl": repo + "/releases/latest", "softwareVersion": version, "isAccessibleForFree": True, "image": image,
             "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "author": {"@type": "Person", "name": "Dmytro Bidlov"},
             "publisher": {"@type": "Organization", "name": "Little Bit", "url": "https://t.me/LittleBitUA"},
             "about": {"@type": "VideoGame", "name": game, "gamePlatform": "PC"}}
        if mit:
            d["license"] = "https://opensource.org/licenses/MIT"
        return d
    faq = {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": LANG,
           "mainEntity": [{"@type": "Question", "name": plain(q), "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in FAQ]}
    # A reader whose browser (or earlier choice) is Ukrainian is taken from "/" to "/uk/" once; a choice made by hand is kept.
    redirect = ("<script>(function(){try{var s=localStorage.getItem('lang');var uk=s?s==='uk':(navigator.language||'').toLowerCase().indexOf('uk')===0;"
                "if(uk)location.replace('uk/'+location.hash)}catch(e){}})();</script>\n") if LANG == "en" else ""
    return '''<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>%(title)s</title>
<meta name="description" content="%(desc)s">
<meta name="keywords" content="%(keywords)s">
<meta name="author" content="Dmytro Bidlov (Little Bit)">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="%(bg)s">
<link rel="canonical" href="%(url)s">
<link rel="alternate" hreflang="en" href="%(site)s">
<link rel="alternate" hreflang="uk" href="%(site)suk/">
<link rel="alternate" hreflang="x-default" href="%(site)s">
<meta property="og:type" content="website">
<meta property="og:url" content="%(url)s">
<meta property="og:site_name" content="UltimateFIX">
<meta property="og:title" content="%(social)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:image" content="%(image)s">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="UltimateFIX: Deadly Premonition, repaired for the PC">
<meta property="og:locale" content="%(locale)s">
<meta property="og:locale:alternate" content="%(other)s">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="%(social)s">
<meta name="twitter:description" content="%(desc)s">
<meta name="twitter:image" content="%(image)s">
%(ld1)s
%(ld2)s
%(ld3)s
%(redirect)s<script>document.documentElement.className='js'</script>
<link rel="icon" href="%(root)slogo.png" type="image/png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="%(fonts)s">
<link rel="stylesheet" href="%(root)slanding.css?v=%(asset)s">
<link rel="preload" as="image" href="%(hero)s">''' % dict(
        title=esc(m["title"]), desc=esc(m["desc"]), keywords=esc(m["keywords"]), bg=BG, url=m["url"], site=SITE, social=esc(m["social"]), image=image,
        locale=m["locale"], other=m["other"], redirect=redirect, root=ROOT, fonts=FONTS, asset=ASSET, hero=img("hero1"),
        ld1=ld(app("UltimateFIXDP", m["alt1"], m["desc"], m["url"], R1, V1, "Deadly Premonition: The Director's Cut", True)),
        ld2=ld(app("UltimateFIXDP2", m["alt2"], m["desc2"], m["url"] + "#dp2", R2, V2, "Deadly Premonition 2: A Blessing in Disguise", False)),
        ld3=ld(faq))


def page(lang):
    global LANG, ROOT
    LANG, ROOT = lang, ("../" if lang == "uk" else "")
    del FAQ[:]
    body = ('<div id="top" style="position: relative; background: %s; color: %s; font-family: %s; font-size: 17px; line-height: 1.5">\n' % (BG, TEXT, BODY)
            + nav() + "\n<main>\n"
            + '<div class="game" id="dp1" data-body="dp1">\n' + game_dp1() + "\n</div>\n"
            + '<div class="game" id="dp2" data-body="dp2">\n' + game_dp2() + "\n</div>\n</main>\n"
            + footer() + "\n</div>\n"
            + '<div id="lightbox" hidden><img alt=""><button type="button" aria-label="%s">×</button></div>\n' % t("Close", "Закрити")
            + '<script src="%slanding.js?v=%s"></script>' % (ROOT, ASSET))
    return '<!DOCTYPE html>\n<html lang="%s">\n<head>\n%s\n</head>\n<body data-game="dp1">\n%s\n</body>\n</html>\n' % (lang, head(), body)


def save(path, text):
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    io.open(path, "w", encoding="utf-8", newline="\n").write(text)


save("index.html", page("en"))
save("uk/index.html", page("uk"))
day = datetime.date.today().isoformat()
alt = '<xhtml:link rel="alternate" hreflang="en" href="%s"/><xhtml:link rel="alternate" hreflang="uk" href="%suk/"/>' % (SITE, SITE)
save("sitemap.xml", '''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">
<url><loc>%s</loc><lastmod>%s</lastmod>%s</url>
<url><loc>%suk/</loc><lastmod>%s</lastmod>%s</url>
<url><loc>%sanalysis.html</loc><lastmod>%s</lastmod></url>
</urlset>
''' % (SITE, day, alt, SITE, day, alt, SITE, day))
print("index.html and uk/index.html written, versions %s and %s" % (V1, V2))
