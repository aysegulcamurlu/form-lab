"""FORM LABX örnek video üreticisi (seslendirmesiz, 9:16).

Kullanım (proje klasöründen):
    python3 -m src.video_renderer.sample_video
Çıktı: RENDER/drafts/formlabx_mit01_ornek.mp4

Yalnızca Pillow + numpy + FFmpeg kullanır; ücretli API çağrısı yapmaz.
"""
from __future__ import annotations

import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "RENDER" / "drafts" / "formlabx_mit01_ornek.mp4"

W, H, FPS = 1080, 1920, 30
DURATION = 19.0

# Marka renkleri
GRAPHITE = (18, 20, 22)
WHITE = (242, 244, 245)
GRAY = (160, 168, 174)
DIM = (90, 97, 103)
MINT = (94, 227, 181)

FONT_DIR = Path("/usr/share/fonts/opentype/inter")


def font(weight: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / f"Inter-{weight}.otf"), size)


F_HOOK = font("Bold", 74)
F_BODY = font("SemiBold", 56)
F_SMALL = font("Medium", 38)
F_TAG = font("Bold", 30)
F_LOGO = font("ExtraBold", 120)
F_LOGO_SM = font("ExtraBold", 34)
F_SUB = font("Medium", 30)


# ---------- yardımcılar ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(t):  # easeOutCubic
    t = clamp(t)
    return 1 - (1 - t) ** 3


