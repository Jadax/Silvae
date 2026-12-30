"""Build the Astraiva website hero images for Silvae from real 0.6.x app screens.

Outputs (1280x720 JPG) into the Astraiva Website repo when it exists next to this repo:
  D:/Dev/Astraiva Website/assets/img/silvae-garden-2026.jpg
  D:/Dev/Astraiva Website/assets/img/silvae-doctor-2026.jpg
  D:/Dev/Astraiva Website/assets/img/silvae-discover-2026.jpg

Run: python scripts/make_site_images.py
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "apps" / "android" / "store-assets" / "screens-v0.6.1"
ICON = ROOT / "apps" / "android" / "store-assets" / "icon" / "app_icon_512.png"
SITE_IMG = ROOT.parent / "Astraiva Website" / "assets" / "img"
if not SITE_IMG.exists():
    SITE_IMG = Path(r"D:\Dev\Astraiva Website\assets\img")

W, H = 1280, 720
FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_SEMI = r"C:\Windows\Fonts\seguisb.ttf"
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"

CREAM = (255, 250, 240)
FOREST = (32, 92, 61)
LEAF = (45, 118, 80)
SUN = (242, 184, 75)
MUTED = (90, 112, 96)


def f(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size=size)


def bg() -> Image.Image:
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    # soft green blob on the right behind the phone
    blob = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(blob)
    bd.ellipse([700, -260, 1600, 640], fill=(220, 235, 221, 255))
    bd.ellipse([560, 320, 1200, 980], fill=(242, 184, 75, 70))
    blob = blob.filter(ImageFilter.GaussianBlur(70))
    return Image.alpha_composite(img.convert("RGBA"), blob).convert("RGB")


def rounded_mask(w: int, h: int, r: int) -> Image.Image:
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
    return m


def hero(screen_name: str, out_name: str, kicker: str, headline_lines: list[str], sub: str, chips: list[str]):
    img = bg()
    d = ImageDraw.Draw(img)

    icon = Image.open(ICON).convert("RGBA").resize((56, 56), Image.Resampling.LANCZOS)
    img.paste(icon, (64, 48), rounded_mask(56, 56, 14))
    d.text((134, 62), "Silvae", font=f(FONT_BOLD, 34), fill=FOREST)
    d.text((134, 98), "Free plant care", font=f(FONT_REG, 19), fill=MUTED)

    d.text((64, 176), kicker, font=f(FONT_BOLD, 20), fill=LEAF)
    y = 214
    for line in headline_lines:
        d.text((64, y), line, font=f(FONT_BOLD, 58), fill=FOREST)
        y += 70
    sub_font = f(FONT_SEMI, 24)
    words = sub.split(" ")
    line = ""
    for w in words:
        cand = (line + " " + w).strip()
        if d.textlength(cand, font=sub_font) > 600:
            d.text((64, y + 18), line, font=sub_font, fill=MUTED)
            y += 36
            line = w
        else:
            line = cand
    if line:
        d.text((64, y + 18), line, font=sub_font, fill=MUTED)

    cx = 64
    cy = 610
    cf = f(FONT_SEMI, 20)
    for c in chips:
        tw = d.textlength(c, font=cf) + 34
        d.rounded_rectangle([cx, cy, cx + tw, cy + 42], radius=21, fill=(226, 240, 228), outline=(180, 208, 186), width=2)
        d.text((cx + tw / 2, cy + 19), c, font=cf, fill=FOREST, anchor="mm")
        cx += tw + 12

    # phone screenshot on the right at height 820 (bleeds top and bottom a little)
    screen = Image.open(RAW / screen_name).convert("RGB")
    ph = 820
    pw = int(screen.width * ph / screen.height)
    px = 830
    py = (H - ph) // 2
    shadow = Image.new("RGBA", (pw + 120, ph + 120), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle([40, 48, pw + 60, ph + 68], radius=48, fill=(0, 0, 0, 110))
    shadow = shadow.filter(ImageFilter.GaussianBlur(26))
    img.paste(shadow, (px - 56, py - 50), shadow)
    d.rounded_rectangle([px - 11, py - 11, px + pw + 11, py + ph + 11], radius=52, fill=(22, 44, 30))
    shot = screen.resize((pw, ph), Image.Resampling.LANCZOS)
    img.paste(shot, (px, py), rounded_mask(pw, ph, 42))

    img.save(SITE_IMG / out_name, "JPEG", quality=86, optimize=True)
    print("wrote", SITE_IMG / out_name)


def main():
    hero(
        "01_garden.png",
        "silvae-garden-2026.jpg",
        "SILVAE  |  PLANT CARE",
        ["Never forget", "a watering."],
        "Care plans that adapt to pot, soil, season and the real weather at your location.",
        ["Free core care", "No ads", "Web + Android"],
    )
    hero(
        "04_plant_doctor.png",
        "silvae-doctor-2026.jpg",
        "PLANT DOCTOR",
        ["Know the plant.", "Spot trouble early."],
        "Identify a plant from one photo, check symptoms and get treatment steps. 5 free photo IDs a month.",
        ["Photo ID", "400 species", "Silvae Plus unlimited"],
    )
    hero(
        "05_discover.png",
        "silvae-discover-2026.jpg",
        "400-SPECIES LIBRARY",
        ["Find the plant", "that fits your space."],
        "Browse care guides, filter pet-safe species and check what suits your climate and season.",
        ["Pet-safe filter", "Care guides", "Free"],
    )


if __name__ == "__main__":
    main()
