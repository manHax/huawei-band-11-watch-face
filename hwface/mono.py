"""Minimalist black-and-white digital watch face for Huawei Band 11 / 11 Pro (HWHD14, 286x482)."""

from PIL import Image, ImageDraw

from . import design, proto

W, H = design.W, design.H

WHITE = (255, 255, 255, 255)
GRAY = (175, 175, 175, 255)
LINE = (64, 64, 64, 255)
BTN_FILL = (18, 18, 18, 255)
BLACK = (0, 0, 0, 255)
CLEAR = (0, 0, 0, 0)

# Verified value codes on Band 11 (HWHD14)
V_STEPS = 0
V_BATTERY = 9
V_DAY = 17
V_MONTH = 51
V_WEEKDAY = 52
V_HOUR_TENS = 59
V_HOUR_ONES = 60
V_MIN_TENS = 61
V_MIN_ONES = 62

# Default container dataType for Workout shortcut (override via --workout-code)
DEFAULT_WORKOUT_CODE = 14

WEEKDAYS = ("", "MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN")
MONTHS = ("", "JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")


def _text_cell(text, size, colour=WHITE, bold=False, font_scale=0.72):
    w, h = size
    ss = 4
    img = Image.new("RGBA", (w * ss, h * ss), CLEAR)
    d = ImageDraw.Draw(img)
    f = design.font(int(h * font_scale) * ss, bold=bold)
    box = d.textbbox((0, 0), text, font=f)
    d.text(
        ((w * ss - (box[2] - box[0])) / 2 - box[0], (h * ss - (box[3] - box[1])) / 2 - box[1]),
        text,
        font=f,
        fill=colour,
    )
    return img.resize((w, h), Image.LANCZOS)


def _background():
    img = Image.new("RGBA", (W, H), BLACK)
    d = ImageDraw.Draw(img)
    # Minimalist 1px hairline divider between clock and date block
    d.line([(76, 226), (W - 76, 226)], fill=LINE, width=1)
    return img


def _colon(size=(18, 84), colour=WHITE):
    w, h = size
    ss = 4
    img = Image.new("RGBA", (w * ss, h * ss), CLEAR)
    d = ImageDraw.Draw(img)
    r = 4 * ss
    cx = (w * ss) // 2
    for cy in (int(h * ss * 0.35), int(h * ss * 0.65)):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=colour)
    return img.resize((w, h), Image.LANCZOS)


def _battery_icon(size=(24, 14), colour=GRAY):
    w, h = size
    ss = 4
    img = Image.new("RGBA", (w * ss, h * ss), CLEAR)
    d = ImageDraw.Draw(img)
    bw, bh = (w - 3) * ss, h * ss
    d.rounded_rectangle([0, 0, bw - 1, bh - 1], radius=2 * ss, outline=colour, width=2 * ss)
    d.rectangle([4 * ss, 4 * ss, bw - 5 * ss, bh - 5 * ss], fill=colour)
    # Battery terminal nub
    d.rectangle([bw, 4 * ss, w * ss - 1, bh - 5 * ss], fill=colour)
    return img.resize((w, h), Image.LANCZOS)


def _steps_icon(size=(18, 18), colour=GRAY):
    w, h = size
    ss = 4
    img = Image.new("RGBA", (w * ss, h * ss), CLEAR)
    d = ImageDraw.Draw(img)
    # Left footprint (higher)
    d.ellipse([2 * ss, 1 * ss, 7 * ss, 9 * ss], fill=colour)
    d.ellipse([3 * ss, 10 * ss, 6 * ss, 13 * ss], fill=colour)
    # Right footprint (slightly lower)
    d.ellipse([10 * ss, 4 * ss, 15 * ss, 12 * ss], fill=colour)
    d.ellipse([11 * ss, 13 * ss, 14 * ss, 16 * ss], fill=colour)
    return img.resize((w, h), Image.LANCZOS)