def window(t, start, end, fade=0.45):
    """Sahne görünürlüğü: start'ta belirir, end'de kaybolur (0..1)."""
    return clamp((t - start) / fade) * clamp((end - t) / fade)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def spaced(draw, xy, text, fnt, fill, spacing):
    """Harf aralıklı metin (logo/etiket için)."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + spacing


def spaced_width(draw, text, fnt, spacing):
    return sum(draw.textlength(c, font=fnt) for c in text) + spacing * (len(text) - 1)


def text_block(layer, t, start, lines, fnt, color, x, y, line_h, alpha, stagger=0.12):
    d = ImageDraw.Draw(layer)
    for i, line in enumerate(lines):
        p = ease((t - start - i * stagger) / 0.6)
        if p <= 0:
            continue
        a = int(255 * p * alpha)
        d.text((x, y + i * line_h + (1 - p) * 40), line, font=fnt, fill=color + (a,))
    return y + len(lines) * line_h


# ---------- sabit arka plan ----------
def make_background() -> Image.Image:
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # merkezden hafif aydınlık, kenarlara vinyet
    r = np.sqrt(((xx - W * 0.5) / W) ** 2 + ((yy - H * 0.42) / H) ** 2)
    glow = np.clip(1.0 - r * 1.6, 0, 1) ** 2
    base = np.array(GRAPHITE, dtype=np.float32)
    img = base + glow[..., None] * np.array([14, 17, 18], dtype=np.float32)
    img = np.clip(img, 0, 255).astype(np.uint8)
    bg = Image.fromarray(img, "RGB")
    # çok silik bilimsel ızgara
    grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = ImageDraw.Draw(grid)
    for x in range(0, W, 90):
        g.line([(x, 0), (x, H)], fill=(255, 255, 255, 7))
    for y in range(0, H, 90):
        g.line([(0, y), (W, y)], fill=(255, 255, 255, 7))
    return Image.alpha_composite(bg.convert("RGBA"), grid)


# ---------- stilize kas lifi illüstrasyonu ----------
FIB_BOX = (90, 330, 990, 900)  # x0, y0, x1, y1
SS = 2  # kenar yumuşatma için 2x çizim


def fiber_layer(t, start, alpha):
    x0, y0, x1, y1 = FIB_BOX
    bw, bh = (x1 - x0) * SS, (y1 - y0) * SS
    layer = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    n_fib, n_pts = 15, 160
    draw_p = ease((t - start) / 1.6)
    cy = bh / 2
    for i in range(n_fib):
        off = (i / (n_fib - 1)) * 2 - 1  # -1..1
        pts = []
        for k in range(n_pts):
            u = k / (n_pts - 1)
            x = 40 * SS + u * (bw - 80 * SS)
            width = (bh * 0.42) * (math.sin(math.pi * u) ** 0.9)
            wobble = 4 * SS * math.sin(u * 9 + i * 0.7 + t * 1.2)
            pts.append((x, cy + off * width + wobble * (1 - abs(off) * 0.3)))
        visible = pts[: max(2, int(n_pts * draw_p))]
        a = int(150 * alpha * (0.55 + 0.45 * (1 - abs(off))))
        d.line(visible, fill=GRAY + (a,), width=3 * SS, joint="curve")
        # lif boyunca ilerleyen mint "sinyal"
        if draw_p >= 1:
            ph = ((t - start) * 0.45 + i * 0.137) % 1.0
            k0 = int(ph * (n_pts - 12))
            seg = pts[k0 : k0 + 12]
            d.line(seg, fill=MINT + (int(230 * alpha),), width=4 * SS, joint="curve")
    # tendon uçları
    for ex in (40 * SS, bw - 40 * SS):
        d.ellipse([ex - 7 * SS, cy - 7 * SS, ex + 7 * SS, cy + 7 * SS],
                  fill=MINT + (int(200 * alpha * draw_p),))
    return layer.resize((x1 - x0, y1 - y0), Image.LANCZOS)


# ---------- temsili ilerleme grafiği ----------
def chart(layer, t, start, alpha):
    d = ImageDraw.Draw(layer)
    x0, base_y, gap, bw = 150, 900, 135, 80
    vals = [0.42, 0.50, 0.55, 0.64, 0.71, 0.82]
    max_h = 480
    d.line([(x0 - 30, base_y), (x0 + gap * 6 - 20, base_y)],
           fill=DIM + (int(255 * alpha),), width=3)
    for i, v in enumerate(vals):
        p = ease((t - start - 0.2 - i * 0.14) / 0.7)
        h = max_h * v * p
        bx = x0 + i * gap
        col = MINT if i == len(vals) - 1 else (200, 206, 210)
        a = int((255 if i == len(vals) - 1 else 120) * alpha)
        d.rounded_rectangle([bx, base_y - h, bx + bw, base_y], radius=10, fill=col + (a,))
        lbl = f"H{i + 1}"
        lw = d.textlength(lbl, font=F_SUB)
        d.text((bx + bw / 2 - lw / 2, base_y + 18), lbl, font=F_SUB,
               fill=GRAY + (int(255 * alpha * clamp(p * 2)),))
    d.text((x0 - 30, base_y - max_h - 70), "Kaldırılan ağırlık · haftalar",
           font=F_SUB, fill=GRAY + (int(255 * alpha),))
    d.text((x0 + gap * 6 - 190, base_y - max_h - 70), "temsili",
           font=F_SUB, fill=DIM + (int(255 * alpha),))


# ---------- kare çizimi ----------
MARGIN = 90
TEXT_W = W - 2 * MARGIN


def render_frame(t: float, bg: Image.Image) -> Image.Image:
    frame = bg.copy()
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # Sahne 1: logo girişi (0–3.2 sn)
    a = window(t, 0.0, 3.2)
    if a > 0:
        logo, sp = "FORM LABX", 18
        lw = spaced_width(d, logo, F_LOGO, sp)
        p = ease(t / 1.2)
        spaced(d, ((W - lw) / 2, 800 + (1 - p) * 30), logo, F_LOGO,
               WHITE + (int(255 * a * p),), sp)
        line_w = 420 * ease((t - 0.5) / 1.0)
        d.rectangle([W / 2 - line_w / 2, 965, W / 2 + line_w / 2, 969],
                    fill=MINT + (int(255 * a),))
        sub, sp2 = "THE SCIENCE OF PERFORMANCE", 6
        sw = spaced_width(d, sub, F_SUB, sp2)
        spaced(d, ((W - sw) / 2, 1005), sub, F_SUB,
               GRAY + (int(255 * a * ease((t - 1.0) / 0.8)),), sp2)

    # Kalıcı üst başlık + etiket (3.2 sn sonrası)
    ha = clamp((t - 3.2) / 0.5) * clamp((16.2 - t) / 0.5)
    if ha > 0:
        d.ellipse([MARGIN, 172, MARGIN + 14, 186], fill=MINT + (int(255 * ha),))
        spaced(d, (MARGIN + 30, 160), "FORM LABX", F_LOGO_SM, WHITE + (int(255 * ha),), 6)
        tag = "FİTNESS MİTİ #01"
        tw = spaced_width(d, tag, F_TAG, 3)
        d.rounded_rectangle([W - MARGIN - tw - 36, 154, W - MARGIN, 204], radius=25,
                            outline=MINT + (int(255 * ha),), width=2)
        spaced(d, (W - MARGIN - tw - 18, 163), tag, F_TAG, MINT + (int(255 * ha),), 3)

    # Sahne 2: kanca soru (3.2–7.8)
    a = window(t, 3.2, 7.8)
    if a > 0:
        lines = wrap(d, "Ertesi gün kasların ağrımıyorsa antrenman boşa mı gitti?",
                     F_HOOK, TEXT_W)
        y = 760
        text_block(layer, t, 3.5, lines, F_HOOK, WHITE, MARGIN, y, 92, a)
        q = ease((t - 4.6) / 0.8)
        d.rectangle([MARGIN, y - 50, MARGIN + 120 * q, y - 44], fill=MINT + (int(255 * a),))

    # Sahne 3: kas lifi + açıklama (7.8–12.8)
    a = window(t, 7.8, 12.8)
    if a > 0:
        fl = fiber_layer(t, 7.9, a)
        layer.alpha_composite(fl, (FIB_BOX[0], FIB_BOX[1]))
        y = 1010
        y = text_block(layer, t, 8.2, ["Hayır."], F_HOOK, MINT, MARGIN, y, 100, a)
        lines = wrap(d, "Kas ağrısı (DOMS), kas gelişiminin güvenilir bir göstergesi değildir.",
                     F_BODY, TEXT_W)
        y = text_block(layer, t, 8.7, lines, F_BODY, WHITE, MARGIN, y, 72, a)
        small = wrap(d, "Ağrı; alışık olmadığın hareketler ve eksantrik yüklenmeyle artar, "
                        "vücut alıştıkça azalır.", F_SMALL, TEXT_W)
        text_block(layer, t, 9.9, small, F_SMALL, GRAY, MARGIN, y + 30, 52, a)

    # Sahne 4: temsili ilerleme grafiği (12.8–16.2)
    a = window(t, 12.8, 16.2)
    if a > 0:
        chart(layer, t, 12.9, a)
        y = 1060
        y = text_block(layer, t, 13.2, ["Daha iyi gösterge:"], F_BODY, MINT, MARGIN, y, 76, a)
        lines = wrap(d, "Haftalar içinde artan ağırlık ve tekrar sayısı.", F_HOOK, TEXT_W)
        text_block(layer, t, 13.5, lines, F_HOOK, WHITE, MARGIN, y + 6, 90, a)

    # Sahne 5: kaynak + kapanış (16.2–19)
    a = window(t, 16.2, DURATION + 1)
    if a > 0:
        src = ["KAYNAK", "Schoenfeld & Contreras (2013)", "Strength and Conditioning Journal, 35(5)"]
        text_block(layer, t, 16.3, src[:1], F_TAG, MINT, MARGIN, 520, 50, a)
        text_block(layer, t, 16.45, src[1:], F_SMALL, GRAY, MARGIN, 575, 54, a)
        logo, sp = "FORM LABX", 14
        lw = spaced_width(d, logo, F_LOGO, sp)
        p = ease((t - 16.7) / 0.9)
        spaced(d, ((W - lw) / 2, 860 + (1 - p) * 30), logo, F_LOGO,
               WHITE + (int(255 * a * p),), sp)
        line_w = 360 * ease((t - 17.0) / 0.8)
        d.rectangle([W / 2 - line_w / 2, 1025, W / 2 + line_w / 2, 1029],
                    fill=MINT + (int(255 * a),))
        slogan = "Bilimin ışığında geliş."
        sw = d.textlength(slogan, font=F_BODY)
        d.text(((W - sw) / 2, 1060), slogan, font=F_BODY,
               fill=WHITE + (int(255 * a * ease((t - 17.3) / 0.8)),))

    # İnce ilerleme çubuğu (üstte)
    d.rectangle([0, 0, W * clamp(t / DURATION), 6], fill=MINT + (200,))

    frame.alpha_composite(layer)
    return frame.convert("RGB")


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bg = make_background()
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        # sessiz ses kanalı: bazı platformlar ses izi olmayan videoları sorunlu işler
        "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
        "-shortest", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart", str(OUT),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    total = int(DURATION * FPS)
    for i in range(total):
        proc.stdin.write(render_frame(i / FPS, bg).tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise SystemExit("FFmpeg hata verdi.")
    print(f"Hazır: {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
