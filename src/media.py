"""Draw the two moving pictures in the README: the title and the size chart.

    python src/media.py path/to/DelaGothicOne-Regular.ttf

The typeface is Dela Gothic One, from Google Fonts.
"""

import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from engine import C, bump, finish, new, over
from props import petal, plume
from states import RIG, Scene

ROOT = Path(__file__).resolve().parent.parent
FRAMES = 60
INK, SPRING, MINT = (8, 8, 15), (137, 214, 193), (196, 247, 232)

# ---------- title ----------
W, H, GROUND = 1440, 470, 408
CAP, LEFT, OUTLINE = 158, 92, 8
# pose, letter it belongs to, shift from that letter's centre, scale
CAST = [
    ("diagonal1", 0, -14, 0.86),
    ("text", 1, 4, 0.86),
    ("extra", 2, 8, 0.86),
    ("move", 3, 6, 0.92),
    ("normal", 4, -10, 0.86),
]
# What the wind carries past: kind, height, size, how often per loop, where it starts
DRIFT = [
    ("plume", 70, 1.5, 1, 0.05),
    ("petal", 128, 1.5, 1, 0.38),
    ("plume", 180, 1.2, 1, 0.62),
    ("petal", 52, 1.3, 1, 0.80),
]


def actor(job):
    """One pose without its pointer symbol, as premultiplied frames cropped to C x C."""
    pose, scale = job
    cv2.setNumThreads(1)
    scene = Scene(pose)
    scene.sym.draw = lambda layer, *a, **k: layer
    scene.push = lambda *a, **k: None
    size, out = round(C * scale), []
    for i in range(FRAMES):
        back, figure, front = scene.frame(i / FRAMES)
        flat = over(over(back, figure), front)
        out.append(cv2.resize(flat, (size, size), interpolation=cv2.INTER_AREA))
    return pose, out


def lay(canvas, picture, x, y):
    h, w = picture.shape[:2]
    x, y = round(x), round(y)
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x0 >= x1 or y0 >= y1:
        return
    part = picture[y0 - y : y1 - y, x0 - x : x1 - x]
    view = canvas[y0:y1, x0:x1]
    view *= 1 - part[..., 3:]
    view += part[..., :3]


def premultiplied(image):
    a = np.asarray(image.convert("RGBA")).astype(np.float32) / 255
    a = a.copy()
    a[..., :3] *= a[..., 3:]
    return a


def letters(font_path):
    """Every letter as its own picture, so each one can give under a landing."""
    k = 3
    font = ImageFont.truetype(font_path, 1000)
    box = font.getbbox("E")
    font = ImageFont.truetype(font_path, round(1000 * CAP * k / (box[3] - box[1])))
    stroke, pad, x, out = OUTLINE * k, 14 * k, LEFT, []
    for ch in "VENTI":
        b = font.getbbox(ch)
        w, h = b[2] - b[0], b[3] - b[1]
        im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad))
        d = ImageDraw.Draw(im)
        d.text(
            (pad - b[0], pad - b[1]),
            ch,
            font=font,
            fill="white",
            stroke_width=stroke,
            stroke_fill=INK,
        )
        if ch == "I":  # the text pointer from the set stands in for the I
            im, w = beam_letter(h, pad, stroke)
        out.append((im, x, w / k, pad / k))
        x += w / k
    spare = W - LEFT - x
    step = spare / (len(out) - 1)
    return [(im, x + i * step, w, p) for i, (im, x, w, p) in enumerate(out)], k


def beam_letter(h, pad, stroke):
    drawing = np.asarray(Image.open(ROOT / "art" / "text_sym.png").convert("RGBA"))
    inside = ((drawing[..., 2] > 90) & (drawing[..., 3] > 128)).astype(np.uint8) * 255
    x, y, bw, bh = cv2.boundingRect(inside)
    inside = cv2.GaussianBlur(inside[y : y + bh, x : x + bw], (0, 0), 2)
    w = round(bw * h / bh * 1.12)
    inside = cv2.resize(inside, (w, h), interpolation=cv2.INTER_CUBIC)
    fill = cv2.copyMakeBorder(inside, pad, pad, pad, pad, cv2.BORDER_CONSTANT)
    fat = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))  # as heavy as the letters
    fill = cv2.GaussianBlur(cv2.dilate(fill, fat), (0, 0), 1.5)
    fill = np.clip((fill.astype(np.float32) - 88) * 3, 0, 255).astype(np.uint8)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * stroke + 1, 2 * stroke + 1))
    edge = cv2.dilate(fill, kernel)
    rgba = np.zeros((*fill.shape, 4), np.uint8)
    a = (fill / 255)[..., None]
    rgba[..., :3] = np.array(MINT) * a + np.array(INK) * (1 - a)
    rgba[..., 3] = edge
    return Image.fromarray(rgba), w


