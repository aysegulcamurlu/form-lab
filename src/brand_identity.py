"""FORM LABX kimlik sistemi — "Eksen" konsepti.

Fikir: L harfi = grafiğin eksenleri (LAB'ın L'si ve ölçümün kendisi).
İçinden yükselip platoya ulaşan mint eğri = adaptasyon / ilerleme
(doz-yanıt eğrisi; protein videosundaki grafikle aynı dil).
Eğrinin kırılma noktasındaki × işareti = veri noktası ve LABX'in X'i.

Kullanım:  python3 -m src.brand_identity
Çıktı:     INDIR/logo_banner/
"""
from pathlib import Path
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "ASSETS/fonts"
OUT = ROOT / "INDIR/logo_banner"

WHITE, GRAY, DIM = (242, 244, 245), (168, 175, 180), (100, 107, 112)
MINT = (94, 227, 181)
GRAPHITE = (14, 15, 16)
INK = (20, 23, 25)          # açık zeminde logo rengi
PAPER = (240, 241, 239)     # açık zemin


def F(name, size, wght=None):
    f = ImageFont.truetype(str(FONTS / name), int(size))
    if wght is not None:
        f.set_variation_by_axes([wght])
    return f


SERIF, SERIF_I = "InstrumentSerif-Regular.ttf", "InstrumentSerif-Italic.ttf"
SANS, MONO = "Manrope-Variable.ttf", "JetBrainsMono-Variable.ttf"


# ------------------------------------------------------------------ zemin
def graphite(w, h, cx=0.5, cy=0.45, glow=1.2, seed=7):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    s = max(w, h)
    r = np.sqrt(((xx - w * cx) / s) ** 2 + ((yy - h * cy) / s) ** 2)
    g = np.clip(1 - r * 1.7, 0, 1) ** 2 * glow
    img = np.array(GRAPHITE, np.float32) + g[..., None] * np.array([22, 25, 26], np.float32)
    img += np.random.default_rng(seed).normal(0, 2.0, (h, w, 1))
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")


def curve_pts(x0, y0, x1, A, n=240, k=4.2):
    """Doz-yanıt eğrisi: hızlı yükselir, sonra platoya ulaşır."""
    pts = []
    for i in range(n + 1):
        t = i / n
        y = y0 - A * (1 - math.exp(-k * t)) / (1 - math.exp(-k))
        pts.append((x0 + (x1 - x0) * t, y))
    return pts


def thick_line(d, pts, color, w):
    """Pürüzsüz kalın eğri: yol boyunca sık aralıklı daireler basılır."""
    r = w / 2
    step = max(1.0, w / 8)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        for j in range(n):
            x = x0 + (x1 - x0) * j / n
            y = y0 + (y1 - y0) * j / n
            d.ellipse((x - r, y - r, x + r, y + r), fill=color)
    x, y = pts[-1]
    d.ellipse((x - r, y - r, x + r, y + r), fill=color)


def cross(d, cx, cy, size, color, w):
    s = size / 2
    d.line((cx - s, cy - s, cx + s, cy + s), fill=color, width=int(w))
    d.line((cx - s, cy + s, cx + s, cy - s), fill=color, width=int(w))


# ------------------------------------------------------------------ işaret (ikon)
def mark(size, fg=WHITE, accent=MINT, bg=None, pad=0.0):
    """Eksen işareti. bg=None -> şeffaf. pad: kenarlardan ek boşluk (yuvarlak kırpma için)."""
    SS = 4
    S = size * SS
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)) if bg is None else bg.resize((S, S))
    d = ImageDraw.Draw(im)
    sc = 1 - 2 * pad
    o = S * pad

    def P(x, y):
        return (o + x * S * sc, o + y * S * sc)

    sw = S * sc * 0.062           # eksen kalınlığı
    cw = S * sc * 0.050           # eğri kalınlığı
    ox, oy = 0.20, 0.80           # eksen başlangıcı (sol alt)
    top, right = 0.16, 0.84
    # L = eksenler (köşe kare birleşim)
    x0, y0 = P(ox, oy)
    xt, yt = P(ox, top)
    xr, _ = P(right, oy)
    d.rectangle((x0 - sw / 2, yt, x0 + sw / 2, y0 + sw / 2), fill=fg)
    d.rectangle((x0 - sw / 2, y0 - sw / 2, xr, y0 + sw / 2), fill=fg)
    # eğri: eksenden biraz içeride başlar
    cx0, cy0 = P(ox + 0.11, oy - 0.10)
    cx1, _ = P(right, 0)
    A = S * sc * 0.40
    pts = curve_pts(cx0, cy0, cx1, A, k=4.4)
    thick_line(d, pts, accent, cw)
    # × veri noktası: kırılma noktasının hemen üstünde
    t = 0.34
    i = int(t * (len(pts) - 1))
    mx, my = pts[i]
    cross(d, mx + S * sc * 0.015, my - S * sc * 0.13, S * sc * 0.095, fg, S * sc * 0.030)
    return im.resize((size, size), Image.LANCZOS)


