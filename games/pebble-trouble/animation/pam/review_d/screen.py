import json
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

root = Path(__file__).resolve().parents[2]
from functools import lru_cache

c = json.load(open(root / "mouse-choreography-scene1.json"))


def at(a, k):
    return 2 * (a[k + "_frame"] - c["origin"]["scene_frame"])


def ease(v):
    v = max(0, min(v, 1))
    return v * v * (3 - 2 * v)


def progress(i, m):
    return ease((i - at(m, "start")) / (at(m, "end") - at(m, "start")))


def mix(a, b, u):
    return tuple(round(x + (y - x) * u) for x, y in zip(a, b))


coords = {
    "rest": (295, 579),
    "newsletter": (940, 604),
    "newsletter_placed": (940, 115),
    "pebble_trouble_link": (936, 47),
}


def pointer(i):
    p = coords["rest"]
    for m in c["moves"]:
        if i >= at(m, "start"):
            p = mix(coords[m["from"]], coords[m["to"]], progress(i, m))
    return p


navy = "#142336"
white = "#fffdf7"
mint = "#92dfcd"
green = "#116558"
gold = "#ffcf53"
ink = "#172f43"
red = "#b44032"


@lru_cache(None)
def font(s, face):
    return ImageFont.truetype(
        "DejaVu" + {"b": "Sans-Bold", "r": "Sans", "s": "Serif-Bold"}[face] + ".ttf", s
    )


