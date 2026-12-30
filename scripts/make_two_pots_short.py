"""Build the Silvae two-pots Short from real screens of the 0.6.2 web app.

Story: two Monsteras, one in terracotta and one in plastic. Water one, tap Still
moist on the other, pause on the two cards with "Which pot would you check
tomorrow?", then open Why this schedule for the answer.

Raw screens are real captures from silvae.vercel.app at a 390x844 mobile viewport
(2x DPR) on 30 Dec 2026, saved in marketing/demo/silvae-two-pots/.
Output: marketing/demo/silvae_two_pots_28s_vertical.mp4 (1080x1920, 30 fps, 27.5 s)
Cover:  marketing/demo/silvae_two_pots_cover.jpg
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "marketing" / "demo" / "silvae-two-pots"
OUT_DIR = ROOT / "marketing" / "demo"
OUT = OUT_DIR / "silvae_two_pots_28s_vertical.mp4"
COVER = OUT_DIR / "silvae_two_pots_cover.jpg"
LOGO_PATH = ROOT / "apps" / "android" / "store-assets" / "icon" / "app_icon_512.png"

W, H = 1080, 1920
FPS = 30
DURATION = 27.5

FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_SEMI = r"C:\Windows\Fonts\seguisb.ttf"
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"

GREEN_LIGHT = (125, 205, 150)
AMBER = (238, 168, 52)
WHITE = (247, 250, 246)
MUTED = (168, 189, 174)
BG_TOP = (8, 27, 19)
BG_BOTTOM = (14, 42, 29)
DARK_BEZEL = (17, 34, 26)


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size=size)


def make_background() -> Image.Image:
    base = Image.new("RGB", (W, H), BG_TOP)
    d = ImageDraw.Draw(base)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(
            int(BG_TOP[0] + (BG_BOTTOM[0] - BG_TOP[0]) * t),
            int(BG_TOP[1] + (BG_BOTTOM[1] - BG_TOP[1]) * t),
            int(BG_TOP[2] + (BG_BOTTOM[2] - BG_TOP[2]) * t),
        ))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-360, -340, 720, 520], fill=(44, 150, 96, 100))
    gd.ellipse([520, 1240, 1620, 2160], fill=(238, 168, 52, 65))
    gd.ellipse([-320, 1000, 380, 1660], fill=(28, 108, 72, 90))
    glow = glow.filter(ImageFilter.GaussianBlur(170))
    return Image.alpha_composite(base.convert("RGBA"), glow).convert("RGB")


BG = make_background()
LOGO = Image.open(LOGO_PATH).convert("RGBA")
SCREEN_HOME = Image.open(RAW / "01_home_due.png").convert("RGB")
CARDS = Image.open(RAW / "02_cards.png").convert("RGB")
CARD_TERRACOTTA = Image.open(RAW / "02_card_terracotta.png").convert("RGB")
CARD_PLASTIC = Image.open(RAW / "02_card_plastic.png").convert("RGB")
WHY_T = Image.open(RAW / "03_why_terracotta.png").convert("RGB")
WHY_P = Image.open(RAW / "04_why_plastic.png").convert("RGB")


def fit_font(draw: ImageDraw.ImageDraw, text: str, path: str, size: int, max_width: int, min_size: int = 24):
    f = font(path, size)
    while size > min_size and draw.textlength(text, font=f) > max_width:
        size -= 2
        f = font(path, size)
    return f


def draw_fit(draw: ImageDraw.ImageDraw, text: str, cx: int, y: int, path: str, size: int, fill, max_width: int = 980, anchor: str = "mm", min_size: int = 24):
    f = fit_font(draw, text, path, size, max_width, min_size)
    draw.text((cx, y), text, font=f, fill=fill, anchor=anchor)


def rounded_mask(w: int, h: int, radius: int) -> Image.Image:
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    return m


def draw_pill(draw: ImageDraw.ImageDraw, text: str, cx: int, cy: int, fg, bg, size: int = 30, pad_x: int = 28, pad_y: int = 12, max_width: int = 980):
    f = fit_font(draw, text, FONT_BOLD, size, max_width - pad_x * 2)
    bbox = draw.textbbox((0, 0), text, font=f)
    tw = draw.textlength(text, font=f)
    th = bbox[3] - bbox[1]
    draw.rounded_rectangle(
        [cx - tw / 2 - pad_x, cy - th / 2 - pad_y, cx + tw / 2 + pad_x, cy + th / 2 + pad_y],
        radius=int(th / 2 + pad_y), fill=bg,
    )
    draw.text((cx, cy - 2), text, font=f, fill=fg, anchor="mm")


def paste_logo(img: Image.Image, cx: int, cy: int, size: int):
    logo = LOGO.resize((size, size), Image.Resampling.LANCZOS)
    mask = rounded_mask(size, size, int(size * 0.24))
    img.paste(logo, (cx - size // 2, cy - size // 2), mask)


def paste_rounded(base: Image.Image, src: Image.Image, x: int, y: int, w: int, radius: int, shadow: bool = True) -> int:
    h = round(src.height * w / src.width)
    im = src.resize((w, h), Image.Resampling.LANCZOS).convert("RGBA")
    if shadow:
        sh = Image.new("RGBA", (w + 120, h + 120), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([60, 68, w + 56, h + 64], radius=radius, fill=(0, 0, 0, 170))
        sh = sh.filter(ImageFilter.GaussianBlur(26))
        base.paste(sh, (x - 60, y - 56), sh)
    base.paste(im, (x, y), rounded_mask(w, h, radius))
    return h


def compose_phone(base: Image.Image, screen: Image.Image, zoom: float = 1.0) -> Image.Image:
    out = base.copy()
    h = int(1340 * zoom)
    w = round(screen.width * h / screen.height)
    x = (W - w) // 2
    y = 300
    d = ImageDraw.Draw(out)
    sh = Image.new("RGBA", (w + 140, h + 140), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([66, 72, w + 68, h + 70], radius=60, fill=(0, 0, 0, 195))
    sh = sh.filter(ImageFilter.GaussianBlur(30))
    out.paste(sh, (x - 68, y - 66), sh)
    b = 14
    d.rounded_rectangle([x - b, y - b, x + w + b, y + h + b], radius=54, fill=DARK_BEZEL)
    im = screen.resize((w, h), Image.Resampling.LANCZOS)
    out.paste(im, (x, y), rounded_mask(w, h, 40))
    return out


def caption_top(img: Image.Image, pill: str, headline: str, h_size: int = 64):
    d = ImageDraw.Draw(img)
    draw_pill(d, pill, W // 2, 82, (16, 46, 30), GREEN_LIGHT, size=30, pad_x=26, pad_y=12)
    draw_fit(d, headline, W // 2, 168, FONT_BOLD, h_size, WHITE, max_width=1000)


def caption_bottom(img: Image.Image, line1: str, line2: str):
    d = ImageDraw.Draw(img)
    draw_fit(d, line1, W // 2, 1818, FONT_SEMI, 40, WHITE, max_width=1000)
    draw_fit(d, line2, W // 2, 1876, FONT_REG, 32, MUTED, max_width=1000)


def scene_a(local: float, dur: float) -> Image.Image:
    img = BG.copy()
    d = ImageDraw.Draw(img)
    paste_logo(img, W // 2, 460, 230)
    draw_fit(d, "Same plant. Two pots.", W // 2, 730, FONT_BOLD, 90, WHITE, max_width=1000)
    draw_pill(d, "Terracotta vs plastic", W // 2, 850, (22, 44, 30), AMBER, size=42, pad_x=38, pad_y=18)
    draw_fit(d, "Which one needs water first?", W // 2, 970, FONT_REG, 44, MUTED, max_width=1000)
    return img


def scene_b(local: float, dur: float) -> Image.Image:
    k = local / dur
    img = compose_phone(BG, SCREEN_HOME, 1.0 + 0.035 * k)
    caption_top(img, "TODAY", "Both are due today")
    caption_bottom(img, "Tap Watered on the terracotta.", "Tap Still moist on the plastic.")
    return img


def scene_c(local: float, dur: float) -> Image.Image:
    k = local / dur
    img = BG.copy()
    caption_top(img, "AFTER ONE TAP EACH", "Which pot would you check tomorrow?", h_size=58)
    # Keep the same order as the home screen and the reveal: terracotta first, plastic second.
    w = 720
    zoom = 1.0 + 0.02 * k
    cw = int(w * zoom)
    h_t = round(CARD_TERRACOTTA.height * cw / CARD_TERRACOTTA.width)
    h_p = round(CARD_PLASTIC.height * cw / CARD_PLASTIC.width)
    x = (W - cw) // 2
    y_t = 278 - (h_t - round(CARD_TERRACOTTA.height * w / CARD_TERRACOTTA.width)) // 2
    gap = 26
    y_p = y_t + h_t + gap
    paste_rounded(img, CARD_TERRACOTTA, x, y_t, cw, radius=30)
    paste_rounded(img, CARD_PLASTIC, x, y_p, cw, radius=30)
    caption_bottom(img, "Terracotta: Watered today.", "Plastic: Checked today, still damp.")
    return img


def scene_d(local: float, dur: float) -> Image.Image:
    img = BG.copy()
    d = ImageDraw.Draw(img)
    caption_top(img, "WHY THIS SCHEDULE?", "Here's what the pot changes", h_size=60)
    cw = 820
    h_t = round(WHY_T.height * cw / WHY_T.width)
    h_p = round(WHY_P.height * cw / WHY_P.width)
    x = (W - cw) // 2
    y1 = 330
    draw_pill(d, "Terracotta pot", W // 2, y1 - 44, (22, 44, 30), AMBER, size=30, pad_x=24, pad_y=10)
    paste_rounded(img, WHY_T, x, y1, cw, radius=26)
    y2 = y1 + h_t + 95
    draw_pill(d, "Plastic pot", W // 2, y2 - 44, (16, 46, 30), GREEN_LIGHT, size=30, pad_x=24, pad_y=10)
    paste_rounded(img, WHY_P, x, y2, cw, radius=26)
    if local >= 3.8:
        ay = y2 + h_p + 76
        draw_pill(d, "Check the plastic pot tomorrow", W // 2, ay, (16, 46, 30), GREEN_LIGHT, size=40, pad_x=34, pad_y=16)
        draw_fit(d, "It is still damp today. Terracotta dries faster, but it was watered today.", W // 2, ay + 68, FONT_REG, 34, MUTED, max_width=1000)
    caption_bottom(img, "Terracotta wicks water away: -15%.", "Starts on the same finger check for both.")
    return img


def scene_e(local: float, dur: float) -> Image.Image:
    img = BG.copy()
    d = ImageDraw.Draw(img)
    paste_logo(img, W // 2, 390, 200)
    draw_fit(d, "Silvae", W // 2, 580, FONT_BOLD, 104, WHITE, max_width=900)
    draw_fit(d, "Still damp? Tap Still moist.", W // 2, 700, FONT_SEMI, 52, GREEN_LIGHT, max_width=960)
    draw_fit(d, "It logs the check, then says check soil tomorrow.", W // 2, 780, FONT_REG, 40, WHITE, max_width=960)
    d.line([(W // 2 - 280, 860), (W // 2 + 280, 860)], fill=(50, 88, 66), width=2)
    draw_pill(d, "Free on Google Play and web", W // 2, 960, (26, 36, 24), AMBER, size=42, pad_x=38, pad_y=18)
    draw_fit(d, "play.google.com/store/apps/details?id=org.silvae", W // 2, 1070, FONT_REG, 30, MUTED, max_width=1000)
    draw_fit(d, "silvae.vercel.app", W // 2, 1120, FONT_REG, 34, WHITE, max_width=900)
    draw_fit(d, "No ads. No data selling.", W // 2, 1210, FONT_REG, 36, MUTED, max_width=900)
    draw_fit(d, "Made by Astraiva", W // 2, 1790, FONT_REG, 30, (124, 152, 132), max_width=900)
    return img


SCENES = [
    (0.0, 3.0, scene_a),
    (3.0, 8.0, scene_b),
    (8.0, 14.5, scene_c),
    (14.5, 22.5, scene_d),
    (22.5, 27.5, scene_e),
]
FADE = 0.35


def smooth(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def render_frame(t: float) -> Image.Image:
    for start, end, fn in SCENES:
        if start <= t < end or (fn is SCENES[-1][2] and t >= end):
            local = t - start
            dur = end - start
            img = fn(local, dur)
            alpha = min(smooth(local / FADE), smooth((dur - local) / FADE))
            if alpha >= 0.999:
                return img
            return Image.blend(BG, img, alpha)
    return BG


def main() -> None:
    if "--cover" in sys.argv:
        render_frame(10.5).save(COVER, quality=92)
        print("wrote", COVER)
        return

    total = int(DURATION * FPS)
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        "-profile:v", "high", "-level", "4.2", "-movflags", "+faststart", str(OUT),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    for i in range(total):
        proc.stdin.write(render_frame(i / FPS).tobytes())
        if i % 90 == 0:
            print(f"frame {i}/{total}", flush=True)
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise SystemExit(f"ffmpeg failed with {rc}")
    print("wrote", OUT, OUT.stat().st_size, "bytes")
    render_frame(10.5).save(COVER, quality=92)
    print("wrote", COVER)


if __name__ == "__main__":
    main()
