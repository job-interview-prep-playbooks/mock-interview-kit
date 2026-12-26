#!/usr/bin/env python3
"""Generate PNG favicon, OpenGraph card, and README preview image for Mock Interview Kit."""

from __future__ import annotations

import pathlib
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "docs" / "assets"


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/System/Library/Fonts/SFNS.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
        if bold
        else [
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/System/Library/Fonts/SFNS.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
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
    img = Image.new("RGBA", (32, 32), (30, 58, 138, 255))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, 31, 31), radius=7, fill=(30, 58, 138, 255))
    d.rounded_rectangle((6, 7, 26, 25), radius=4, fill=(255, 255, 255, 255))
    d.rectangle((9, 11, 23, 13), fill=(30, 58, 138, 255))
    d.rectangle((9, 16, 19, 18), fill=(180, 83, 9, 255))
    d.rectangle((9, 20, 21, 22), fill=(30, 58, 138, 255))
    img.save(ASSETS / "favicon-32.png")


def build_og_card() -> None:
    w, h = 1200, 630
    img = Image.new("RGB", (w, h), (250, 250, 249))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, w, 14), fill=(30, 58, 138))
    d.rounded_rectangle((46, 46, w - 46, h - 46), radius=16, fill=(255, 255, 255), outline=(231, 229, 228), width=2)

    f_tag = load_font(21, bold=True)
    f_h1 = load_font(46, bold=True)
    f_sub = load_font(24, bold=False)
    f_num = load_font(36, bold=True)
    f_lbl = load_font(18, bold=False)

    d.rounded_rectangle((86, 84, 392, 124), radius=18, fill=(254, 243, 199))
    d.text((104, 92), "MOCK INTERVIEW KIT", font=f_tag, fill=(146, 64, 14))

    d.text((86, 150), "Job Interview Playbooks,", font=f_h1, fill=(15, 23, 42))
    d.text((86, 208), "STAR Templates & Vacancy Timer", font=f_h1, fill=(15, 23, 42))
    d.text(
        (86, 282),
        "Turn any job posting into tailored behavioral questions, build a 6-story",
        font=f_sub,
        fill=(87, 83, 78),
    )
    d.text(
        (86, 318),
        "STAR matrix, and rehearse spoken answers under a 90-second split clock.",
        font=f_sub,
        fill=(87, 83, 78),
    )

    cards = [
        ("210+", "Role & employer playbooks"),
        ("15-10-55-20", "90s STAR timing split"),
        ("Python + Web", "Zero-dependency JD parser"),
    ]
    x = 86
    for val, lbl in cards:
        d.rounded_rectangle((x, 402, x + 322, 530), radius=12, fill=(245, 245, 244), outline=(231, 229, 228))
        d.text((x + 24, 426), val, font=f_num, fill=(30, 58, 138))
        d.text((x + 24, 480), lbl, font=f_lbl, fill=(87, 83, 78))
        x += 348

    img.save(ASSETS / "og-preview.png", optimize=True)


def build_readme_preview() -> None:
    w, h = 1280, 720
    img = Image.new("RGB", (w, h), (245, 245, 244))
    d = ImageDraw.Draw(img)

    d.rounded_rectangle((36, 28, w - 36, h - 28), radius=14, fill=(255, 255, 255), outline=(214, 211, 209), width=2)
    d.rounded_rectangle((38, 30, w - 38, 82), radius=12, fill=(250, 250, 249))
    d.line((38, 82, w - 38, 82), fill=(231, 229, 228), width=2)
    for idx, col in enumerate([(239, 68, 68), (245, 158, 11), (16, 185, 129)]):
        cx = 68 + idx * 22
        d.ellipse((cx - 6, 50, cx + 6, 62), fill=col)

    f_url = load_font(16)
    f_title = load_font(27, bold=True)
    f_bold = load_font(18, bold=True)
    f_reg = load_font(17, bold=False)
    f_sm = load_font(15, bold=False)
    f_clock = load_font(36, bold=True)

    d.rounded_rectangle((156, 41, 940, 71), radius=8, fill=(255, 255, 255), outline=(214, 211, 209))
    d.text(
        (174, 47),
        "https://job-interview-prep-playbooks.github.io/mock-interview-kit/",
        font=f_url,
        fill=(87, 83, 78),
    )

    d.text((76, 106), "Vacancy-to-Questions Parser & 90-Second STAR Split Timer", font=f_title, fill=(15, 23, 42))
    d.text(
        (76, 145),
        "Target posting: Clinic Operations Supervisor (8 front-desk coordinators, HIPAA, co-pay reconciliation)",
        font=f_reg,
        fill=(87, 83, 78),
    )

    # Timer strip
    d.rounded_rectangle((76, 188, w - 76, 294), radius=10, fill=(239, 246, 255), outline=(191, 219, 254))
    d.text((100, 204), "01:12", font=f_clock, fill=(30, 58, 138))
    d.text((225, 214), "Active beat: 25-70s Action (walk through 2-3 personal 'I' decisions)", font=f_bold, fill=(30, 64, 175))

    beats = [
        ("0-15s Situation", 100),
        ("15-25s Task", 370),
        ("25-70s Action ('I')", 640),
        ("70-90s Result (#)", 910),
    ]
    for btxt, bx in beats:
        d.rounded_rectangle((bx, 252, bx + 245, 282), radius=6, fill=(219, 234, 254))
        d.text((bx + 16, 258), btxt, font=f_sm, fill=(30, 58, 138))

    # Extracted prompts card
    d.rounded_rectangle((76, 316, w - 76, 650), radius=10, fill=(255, 255, 255), outline=(231, 229, 228))
    d.rectangle((77, 317, w - 77, 360), fill=(245, 245, 244))
    d.text((98, 330), "DETECTED JD THEME", font=f_sm, fill=(87, 83, 78))
    d.text((420, 330), "HIGH-PROBABILITY SPOKEN PROMPT TO REHEARSE", font=f_sm, fill=(87, 83, 78))

    rows = [
        ("Leadership & supervision", "Tell me about coaching a teammate whose accuracy slipped over several shifts."),
        ("Patient de-escalation", "Describe calming an upset patient or family member when a billing rule could not bend."),
        ("Accuracy & compliance", "Walk through a reconciliation discrepancy you caught and the safeguard you added."),
        ("Cross-shift handoffs", "Give an example of fixing a recurring handoff breakdown with nursing leads."),
    ]
    ry = 376
    for theme, prompt in rows:
        d.line((77, ry - 10, w - 77, ry - 10), fill=(231, 229, 228))
        d.rounded_rectangle((96, ry + 2, 386, ry + 40), radius=8, fill=(254, 243, 199))
        d.text((112, ry + 12), theme, font=f_bold, fill=(146, 64, 14))
        d.text((420, ry + 12), prompt, font=f_reg, fill=(28, 25, 23))
        ry += 68

    img.save(ASSETS / "mock-kit-preview.png", optimize=True)


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    build_favicon()
    build_og_card()
    build_readme_preview()
    print("Generated favicon-32.png, og-preview.png, and mock-kit-preview.png")


if __name__ == "__main__":
    main()
