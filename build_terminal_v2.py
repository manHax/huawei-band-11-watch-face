#!/usr/bin/env python3
"""Build Terminal v2 (fullscreen, larger typography) for Band 11 / 11 Pro.

    python build_terminal_v2.py
    python build_terminal_v2.py --user mnhkm --name terminal_v2_mnhkm
"""

import argparse
import io
import os
import sys

from PIL import Image

from hwface import preview, terminal_v2
from hwface.hwt import Picture, parse_bin, write_hwt

SCREEN = "HWHD14"  # Band 11 / 11 Pro, 286 x 482


def jpeg(img, size, quality=88):
    out = io.BytesIO()
    img.convert("RGB").resize(size, Image.LANCZOS).save(out, "JPEG", quality=quality)
    return out.getvalue()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="dist")
    ap.add_argument("--name", default="terminal_v2")
    ap.add_argument("--user", default="nrsy")
    ap.add_argument("--no-aod", action="store_true")
    ap.add_argument(
        "--workout-code",
        type=int,
        default=terminal_v2.DEFAULT_WORKOUT_CODE,
        help="Container dataType code for the Workout tap shortcut",
    )
    args = ap.parse_args(argv)

    os.makedirs(args.out, exist_ok=True)
    layout, pics, layers, layers_aod = terminal_v2.build(
        aod=not args.no_aod,
        user=args.user,
        workout_code=args.workout_code,
    )

    face = preview.render(layers, pics)
    face.save(os.path.join(args.out, f"{args.name}-preview.png"))
    face.resize((terminal_v2.W * 2, terminal_v2.H * 2), Image.NEAREST).save(
        os.path.join(args.out, f"{args.name}-preview@2x.png")
    )

    if layers_aod:
        preview.render(layers_aod, pics).save(os.path.join(args.out, f"{args.name}-aod-preview.png"))

    path = os.path.join(args.out, f"{args.name}.hwt")
    binary = write_hwt(
        path,
        layout,
        [Picture.from_rgba(im.width, im.height, im.convert("RGBA").tobytes()) for im in pics],
        title=f"Terminal2 {args.user}",
        author=args.user,
        screen=SCREEN,
        version="2.0.0",
        cover=jpeg(face, (506, 853)),
        icon=jpeg(face, (206, 347)),
    )

    layout2, pics2 = parse_bin(binary)
    assert layout2 == layout, "layout changed on the way in"
    assert len(pics2) == len(pics), "picture count changed"

    print(f"{path}: {os.path.getsize(path)} bytes, {len(pics)} pictures, binary {len(binary)} bytes")
    print(f"layout {len(layout)} bytes, user={args.user}, workout tap dataType={args.workout_code}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
