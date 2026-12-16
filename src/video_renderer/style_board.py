"""FORM LABX görsel stil seçenekleri (A / B / C) — durağan örnek kareler.

Kullanım (proje klasöründen):
    python3 -m src.video_renderer.style_board
Çıktı: RENDER/drafts/style_options/stil_A.png, stil_B.png, stil_C.png

Aynı içerik (#02 Hafif ağırlık) üç farklı görsel dille çizilir:
açılış sorusu · veri sahnesi · kapanış.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
FONTS = ROOT / "ASSETS" / "fonts"
OUT = ROOT / "RENDER" / "drafts" / "style_options"
W, H = 1080, 1920
M = 90  # kenar boşluğu

WHITE = (242, 244, 245)
GRAY = (160, 168, 174)
DIM = (92, 99, 105)
MINT = (94, 227, 181)


def F(name: str, size: int, wght: int | None = None) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(FONTS / name), size)
    if wght is not None:
        f.set_variation_by_axes([wght])
    return f


def spaced(d, xy, text, fnt, fill, sp):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=fnt, fill=fill)
        x += d.textlength(ch, font=fnt) + sp
    return x


def spaced_w(d, text, fnt, sp):
    return sum(d.textlength(c, font=fnt) for c in text) + sp * (len(text) - 1)


def center(d, y, text, fnt, fill, sp=0):
    w = spaced_w(d, text, fnt, sp) if sp else d.textlength(text, font=fnt)
    if sp:
        spaced(d, ((W - w) / 2, y), text, fnt, fill, sp)
    else:
        d.text(((W - w) / 2, y), text, font=fnt, fill=fill)


def base(rgb, glow=(14, 16, 17), grain=0.0, cy=0.42):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * cy) / H) ** 2)
    g = np.clip(1 - r * 1.6, 0, 1) ** 2
    img = np.array(rgb, np.float32) + g[..., None] * np.array(glow, np.float32)
    if grain:
        img += np.random.default_rng(7).normal(0, grain, (H, W, 1))
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")


# =====================================================================
# A — SİNEMATİK / EDİTORYAL  (Instrument Serif + Manrope)
# =====================================================================
def style_a(scene: str) -> Image.Image:
    im = base((13, 14, 15), glow=(20, 19, 17), grain=5)
    d = ImageDraw.Draw(im)
    serif, serif_i = "InstrumentSerif-Regular.ttf", "InstrumentSerif-Italic.ttf"
    sans = "Manrope-Variable.ttf"
    lab = F(sans, 26, 600)
    # sinema çerçevesi: üst/alt ince çizgi
    d.line([(M, 230), (W - M, 230)], fill=(60, 64, 67), width=1)
    d.line([(M, 1560), (W - M, 1560)], fill=(60, 64, 67), width=1)
    spaced(d, (M, 180), "FORM LABX", F(sans, 26, 800), WHITE, 7)
    tag = "BÖLÜM 02 — HİPERTROFİ"
    spaced(d, (W - M - spaced_w(d, tag, lab, 4), 182), tag, lab, GRAY, 4)

    if scene == "hook":
        d.rectangle([M, 700, M + 90, 702], fill=MINT)
        d.text((M, 740), "Hafif ağırlıkla", font=F(serif, 132), fill=WHITE)
        x = M
        d.text((x, 885), "kas ", font=F(serif, 132), fill=WHITE)
        x += d.textlength("kas ", font=F(serif, 132))
        d.text((x, 885), "yapılmaz", font=F(serif_i, 132), fill=MINT)
        x += d.textlength("yapılmaz ", font=F(serif_i, 132))
        d.text((x, 885), "mı?", font=F(serif, 132), fill=WHITE)
        d.text((M, 1090), "Spor salonunun en eski inançlarından biri.\nBilim ne diyor?",
               font=F(sans, 40, 500), fill=GRAY, spacing=18)
    elif scene == "data":
        d.text((M, 330), "49 antrenmanlı erkek · 12 hafta", font=F(serif_i, 58), fill=GRAY)
        mid = W / 2
        d.line([(mid, 500), (mid, 1000)], fill=(70, 74, 77), width=1)
        for i, (num, lbl) in enumerate([("%30–50", "HAFİF YÜK"), ("%75–90", "AĞIR YÜK")]):
            cx = M + 10 if i == 0 else mid + 60
            d.text((cx, 520), lbl, font=F(sans, 28, 700), fill=MINT if i == 0 else GRAY)
            d.text((cx, 580), num, font=F(serif, 128), fill=WHITE)
            d.text((cx, 760), "en fazla kaldırılan\nağırlığın", font=F(sans, 34, 500), fill=GRAY, spacing=10)
            d.text((cx, 880), "her set tükenişe kadar", font=F(serif_i, 40), fill=DIM)
        d.text((M, 1120), "Sonuç:", font=F(serif, 96), fill=WHITE)
        d.text((M, 1230), "kas büyümesi neredeyse aynı.", font=F(serif_i, 80), fill=MINT)
        d.text((M, 1600), "Morton ve ark., J Appl Physiol, 2016", font=F(sans, 28, 500), fill=DIM)
    else:  # outro
        center(d, 760, "FORM LABX", F(serif, 170), WHITE, sp=10)
        d.rectangle([W / 2 - 60, 975, W / 2 + 60, 977], fill=MINT)
        center(d, 1010, "Bilimin ışığında geliş.", F(serif_i, 64), GRAY)
        center(d, 1600, "THE SCIENCE OF PERFORMANCE", F(sans, 26, 700), DIM, sp=6)
    return im


# =====================================================================
# B — LABORATUVAR / TEKNİK  (Space Grotesk + JetBrains Mono)
# =====================================================================
def style_b(scene: str) -> Image.Image:
    im = base((16, 18, 20), glow=(10, 16, 16)).convert("RGBA")
    grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = ImageDraw.Draw(grid)
    for x in range(0, W, 30):
        g.line([(x, 0), (x, H)], fill=(255, 255, 255, 5 if x % 150 else 13))
    for y in range(0, H, 30):
        g.line([(0, y), (W, y)], fill=(255, 255, 255, 5 if y % 150 else 13))
    im = Image.alpha_composite(im, grid).convert("RGB")
    d = ImageDraw.Draw(im)
    grot, mono = "SpaceGrotesk-Variable.ttf", "JetBrainsMono-Variable.ttf"
    m26 = F(mono, 26, 500)
    # köşe nişangâhları
    for (x, y, sx, sy) in [(M - 30, 150, 1, 1), (W - M + 30, 150, -1, 1),
                           (M - 30, 1600, 1, -1), (W - M + 30, 1600, -1, -1)]:
        d.line([(x, y), (x + 40 * sx, y)], fill=MINT, width=3)
        d.line([(x, y), (x, y + 40 * sy)], fill=MINT, width=3)
    d.text((M, 180), "FORM LABX", font=F(grot, 34, 700), fill=WHITE)
    d.text((W - M - d.textlength("FLX-02 / HİPERTROFİ", font=m26), 186),
           "FLX-02 / HİPERTROFİ", font=m26, fill=MINT)

    if scene == "hook":
        d.text((M, 620), "[ HİPOTEZ ]", font=F(mono, 32, 600), fill=MINT)
        d.text((M, 690), "Hafif ağırlıkla\nkas yapılmaz\nmı?", font=F(grot, 118, 700),
               fill=WHITE, spacing=6)
        d.rectangle([M, 1140, W - M, 1142], fill=(60, 66, 70))
        d.text((M, 1170), "> test ediliyor: n = 49 · t = 12 hafta", font=F(mono, 32, 400), fill=GRAY)
    elif scene == "data":
        d.text((M, 330), "FIG. 02 — Kas büyümesi (temsili)", font=F(mono, 30, 500), fill=GRAY)
        x0, base_y, top = M + 60, 1000, 480
        d.line([(x0, top), (x0, base_y)], fill=GRAY, width=2)
        d.line([(x0, base_y), (W - M, base_y)], fill=GRAY, width=2)
        for k in range(5):
            y = base_y - k * (base_y - top) / 4
            d.line([(x0 - 12, y), (x0, y)], fill=GRAY, width=2)
        bars = [("A · %30–50", 0.70, MINT), ("B · %75–90", 0.72, (200, 206, 210))]
        for i, (lbl, v, col) in enumerate(bars):
            bx = x0 + 110 + i * 360
            h = (base_y - top) * v
            d.rectangle([bx, base_y - h, bx + 200, base_y], fill=col)
            ey = base_y - h  # hata çubuğu
            d.line([(bx + 100, ey - 45), (bx + 100, ey + 45)], fill=WHITE, width=3)
            for yy in (ey - 45, ey + 45):
                d.line([(bx + 80, yy), (bx + 120, yy)], fill=WHITE, width=3)
            d.text((bx, base_y + 25), lbl, font=F(mono, 30, 600), fill=WHITE)
        d.text((W - M - 210, top - 10), "Δ ≈ 0", font=F(mono, 54, 700), fill=MINT)
        d.text((M, 1150), "Sonuç: Kas büyümesi\niki grupta benzer.", font=F(grot, 84, 700),
               fill=WHITE, spacing=8)
        d.text((M, 1400), "REF  Morton ve ark., J Appl Physiol, 2016", font=m26, fill=DIM)
    else:
        center(d, 780, "FORM LABX", F(grot, 150, 700), WHITE)
        center(d, 960, "THE SCIENCE OF PERFORMANCE", F(mono, 30, 600), MINT, sp=4)
        center(d, 1040, "Bilimin ışığında geliş.", F(grot, 52, 500), GRAY)
    return im


# =====================================================================
# C — GÜÇLÜ / SPORTİF  (Barlow Condensed)
# =====================================================================
def style_c(scene: str) -> Image.Image:
    im = base((12, 13, 14), glow=(16, 18, 19), grain=3)
    d = ImageDraw.Draw(im)
    blk, bold, med = "BarlowCondensed-Black.ttf", "BarlowCondensed-Bold.ttf", "BarlowCondensed-Medium.ttf"
    dark = (14, 15, 16)
    # çapraz mint şerit (dekor)
    d.polygon([(W - 260, 0), (W, 0), (W, 260)], fill=MINT)
    spaced(d, (M, 170), "FORM LABX", F(blk, 46), WHITE, 4)
    d.text((M, 225), "HİPERTROFİ · 02", font=F(bold, 30), fill=MINT)

    def block_line(y, text, fnt, fg, bg=None, pad=14):
        if bg:
            w = d.textlength(text, font=fnt)
            box = d.textbbox((M, y), text, font=fnt)
            d.rectangle([M - pad, box[1] - pad, M + w + pad, box[3] + pad], fill=bg)
        d.text((M, y), text, font=fnt, fill=fg)

    if scene == "hook":
        f = F(blk, 200)
        block_line(560, "HAFİF", f, WHITE)
        block_line(760, "AĞIRLIKLA", f, WHITE)
        block_line(990, "KAS YAPILMAZ", F(blk, 160), dark, bg=MINT)
        block_line(1180, "MI?", f, WHITE)
    elif scene == "data":
        y = 380
        for big, small in [("49", "ANTRENMANLI ERKEK"), ("12", "HAFTA")]:
            d.text((M, y), big, font=F(blk, 230), fill=WHITE)
            d.text((M + d.textlength(big, font=F(blk, 230)) + 30, y + 135), small,
                   font=F(bold, 54), fill=GRAY)
            y += 250
        d.text((M, 920), "%30–50", font=F(blk, 120), fill=MINT)
        d.text((M + 400, 950), "VS", font=F(bold, 70), fill=DIM)
        d.text((M + 520, 920), "%75–90", font=F(blk, 120), fill=WHITE)
        block_line(1150, "SONUÇ: BENZER KAS BÜYÜMESİ", F(blk, 84), dark, bg=MINT)
        d.text((M, 1320), "MORTON VE ARK., J APPL PHYSIOL, 2016", font=F(med, 32), fill=DIM)
    else:
        center(d, 760, "FORM LABX", F(blk, 200), WHITE)
        slogan, sf = "BİLİMİN IŞIĞINDA GELİŞ.", F(blk, 62)
        bw = d.textlength(slogan, font=sf) + 48
        d.rectangle([(W - bw) / 2, 1004, (W + bw) / 2, 1092], fill=MINT)
        center(d, 1010, slogan, sf, dark)
        center(d, 1130, "THE SCIENCE OF PERFORMANCE", F(bold, 36), GRAY, sp=4)
    return im


STYLES = {
    "A": ("A — Sinematik / Editoryal", style_a),
    "B": ("B — Laboratuvar / Teknik", style_b),
    "C": ("C — Güçlü / Sportif", style_c),
}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    label_f = F("Manrope-Variable.ttf", 40, 700)
    for key, (title, fn) in STYLES.items():
        frames = [fn(s) for s in ("hook", "data", "outro")]
        tw, th, gap, top = W // 2, H // 2, 24, 100
        sheet = Image.new("RGB", (tw * 3 + gap * 4, th + top + gap), (32, 34, 36))
        d = ImageDraw.Draw(sheet)
        d.text((gap, 30), title, font=label_f, fill=WHITE)
        for i, fr in enumerate(frames):
            sheet.paste(fr.resize((tw, th), Image.LANCZOS), (gap + i * (tw + gap), top))
            fr.save(OUT / f"stil_{key}_{i + 1}.png")
        sheet.save(OUT / f"stil_{key}.png")
        print(f"Hazır: {(OUT / f'stil_{key}.png').relative_to(ROOT)}")


if __name__ == "__main__":
    main()
