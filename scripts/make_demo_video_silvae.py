"""Build the vertical Silvae demo video from the real 0.6.1 Android screenshots.

Output: marketing/demo/silvae_demo_25s_vertical.mp4 (1080x1920, 30 fps, 25.6 s, H.264, no audio)
Cover:  marketing/demo/silvae_demo_cover.jpg

The phone screens are the real screens captured on the 0.6.1 build (apps/android/store-assets/screens-v0.6.1).
Slow zoom and captions are drawn in code. No AI-generated imagery, no third-party music, no em dashes.
"""
from __future__ import annotations

import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "marketing" / "demo"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT = OUT_DIR / "silvae_demo_25s_vertical.mp4"
COVER = OUT_DIR / "silvae_demo_cover.jpg"

W, H = 1080, 1920
FPS = 30
DURATION = 25.6

FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_SEMI = r"C:\Windows\Fonts\seguisb.ttf"
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"

# Silvae palette: forest green, cream, amber (matches the app's garden header and Add plant button).
GREEN = (38, 112, 74)
GREEN_LIGHT = (125, 205, 150)
AMBER = (238, 168, 52)
WHITE = (247, 250, 246)
MUTED = (168, 189, 174)
DARK_BEZEL = (17, 34, 26)
BG_TOP = (8, 27, 19)
BG_BOTTOM = (14, 42, 29)

SCREENS_DIR = ROOT / "apps" / "android" / "store-assets" / "screens-v0.6.1"
SCREEN_FILES = {
    "garden": SCREENS_DIR / "01_garden.png",
    "detail": SCREENS_DIR / "02_plant_detail.png",
    "add": SCREENS_DIR / "03_add_plant_photo_id.png",
    "doctor": SCREENS_DIR / "04_plant_doctor.png",
    "discover": SCREENS_DIR / "05_discover.png",
}
LOGO = ROOT / "apps" / "android" / "store-assets" / "icon" / "app_icon_512.png"


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size=size)


F_PILL = font(FONT_BOLD, 30)
F_H1 = font(FONT_BOLD, 66)
F_H1_SMALL = font(FONT_BOLD, 60)
F_SUB = font(FONT_SEMI, 40)
F_SUB_SMALL = font(FONT_REG, 33)
F_TITLE = font(FONT_BOLD, 88)
F_END_LINE = font(FONT_SEMI, 48)
F_END_SMALL = font(FONT_REG, 37)
F_BTN = font(FONT_BOLD, 44)
F_URL = font(FONT_REG, 30)
F_STEP = font(FONT_BOLD, 32)


def make_background() -> Image.Image:
    base = Image.new("RGB", (W, H), BG_TOP)
    draw = ImageDraw.Draw(base)
    for y in range(H):
        t = y / H
        r = int(BG_TOP[0] + (BG_BOTTOM[0] - BG_TOP[0]) * t)
        g = int(BG_TOP[1] + (BG_BOTTOM[1] - BG_TOP[1]) * t)
        b = int(BG_TOP[2] + (BG_BOTTOM[2] - BG_TOP[2]) * t)
        draw.line([(0, y), (W, y)], fill=(r, g, b))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-340, -320, 700, 520], fill=(44, 150, 96, 100))
    gd.ellipse([500, 1240, 1600, 2160], fill=(238, 168, 52, 70))
    gd.ellipse([-320, 1020, 360, 1660], fill=(28, 108, 72, 90))
    glow = glow.filter(ImageFilter.GaussianBlur(170))
    return Image.alpha_composite(base.convert("RGBA"), glow).convert("RGB")


BG = make_background()
SCREENS = {k: Image.open(v).convert("RGB") for k, v in SCREEN_FILES.items()}
LOGO_IMG = Image.open(LOGO).convert("RGBA")

# Each raw screen is 1080x2340. Fit it in a 0.60-scale phone body with a dark bezel.
SHOT_W, SHOT_H = 1080, 2340
BASE_SCALE = 0.60
PHONE_CENTER_Y = 995

