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

DEFAULT_WORKOUT_CODE = 14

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


def _colon(size=(14, 72), colour=MINT):
    w, h = size
    ss = 4
    img = Image.new("RGBA", (w * ss, h * ss), CLEAR)
    d = ImageDraw.Draw(img)
    s = 6 * ss
    cx = (w * ss) // 2 - s // 2
    for cy in (int(h * ss * 0.34), int(h * ss * 0.66)):
        d.rectangle([cx, cy - s // 2, cx + s, cy + s // 2], fill=colour)
    return img.resize((w, h), Image.LANCZOS)


def _background(user="nrsy"):
    ss = 2
    img = Image.new("RGBA", (W * ss, H * ss), BLACK)
    d = ImageDraw.Draw(img)

    # Terminal window frame
    pad = 8 * ss
    d.rounded_rectangle(
        [pad, 12 * ss, (W - 8) * ss, (H - 12) * ss],
        radius=12 * ss,
        fill=BG,
        outline=BORDER,
        width=1 * ss,
    )
    # Header bar
    d.rounded_rectangle(
        [pad, 12 * ss, (W - 8) * ss, 40 * ss],
        radius=12 * ss,
        fill=HEADER,
    )
    d.rectangle([pad, 28 * ss, (W - 8) * ss, 40 * ss], fill=HEADER)
    d.line([(pad, 40 * ss), ((W - 8) * ss, 40 * ss)], fill=BORDER, width=1 * ss)

    # Traffic light dots
    for i, col in enumerate((DOT_RED, DOT_YELLOW, DOT_GREEN)):
        cx = (24 + i * 14) * ss
        cy = 26 * ss
        r = 4 * ss
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)

    # Window title
    f_title = design.mono_font(11 * ss)
    title = f"{user}@band11:~"
    tb = d.textbbox((0, 0), title, font=f_title)
    d.text(((W * ss - (tb[2] - tb[0])) / 2 + 24 * ss, 20 * ss), title, font=f_title, fill=SLATE)

    # Prompt line 1: nrsy@band:~$ date +%R
    f_cmd = design.mono_font(12 * ss)
    px, py = 20 * ss, 54 * ss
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
    d.line([(20 * ss, 174 * ss), ((W - 20) * ss, 174 * ss)], fill=DIVIDER, width=1 * ss)

    # Key labels for system rows
    f_row = design.mono_font(14 * ss)
    for label, y in (("CAL >", 194), ("STP >", 228), ("BAT >", 262), ("TMP >", 296)):
        d.text((22 * ss, y * ss), label, font=f_row, fill=SLATE)

    # Unit suffixes
    d.text((144 * ss, 229 * ss), "steps", font=f_cmd, fill=DIM)
    d.text((114 * ss, 297 * ss), "C", font=f_cmd, fill=DIM)

    # Bottom prompt + block cursor
    px, py = 22 * ss, 336 * ss
    for txt, col in ((f"{user}@band", GREEN), (":", SLATE), ("~", CYAN), ("$ ", SLATE)):
        d.text((px, py), txt, font=f_cmd, fill=col)
        box = d.textbbox((0, 0), txt, font=f_cmd)
        px += box[2] - box[0]
    d.rectangle([px + 2 * ss, py + 1 * ss, px + 9 * ss, py + 13 * ss], fill=GREEN)

    return img.resize((W, H), Image.LANCZOS)


def _workout_button(size=(242, 46)):
    w, h = size
    ss = 4
    img = Image.new("RGBA", (w * ss, h * ss), CLEAR)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(
        [ss, ss, w * ss - ss - 1, h * ss - ss - 1],
        radius=8 * ss,
        fill=HEADER,
        outline=GREEN,
        width=2 * ss,
    )
    f = design.mono_font(14 * ss)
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

    big_cell = (44, 72)
    big_digits = [pics.add(_mono_cell(str(i), big_cell, colour=MINT, font_scale=0.86)) for i in range(10)]
    colon = pics.add(_colon((14, 72), colour=MINT))

    # Row value cells
    val_cell = (11, 20)
    wd_cell = (40, 20)
    mon_cell = (40, 20)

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
    bat_pct = pics.add(_mono_cell("%", (13, 20), colour=TEAL, font_scale=0.76))

    temp_digits = [pics.add(_mono_cell(str(i), val_cell, colour=ORANGE, font_scale=0.76)) for i in range(10)]
    temp_minus = pics.add(_mono_cell("-", val_cell, colour=ORANGE, font_scale=0.76))

    btn_size = (242, 46)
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
    x0 = (W - (4 * big_cell[0] + colon_w)) // 2  # 48
    y0 = 86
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
    vx = 86
    info_layers = [
        # CAL > THU 3 DEC
        {"kind": "digit", "images": weekdays, "x": vx, "y": 192, "source": V_WEEKDAY},
        {"kind": "number", "images": day_digits, "defaults": (day_digits[0],), "x": vx + 36, "y": 192, "align": 0, "source": V_DAY},
        {"kind": "digit", "images": months, "x": vx + 64, "y": 192, "source": V_MONTH},
        # STP > 6420 steps
        {"kind": "number", "images": step_digits, "defaults": (step_digits[0],), "x": vx, "y": 226, "align": 0, "source": V_STEPS},
        # BAT > 82%
        {"kind": "number", "images": bat_digits, "defaults": (bat_digits[0],), "x": vx, "y": 260, "align": 0, "source": V_BATTERY},
        {"kind": "image", "image": bat_pct, "x": vx + 3 * val_cell[0] + 2, "y": 260},
        # TMP > 18 C
        {"kind": "number", "images": temp_digits, "defaults": (temp_digits[0],), "sign": temp_minus, "x": vx, "y": 294, "align": 0, "source": V_TEMPERATURE},
    ]
    seen(("digit", weekdays, vx, 192, 4))
    seen(("number", day_digits, vx + 36, 192, 2, "day", "left"))
    seen(("digit", months, vx + 64, 192, 12))
    seen(("number", step_digits, vx, 226, 5, "steps", "left"))
    seen(("number", bat_digits, vx, 260, 3, "battery", "left"))
    seen(("image", bat_pct, vx + 3 * val_cell[0] + 2, 260))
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
