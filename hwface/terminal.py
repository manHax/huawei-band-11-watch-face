"""Terminal / CLI watch face for Huawei Band 11 / 11 Pro (HWHD14, 286x482)."""

from PIL import Image, ImageDraw

from . import design, proto

W, H = design.W, design.H

# GitHub Dark / Phosphor Terminal palette
BG = (13, 17, 23, 255)
HEADER = (22, 27, 34, 255)
BORDER = (48, 54, 61, 255)
DIVIDER = (33, 38, 45, 255)
BLACK = (0, 0, 0, 255)
CLEAR = (0, 0, 0, 0)

GREEN = (63, 185, 80, 255)
MINT = (126, 231, 135, 255)
AOD_GREEN = (56, 160, 72, 255)
CYAN = (88, 166, 255, 255)
TEAL = (57, 197, 207, 255)
AMBER = (210, 153, 34, 255)
PURPLE = (188, 140, 255, 255)
ORANGE = (255, 166, 87, 255)
SLATE = (139, 148, 158, 255)
DIM = (88, 96, 105, 255)
WHITE = (230, 237, 243, 255)

DOT_RED = (255, 95, 86, 255)
DOT_YELLOW = (255, 189, 46, 255)
DOT_GREEN = (39, 201, 63, 255)

# Verified value codes on Band 11 (HWHD14)
V_STEPS = 0
V_TEMPERATURE = 4
V_BATTERY = 9
V_DAY = 17
V_MONTH = 51
V_WEEKDAY = 52
V_HOUR_TENS = 59
V_HOUR_ONES = 60
V_MIN_TENS = 61
V_MIN_ONES = 62

# Confirmed container dataType for Workout shortcut on Band 11 Pro (HWHD14)
DEFAULT_WORKOUT_CODE = 26

WEEKDAYS = ("", "MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN")
MONTHS = ("", "JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")


def _mono_cell(text, size, colour=WHITE, font_scale=0.76, align="center"):
    w, h = size
    ss = 4
    img = Image.new("RGBA", (w * ss, h * ss), CLEAR)
    d = ImageDraw.Draw(img)
    f = design.mono_font(int(h * font_scale) * ss)
    box = d.textbbox((0, 0), text, font=f)
    tw, th = box[2] - box[0], box[3] - box[1]
    if align == "left":
        tx = -box[0]
    elif align == "right":
        tx = w * ss - tw - box[0]
    else:
        tx = (w * ss - tw) / 2 - box[0]
    ty = (h * ss - th) / 2 - box[1]
    d.text((tx, ty), text, font=f, fill=colour)
    return img.resize((w, h), Image.LANCZOS)


