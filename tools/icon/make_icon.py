#!/usr/bin/env python3
"""Render the RipOff app icon from the arcade's player 1 ship (ShapeData.Body[0] + tread frame 0).

The geometry is parsed straight out of src/RipOff.Core/Shapes/ShapeData.g.cs (the same segments
Scene.DrawShip draws for CLASSIC 1), so the icon can't drift from the game art.

    python3 tools/icon/make_icon.py [--preview out.png]

Writes src/RipOff.Game/Icon.png (512), Icon.bmp (256, 24-bit) and Icon.ico (16..256). Needs Pillow.
"""
import argparse, math, re, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
SHAPES = ROOT / "src/RipOff.Core/Shapes/ShapeData.g.cs"
GAME = ROOT / "src/RipOff.Game"

BG = (6, 10, 18)          # #060A12
GLOW = (60, 170, 255)     # blue-cyan bloom
CORE = (235, 250, 255)    # phosphor white, faint ice tint
DIM = (150, 215, 255)     # dim (FE-move) segments: same phosphor, lower intensity
SEG = re.compile(r"new\((-?\d+),(-?\d+),(-?\d+),(-?\d+),(true|false)\)")


def player1_segments():
    src = SHAPES.read_text()
    def block(name):  # text of "public static readonly ... <name> = {" up to the next "public static"
        i = src.index(f" {name} = {{")
        return src[i:src.index("public static", i)]
    body = next(l for l in block("Body").splitlines() if "// player1" in l)
    anim = []
    for name in ("Anim8", "Anim9"):
        lines = block(name).splitlines()
        k = next(i for i, l in enumerate(lines) if "// player1" in l)
        anim.append(lines[k + 1])  # frame 0, as Scene.DrawShip draws it
    segs = []
    for line in [body] + anim:
        for m in SEG.finditer(line):
            x1, y1, x2, y2 = map(int, m.groups()[:4])
            segs.append((x1, y1, x2, y2, m.group(5) == "true"))
    return segs


def render(size, segs, ss=8):
    S = size * ss
    # background: dark navy with a soft radial lift in the middle (vignette toward the edges)
    bg = Image.new("RGB", (S, S), BG)
    lift = Image.new("L", (S, S), 0)
    ImageDraw.Draw(lift).ellipse([S * 0.18, S * 0.18, S * 0.82, S * 0.82], fill=255)
    lift = lift.filter(ImageFilter.GaussianBlur(S * 0.16))
    bg = Image.composite(Image.new("RGB", (S, S), (14, 24, 42)), bg, lift)

    xs = [v for s in segs for v in (s[0], s[2])]
    ys = [v for s in segs for v in (s[1], s[3])]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    span = max(max(xs) - min(xs), max(ys) - min(ys))
    pad = 0.20 if size >= 48 else (0.14 if size >= 32 else 0.08)
    k = S * (1 - 2 * pad) / span
    # Shape coords are pivot-relative with the nose at -y; drawing y straight down the image puts the nose up.
    pts = lambda s: ((S / 2 + (s[0] - cx) * k, S / 2 + (s[1] - cy) * k), (S / 2 + (s[2] - cx) * k, S / 2 + (s[3] - cy) * k))

    # stroke width in output pixels: bold enough to read at 16 px
    core_px = max(1.15, size * 0.022) if size < 64 else size * 0.018
    w = core_px * ss

    def stroke(width, dim_scale=1.0, only_bright=None):
        m = Image.new("L", (S, S), 0)
        d = ImageDraw.Draw(m)
        for s in segs:
            if only_bright is not None and s[4] == only_bright:
                continue
            a, b = pts(s)
            ww = width * (dim_scale if s[4] else 1.0)
            d.line([a, b], fill=255, width=max(1, int(round(ww))))
            r = ww / 2
            for p in (a, b):
                d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=255)
        return m

    img = bg
    # bloom: wide faint halo + tighter brighter glow
    for width, blur, alpha in ((w * 5.0, w * 3.2, 0.45), (w * 2.4, w * 1.2, 0.75)):
        m = stroke(width).filter(ImageFilter.GaussianBlur(blur))
        m = m.point(lambda v, a=alpha: int(v * a))
        img = Image.composite(Image.new("RGB", (S, S), GLOW), img, m)
    # crisp cores: dim segments slightly thinner/cooler, bright ones phosphor white
    img = Image.composite(Image.new("RGB", (S, S), DIM), img, stroke(w * 0.9, only_bright=False))
    img = Image.composite(Image.new("RGB", (S, S), CORE), img, stroke(w, only_bright=True))
    return img.resize((size, size), Image.LANCZOS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", help="also write a 512x512 RGBA PNG here")
    a = ap.parse_args()
    segs = player1_segments()
    if len(segs) != 28:
        sys.exit(f"expected 24 body + 4 tread segments for player 1, got {len(segs)}")
    big = render(512, segs).convert("RGBA")
    big.save(GAME / "Icon.png")
    if a.preview:
        big.save(a.preview)
    render(256, segs).save(GAME / "Icon.bmp")  # 24-bit, opaque: SDL_LoadBMP_RW reads it as the window icon
    sizes = [16, 32, 48, 64, 128, 256]
    frames = {s: render(s, segs).convert("RGBA") for s in sizes}
    frames[256].save(GAME / "Icon.ico", sizes=[(s, s) for s in sizes],
                     append_images=[frames[s] for s in sizes if s != 256])
    print("wrote Icon.png, Icon.bmp, Icon.ico")


if __name__ == "__main__":
    main()
