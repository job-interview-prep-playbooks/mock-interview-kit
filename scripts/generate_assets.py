#!/usr/bin/env python3
"""Generate Editorial-themed PNG favicon and OpenGraph card for Mock Interview Kit."""

from __future__ import annotations

import pathlib
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "docs" / "assets"

PAPER = (248, 246, 240)
PAPER_2 = (240, 237, 229)
INK = (22, 22, 28)
INK_2 = (62, 62, 70)
MUTED = (115, 111, 104)
RULE = (210, 206, 198)
GREEN = (34, 118, 72)


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [
            "/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf",
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/System/Library/Fonts/SFNS.ttf",
        ]
        if bold
        else [
            "/System/Library/Fonts/Supplemental/Georgia.ttf",
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/System/Library/Fonts/SFNS.ttf",
        ]
    )
    for path in candidates:
        if pathlib.Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size)
            except Exception:
                pass
    return ImageFont.load_default()


def build_favicon() -> None:
    img = Image.new("RGBA", (32, 32), (*PAPER, 255))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 31, 31), outline=(*INK, 255), width=2)
    d.rectangle((0, 0, 31, 6), fill=(*INK, 255))
    d.rectangle((5, 12, 26, 15), fill=(*INK, 255))
    d.rectangle((5, 19, 19, 22), fill=(*GREEN, 255))
    d.rectangle((5, 25, 23, 27), fill=(*INK, 255))
    img.save(ASSETS / "favicon-32.png")


def build_og_card() -> None:
    w, h = 1200, 630
    img = Image.new("RGB", (w, h), PAPER)
    d = ImageDraw.Draw(img)

    d.rectangle((64, 56, w - 64, 62), fill=INK)
    f_brand = load_font(24, bold=True)
    f_h1 = load_font(62, bold=True)
    f_sub = load_font(27, bold=False)
    f_num = load_font(48, bold=True)
    f_lbl = load_font(19, bold=True)

    d.text((64, 78), "Mock Interview Kit", font=f_brand, fill=INK)
    d.rectangle((w - 220, 78, w - 64, 112), fill=GREEN)
    d.text((w - 204, 83), "90s STAR Clock", font=f_lbl, fill=PAPER)

    d.text((64, 156), "Rehearse for the job", font=f_h1, fill=INK)
    d.text((64, 226), "you applied for", font=f_h1, fill=INK)
    d.text(
        (64, 316),
        "Turn any job posting into spoken behavioral prompts, build six",
        font=f_sub,
        fill=INK_2,
    )
    d.text(
        (64, 354),
        "STAR stories, and practice answers under a ninety-second clock.",
        font=f_sub,
        fill=INK_2,
    )

    d.rectangle((64, 430, w - 64, 434), fill=INK)
    cols = [
        ("210", "Role & employer clusters"),
        ("15-10-55-20", "Spoken STAR timing split"),
        ("Python + Web", "Zero-dependency parser"),
    ]
    x = 64
    for idx, (val, lbl) in enumerate(cols):
        if idx > 0:
            d.line((x - 24, 450, x - 24, 566), fill=RULE, width=1)
        d.text((x, 452), val, font=f_num, fill=INK)
        d.text((x, 518), lbl, font=f_lbl, fill=MUTED)
        x += 376

    img.save(ASSETS / "og-preview.png", optimize=True)


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    build_favicon()
    build_og_card()
    print("Generated Editorial favicon-32.png and og-preview.png")


if __name__ == "__main__":
    main()