def drift(canvas, t):
    """Feathers and petals on the wind, behind the letters."""
    for i, (kind, y, size, times, start) in enumerate(DRIFT):
        u = (t * times + start) % 1
        layer = new()
        sway = math.sin(2 * math.pi * (2 * u + 0.3 * i))
        if kind == "plume":
            plume(layer, 40, 40, size, 0.35 * sway - 0.2)
        else:
            petal(layer, 40, 40, size, 2 * math.pi * u * (1 if i % 2 else -1), sway)
        k = layer.shape[0] // C
        piece = cv2.resize(layer[: 80 * k, : 80 * k], (80, 80), interpolation=cv2.INTER_AREA)
        lay(canvas, piece, W + 40 - u * (W + 120), y + 16 * sway - 40)


def title(font_path, cast):
    glyphs, k = letters(font_path)
    small = ImageFont.truetype(font_path, 26)
    frames = []
    for i in range(FRAMES):
        t = i / FRAMES
        canvas = np.empty((H, W, 3), np.float32)
        canvas[:] = np.array(SPRING, np.float32) / 255
        drift(canvas, t)
        canvas[GROUND:] = np.array(INK, np.float32) / 255
        tops = []
        for n, (im, x, w, pad) in enumerate(glyphs):
            give, lift, picture = 0.0, 0.0, im
            if n in (1, 2):  # the letters under the two musicians give a little on the beat
                give = 0.022 * max(bump(t, c, 0.06) for c in (0.0, 0.25, 0.5, 0.75, 1.0))
            if n == 4:  # the text pointer blinks, as it should
                light = 0.55 * bump(t, 0.25, 0.16) + 0.55 * bump(t, 0.75, 0.16)
                rgba = np.asarray(im).astype(np.float32)
                on = np.clip((rgba[..., 2:3] - 60) / 170, 0, 1) * light
                rgba[..., :3] = rgba[..., :3] * (1 - on) + np.array((70, 178, 170)) * on
                picture = Image.fromarray(rgba.astype(np.uint8))
            width = round(picture.width / k * (1 + give * 0.5))
            height = round(picture.height / k * (1 - give))
            flat = cv2.resize(premultiplied(picture), (width, height), interpolation=cv2.INTER_AREA)
            y = GROUND - OUTLINE + 1 - (height - pad) - lift
            lay(canvas, flat, x + w / 2 - width / 2, y)
            tops.append(y + pad - OUTLINE)
        for pose, n, dx, scale in CAST:
            rig = RIG[pose]
            x = glyphs[n][1] + glyphs[n][2] / 2 + dx
            foot = (rig["feet"] - rig["org"][1]) * scale
            middle = (rig["neck"][0] - rig["org"][0]) * scale
            hover = 22 if pose == "move" else -3
            lay(canvas, cast[pose][i], x - middle, tops[n] - foot - hover)
        im = Image.fromarray((np.clip(canvas, 0, 1) * 255 + 0.5).astype(np.uint8))
        d = ImageDraw.Draw(im)
        y = (GROUND + H) / 2 + 1
        d.text((LEFT - 8, y), "cursors", font=small, fill="white", anchor="lm")
        d.text((W - LEFT + 8, y), "Windows  Linux  macOS", font=small, fill=SPRING, anchor="rm")
        frames.append(im)
    return frames


# ---------- size chart ----------
def sizes(font_path):
    label = ImageFont.truetype(font_path, 19)
    scales = {32: 1.35, 48: 1.12, 64: 1.12, 96: 1.0}
    scene, frames = Scene("normal"), []
    cw, ch = 760, 170
    for i in range(FRAMES):
        im = Image.new("RGB", (cw, ch), "white")
        d = ImageDraw.Draw(im)
        d.rectangle((cw // 2, 0, cw, ch), fill=(24, 30, 32))
        x = 28
        for size, scale in scales.items():
            pointer = Image.fromarray(finish(*scene.frame(i / FRAMES, scale), size))
            for half, ink in ((0, (52, 74, 74)), (cw // 2, (186, 214, 208))):
                im.paste(pointer, (x + half, 118 - size), pointer)
                d.text((x + half + size / 2, 143), str(size), font=label, fill=ink, anchor="mm")
            x += size + 28
        frames.append(im)
    return frames


def save(name, frames, quality):
    path = ROOT / "media" / name
    frames[0].save(
        path,
        save_all=True,
        append_images=frames[1:],
        duration=50,
        loop=0,
        quality=quality,
        method=4,
    )
    print(name, frames[0].size, f"{path.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as pool:
        chart = pool.submit(sizes, sys.argv[1])
        cast = dict(pool.map(actor, [(p, s) for p, _, _, s in CAST]))
        save("title.webp", title(sys.argv[1], cast), 84)
        save("sizes.webp", chart.result(), 88)