# ------------------------------------------------------------------ yazı (wordmark)
def wordmark(d, x, y, h, fg=WHITE, accent=MINT, anchor="l"):
    """FORM LABX — X mint. h: büyük harf yüksekliği (px). Genişliği döndürür."""
    f = F(SERIF, h / 0.70)
    sp = h * 0.16
    parts = [("FORM", fg), (" ", fg), ("LAB", fg), ("X", accent)]
    chars = [(c, col) for txt, col in parts for c in txt]
    width = sum(d.textlength(c, font=f) for c, _ in chars) + sp * (len(chars) - 1) - sp
    if anchor == "m":
        x -= width / 2
    cx = x
    for c, col in chars:
        d.text((cx, y), c, font=f, fill=col, anchor="ls")
        cx += d.textlength(c, font=f) + sp
    return width


def spaced(d, x, y, text, fnt, fill, sp, anchor="l"):
    w = sum(d.textlength(c, font=fnt) for c in text) + sp * (len(text) - 1)
    if anchor == "m":
        x -= w / 2
    elif anchor == "r":
        x -= w
    for ch in text:
        d.text((x, y), ch, font=fnt, fill=fill, anchor="ls")
        x += d.textlength(ch, font=fnt) + sp
    return w


# ------------------------------------------------------------------ profil
def profile(size=1080):
    bg = graphite(size, size, 0.45, 0.40, 1.5)
    return mark(size, bg=bg, pad=0.10).convert("RGB")


# ------------------------------------------------------------------ banner
def banner():
    """2560x1440. Tüm cihazlarda görünen bant: y 508–931 (masaüstü tüm genişliği görür).
    Telefonda yalnız orta 1546 px görünür: x 507–2053."""
    W, H = 2560, 1440
    im = graphite(W, H, 0.38, 0.5, 1.15)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # milimetrik kâğıt: bandın dışına doğru söner
    for x in range(0, W, 40):
        a = 10 if x % 200 == 0 else 4
        d.line((x, 0, x, H), fill=(255, 255, 255, a))
    for y in range(0, H, 40):
        a = 10 if y % 200 == 0 else 4
        d.line((0, y, W, y), fill=(255, 255, 255, a))
    mask = np.zeros((H, W), np.float32)
    yy = np.arange(H)[:, None]
    mask[:] = np.clip(1 - np.abs(yy - 720) / 520, 0, 1)
    ov.putalpha(Image.fromarray((np.array(ov.split()[3], np.float32) * mask).astype(np.uint8)))
    im.alpha_composite(ov)

    # --- grafik (sağ taraf): eksen + eğri + etiketli veri noktaları
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    ox, oy = 1580, 850
    xr, yt = 2520, 545
    gd.line((ox, yt, ox, oy), fill=WHITE + (200,), width=5)
    gd.line((ox, oy, xr, oy), fill=WHITE + (200,), width=5)
    for i, x in enumerate(range(ox + 120, xr, 120)):          # x ekseni çentikleri
        gd.line((x, oy, x, oy + 14), fill=WHITE + (110,), width=3)
    pts = curve_pts(ox + 40, oy - 30, xr - 20, 290, k=4.4)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    thick_line(ImageDraw.Draw(glow), pts, MINT + (120,), 26)
    g.alpha_composite(glow.filter(ImageFilter.GaussianBlur(18)))
    gd = ImageDraw.Draw(g)
    thick_line(gd, pts, MINT, 9)
    fl = F(MONO, 22, 700)
    for t, lab in [(0.08, "MİT"), (0.20, "HİPERTROFİ"), (0.33, "BESLENME")]:
        px, py = pts[int(t * (len(pts) - 1))]
        cross(gd, px, py, 24, WHITE, 4)
        gd.line((px, py + 22, px, py + 58), fill=WHITE + (70,), width=2)
        spaced(gd, px - 10, py + 92, lab, fl, GRAY + (255,), 4)
    spaced(gd, xr - 20, oy + 48, "ANTRENMAN →", F(MONO, 22, 700), DIM + (255,), 5, anchor="r")
    im.alpha_composite(g)

    # --- yazı bloğu (sol, telefonda görünen alanın içinde)
    d = ImageDraw.Draw(im)
    x = 560
    wordmark(d, x, 712, 104)
    spaced(d, x + 4, 790, "THE SCIENCE OF PERFORMANCE", F(MONO, 28, 500), GRAY, 8)
    w1 = spaced(d, x + 4, 846, "PZT · ÇAR · CUM", F(MONO, 24, 700), MINT, 7)
    spaced(d, x + 4 + w1 + 30, 846, "YENİ VİDEO", F(MONO, 24, 500), DIM, 7)
    return im.convert("RGB")


