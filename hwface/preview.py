"""Render what the band should show, from the same spec the layout is built from."""

import math

from PIL import Image, ImageDraw, ImageFont

from . import design

SAMPLE = {"hour": 10, "minute": 9, "day": 3, "battery": 82, "temp": 18, "weekday": "THU", "icon": 0, "month": 12, "steps": 6420}


def _digits(pics, indices, value, places, align="right"):
    """Lay out a number: right-aligned in its box by default, or left/center-aligned on x."""
    raw = str(abs(int(value)))
    text = raw if align in ("left", "center") else raw.rjust(places)[-places:]
    out = []
    cell = pics[indices[0]].width
    offset = -(len(text) * cell) // 2 if align == "center" else 0
    for i, ch in enumerate(text):
        if ch != " ":
            out.append((pics[indices[int(ch)]], offset + i * cell))
    return out


def render(layers, pics, values=None, background=None):
    values = {**SAMPLE, **(values or {})}
    img = Image.new("RGBA", (design.W, design.H), (0, 0, 0, 255))
    for item in layers:
        kind = item[0]
        if kind == "image":
            _, index, x, y = item
            img.alpha_composite(pics[index], (x, y))
        elif kind == "text":
            _, source, x, y = item
            d = ImageDraw.Draw(img)
            f = design.font(20)
            text = values["weekday"] if source == 231 else "?"
            box = d.textbbox((0, 0), text, font=f)
            d.text((x - (box[2] - box[0]) / 2 - box[0], y - (box[3] - box[1]) / 2 - box[1]), text, font=f, fill=design.draw.DATE)
        elif kind == "number":
            align = item[6] if len(item) > 6 else "right"
            _, indices, x, y, places, label = item[:6]
            key = {"day": "day", "month": "month", "battery": "battery", "temp": "temp", "steps": "steps"}[label]
            n_places = places if label == "steps" else {"day": 2, "month": 2, "battery": 3, "temp": 2}[label]
            for pic, dx in _digits(pics, indices, values[key], n_places, align=align):
                dy = -(pic.height // 2) if align == "center" else 0
                img.alpha_composite(pic, (x + dx, y + dy))
        elif kind == "digit":
            # a digit layer picks one picture by value: here, the sample value
            _, indices, x, y, sample = item
            img.alpha_composite(pics[indices[sample]], (x, y))
        elif kind == "hand":
            _, index, x, y, which = item
            angle = values["minute"] * 6 if which == "minute" else (values["hour"] % 12) * 30 + values["minute"] * 0.5
            # rotate on a full-size canvas: a hand is far longer than it is wide
            canvas = Image.new("RGBA", (design.W, design.H), (0, 0, 0, 0))
            canvas.alpha_composite(pics[index], (x, y))
            img.alpha_composite(canvas.rotate(-angle, resample=Image.BICUBIC, center=(design.CX, design.CY)))
    return img


def with_device(img, scale=1):
    """A plain render of the panel; no bezel, this is a spec sheet, not a photo."""
    return img
