"""FORM LABX logo seçenekleri (fitness odaklı). Ücretsiz, Pillow ile.

A · Çapraz dambıl: iki dambıl X oluşturur (LABX'in X'i + spor amblemi).
B · Plaka göstergesi: ağırlık plakası + mint ölçüm göstergesi (bilim + spor).
C · Halter monogramı: kalın "FL" harflerinin önünden geçen halter.
Yazı: Barlow Condensed Black (atletik), X mint.

Kullanım:  python3 -m src.logo_options
Çıktı:     INDIR/logo_secenekleri/
"""
from pathlib import Path
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "ASSETS/fonts"
OUT = ROOT / "INDIR/logo_secenekleri"

WHITE, GRAY, DIM = (242, 244, 245), (168, 175, 180), (100, 107, 112)
MINT = (94, 227, 181)
GRAPHITE = (14, 15, 16)
SS = 4  # süper örnekleme


def F(name, size, wght=None):
    f = ImageFont.truetype(str(FONTS / name), int(size))
    if wght is not None:
        f.set_variation_by_axes([wght])
    return f


BLACK = "BarlowCondensed-Black.ttf"
BOLD = "BarlowCondensed-Bold.ttf"
MONO = "JetBrainsMono-Variable.ttf"


def graphite(w, h, cx=0.5, cy=0.45, glow=1.4, seed=7):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    s = max(w, h)
    r = np.sqrt(((xx - w * cx) / s) ** 2 + ((yy - h * cy) / s) ** 2)
    g = np.clip(1 - r * 1.7, 0, 1) ** 2 * glow
    img = np.array(GRAPHITE, np.float32) + g[..., None] * np.array([22, 25, 26], np.float32)
    img += np.random.default_rng(seed).normal(0, 2.0, (h, w, 1))
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")


# ------------------------------------------------------------------ çizim yardımcıları
def dumbbell(L, color, plate_color=None):
    """Yatay dambıl, L genişliğinde şeffaf katman."""
    plate_color = plate_color or color
    h = int(L * 0.42)
    im = Image.new("RGBA", (L, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cy = h / 2
    bar = L * 0.055
    d.rounded_rectangle((L * 0.03, cy - bar / 2, L * 0.97, cy + bar / 2), bar / 2, fill=color)
    for side in (-1, 1):
        # iç büyük plaka, dış küçük plaka
        for off, pw, ph in ((0.25, 0.10, 0.98), (0.135, 0.08, 0.66)):
            x = L / 2 + side * (L / 2 - L * off)
            d.rounded_rectangle((x - L * pw / 2, cy - h * ph / 2, x + L * pw / 2, cy + h * ph / 2),
                                L * 0.018, fill=plate_color)
    return im


def rotated(layer, angle):
    return layer.rotate(angle, resample=Image.BICUBIC, expand=True)


def paste_center(base, layer, cx, cy):
    base.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))


# ------------------------------------------------------------------ işaretler
def mark_A(S):
    """Çapraz dambıl X."""
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    L = int(S * 0.98)
    w = dumbbell(L, WHITE)
    m = dumbbell(L, MINT)
    paste_center(im, rotated(w, 45), S / 2, S / 2)
    # mint olan üstte, ortada kesişim için ince bir koyu boşluk (derinlik)
    mm = rotated(m, -45)
    gap = rotated(dumbbell(L, (14, 15, 16, 255)), -45)
    gap = gap.resize((int(gap.width * 1.0), int(gap.height * 1.0)))
    # boşluk efekti: mint dambılın sapını kalınlaştırılmış koyu çizgiyle çerçevele
    halo = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    r = S * 0.055
    a = math.radians(45)
    for t in np.linspace(-0.17, 0.17, 60):
        x = S / 2 + t * S * math.cos(a)
        y = S / 2 + t * S * math.sin(a)
        hd.ellipse((x - r, y - r, x + r, y + r), fill=GRAPHITE + (255,))
    im.alpha_composite(halo)
    paste_center(im, mm, S / 2, S / 2)
    return im


def mark_B(S):
    """Ağırlık plakası + ölçüm göstergesi."""
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S / 2
    R = S * 0.42
    d.ellipse((c - R, c - R, c + R, c + R), fill=WHITE)                 # dış jant
    R2 = R * 0.80
    d.ellipse((c - R2, c - R2, c + R2, c + R2), fill=(26, 29, 31, 255))  # plaka yüzü
    # tutma delikleri (3 adet)
    for ang in (90, 210, 330):
        a = math.radians(ang)
        px, py = c + math.cos(a) * R2 * 0.62, c - math.sin(a) * R2 * 0.62
        slot = Image.new("RGBA", (int(R2 * 0.56), int(R2 * 0.20)), (0, 0, 0, 0))
        ImageDraw.Draw(slot).rounded_rectangle((0, 0, slot.width - 1, slot.height - 1), slot.height / 2,
                                               fill=(62, 67, 71, 255))
        paste_center(im, slot.rotate(ang - 90, expand=True, resample=Image.BICUBIC), px, py)
    # göbek
    R3 = R2 * 0.30
    d.ellipse((c - R3, c - R3, c + R3, c + R3), fill=WHITE)
    R4 = R3 * 0.48
    d.ellipse((c - R4, c - R4, c + R4, c + R4), fill=GRAPHITE + (255,))
    # mint gösterge yayı (dış jantın üstünde, %70)
    Rg = R * 1.0
    wg = int(R * 0.20)
    d.arc((c - Rg + wg / 2, c - Rg + wg / 2, c + Rg - wg / 2, c + Rg - wg / 2), start=135, end=135 + 270 * 0.72,
          fill=MINT, width=wg)
    return im