def _workout_button(size=(184, 48)):
    w, h = size
    ss = 4
    img = Image.new("RGBA", (w * ss, h * ss), CLEAR)
    d = ImageDraw.Draw(img)
    # Crisp monochrome pill/rounded-rect outline
    d.rounded_rectangle(
        [ss, ss, w * ss - ss - 1, h * ss - ss - 1],
        radius=24 * ss,
        fill=BTN_FILL,
        outline=WHITE,
        width=2 * ss,
    )
    # Minimalist play/start triangle icon on the left
    ix = 32 * ss
    cy = (h * ss) // 2
    tri = [(ix, cy - 7 * ss), (ix, cy + 7 * ss), (ix + 11 * ss, cy)]
    d.polygon(tri, fill=WHITE)
    # "WORKOUT" label
    f = design.font(15 * ss, bold=True)
    label = "WORKOUT"
    box = d.textbbox((0, 0), label, font=f)
    tx = ix + 20 * ss
    ty = (h * ss - (box[3] - box[1])) / 2 - box[1]
    d.text((tx, ty), label, font=f, fill=WHITE)
    return img.resize((w, h), Image.LANCZOS)


def build(*, aod=True, workout_code=DEFAULT_WORKOUT_CODE):
    """Return (layout bytes, pictures, preview layers, AOD preview layers)."""
    pics = design.Pictures()
    layers, layers_aod = [], []

    def seen(entry, on_aod=False):
        layers.append(entry)
        if on_aod:
            layers_aod.append(entry)

    # ---------- pictures ----------
    bg = pics.add(_background())
    bg_aod = pics.add(Image.new("RGBA", (W, H), BLACK)) if aod else None

    big_cell = (44, 82)
    big_digits = [pics.add(_text_cell(str(i), big_cell, colour=WHITE, bold=True, font_scale=0.88)) for i in range(10)]
    colon = pics.add(_colon((14, 82), colour=WHITE))

    bat_cell = (10, 18)
    bat_digits = [pics.add(_text_cell(str(i), bat_cell, colour=GRAY, bold=False, font_scale=0.80)) for i in range(10)]
    bat_blank = pics.add(Image.new("RGBA", bat_cell, CLEAR))
    bat_pct = pics.add(_text_cell("%", (13, 18), colour=GRAY, bold=False, font_scale=0.80))
    bat_icon = pics.add(_battery_icon((22, 13), colour=GRAY))

    wd_cell = (48, 24)
    weekdays = [pics.add(_text_cell(w, wd_cell, colour=GRAY, bold=True, font_scale=0.72) if w else Image.new("RGBA", wd_cell, CLEAR)) for w in WEEKDAYS]

    date_cell = (13, 24)
    date_digits = [pics.add(_text_cell(str(i), date_cell, colour=WHITE, bold=True, font_scale=0.76)) for i in range(10)]
    date_blank = pics.add(Image.new("RGBA", date_cell, CLEAR))

    mon_cell = (44, 24)
    months = [pics.add(_text_cell(m, mon_cell, colour=GRAY, bold=False, font_scale=0.72) if m else Image.new("RGBA", mon_cell, CLEAR)) for m in MONTHS]

    step_cell = (11, 20)
    step_digits = [pics.add(_text_cell(str(i), step_cell, colour=WHITE, bold=False, font_scale=0.80)) for i in range(10)]
    step_blank = pics.add(Image.new("RGBA", step_cell, CLEAR))
    step_icon = pics.add(_steps_icon((16, 16), colour=GRAY))

    btn_size = (184, 48)
    btn_pic = pics.add(_workout_button(btn_size))

    both = 2 if aod else None

    # ---------- group 0: background ----------
    bg_layers = [{"kind": "image", "image": bg, "x": 0, "y": 0, "ambient": 0 if aod else None}]
    seen(("image", bg, 0, 0))
    if aod:
        bg_layers.append({"kind": "image", "image": bg_aod, "x": 0, "y": 0, "ambient": 1})
        seen(("image", bg_aod, 0, 0), on_aod=True)

    # ---------- group 1: digital time (HH:MM) ----------
    colon_w = 14
    x0 = (W - (4 * big_cell[0] + colon_w)) // 2  # 48
    y0 = 122
    time_layers = []
    clock_specs = (
        (V_HOUR_TENS, x0, 1),
        (V_HOUR_ONES, x0 + big_cell[0], 0),
        (V_MIN_TENS, x0 + 2 * big_cell[0] + colon_w, 0),
        (V_MIN_ONES, x0 + 3 * big_cell[0] + colon_w, 9),
    )
    for src, x, sample in clock_specs:
        time_layers.append({"kind": "digit", "images": big_digits, "x": x, "y": y0, "source": src, "ambient": both})
        seen(("digit", big_digits, x, y0, sample), on_aod=True)

    colon_x = x0 + 2 * big_cell[0]
    time_layers.append({"kind": "image", "image": colon, "x": colon_x, "y": y0, "ambient": both})
    seen(("image", colon, colon_x, y0), on_aod=True)

    # ---------- group 2: battery, weekday, date & month, steps ----------
    # Top battery status: icon + 82% centered
    bat_total_w = 22 + 4 + 3 * bat_cell[0] + 13
    bat_ix = (W - bat_total_w) // 2
    bat_nx = bat_ix + 22 + 4
    bat_y = 58

    # Weekday + Day + Month in 1 row centered under hairline
    date_total_w = wd_cell[0] + 2 + 2 * date_cell[0] + 6 + mon_cell[0]
    wd_x = (W - date_total_w) // 2
    day_x = wd_x + wd_cell[0] + 2
    mon_x = day_x + 2 * date_cell[0] + 6
    date_y = 246

    # Steps (icon + 5-digit number) centered below date row
    step_total_w = 16 + 4 + 5 * step_cell[0]
    step_ix = (W - step_total_w) // 2
    step_nx = step_ix + 16 + 4
    step_y = 286

    info_layers = [
        {"kind": "image", "image": bat_icon, "x": bat_ix, "y": bat_y + 2},
        {"kind": "number", "images": bat_digits, "defaults": (bat_digits[0], bat_blank), "x": bat_nx, "y": bat_y, "align": 0, "source": V_BATTERY},
        {"kind": "image", "image": bat_pct, "x": bat_nx + 3 * bat_cell[0], "y": bat_y},
        {"kind": "digit", "images": weekdays, "x": wd_x, "y": date_y, "source": V_WEEKDAY},
        {"kind": "number", "images": date_digits, "defaults": (date_digits[0], date_blank), "x": day_x, "y": date_y, "align": 0, "source": V_DAY},
        {"kind": "digit", "images": months, "x": mon_x, "y": date_y, "source": V_MONTH},
        {"kind": "image", "image": step_icon, "x": step_ix, "y": step_y + 1},
        {"kind": "number", "images": step_digits, "defaults": (step_digits[0], step_blank, step_blank, step_blank, step_blank), "x": step_nx, "y": step_y, "align": 0, "source": V_STEPS},
    ]
    seen(("image", bat_icon, bat_ix, bat_y + 2))
    seen(("number", bat_digits, bat_nx, bat_y, 3, "battery"))
    seen(("image", bat_pct, bat_nx + 3 * bat_cell[0], bat_y))
    seen(("digit", weekdays, wd_x, date_y, 4))  # THU
    seen(("number", date_digits, day_x, date_y, 2, "day"))
    seen(("digit", months, mon_x, date_y, 12))  # DEC
    seen(("image", step_icon, step_ix, step_y + 1))
    seen(("number", step_digits, step_nx, step_y, 5, "steps"))

    # ---------- group 3: workout shortcut container ----------
    btn_x = (W - btn_size[0]) // 2
    btn_y = 352
    btn_rect = (btn_x, btn_y, btn_size[0], btn_size[1])
    btn_layer = {"kind": "image", "image": btn_pic, "x": btn_x, "y": btn_y}
    workout_container = proto.container(0, btn_rect, [btn_layer], tap_app=workout_code)
    seen(("image", btn_pic, btn_x, btn_y))

    groups = [
        proto.group(0, layers=bg_layers),
        proto.group(1, layers=time_layers),
        proto.group(2, layers=info_layers),
        proto.group(3, containers=[workout_container]),
    ]
    layout = proto.layout(groups, title_en="Mono Digital", screen_size=f"{W}x{H}")
    return layout, pics, layers, layers_aod
