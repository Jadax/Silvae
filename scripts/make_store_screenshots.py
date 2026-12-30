"""Build the Google Play phone screenshots for Silvae 0.6.x with device framing and captions.

Inputs: real Android screens in apps/android/store-assets/screens-v0.6.1/
        (01_garden, 02_plant_detail, 03_add_plant_photo_id, 04_plant_doctor,
        05_discover, 06_you) captured from the 0.6.1 build, plus the 512 px app icon.
Output: apps/android/store-assets/marketing-v0.6.1/01_...06_...png (1080x1920 PNG)

Run: python scripts/make_store_screenshots.py
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
STORE = ROOT / "apps" / "android" / "store-assets"
RAW = STORE / "screens-v0.6.1"
OUT = STORE / "marketing-v0.6.1"
OUT.mkdir(parents=True, exist_ok=True)

W, H = 1080, 1920
FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_SEMI = r"C:\Windows\Fonts\seguisb.ttf"
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"

CREAM = (255, 250, 240)
MUTED = (185, 204, 190)
LEAF = (114, 200, 149)
LEAF_DEEP = (45, 118, 80)
SUN = (242, 184, 75)
CARD = (22, 58, 40)
CARD_BORDER = (48, 96, 70)


def f(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size=size)


def make_bg() -> Image.Image:
    base = Image.new("RGB", (W, H), (10, 30, 20))
    d = ImageDraw.Draw(base)
    for y in range(H):
        t = y / H
        r = int(10 + (18 - 10) * t)
        g = int(30 + (50 - 30) * t)
        b = int(20 + (32 - 20) * t)
        d.line([(0, y), (W, y)], fill=(r, g, b))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-380, -420, 780, 540], fill=(45, 118, 80, 120))
    gd.ellipse([560, 1260, 1660, 2160], fill=(242, 184, 75, 46))
    gd.ellipse([-300, 1100, 460, 1760], fill=(45, 118, 80, 70))
    glow = glow.filter(ImageFilter.GaussianBlur(170))
    return Image.alpha_composite(base.convert("RGBA"), glow).convert("RGB")


BG = make_bg()
SCREENS = {
    "garden": Image.open(RAW / "01_garden.png").convert("RGB"),
    "detail": Image.open(RAW / "02_plant_detail.png").convert("RGB"),
    "add": Image.open(RAW / "03_add_plant_photo_id.png").convert("RGB"),
    "doctor": Image.open(RAW / "04_plant_doctor.png").convert("RGB"),
    "discover": Image.open(RAW / "05_discover.png").convert("RGB"),
}
LOGO = Image.open(STORE / "icon" / "app_icon_512.png").convert("RGBA")


def rounded_mask(w: int, h: int, r: int) -> Image.Image:
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
    return m


def pill(d: ImageDraw.ImageDraw, text: str, cx: int, cy: int, fnt, fg, bg, pad_x=26, pad_y=12):
    tw = d.textlength(text, font=fnt)
    bbox = d.textbbox((0, 0), text, font=fnt)
    th = bbox[3] - bbox[1]
    d.rounded_rectangle(
        [cx - tw / 2 - pad_x, cy - th / 2 - pad_y, cx + tw / 2 + pad_x, cy + th / 2 + pad_y],
        radius=int(th / 2 + pad_y),
        fill=bg,
    )
    d.text((cx, cy - 2), text, font=fnt, fill=fg, anchor="mm")


def fit_font(d: ImageDraw.ImageDraw, text: str, path: str, size: int, max_w: int):
    while size > 24:
        fnt = f(path, size)
        if d.textlength(text, font=fnt) <= max_w:
            return fnt
        size -= 2
    return f(path, size)


def paste_logo(img: Image.Image, cx: int, cy: int, size: int):
    logo = LOGO.resize((size, size), Image.Resampling.LANCZOS)
    img.paste(logo, (cx - size // 2, cy - size // 2), rounded_mask(size, size, int(size * 0.24)))


def phone_layer(screen_key: str, scale: float = 0.56, center_y: int = 1010) -> Image.Image:
    screen = SCREENS[screen_key]
    sw, sh = int(screen.width * scale), int(screen.height * scale)
    px = (W - sw) // 2
    py = center_y - sh // 2

    layer = BG.copy()
    sh_img = Image.new("RGBA", (sw + 180, sh + 180), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh_img)
    sd.rounded_rectangle([76, 84, sw + 96, sh + 104], radius=56, fill=(0, 0, 0, 190))
    sh_img = sh_img.filter(ImageFilter.GaussianBlur(30))
    layer.paste(sh_img, (px - 90, py - 84), sh_img)

    d = ImageDraw.Draw(layer)
    bezel = 11
    d.rounded_rectangle([px - bezel, py - bezel, px + sw + bezel, py + sh + bezel], radius=52, fill=(12, 24, 17))
    shot = screen.resize((sw, sh), Image.Resampling.LANCZOS)
    layer.paste(shot, (px, py), rounded_mask(sw, sh, 42))
    return layer


def top_caption(img: Image.Image, label: str, headline: str, sub: str):
    d = ImageDraw.Draw(img)
    lf = f(FONT_BOLD, 26)
    hf = fit_font(d, headline, FONT_BOLD, 66, 980)
    sf = fit_font(d, sub, FONT_SEMI, 36, 980)
    pill(d, label, W // 2, 62, lf, (10, 38, 26), LEAF, pad_x=26, pad_y=10)
    d.text((W // 2, 142), headline, font=hf, fill=CREAM, anchor="mm")
    d.text((W // 2, 212), sub, font=sf, fill=MUTED, anchor="mm")


def bottom_chips(img: Image.Image, chips: list[str]):
    d = ImageDraw.Draw(img)
    cf = f(FONT_SEMI, 30)
    gap = 16
    widths = [d.textlength(c, font=cf) + 52 for c in chips]
    total = sum(widths) + gap * (len(chips) - 1)
    x = (W - total) / 2
    y = 1836
    for c, w in zip(chips, widths):
        d.rounded_rectangle([x, y - 32, x + w, y + 32], radius=32, fill=CARD, outline=CARD_BORDER, width=2)
        d.text((x + w / 2, y - 2), c, font=cf, fill=CREAM, anchor="mm")
        x += w + gap


def save(img: Image.Image, name: str):
    path = OUT / name
    img.save(path, "PNG", optimize=True)
    print("wrote", path, path.stat().st_size)


def shot_garden():
    img = phone_layer("garden")
    top_caption(img, "SILVAE  |  FREE PLANT CARE", "Never forget a watering.", "Care plans that adapt to pot, soil, season and weather.")
    bottom_chips(img, ["Weather-aware", "Free core", "No ads"])
    save(img, "01_garden_never_forget.png")


def shot_detail():
    img = phone_layer("detail")
    top_caption(img, "PERSONAL CARE PLAN", "Water in 5 days. About 420 ml.", "Pot size, pot type and season shape every reminder.")
    bottom_chips(img, ["Why this schedule", "Feeding plan", "Care history"])
    save(img, "02_care_plan.png")


def shot_add():
    img = phone_layer("add")
    top_caption(img, "PHOTO ID  |  ADD A PLANT", "Snap it. We name it.", "Identify a plant from a photo, then get its care plan.")
    bottom_chips(img, ["400-species library", "5 free IDs a month", "Silvae Plus unlimited"])
    save(img, "03_photo_id.png")


def shot_doctor():
    img = phone_layer("doctor")
    top_caption(img, "PLANT DOCTOR", "Spot trouble early.", "Photo ID, a symptom checklist and step-by-step treatment.")
    bottom_chips(img, ["Photo ID", "Symptom checklist", "Save to journal"])
    save(img, "04_plant_doctor.png")


def shot_discover():
    img = phone_layer("discover")
    top_caption(img, "400-SPECIES LIBRARY", "Find the right plant for your space.", "Filter pet-safe species and check what suits your climate.")
    bottom_chips(img, ["Pet-safe filter", "Care guides", "Indoor + outdoor"])
    save(img, "05_discover_400_species.png")


def shot_features():
    img = BG.copy()
    d = ImageDraw.Draw(img)
    paste_logo(img, W // 2, 92, 96)
    d.text((W // 2, 178), "Plant care that remembers for you.", font=f(FONT_BOLD, 60), fill=CREAM, anchor="mm")
    d.text((W // 2, 242), "Free to start. Optional Silvae Plus for unlimited photo IDs.", font=f(FONT_SEMI, 32), fill=MUTED, anchor="mm")

    cards = [
        ("Personal care plans", "Pot, soil, season and real weather", "FREE", False),
        ("Plant Doctor", "Photo ID and a symptom checklist", "FREE", False),
        ("400-species library", "Care guides and pet-safe filter", "FREE", False),
        ("Growth journal", "Photos, notes and before / after", "FREE", False),
        ("Unlimited photo IDs", "Unlimited health checks too", "PLUS", True),
        ("Web + Android", "Syncs across your devices", "FREE", False),
    ]
    x0, y0 = 54, 310
    cw, ch = 474, 222
    gap_x, gap_y = 24, 20
    for i, (title, sub, tag, plus) in enumerate(cards):
        col = i % 2
        row = i // 2
        x = x0 + col * (cw + gap_x)
        y = y0 + row * (ch + gap_y)
        d.rounded_rectangle([x, y, x + cw, y + ch], radius=26, fill=CARD, outline=CARD_BORDER, width=2)
        tw = d.textlength(tag, font=f(FONT_BOLD, 22)) + 26
        tag_bg = SUN if plus else LEAF_DEEP
        d.rounded_rectangle([x + 26, y + 22, x + 26 + tw, y + 58], radius=18, fill=tag_bg)
        d.text((x + 26 + tw / 2, y + 40), tag, font=f(FONT_BOLD, 22), fill=CREAM if plus else CREAM, anchor="mm")
        tf = fit_font(d, title, FONT_BOLD, 40, cw - 52)
        d.text((x + 26, y + 104), title, font=tf, fill=CREAM, anchor="lm")
        sf = fit_font(d, sub, FONT_REG, 27, cw - 52)
        d.text((x + 26, y + 160), sub, font=sf, fill=MUTED, anchor="lm")

    y = 1500
    d.text((W // 2, y), "No ads. No data selling. Ever.", font=f(FONT_BOLD, 46), fill=CREAM, anchor="mm")
    d.text((W // 2, y + 62), "Free: every care feature and 5 photo IDs a month.", font=f(FONT_REG, 32), fill=MUTED, anchor="mm")
    bw = 740
    d.rounded_rectangle([W // 2 - bw // 2, y + 118, W // 2 + bw // 2, y + 224], radius=52, fill=SUN)
    d.text((W // 2, y + 169), "Free on Google Play", font=f(FONT_BOLD, 46), fill=(24, 40, 26), anchor="mm")
    d.text((W // 2, y + 282), "astraiva.app/apps/silvae.html", font=f(FONT_SEMI, 30), fill=MUTED, anchor="mm")
    save(img, "06_features_overview.png")


def main():
    shot_garden()
    shot_detail()
    shot_add()
    shot_doctor()
    shot_discover()
    shot_features()


if __name__ == "__main__":
    main()
