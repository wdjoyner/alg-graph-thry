import numpy as np
import cairo as c, math, json, sys, subprocess, io
from pathlib import Path
from edit import drawing_holds
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
from screen import screen, compare, root

assets = Path(__file__).resolve().parent
work = Path(sys.argv[1]).resolve()
mapping = drawing_holds()
rows = json.loads((work / "tracks.json").read_text())


def ramp(f, start, end):
    t = max(0, min(1, (f - start) / (end - start)))
    return t * t * (3 - 2 * t)


@lru_cache(100)
def monitor(f):
    s = c.ImageSurface(c.FORMAT_RGB24, 1240, 780)
    a = c.Context(s)

    def color(v):
        a.set_source_rgb(*(int(v[i : i + 2], 16) / 255 for i in (0, 2, 4)))

    def rect(x, y, w, h, v):
        color(v)
        a.rectangle(x, y, w, h)
        a.fill()

    def label(x, y, t, size, v):
        a.select_font_face("DejaVu Sans", 0, 1)
        a.set_font_size(size)
        color(v)
        a.move_to(x, y)
        a.show_text(t)

    navy = "162f49"
    teal = "006c68"
    white = "ffffff"
    rect(0, 0, 1240, 780, "ecf5fa")
    rect(0, 0, 1240, 105, navy)
    for i in range(3):
        color(["fa9179", "ffda69", "65d5bf"][i])
        a.arc(56 + 50 * i, 53, 15, 0, 6.29)
        a.fill()
    label(768, 69, "Pebble Trouble", 49, white)
    d = ramp(f, 152, 162)
    a.save()
    a.translate(0, 65 * d)
    a.scale(1 - 0.48 * d, 1 - 0.15 * d)
    rect(40, 144, 1160, 510, white)
    rect(40, 144, 16, 510, teal)
    label(104, 232, "CHATBOT", 54, teal)
    label(100, 395, "CHESS CLUB", 141, navy)
    label(100, 544, "MEETS", 113, navy)
    rect(562, 430, 582, 143, "ffdf78")
    label(590, 544, "FRIDAY.", 113, navy)
    a.restore()
    x = 505 + 128 * d
    y = 685 - 548 * d
    rect(x, y, 690 - 107 * d, 680, white)
    rect(x, y, 690 - 107 * d, 95, "94c5df" if 149 <= f < 164 else "c3dfed")
    label(x + 34, y + 65, "School newsletter", 54 - 6 * d, navy)
    a.save()
    a.rectangle(x, y + 95, 583, 530)
    a.clip()
    for i, title in enumerate(
        [
            "This week",
            "School news",
            "Arts & music",
            "School calendar",
            "Club notices",
            "Sports day",
            "Field trips",
        ]
    ):
        top = y + 180 + i * 280 - 1250 * ramp(f, 169, 183)
        label(x + 32, top, title, 52, teal)
        for j, w in enumerate([470, 500, 411, 265]):
            rect(x + 34, top + 30 + 33 * j, w, 13, "99b1bc")
    a.restore()
    u = ramp(f, 141, 147)
    a.new_path()
    a.translate(290 + 750 * u + 84 * d, 598 + 120 * u - 548 * d)
    for X, Y in [(0, 0), (4, 86), (26, 65), (47, 103), (64, 94), (44, 57), (75, 54)]:
        a.line_to(X, Y)
    a.close_path()
    color(white)
    a.fill_preserve()
    color(navy)
    a.set_line_width(7)
    a.stroke()
    return s


def pil(s):
    return Image.frombytes(
        "RGB", (s.get_width(), s.get_height()), bytes(s.get_data()), "raw", "BGRX"
    )


def cairo(im):
    b = io.BytesIO()
    im.save(b, format="PNG", compress_level=1)
    b.seek(0)
    return c.ImageSurface.create_from_png(b)


comp = cairo(compare())
stable = Image.open(assets / "newsletter.png").convert("RGB")


@lru_cache(8)
def plate(t):
    if t >= 593:
        return cairo(screen(round(2 * (t - 31))))
    if t < 193:
        return monitor(max(t, 141))
    im = stable.copy() if t >= 218 else pil(monitor(190))
    d = ImageDraw.Draw(im)
    if t < 218:
        d.rectangle((646, 238, 1198, 357), "white")
        d.rectangle((685, 272, 1160, 337), "#e4eef3")
        term = "".join(k["key"] for k in cues["keys"][1:-1] if t >= k["press_frame"])
        d.text(
            (701, 320),
            "Find    " + term + "|",
            font=ImageFont.truetype("DejaVuSans-Bold.ttf", 42),
            anchor="ls",
            fill="#162f49",
        )
    if t < 380 or t >= 520:
        u = ramp(t, 578, 585)
        x, y = 1124 - 175 * u, 170 - 112 * u
        p = [
            (x + i, y + j)
            for i, j in [
                (0, 0),
                (4, 68),
                (22, 50),
                (38, 81),
                (51, 74),
                (35, 45),
                (60, 43),
                (0, 0),
            ]
        ]
        d.polygon(p, "#ff8651" if 587 <= t < 589 else "white")
        d.line(p, "#162f49", 6)
    return cairo(im)


cues = json.load(open(root / "mouse-choreography-scene1.json"))


@lru_cache(6)
def img(name):
    return c.ImageSurface.create_from_png(str(work / name))