def _colon(size=(14, 88), colour=MINT):
    w, h = size
    ss = 4
    img = Image.new("RGBA", (w * ss, h * ss), CLEAR)
    d = ImageDraw.Draw(img)
    s = 7 * ss
    cx = (w * ss) // 2 - s // 2
    for cy in (int(h * ss * 0.34), int(h * ss * 0.66)):
        d.rectangle([cx, cy - s // 2, cx + s, cy + s // 2], fill=colour)
    return img.resize((w, h), Image.LANCZOS)


def _background(user="nrsy"):
    ss = 2
    img = Image.new("RGBA", (W * ss, H * ss), BLACK)
    d = ImageDraw.Draw(img)

    # Terminal window frame (wider for Band 11 Pro 1.62" screen)
    pad = 4 * ss
    d.rounded_rectangle(
        [pad, 6 * ss, (W - 4) * ss, (H - 6) * ss],
        radius=10 * ss,
        fill=BG,
        outline=BORDER,
        width=1 * ss,
    )
    # Header bar
    d.rounded_rectangle(
        [pad, 6 * ss, (W - 4) * ss, 34 * ss],
        radius=10 * ss,
        fill=HEADER,
    )
    d.rectangle([pad, 22 * ss, (W - 4) * ss, 34 * ss], fill=HEADER)
    d.line([(pad, 34 * ss), ((W - 4) * ss, 34 * ss)], fill=BORDER, width=1 * ss)

    # Traffic light dots
    for i, col in enumerate((DOT_RED, DOT_YELLOW, DOT_GREEN)):
        cx = (18 + i * 14) * ss
        cy = 20 * ss
        r = 4 * ss
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)

    # Window title
    f_title = design.mono_font(12 * ss)
    title = f"{user}@band11:~"
    tb = d.textbbox((0, 0), title, font=f_title)
    d.text(((W * ss - (tb[2] - tb[0])) / 2 + 22 * ss, 13 * ss), title, font=f_title, fill=SLATE)

    # Prompt line 1: user@band:~$ date +%R
    f_cmd = design.mono_font(14 * ss)
    px, py = 16 * ss, 44 * ss
    segments = [
        (f"{user}@band", GREEN),
        (":", SLATE),
        ("~", CYAN),
        ("$ ", SLATE),
        ("date +%R", WHITE),
    ]
    for txt, col in segments:
        d.text((px, py), txt, font=f_cmd, fill=col)
        box = d.textbbox((0, 0), txt, font=f_cmd)
        px += box[2] - box[0]

    # Divider under clock
    d.line([(16 * ss, 170 * ss), ((W - 16) * ss, 170 * ss)], fill=DIVIDER, width=1 * ss)

    # Key labels for system rows
    f_row = design.mono_font(16 * ss)
    for label, y in (("CAL >", 188), ("STP >", 224), ("BAT >", 260), ("TMP >", 296)):
        d.text((16 * ss, y * ss), label, font=f_row, fill=SLATE)

    # Unit suffixes
    f_unit = design.mono_font(15 * ss)
    d.text((160 * ss, 225 * ss), "steps", font=f_unit, fill=DIM)
    d.text((120 * ss, 297 * ss), "C", font=f_unit, fill=DIM)

    # Bottom prompt + block cursor
    px, py = 16 * ss, 336 * ss
    for txt, col in ((f"{user}@band", GREEN), (":", SLATE), ("~", CYAN), ("$ ", SLATE)):
        d.text((px, py), txt, font=f_cmd, fill=col)
        box = d.textbbox((0, 0), txt, font=f_cmd)
        px += box[2] - box[0]
    d.rectangle([px + 2 * ss, py + 1 * ss, px + 10 * ss, py + 15 * ss], fill=GREEN)

    return img.resize((W, H), Image.LANCZOS)


def _workout_button(size=(254, 54)):
    w, h = size
    ss = 4
    img = Image.new("RGBA", (w * ss, h * ss), CLEAR)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(
        [ss, ss, w * ss - ss - 1, h * ss - ss - 1],
        radius=10 * ss,
        fill=HEADER,
        outline=GREEN,
        width=2 * ss,
    )
    f = design.mono_font(16 * ss)
    label = "> ./start_workout.sh"
    box = d.textbbox((0, 0), label, font=f)
    tx = (w * ss - (box[2] - box[0])) / 2 - box[0]
    ty = (h * ss - (box[3] - box[1])) / 2 - box[1]
    d.text((tx, ty), label, font=f, fill=MINT)
    return img.resize((w, h), Image.LANCZOS)


def build(*, aod=True, user="nrsy", workout_code=DEFAULT_WORKOUT_CODE):
    """Return (layout bytes, pictures, preview layers, AOD preview layers)."""
    pics = design.Pictures()
    layers, layers_aod = [], []

    def seen(entry, on_aod=False):
        layers.append(entry)
        if on_aod:
            layers_aod.append(entry)

    # ---------- pictures ----------
    bg = pics.add(_background(user=user))
    bg_aod = pics.add(Image.new("RGBA", (W, H), BLACK)) if aod else None

    big_cell = (54, 88)
    big_digits = [pics.add(_mono_cell(str(i), big_cell, colour=MINT, font_scale=0.88)) for i in range(10)]
    colon = pics.add(_colon((14, 88), colour=MINT))

    # Row value cells
    val_cell = (14, 24)
    wd_cell = (48, 24)
    mon_cell = (48, 24)

    weekdays = [
        pics.add(_mono_cell(w, wd_cell, colour=AMBER, font_scale=0.72, align="left") if w else Image.new("RGBA", wd_cell, CLEAR))
        for w in WEEKDAYS
    ]
    day_digits = [pics.add(_mono_cell(str(i), val_cell, colour=WHITE, font_scale=0.76)) for i in range(10)]
    months = [
        pics.add(_mono_cell(m, mon_cell, colour=AMBER, font_scale=0.72, align="left") if m else Image.new("RGBA", mon_cell, CLEAR))
        for m in MONTHS
    ]

    step_digits = [pics.add(_mono_cell(str(i), val_cell, colour=PURPLE, font_scale=0.76)) for i in range(10)]

    bat_digits = [pics.add(_mono_cell(str(i), val_cell, colour=TEAL, font_scale=0.76)) for i in range(10)]
    bat_pct = pics.add(_mono_cell("%", (15, 24), colour=TEAL, font_scale=0.76))

    temp_digits = [pics.add(_mono_cell(str(i), val_cell, colour=ORANGE, font_scale=0.76)) for i in range(10)]
    temp_minus = pics.add(_mono_cell("-", val_cell, colour=ORANGE, font_scale=0.76))

    btn_size = (254, 54)
    btn_pic = pics.add(_workout_button(btn_size))

    both = 2 if aod else None

    # ---------- group 0: background ----------
    bg_layers = [{"kind": "image", "image": bg, "x": 0, "y": 0, "ambient": 0 if aod else None}]
    seen(("image", bg, 0, 0))
    if aod:
        bg_layers.append({"kind": "image", "image": bg_aod, "x": 0, "y": 0, "ambient": 1})
        layers_aod.append(("image", bg_aod, 0, 0))

    # ---------- group 1: digital time (HH:MM) ----------
    colon_w = 14
    x0 = (W - (4 * big_cell[0] + colon_w)) // 2  # 28
    y0 = 72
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

    # ---------- group 2: terminal system info ----------
    vx = 84
    info_layers = [
        # CAL > THU 3 DEC
        {"kind": "digit", "images": weekdays, "x": vx, "y": 186, "source": V_WEEKDAY},
        {"kind": "number", "images": day_digits, "defaults": (day_digits[0],), "x": vx + 44, "y": 186, "align": 0, "source": V_DAY},
        {"kind": "digit", "images": months, "x": vx + 80, "y": 186, "source": V_MONTH},
        # STP > 6420 steps
        {"kind": "number", "images": step_digits, "defaults": (step_digits[0],), "x": vx, "y": 222, "align": 0, "source": V_STEPS},
        # BAT > 82%
        {"kind": "number", "images": bat_digits, "defaults": (bat_digits[0],), "x": vx, "y": 258, "align": 0, "source": V_BATTERY},
        {"kind": "image", "image": bat_pct, "x": vx + 3 * val_cell[0] + 2, "y": 258},
        # TMP > 18 C
        {"kind": "number", "images": temp_digits, "defaults": (temp_digits[0],), "sign": temp_minus, "x": vx, "y": 294, "align": 0, "source": V_TEMPERATURE},
    ]
    seen(("digit", weekdays, vx, 186, 4))
    seen(("number", day_digits, vx + 44, 186, 2, "day", "left"))
    seen(("digit", months, vx + 80, 186, 12))
    seen(("number", step_digits, vx, 222, 5, "steps", "left"))
    seen(("number", bat_digits, vx, 258, 3, "battery", "left"))
    seen(("image", bat_pct, vx + 3 * val_cell[0] + 2, 258))
    seen(("number", temp_digits, vx, 294, 2, "temp", "left"))

    # ---------- group 3: workout shortcut container ----------
    btn_x = (W - btn_size[0]) // 2
    btn_y = 374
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
    layout = proto.layout(groups, title_en=f"Terminal {user}", screen_size=f"{W}x{H}")
    return layout, pics, layers, layers_aod