def mark_C(S):
    """Halter monogramı: FL + önünden geçen halter."""
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = F(BLACK, S * 0.72)
    d.text((S / 2, S * 0.53), "FL", font=f, fill=WHITE, anchor="mm")
    # halter: ortada, harflerin önünden
    cy = S * 0.53
    bar = S * 0.045
    d.rectangle((S * 0.04, cy - bar / 2 - S * 0.018, S * 0.96, cy + bar / 2 + S * 0.018), fill=GRAPHITE + (255,))
    d.rounded_rectangle((S * 0.04, cy - bar / 2, S * 0.96, cy + bar / 2), bar / 2, fill=MINT)
    for side in (-1, 1):
        for off, pw, ph in ((0.155, 0.055, 0.46), (0.095, 0.045, 0.32)):
            x = S / 2 + side * (S / 2 - S * off)
            d.rounded_rectangle((x - S * pw / 2 - S * 0.012, cy - S * ph / 2 - S * 0.012,
                                 x + S * pw / 2 + S * 0.012, cy + S * ph / 2 + S * 0.012),
                                S * 0.02, fill=GRAPHITE + (255,))
            d.rounded_rectangle((x - S * pw / 2, cy - S * ph / 2, x + S * pw / 2, cy + S * ph / 2),
                                S * 0.014, fill=MINT)
    return im


MARKS = {"A": mark_A, "B": mark_B, "C": mark_C}
NAMES = {"A": "Çapraz dambıl", "B": "Plaka göstergesi", "C": "Halter monogramı"}


def render_mark(key, size, scale=0.78):
    S = size * SS
    m = MARKS[key](int(S * scale))
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    paste_center(im, m, S / 2, S / 2)
    return im.resize((size, size), Image.LANCZOS)


def profile(key, size=1080):
    bg = graphite(size, size)
    bg.alpha_composite(render_mark(key, size, 0.80))
    return bg.convert("RGB")


def wordmark(d, x, y, h, fg=WHITE, accent=MINT, anchor="l"):
    f = F(BLACK, h / 0.70)
    sp = h * 0.09
    chars = [(c, accent if c == "X" else fg) for c in "FORM LABX"]
    width = sum(d.textlength(c, font=f) for c, _ in chars) + sp * (len(chars) - 1)
    if anchor == "m":
        x -= width / 2
    for c, col in chars:
        d.text((x, y), c, font=f, fill=col, anchor="ls")
        x += d.textlength(c, font=f) + sp
    return width


def lockup(key, h=600):
    """Yatay logo (şeffaf)."""
    tmp = Image.new("RGBA", (10, 10))
    wd = ImageDraw.Draw(tmp)
    cap = h * 0.42
    f = F(BLACK, cap / 0.70)
    tw = sum(wd.textlength(c, font=f) for c in "FORM LABX") + cap * 0.09 * 8
    w = int(h + h * 0.12 + tw + 40)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    im.alpha_composite(render_mark(key, h, 0.92))
    d = ImageDraw.Draw(im)
    wordmark(d, h + h * 0.08, h / 2 + cap / 2, cap)
    return im


def mask_circle(im):
    s = im.width
    m = Image.new("L", (s, s), 0)
    ImageDraw.Draw(m).ellipse((0, 0, s - 1, s - 1), fill=255)
    return m


def board():
    W, H = 2400, 1500
    im = graphite(W, H, 0.5, 0.3, 0.9)
    d = ImageDraw.Draw(im)
    lab = F(MONO, 22, 700)
    d.text((120, 130), "FORM LABX · LOGO SEÇENEKLERİ", font=lab, fill=MINT, anchor="ls")
    colw = 720
    for i, key in enumerate("ABC"):
        x0 = 120 + i * (colw + 30)
        d.rounded_rectangle((x0, 180, x0 + colw, 1400), 28, fill=(22, 25, 27))
        d.text((x0 + 50, 250), f"{key}", font=F(BLACK, 64), fill=MINT, anchor="ls")
        d.text((x0 + 110, 250), NAMES[key].upper(), font=F(BOLD, 44), fill=WHITE, anchor="ls")
        p = profile(key, 420)
        im.paste(p, (int(x0 + (colw - 420) / 2), 310), mask_circle(p))
        lk = lockup(key, 150)
        sc = min(1, (colw - 100) / lk.width)
        lk = lk.resize((int(lk.width * sc), int(lk.height * sc)), Image.LANCZOS)
        im.alpha_composite(lk, (int(x0 + (colw - lk.width) / 2), 800))
        # küçük boylar
        xx = x0 + 70
        for s in (120, 72, 48, 32):
            sp = profile(key, s * 2).resize((s, s), Image.LANCZOS)
            im.paste(sp, (xx, 1050 + (120 - s) // 2), mask_circle(sp))
            d.text((xx + s / 2, 1210), f"{s}px", font=F(MONO, 18, 500), fill=DIM, anchor="ms")
            xx += s + 60
        desc = {
            "A": ["İki dambıl LABX'in X'ini çizer.", "Klasik spor amblemi, en net 'fitness'."],
            "B": ["Ağırlık plakası + mint ölçüm göstergesi.", "Spor + bilim: performansı ölçeriz."],
            "C": ["FL harflerinin önünden geçen halter.", "Marka adı ve spor tek işarette."],
        }[key]
        for j, line in enumerate(desc):
            d.text((x0 + 50, 1290 + j * 44), line, font=F("Manrope-Variable.ttf", 28, 500), fill=GRAY, anchor="ls")
    return im.convert("RGB")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    board().save(OUT / "logo_secenekleri.png")
    for key in "ABC":
        profile(key).save(OUT / f"secenek_{key}_profil.png")
    print("Hazır:", OUT)


if __name__ == "__main__":
    main()