def frame(n):
    return img(f"frames/{n}.png")


def draw(a, s, x=0, y=0, alpha=1):
    a.set_source_surface(s, x, y)
    a.paint_with_alpha(alpha)


refpixel = bytes(
    frame(761).get_data()[4 * (234 * 1280 + 779) : 4 * (234 * 1280 + 779) + 3]
)


def render(f):
    t = (f - 1) / 2
    if 234 <= t < 259:
        return comp
    s = c.ImageSurface(c.FORMAT_RGB24, 1280, 720)
    a = c.Context(s)
    n = mapping.get(str(f), f)
    if f < 25:
        draw(a, img("room.png"))
        for left, right, start in [(262, 1280, 0), (0, 262, 6)]:
            a.save()
            a.rectangle(left, 0, right - left, 720)
            a.clip()
            draw(a, frame(25), alpha=ramp(t, start, start + 6))
            a.restore()
    elif 63 <= n <= 362:
        draw(a, frame(63))
        if n != 63:
            draw(a, frame(n), 0, 65)
    else:
        draw(a, frame(n))
    if not 761 <= f <= 1040:
        if 558 <= t <= 666:
            s.flush()
            crop = np.frombuffer(s.get_data(), np.uint8).reshape(720, 1280, 4)[
                190:375, 677:810
            ]
            front = crop.copy()
            b, g, r = front[:, :, :3].astype(float).transpose(2, 0, 1)
            mask = (r - g > 3) & (r - b > 4)

        p = plate(t)
        cx, cy, w = rows[f - 1]["camera"]
        z = 14.2 / w
        u = (14.2 - w) / (14.2 - 3.7896)
        cx, cy = cx - 0.54 * z, cy - 8.5 * z
        if t >= 665:
            # Trace ends wider than the display. Ease a small optical crop
            # across the whole room so the title reaches the edges exactly.
            k = ramp(u, 0, 1)
            mag = 1 + k * (1280 * 3.7896 / (277 * 14.2) - 1)
            dx, dy = (
                640 - mag * 640 + k * 0.54 * z * mag,
                360 - mag * 360 + k * 8.5 * z * mag,
            )
            room = s
            s = c.ImageSurface(c.FORMAT_RGB24, 1280, 720)
            a = c.Context(s)
            a.save()
            a.translate(dx, dy)
            a.scale(mag, mag)
            draw(a, room)
            a.restore()
            cx, cy = cx * mag + dx, cy * mag + dy
            z *= mag
        width, height = 277 * z, 174 * z
        a.save()
        a.translate(cx - width / 2, cy - height / 2)
        if t >= 593:
            a.set_source_rgb(20 / 255, 35 / 255, 54 / 255)
            a.rectangle(0, 0, width, height)
            a.fill()
            h2 = width * 720 / 1280
            a.translate(0, (height - h2) / 2)
            height = h2
        a.scale(width / p.get_width(), height / p.get_height())
        a.set_source_surface(p)
        a.get_source().set_filter(c.FILTER_BEST)
        a.get_source().set_extend(c.EXTEND_PAD)
        a.rectangle(0, 0, p.get_width(), p.get_height())
        a.fill()
        a.restore()
        if 558 <= t <= 666:
            s.flush()
            crop[mask] = front[mask]
            s.mark_dirty()
    if 761 <= f <= 1040:
        # The pointer waits on the newsletter bar behind the passing character.
        if (
            bytes(s.get_data()[4 * (234 * 1280 + 779) : 4 * (234 * 1280 + 779) + 3])
            == refpixel
        ):
            a.save()
            a.translate(779, 234)
            a.scale(277 / 1240, 174 / 780)
            for i, j in [
                (0, 0),
                (4, 68),
                (22, 50),
                (38, 81),
                (51, 74),
                (35, 45),
                (60, 43),
                (0, 0),
            ]:
                a.line_to(i, j)
            a.set_source_rgb(1, 1, 1)
            a.fill_preserve()
            a.set_source_rgb(0.086, 0.18, 0.28)
            a.set_line_width(6)
            a.stroke()
            a.restore()
    for who, (x, y, r, h, w) in rows[f - 1]["mouth"].items():
        z0 = 0.01344 if who == "adam" else 0.0126336
        if h <= z0 + 0.0001:
            continue
        a.save()
        a.translate(x, y)
        a.scale(r * (0.93 + 0.22 * (h / z0 - 1) / 7.33), 1 + (h - z0) * 63)
        a.set_source_rgb(0.18, 0.075, 0.065)
        a.arc(0, 0, 1, 0, 2 * math.pi)
        a.fill()
        a.restore()
    return s


def encode():
    output = work / "Scene-1.mp4"
    command = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgr0",
        "-s",
        "1280x720",
        "-r",
        "30",
        "-i",
        "-",
        "-i",
        str(assets / "dialogue.flac"),
        "-c:v",
        "libx264",
        "-threads",
        "2",
        "-preset",
        "veryfast",
        "-crf",
        "15",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "128k",
        "-ar",
        "48000",
        "-movflags",
        "+faststart",
        str(output),
    ]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as p:
        for f in range(1, 1403):
            surface = render(f)
            p.stdin.write(surface.get_data())
    if p.returncode:
        raise subprocess.CalledProcessError(p.returncode, command)


if __name__ == "__main__":
    encode()