def screen(i):
    im = Image.new("RGB", (1280, 720), navy)
    d = ImageDraw.Draw(im)

    def t(x, y, msg, s, col=ink, face="b", anchor="lm"):
        d.text((x, y), msg, font=font(s, face), fill=col, anchor=anchor)

    def box(x, y, w, h, col, r=12):
        d.rounded_rectangle((x, y, x + w, y + h), r, col)

    def center(x, y, msg, s, col=ink, face="b"):
        t(x, y, msg, s, col, face, "mm")

    def star(x, y):
        d.polygon(
            [
                (x, y - 17),
                (x + 5, y - 5),
                (x + 17, y),
                (x + 5, y + 5),
                (x, y + 17),
                (x - 5, y + 5),
                (x - 17, y),
                (x - 5, y - 5),
            ],
            fill=gold,
        )

    def ball(x, y, r, col, txt):
        d.ellipse((x - r, y - r, x + r, y + r), fill=col, outline=white, width=4)
        center(x, y, txt, 32, navy)

    match = at(c["keys"][-1], "press") <= i
    title = i >= round(c["screen"][-1]["by"] * 30)
    if title:
        center(640, 117, "THE APPRENTICE’S BOARD", 23, mint)
        center(640, 244, "PEBBLE TROUBLE", 99, gold)
        for x in (503, 777):
            d.line((x, 552, 640, 383), white, 5)
            dx = 1 if x == 503 else -1
            xx = 640 - 42 * dx
            d.polygon([(xx, 433), (xx - 24 * dx, 444), (xx - 5 * dx, 462)], white)
        ball(640, 383, 47, gold, "C")
        for x, letter in [(503, "A"), (777, "B")]:
            ball(x, 552, 47, "#98cdf9", letter)
    else:
        star(53, 43)
        t(88, 44, "Study desk", 28, white)
        box(825, 18, 238, 51, "#29445b", 23)
        center(944, 43, "Pebble Trouble", 22, gold)
        box(30, 87, 577, 591, white, 20)
        star(76, 130)
        t(109, 131, "CHATBOT", 20, green)
        d.line((60, 168, 575, 168), "#d5dedc", 2)
        center(316, 209, "CHESS CLUB MEETS", 32)
        center(316, 277, "FRIDAY", 72, red if match else ink)
        box(86, 368, 466, 112, "#e3efec", 16)
        t(110, 398, "You asked", 18, green)
        t(110, 440, "When does chess club meet?", 26, ink, "r")
        box(85, 501, 468, 53, "#f3eddf")
        t(106, 527, "School newsletter.pdf", 21)
        t(67, 638, "Ask a question…", 22, "#647481", "r")
        ox = 638
        oy = (
            pointer(i)[1] - 28
            if at(c["moves"][1], "start") <= i < at(c["moves"][1], "end")
            else (576 if i < at(c["moves"][1], "start") else 87)
        )
        box(ox, oy, 612, 591, "#f9f4e6", 18)
        box(ox, oy, 612, 60, mint, 15)
        d.rectangle((ox, oy + 35, 1250, oy + 60), mint)
        t(663, oy + 30, "Newsletter.pdf", 21)
        if i >= at(c["keys"][0], "press"):
            box(970, oy + 6, 264, 48, white, 8)
            term = "".join(k["key"] for k in c["keys"][1:-1] if i >= at(k, "press"))
            t(989, oy + 30, term + ("" if match else "│"), 23)
            if match:
                t(1141, oy + 30, "1 of 1", 19, green)
        page = Image.new("RGB", (612, 508), "#f9f4e6")
        d = ImageDraw.Draw(page)
        scroll = round(2 * 526 * progress(i, c["scrolls"][0]))
        for j, (a, b, e, f) in enumerate(
            [
                ("Art exhibition", "Student gallery", "Spring concert", "Music hall"),
                ("Track practice", "Athletic field", "Book drive", "Main office"),
                ("Science fair", "Gymnasium", "Band practice", "Music room"),
                ("Chess club", "Library", "Drama rehearsal", "Auditorium"),
            ]
        ):
            y = (j - 3) * 526 if match else j * 526 - scroll
            center(306, y + 49, "The School Post", 43, navy, "s")
            d.line((38, y + 92, 574, y + 92), navy, 3)
            t(40, y + 122, "THIS WEEK", 18, green)
            t(455, y + 122, f"PAGE   {j+1}", 17, green)
            t(40, y + 169, a, 30)
            if j == 3:
                box(36, y + 199, 344, 65, gold, 6)
                t(49, y + 232, "THURSDAY", 46)
            else:
                t(40, y + 232, ["MONDAY", "TUESDAY", "WEDNESDAY"][j], 35, green)
            t(
                40,
                y + 293,
                b + ("   •   4:00 pm" if j == 3 else "   •   3:30 pm"),
                23,
                ink,
                "r",
            )
            d.line((40, y + 336, 572, y + 336), "#bec8be", 2)
            t(40, y + 389, e, 29)
            t(40, y + 446, f + "   •   4:00 pm", 23, ink, "r")
            d.rectangle((0, y + 503, 612, y + 525), navy)
        im.paste(page, (ox, oy + 62))
        d = ImageDraw.Draw(im)
    x, y = pointer(i)
    down = any(at(q, "press") <= i < at(q, "release") for q in c["drags"] + c["clicks"])
    pts = [
        (x + a, y + b)
        for a, b in [
            (0, 0),
            (3, 35),
            (11, 27),
            (20, 42),
            (28, 38),
            (20, 24),
            (32, 23),
            (0, 0),
        ]
    ]
    d.polygon(pts, "#ff8651" if down else gold)
    d.line(pts, navy, 3)
    return im


def compare():
    im = Image.new("RGB", (1280, 720), navy)
    d = ImageDraw.Draw(im)
    for x, title, day, bg, col in [
        (30, "CHATBOT", "FRIDAY", white, red),
        (650, "NEWSLETTER", "THURSDAY", "#f9f4e6", green),
    ]:
        d.rounded_rectangle((x, 125, x + 600, 595), 22, bg)
        d.text((x + 300, 213), title, fill=col, font=font(26, "b"), anchor="mm")
        d.text(
            (x + 300, 317),
            "Chess club meets",
            fill=ink,
            font=font(38, "r"),
            anchor="mm",
        )
        if x > 600:
            d.rounded_rectangle((x + 30, 370, x + 570, 483), 10, gold)
        d.text((x + 300, 427), day, fill=col, font=font(74, "b"), anchor="mm")
    return im
