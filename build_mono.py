#!/usr/bin/env python3
"""Build the minimalist black-and-white digital watch face for Band 11 / 11 Pro.

    python build_mono.py                       # dist/mono.hwt + previews
    python build_mono.py --workout-code 14     # override container dataType for Workout shortcut
    python build_mono.py --no-aod
"""

import argparse
import io
import os
import sys

from PIL import Image

from hwface import mono, preview
from hwface.hwt import Picture, parse_bin, write_hwt

SCREEN = "HWHD14"  # Band 11 / 11 Pro, 286 x 482


def jpeg(img, size, quality=88):
    out = io.BytesIO()
    img.convert("RGB").resize(size, Image.LANCZOS).save(out, "JPEG", quality=quality)
    return out.getvalue()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="dist")
    ap.add_argument("--name", default="mono")
    ap.add_argument("--no-aod", action="store_true")
    ap.add_argument(
        "--workout-code",
        type=int,
        default=mono.DEFAULT_WORKOUT_CODE,
        help="Container dataType code for the Workout tap shortcut",
    )
    args = ap.parse_args(argv)

    os.makedirs(args.out, exist_ok=True)
    layout, pics, layers, layers_aod = mono.build(
        aod=not args.no_aod,
        workout_code=args.workout_code,
    )

    face = preview.render(layers, pics)
    face.save(os.path.join(args.out, f"{args.name}-preview.png"))
    face.resize((mono.W * 2, mono.H * 2), Image.NEAREST).save(
        os.path.join(args.out, f"{args.name}-preview@2x.png")
    )

    if layers_aod:
        preview.render(layers_aod, pics).save(os.path.join(args.out, f"{args.name}-aod-preview.png"))

    path = os.path.join(args.out, f"{args.name}.hwt")
    binary = write_hwt(
        path,
        layout,
        [Picture.from_rgba(im.width, im.height, im.convert("RGBA").tobytes()) for im in pics],
        title="Mono Digital",
        author="hwtface",
        screen=SCREEN,
        version="1.0.0",
        cover=jpeg(face, (506, 853)),
        icon=jpeg(face, (206, 347)),
    )

    layout2, pics2 = parse_bin(binary)
    assert layout2 == layout, "layout changed on the way in"
    assert len(pics2) == len(pics), "picture count changed"

    print(f"{path}: {os.path.getsize(path)} bytes, {len(pics)} pictures, binary {len(binary)} bytes")
    print(f"layout {len(layout)} bytes, workout tap dataType={args.workout_code}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
