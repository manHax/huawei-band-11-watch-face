#!/usr/bin/env python3
"""Probe face: 20 tap containers (dataType START..START+19) to find which opens Workout.

    python build_probe_tap.py       # dist/probe_tap.hwt (codes 1..20)
    python build_probe_tap.py 21    # dist/probe_tap_21.hwt (codes 21..40)
"""

import io
import os
import sys

from PIL import Image, ImageDraw

from hwface import design, proto
from hwface.hwt import Picture, write_hwt

START = int(sys.argv[1]) if len(sys.argv) > 1 else 1
W, H = 286, 482
COLS, ROWS = 4, 5
CELL_W, CELL_H = 64, 78
PAD_X = (W - COLS * CELL_W) // 2
PAD_Y = 54


def jpeg(img, size, quality=88):
    out = io.BytesIO()
    img.convert("RGB").resize(size, Image.LANCZOS).save(out, "JPEG", quality=quality)
    return out.getvalue()


pics = design.Pictures()
bg = Image.new("RGBA", (W, H), (13, 17, 23, 255))
d = ImageDraw.Draw(bg)
f_hdr = design.mono_font(15)
d.text((14, 16), f"tap probe {START}-{START + 19}", font=f_hdr, fill=(126, 231, 135, 255))
bg_idx = pics.add(bg)

f_btn = design.mono_font(18)
containers = []
for i in range(COLS * ROWS):
    code = START + i
    col, row = i % COLS, i // COLS
    x = PAD_X + col * CELL_W
    y = PAD_Y + row * CELL_H

    btn = Image.new("RGBA", (CELL_W - 4, CELL_H - 4), (0, 0, 0, 0))
    bd = ImageDraw.Draw(btn)
    bd.rounded_rectangle(
        [0, 0, CELL_W - 5, CELL_H - 5],
        radius=8,
        fill=(22, 27, 34, 255),
        outline=(63, 185, 80, 255),
        width=2,
    )
    txt = str(code)
    tb = bd.textbbox((0, 0), txt, font=f_btn)
    bd.text(
        ((CELL_W - 4 - (tb[2] - tb[0])) / 2 - tb[0], (CELL_H - 4 - (tb[3] - tb[1])) / 2 - tb[1]),
        txt,
        font=f_btn,
        fill=(230, 237, 243, 255),
    )
    pic_idx = pics.add(btn)
    rect_ = (x + 2, y + 2, CELL_W - 4, CELL_H - 4)
    layer = {"kind": "image", "image": pic_idx, "x": rect_[0], "y": rect_[1]}
    containers.append(proto.container(i, rect_, [layer], tap_app=code))

layout = proto.layout(
    [
        proto.group(0, layers=[{"kind": "image", "image": bg_idx, "x": 0, "y": 0}]),
        proto.group(3, containers=containers),
    ],
    title_en=f"TapProbe {START}",
    screen_size=f"{W}x{H}",
)

os.makedirs("dist", exist_ok=True)
suffix = "" if START == 1 else f"_{START}"
out_path = f"dist/probe_tap{suffix}.hwt"
write_hwt(
    out_path,
    layout,
    [Picture.from_rgba(p.width, p.height, p.convert("RGBA").tobytes()) for p in pics],
    title=f"TapProbe {START}",
    author="hwtface",
    screen="HWHD14",
    version="1.0.0",
    cover=jpeg(bg, (506, 853)),
    icon=jpeg(bg, (206, 347)),
)
print(f"{out_path}: {os.path.getsize(out_path)} bytes, {len(containers)} tap containers ({START}..{START + 19})")
