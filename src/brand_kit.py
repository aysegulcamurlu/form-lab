"""FORM LABX hesap kiti: profil fotoğrafı, YouTube banner'ı, filigran, Instagram öne çıkan kapakları.

Ücretsiz; yalnızca Pillow + projedeki yazı tipleri.
Kullanım:  python3 -m src.brand_kit
Çıktı:     INDIR/hesap_kiti/
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "ASSETS/fonts"
OUT = ROOT / "INDIR/hesap_kiti"

WHITE, GRAY, DIM = (242, 244, 245), (168, 175, 180), (100, 107, 112)
MINT = (94, 227, 181)
GRAPHITE = (14, 15, 16)


def F(name, size, wght=None):
    f = ImageFont.truetype(str(FONTS / name), size)
    if wght is not None:
        f.set_variation_by_axes([wght])
    return f


SERIF, SERIF_I = "InstrumentSerif-Regular.ttf", "InstrumentSerif-Italic.ttf"
SANS, MONO = "Manrope-Variable.ttf", "JetBrainsMono-Variable.ttf"


def bg(w, h, cx=0.5, cy=0.45, glow=1.0):
    """Ortası hafif aydınlık koyu grafit zemin + ince film greni."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    s = max(w, h)
    r = np.sqrt(((xx - w * cx) / s) ** 2 + ((yy - h * cy) / s) ** 2)
    g = np.clip(1 - r * 1.7, 0, 1) ** 2 * glow
    img = np.array(GRAPHITE, np.float32) + g[..., None] * np.array([22, 25, 26], np.float32)
    img += np.random.default_rng(7).normal(0, 2.2, (h, w, 1))
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")


def spaced_w(d, text, fnt, sp):
    return sum(d.textlength(c, font=fnt) for c in text) + sp * (len(text) - 1)


def spaced(d, x, y, text, fnt, fill, sp, anchor_mid=True):
    """Harf aralıklı yazı; x verilen merkezdir (anchor_mid)."""
    if anchor_mid:
        x -= spaced_w(d, text, fnt, sp) / 2
    for ch in text:
        d.text((x, y), ch, font=fnt, fill=fill, anchor="ls")
        x += d.textlength(ch, font=fnt) + sp


def monogram(size, transparent=False, ring=True):
    """Yuvarlak kırpmaya uygun 'FL' monogramı; mint nokta marka imzası."""
    S = size * 2  # 2x çizip küçült: daha temiz kenar
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)) if transparent else bg(S, S, 0.5, 0.42, 1.3)
    d = ImageDraw.Draw(im)
    f = F(SERIF, int(S * 0.50))
    txt = "FL"
    tw = d.textlength(txt, font=f)
    base = S * 0.635
    x0 = (S - tw) / 2 - S * 0.03
    d.text((x0, base), txt, font=f, fill=WHITE, anchor="ls")
    # mint nokta: "X" yerine geçen küçük imza (laboratuvar damlası)
    r = S * 0.038
    cx, cy = x0 + tw + S * 0.06, base - r
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=MINT)
    if ring:
        ov = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        m = S * 0.085
        ImageDraw.Draw(ov).ellipse((m, m, S - m, S - m), outline=MINT + (150,), width=max(2, S // 260))
        im.alpha_composite(ov)
    return im.resize((size, size), Image.LANCZOS)


def wordmark_profile(size):
    """Alternatif profil: iki satır FORM / LABX."""
    S = size * 2
    im = bg(S, S, 0.5, 0.45, 1.3)
    d = ImageDraw.Draw(im)
    f = F(SERIF, int(S * 0.215))
    spaced(d, S / 2, S * 0.47, "FORM", f, WHITE, S * 0.012)
    spaced(d, S / 2, S * 0.725, "LABX", f, WHITE, S * 0.012)
    d.line((S * 0.44, S * 0.515, S * 0.56, S * 0.515), fill=MINT, width=max(3, S // 250))
    return im.resize((size, size), Image.LANCZOS)


def yt_banner():
    """2560x1440. Yazılar, her cihazda görünen 1546x423 güvenli alanda."""
    w, h = 2560, 1440
    im = bg(w, h, 0.5, 0.5, 1.2)
    # ince ölçüm ızgarası (laboratuvar defteri hissi)
    grid = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grid)
    for x in range(0, w, 80):
        gd.line((x, 0, x, h), fill=(255, 255, 255, 9))
    for y in range(0, h, 80):
        gd.line((0, y, w, y), fill=(255, 255, 255, 9))
    im.alpha_composite(grid)
    # plato eğrisi motifi (protein videosundaki grafik) — arka planda silik
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    xs = np.linspace(0, w, 400)
    ys = h * 0.80 - (h * 0.42) * (1 - np.exp(-xs / (w * 0.22)))
    ld.line(list(zip(xs, ys)), fill=MINT + (70,), width=4)
    layer = layer.filter(ImageFilter.GaussianBlur(1.2))
    im.alpha_composite(layer)
    d = ImageDraw.Draw(im)
    # güvenli alan: x 507–2053, y 508–931
    cx = w / 2
    spaced(d, cx, 740, "FORM LABX", F(SERIF, 190), WHITE, 26)
    d.line((cx - 70, 790, cx + 70, 790), fill=MINT, width=4)
    spaced(d, cx, 862, "THE SCIENCE OF PERFORMANCE", F(MONO, 34, 500), GRAY, 9)
    spaced(d, cx, 918, "PZT · ÇAR · CUM  —  YENİ VİDEO", F(MONO, 26, 700), MINT, 7)
    return im.convert("RGB")


def highlight(label, word, italic=False):
    """Instagram öne çıkan kapağı (1080x1920); orta daire görünür."""
    w, h = 1080, 1920
    im = bg(w, h, 0.5, 0.5, 1.4)
    d = ImageDraw.Draw(im)
    cy = h / 2
    R = 440
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(ov).ellipse((w / 2 - R, cy - R, w / 2 + R, cy + R), outline=MINT + (170,), width=6)
    im.alpha_composite(ov)
    d = ImageDraw.Draw(im)
    f = F(SERIF_I if italic else SERIF, 280)
    d.text((w / 2, cy), word, font=f, fill=WHITE, anchor="mm")
    r = 14
    d.ellipse((w / 2 - r, cy + 190 - r, w / 2 + r, cy + 190 + r), fill=MINT)
    return im.convert("RGB")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    monogram(1080).convert("RGB").save(OUT / "profil_A_monogram_1080.png")
    wordmark_profile(1080).convert("RGB").save(OUT / "profil_B_yazi_1080.png")
    yt_banner().save(OUT / "youtube_banner_2560x1440.png")
    monogram(150, transparent=True, ring=False).save(OUT / "youtube_filigran_150.png")
    hl = OUT / "instagram_one_cikanlar"
    hl.mkdir(exist_ok=True)
    for i, (label, word, it, fn) in enumerate([
        ("MİTLER", "Mit?", True, "mitler"),
        ("HİPERTROFİ", "Kas", False, "hipertrofi"),
        ("BESLENME", "Besin", False, "beslenme"),
        ("ANTRENMAN", "Set", False, "antrenman"),
        ("KAYNAKLAR", "Ref.", True, "kaynaklar"),
    ], 1):
        highlight(label, word, it).save(hl / f"{i}_{fn}.png")
    print("Hazır:", OUT)


if __name__ == "__main__":
    main()
