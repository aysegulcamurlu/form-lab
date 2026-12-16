"""FORM LABX nihai kimlik: C · Halter monogramı.

Kullanım:  python3 -m src.brand_final
Çıktı:     INDIR/logo_final/
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance

from src.logo_options import (F, BLACK, MONO, WHITE, GRAY, MINT, GRAPHITE, graphite, render_mark,
                              profile, lockup, wordmark)
from src.brand_identity import youtube_mockup

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "INDIR/logo_final"
PHOTO = ROOT / "ASSETS/footage/ai/01/3_plaka.png"


def spaced(d, x, y, text, fnt, fill, sp):
    for ch in text:
        d.text((x, y), ch, font=fnt, fill=fill, anchor="ls")
        x += d.textlength(ch, font=fnt) + sp


def banner():
    """2560x1440. Telefonda görünen alan: x 507–2053, y 508–931."""
    W, H = 2560, 1440
    im = graphite(W, H, 0.30, 0.5, 1.1)
    # sağ: plakalı halter (insan yok); ayna çevrilir, bar logoya doğru uzanır
    px0, pw = 1000, 1560
    ph = Image.open(PHOTO).convert("RGB")
    ph = ph.crop((0, int(ph.height * 0.465), ph.width, int(ph.height * 0.685)))
    ph = ph.transpose(Image.FLIP_LEFT_RIGHT)
    ph = ph.resize((pw, int(ph.height * pw / ph.width)), Image.LANCZOS)
    ph = ImageEnhance.Brightness(ph).enhance(1.3)
    ph_h = ph.height
    canvas = Image.new("RGB", (pw, H), GRAPHITE)
    y0 = 720 - ph.height // 2 + 20
    canvas.paste(ph, (0, y0))
    ph = canvas
    a = np.ones((H, pw), np.float32)
    xs = np.arange(pw)[None, :]
    a *= np.clip((xs - 420) / 420, 0, 1) ** 1.3                  # soldan yumuşak geçiş
    ys = np.arange(H)[:, None]
    hh = ph_h
    fe = 150
    a *= np.clip((ys - y0) / fe, 0, 1) * np.clip((y0 + hh - ys) / fe, 0, 1)
    phr = ph.convert("RGBA")
    phr.putalpha(Image.fromarray((a * 255).astype(np.uint8)))
    im.alpha_composite(phr, (px0, 0))

    # sol: logo + yazı (telefon alanının içinde)
    d = ImageDraw.Draw(im)
    x = 560
    mk = render_mark("C", 230, 0.95)
    im.alpha_composite(mk, (x - 20, 560))
    d = ImageDraw.Draw(im)
    wordmark(d, x + 225, 727, 96)
    spaced(d, x + 6, 848, "THE SCIENCE OF PERFORMANCE", F(MONO, 30, 600), GRAY, 9)
    d.rectangle((x + 6, 872, x + 86, 877), fill=MINT)
    return im.convert("RGB")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    prof = profile("C", 1080)
    prof.save(OUT / "profil_fotografi_1080.png")
    render_mark("C", 1080, 0.95).save(OUT / "logo_isaret_seffaf_1080.png")
    lockup("C", 600).save(OUT / "logo_yatay_seffaf.png")
    render_mark("C", 150, 0.98).save(OUT / "youtube_filigran_150.png")
    ban = banner()
    ban.save(OUT / "youtube_banner_2560x1440.png")
    youtube_mockup(ban, prof).save(OUT / "youtube_prova.png")
    print("Hazır:", OUT)


if __name__ == "__main__":
    main()