# ------------------------------------------------------------------ marka panosu
def board():
    W, H = 2400, 1500
    im = graphite(W, H, 0.3, 0.35, 1.0)
    d = ImageDraw.Draw(im)
    lab = F(MONO, 22, 700)
    body = F(SANS, 30, 500)
    spaced(d, 120, 140, "FORM LABX · KİMLİK · EKSEN KONSEPTİ", lab, MINT, 6)
    # büyük işaret
    im.alpha_composite(mark(620), (90, 230))
    # yatay kilit (logo + yazı)
    im.alpha_composite(mark(230), (800, 300))
    wordmark(d, 1050, 465, 92)
    d.text((1052, 540), "Yatay logo", font=F(MONO, 20, 500), fill=DIM, anchor="ls")
    # gerekçe
    y = 640
    for head, txt in [
        ("L = EKSEN", "LAB'ın L'si aynı zamanda bir grafiğin eksenleri: biz ölçeriz."),
        ("EĞRİ = İLERLEME", "Hızla yükselip platoya ulaşan doz-yanıt eğrisi; videolarımızdaki grafik dili."),
        ("× = VERİ NOKTASI", "Kırılma noktasındaki işaret hem ölçüm hem de LABX'in X'i."),
    ]:
        spaced(d, 800, y, head, lab, MINT, 5)
        d.text((800, y + 46), txt, font=body, fill=GRAY, anchor="ls")
        y += 118
    # küçük boy testi
    spaced(d, 120, 1010, "KÜÇÜK BOY TESTİ", lab, MINT, 5)
    x = 120
    for s in (160, 96, 64, 40, 28):
        pic = profile(s * 2).resize((s, s), Image.LANCZOS)
        m = Image.new("L", (s, s), 0)
        ImageDraw.Draw(m).ellipse((0, 0, s - 1, s - 1), fill=255)
        im.paste(pic, (x, 1050 + (160 - s) // 2), m)
        d.text((x + s / 2, 1250), f"{s}px", font=F(MONO, 18, 500), fill=DIM, anchor="ms")
        x += s + 50
    # açık zemin
    lx, ly = 900, 1030
    d.rounded_rectangle((lx, ly, lx + 640, ly + 300), 18, fill=PAPER)
    im.alpha_composite(mark(200, fg=INK, accent=(23, 166, 124)), (lx + 40, ly + 50))
    wordmark(d, lx + 260, ly + 172, 46, fg=INK, accent=(23, 166, 124))
    d.text((lx, ly + 340), "Açık zemin sürümü", font=F(MONO, 20, 500), fill=DIM, anchor="ls")
    # renkler
    cx = 1640
    spaced(d, cx, 1010, "RENKLER", lab, MINT, 5)
    for i, (c, name, hexv) in enumerate([(GRAPHITE, "Grafit", "#0E0F10"), (WHITE, "Kırık beyaz", "#F2F4F5"),
                                         (GRAY, "Gri", "#A8AFB4"), (MINT, "Mint", "#5EE3B5")]):
        y0 = 1050 + i * 68
        d.rounded_rectangle((cx, y0, cx + 52, y0 + 52), 10, fill=c, outline=(60, 64, 68), width=2)
        d.text((cx + 76, y0 + 36), f"{name}  {hexv}", font=F(MONO, 22, 500), fill=GRAY, anchor="ls")
    spaced(d, 120, 1420, "YAZI: INSTRUMENT SERIF (BAŞLIK) · MANROPE (METİN) · JETBRAINS MONO (ETİKET)", F(MONO, 18, 500), DIM, 4)
    return im.convert("RGB")


# ------------------------------------------------------------------ YouTube görünüm provası
def youtube_mockup(ban, prof):
    W, H = 2000, 920
    im = Image.new("RGB", (W, H), (15, 15, 15))
    d = ImageDraw.Draw(im)
    # masaüstünde banner: tam genişlik, yalnız orta bant (2560x423 oranı)
    bw = W - 160
    band = ban.crop((0, 508, 2560, 931)).resize((bw, int(bw * 423 / 2560)), Image.LANCZOS)
    m = Image.new("L", band.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, band.size[0] - 1, band.size[1] - 1), 24, fill=255)
    im.paste(band, (80, 90), m)
    y = 90 + band.size[1] + 50
    s = 230
    p = prof.resize((s, s), Image.LANCZOS)
    cm = Image.new("L", (s, s), 0)
    ImageDraw.Draw(cm).ellipse((0, 0, s - 1, s - 1), fill=255)
    im.paste(p, (80, y), cm)
    d.text((350, y + 80), "FORM LABX", font=F(SANS, 64, 800), fill=(241, 241, 241), anchor="ls")
    d.text((350, y + 130), "@formlabx · Fitness iddialarını bilimle test ediyoruz", font=F(SANS, 28, 500),
           fill=(170, 170, 170), anchor="ls")
    d.rounded_rectangle((350, y + 160, 520, y + 220), 30, fill=(241, 241, 241))
    d.text((435, y + 200), "Abone ol", font=F(SANS, 26, 700), fill=(15, 15, 15), anchor="ms")
    d.text((80, H - 40), "Prova: masaüstünde YouTube kanal sayfası (temsili)", font=F(MONO, 20, 500),
           fill=(110, 110, 110), anchor="ls")
    # telefon görünümü: yalnız orta 1546x423
    ph = ban.crop((507, 508, 2053, 931)).resize((620, int(620 * 423 / 1546)), Image.LANCZOS)
    px, py = W - 80 - 660, y - 10
    d.rounded_rectangle((px, py, px + 660, py + 380), 40, fill=(30, 30, 30))
    im.paste(ph, (px + 20, py + 30))
    im.paste(p.resize((96, 96)), (px + 20, py + 30 + ph.size[1] + 30),
             cm.resize((96, 96)))
    d.text((px + 136, py + 30 + ph.size[1] + 90), "FORM LABX", font=F(SANS, 34, 800), fill=(241, 241, 241), anchor="ls")
    d.text((px + 20, py + 375 + 40), "Telefonda", font=F(MONO, 20, 500), fill=(110, 110, 110), anchor="ls")
    return im


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    prof = profile(1080)
    prof.save(OUT / "profil_fotografi_1080.png")
    mark(1080).save(OUT / "logo_isaret_seffaf_1080.png")
    # yatay logo (şeffaf)
    lw, lh = 2400, 600
    lo = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    lo.alpha_composite(mark(520), (20, 40))
    wordmark(ImageDraw.Draw(lo), 600, 395, 190)
    lo.save(OUT / "logo_yatay_seffaf.png")
    mark(150).save(OUT / "youtube_filigran_150.png")
    ban = banner()
    ban.save(OUT / "youtube_banner_2560x1440.png")
    board().save(OUT / "marka_panosu.png")
    youtube_mockup(ban, prof).save(OUT / "youtube_prova.png")
    print("Hazır:", OUT)


if __name__ == "__main__":
    main()