_SW0 = int(SHOT_W * BASE_SCALE)
_SH0 = int(SHOT_H * BASE_SCALE)
_shadow = Image.new("RGBA", (_SW0 + 160, _SH0 + 160), (0, 0, 0, 0))
_sd = ImageDraw.Draw(_shadow)
_sd.rounded_rectangle([56, 64, _SW0 + 104, _SH0 + 112], radius=64, fill=(0, 0, 0, 190))
SHADOW = _shadow.filter(ImageFilter.GaussianBlur(32))


def rounded_mask(w: int, h: int, radius: int) -> Image.Image:
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    return mask


def draw_pill(draw: ImageDraw.ImageDraw, text: str, cx: int, cy: int, fnt, fg, bg, pad_x=28, pad_y=12):
    tw = draw.textlength(text, font=fnt)
    bbox = draw.textbbox((0, 0), text, font=fnt)
    th = bbox[3] - bbox[1]
    draw.rounded_rectangle(
        [cx - tw / 2 - pad_x, cy - th / 2 - pad_y, cx + tw / 2 + pad_x, cy + th / 2 + pad_y],
        radius=int(th / 2 + pad_y),
        fill=bg,
    )
    draw.text((cx, cy - 2), text, font=fnt, fill=fg, anchor="mm")


def paste_logo(img: Image.Image, cx: int, cy: int, size: int, radius: int | None = None):
    logo = LOGO_IMG.resize((size, size), Image.Resampling.LANCZOS)
    r = radius or int(size * 0.24)
    mask = rounded_mask(size, size, r)
    img.paste(logo, (cx - size // 2, cy - size // 2), mask)


def compose_phone(base: Image.Image, screen_key: str, zoom: float) -> Image.Image:
    out = base.copy()
    scale = BASE_SCALE * zoom
    sw, sh = int(SHOT_W * scale), int(SHOT_H * scale)
    px = (W - sw) // 2
    py = PHONE_CENTER_Y - sh // 2

    ssx = px + sw // 2 - SHADOW.width // 2
    ssy = py + sh // 2 - SHADOW.height // 2
    out.paste(SHADOW, (ssx, ssy), SHADOW)

    d = ImageDraw.Draw(out)
    bezel = int(14 * zoom)
    d.rounded_rectangle(
        [px - bezel, py - bezel, px + sw + bezel, py + sh + bezel],
        radius=int(52 * zoom),
        fill=DARK_BEZEL,
    )
    shot = SCREENS[screen_key].resize((sw, sh), Image.Resampling.LANCZOS)
    mask = rounded_mask(sw, sh, int(40 * zoom))
    out.paste(shot, (px, py), mask)
    return out


def caption_top(img: Image.Image, step: str, headline: str, f_head=F_H1):
    d = ImageDraw.Draw(img)
    draw_pill(d, step, W // 2, 78, F_STEP, (16, 46, 30), GREEN_LIGHT, pad_x=26, pad_y=12)
    d.text((W // 2, 162), headline, font=f_head, fill=WHITE, anchor="mm")


def caption_bottom(img: Image.Image, line1: str, line2: str):
    d = ImageDraw.Draw(img)
    d.text((W // 2, 1826), line1, font=F_SUB, fill=WHITE, anchor="mm")
    d.text((W // 2, 1880), line2, font=F_SUB_SMALL, fill=MUTED, anchor="mm")


def scene_a(local: float, dur: float) -> Image.Image:
    img = BG.copy()
    d = ImageDraw.Draw(img)
    paste_logo(img, W // 2, 500, 250)
    d.text((W // 2, 760), "Water the right plant", font=F_TITLE, fill=WHITE, anchor="mm")
    d.text((W // 2, 862), "on the right day.", font=F_TITLE, fill=WHITE, anchor="mm")
    draw_pill(d, "Free plant care for Android and web", W // 2, 986, font(FONT_BOLD, 40), (22, 44, 30), AMBER, pad_x=36, pad_y=18)
    d.text((W // 2, 1104), "No ads. No data selling.", font=font(FONT_REG, 44), fill=MUTED, anchor="mm")
    return img


def scene_b(local: float, dur: float) -> Image.Image:
    k = local / dur
    img = BG.copy()
    img = compose_phone(img, "garden", 1.0 + 0.045 * k)
    caption_top(img, "YOUR GARDEN", "Every plant at a glance")
    caption_bottom(img, "See what needs water today", "Tap Water and the plan recalculates.")
    return img


def scene_c(local: float, dur: float) -> Image.Image:
    k = local / dur
    img = BG.copy()
    img = compose_phone(img, "detail", 1.3 - 0.045 * k)
    caption_top(img, "CARE PLAN", "Built for your pot and season", F_H1_SMALL)
    caption_bottom(img, "Pot, soil, season and local weather", "Water in 5 days, about 420 ml.")
    return img


def scene_d(local: float, dur: float) -> Image.Image:
    k = local / dur
    img = BG.copy()
    img = compose_phone(img, "add", 1.0 + 0.045 * k)
    caption_top(img, "PHOTO ID", "Find out what it is")
    caption_bottom(img, "400 species with full care guides", "5 free IDs a month. Cached ones are free.")
    return img


def scene_e(local: float, dur: float) -> Image.Image:
    k = local / dur
    img = BG.copy()
    img = compose_phone(img, "doctor", 1.3 - 0.045 * k)
    caption_top(img, "PLANT DOCTOR", "Leaves looking wrong?")
    caption_bottom(img, "Identify the plant from a photo", "Then check symptoms for a likely cause.")
    return img


def scene_f(local: float, dur: float) -> Image.Image:
    img = BG.copy()
    d = ImageDraw.Draw(img)
    paste_logo(img, W // 2, 430, 200)
    d.text((W // 2, 640), "Silvae", font=font(FONT_BOLD, 108), fill=WHITE, anchor="mm")
    d.text((W // 2, 750), "Plant care that adapts to you", font=F_END_LINE, fill=GREEN_LIGHT, anchor="mm")
    d.line([(W // 2 - 260, 834), (W // 2 + 260, 834)], fill=(48, 86, 64), width=2)
    d.text((W // 2, 920), "Free core. No ads. No data selling.", font=F_END_LINE, fill=WHITE, anchor="mm")
    d.text((W // 2, 998), "Watering plan, 400 species, photo ID, journal.", font=F_END_SMALL, fill=MUTED, anchor="mm")
    btn_text = "Free on Google Play"
    tw = d.textlength(btn_text, font=F_BTN)
    bw = tw + 110
    d.rounded_rectangle([W // 2 - bw / 2, 1090, W // 2 + bw / 2, 1196], radius=53, fill=AMBER)
    d.text((W // 2, 1142), btn_text, font=F_BTN, fill=(26, 36, 24), anchor="mm")
    d.text(
        (W // 2, 1272),
        "play.google.com/store/apps/details?id=org.silvae",
        font=F_URL,
        fill=MUTED,
        anchor="mm",
    )
    d.text((W // 2, 1790), "Made by Astraiva", font=font(FONT_REG, 30), fill=(124, 152, 132), anchor="mm")
    return img


SCENES = [
    (0.0, 2.8, scene_a),
    (2.8, 7.2, scene_b),
    (7.2, 11.8, scene_c),
    (11.8, 16.2, scene_d),
    (16.2, 20.6, scene_e),
    (20.6, 25.6, scene_f),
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
        frame = render_frame(9.2)
        frame.save(COVER, quality=92)
        print("wrote", COVER)
        return

    total = int(DURATION * FPS)
    cmd = [
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-f",
        "rawvideo",
        "-vcodec",
        "rawvideo",
        "-s",
        f"{W}x{H}",
        "-pix_fmt",
        "rgb24",
        "-r",
        str(FPS),
        "-i",
        "-",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "20",
        "-pix_fmt",
        "yuv420p",
        "-profile:v",
        "high",
        "-level",
        "4.2",
        "-movflags",
        "+faststart",
        str(OUT),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    for i in range(total):
        t = i / FPS
        frame = render_frame(t)
        proc.stdin.write(frame.tobytes())
        if i % 90 == 0:
            print(f"frame {i}/{total}", flush=True)
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise SystemExit(f"ffmpeg failed with {rc}")
    print("wrote", OUT, OUT.stat().st_size, "bytes")
    render_frame(9.2).save(COVER, quality=92)
    print("wrote", COVER)


if __name__ == "__main__":
    main()
