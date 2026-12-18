"""#03 Günde ne kadar protein? — sinematik video (seslendirmeli).

Kullanım (proje klasöründen):
    python3 -m src.video_renderer.draft_03
Çıktılar: RENDER/drafts/formlabx_03_protein_sesli.mp4 (+ ~7 MB paylaşım kopyası)
Görseller: ASSETS/footage/ai/03/ (ElevenLabs Seedream 5 Lite). Grafikler bu dosyada çizilir.
"""
from __future__ import annotations

from PIL import Image, ImageDraw

from src.video_renderer import sound_design as sd
from src.video_renderer.draft_02 import (
    DIM, GRAY, H, M, MINT, ROOT, SANS, W, WHITE, Draft, F, KenBurns, appear, clamp, ease,
    f_big, f_big_i, f_body, f_hook, f_hook_i, f_lab, f_lab_b, f_mid, f_mid_i, f_num, render,
    rich_line, shade,
)

IMGS = ROOT / "ASSETS" / "footage" / "ai" / "03"
VOICE = ROOT / "ASSETS" / "voiceovers" / "f0257777d15a4227.mp3"  # Emin Efendi, 61,1 sn
RAW = ROOT / "RENDER" / "drafts" / "formlabx_03_protein_taslak.mp4"
OUT = ROOT / "RENDER" / "drafts" / "formlabx_03_protein_sesli.mp4"
SHARE = ROOT / "RENDER" / "final" / "formlabx_03_protein.mp4"

f_s46 = F(SANS, 46, 600)
f_s46b = F(SANS, 46, 800)


class Draft03(Draft):
    SCENES = [
        # Emin Efendi sesine göre (src/video_renderer/retime.py ile hizalandı)
        ("hook", 0.0, 2.69),
        ("opinions", 2.69, 7.09),
        ("study", 7.09, 18.83),
        ("curve", 18.83, 30.29),
        ("example", 30.29, 32.68),
        ("example2", 32.68, 35.44),
        ("upper", 35.44, 43.41),
        ("beyond", 43.41, 47.42),
        ("train", 47.42, 54.78),
        ("warn", 54.78, 60.01),
        ("outro", 60.01, 64.01),
    ]
    TAG = "BESLENME"
    SOURCES = "Morton ve ark., Br J Sports Med, 2018 (meta-analiz)"

    def __init__(self):
        self.common_init()
        kb = lambda n, *a: KenBurns(IMGS / n, *a)
        self.kb_hook = kb("1_protein_kaynaklari.png", 1.0, 1.14, (0.5, 0.62), (0.5, 0.58))
        self.kb_eggs = kb("4_yumurta.png", 1.05, 1.18, (0.5, 0.5), (0.52, 0.47))
        self.kb_scale = kb("2_tarti.png", 1.05, 1.15, (0.45, 0.55), (0.5, 0.55))
        self.kb_palm = kb("6_avuc_porsiyon.png", 1.0, 1.1, (0.5, 0.45), (0.5, 0.5))
        self.kb_yog = kb("5_yogurt.png", 1.02, 1.14, (0.5, 0.55), (0.48, 0.6))
        self.kb_meal = kb("3_ogun.png", 1.04, 1.16, (0.55, 0.6), (0.5, 0.62))

    # ---------------------------------------------------------- sahneler
    def hook(self, t, dur):
        im = shade(self.kb_hook.frame(t / dur), top=1.0, bottom=0.3, overall=0.05)
        lay = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(lay)
        d.rectangle([M, 400, M + 90 * ease((t - 0.2) / 0.7), 402], fill=MINT + (255,))
        appear(d, t, 0.2, (M, 435), "Günde ne kadar", f_hook, WHITE)
        appear(d, t, 0.6, (M, 570), "protein?", f_hook_i, MINT)
        return im, lay

    def opinions(self, t, dur):
        im = shade(self.kb_eggs.frame(t / dur), top=1.0, bottom=0.6, overall=0.15)
        lay = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(lay)
        appear(d, t, 0.15, (M, 420), "Herkes farklı", f_big, WHITE)
        appear(d, t, 0.45, (M, 525), "bir rakam söylüyor.", f_big, WHITE)
        rich_line(d, t, 3.1, (M, 700), [("Araştırmalar ", F(SANS, 52, 500), WHITE),
                                         ("ne diyor?", F(SANS, 52, 800), MINT)])
        return im, lay

    def study(self, t, dur):
        im = self.bg.copy()
        lay = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(lay)
        appear(d, t, 0.2, (M, 300), "META-ANALİZ · MORTON VE ARK., 2018", f_lab_b, MINT)
        appear(d, t, 0.5, (M, 350), "BRITISH JOURNAL OF SPORTS MEDICINE", f_lab, GRAY)
        for i, (ts, num, lab) in enumerate([(4.0, "49", "çalışma"), (6.0, "1.863", "katılımcı")]):
            y = 560 + i * 300
            p = ease((t - ts) / 0.8)
            if p > 0:
                d.rectangle([M, y + 20, M + 6, y + 230], fill=MINT + (int(255 * p),))
            appear(d, t, ts, (M + 50, y), num, f_num, WHITE)
            appear(d, t, ts + 0.3, (M + 50, y + 160), lab, F(SANS, 44, 500), GRAY)
        appear(d, t, 8.7, (M, 1260), "Hepsinde katılımcılar", f_mid, WHITE)
        rich_line(d, t, 9.1, (M, 1345), [("direnç antrenmanı ", f_mid_i, MINT), ("yapıyordu.", f_mid, WHITE)])
        return im, lay

    def curve(self, t, dur):
        im = self.bg.copy()
        lay = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(lay)
        appear(d, t, 0.15, (M, 290), "Sonuç?", f_big, WHITE)
        x0, x1, y0, y1 = M + 30, W - M - 10, 560, 1180
        xmax = 3.0  # g/kg/gün
        pa = ease((t - 0.5) / 0.8)
        d.line([(x0, y1), (x0 + (x1 - x0) * pa, y1)], fill=DIM + (255,), width=3)
        d.line([(x0, y1), (x0, y1 - (y1 - y0) * pa)], fill=DIM + (255,), width=3)
        for g in (0, 1, 2, 3):
            appear(d, t, 0.8, (x0 + (x1 - x0) * g / xmax - 10, y1 + 18), str(g), F(SANS, 34, 600), GRAY)
        appear(d, t, 0.9, (x1 - 330, y1 + 70), "Protein (g/kg/gün)", F(SANS, 32, 500), GRAY)
        appear(d, t, 0.9, (x0 + 20, y0 - 60), "Kas kazanımı", F(SANS, 32, 500), GRAY)

        bp = 1.6

        def f(g):  # temsili: 1,6'ya kadar artan, sonra düzleşen eğri
            if g <= bp:
                return 0.08 + 0.72 * (g / bp) ** 0.8
            return 0.80 + 0.04 * (1 - 2.718 ** (-(g - bp) * 2))

        p = clamp((t - 1.2) / 2.6)
        n = int(90 * p)
        if n >= 2:
            pts = [(x0 + (x1 - x0) * (k / 89), y1 - (y1 - y0) * f(xmax * k / 89)) for k in range(n)]
            d.line(pts, fill=MINT + (255,), width=8, joint="curve")
        q = ease((t - 5.6) / 0.6)  # kırılma noktası
        if q > 0:
            bx = x0 + (x1 - x0) * bp / xmax
            by = y1 - (y1 - y0) * f(bp)
            for yy in range(int(by) + 20, y1, 22):
                d.line([(bx, yy), (bx, yy + 10)], fill=WHITE + (int(200 * q),), width=3)
            r = 14
            d.ellipse([bx - r, by - r, bx + r, by + r], fill=WHITE + (int(255 * q),))
            appear(d, t, 5.6, (bx - 120, by - 110), "≈ 1,6 g/kg", F(SANS, 48, 800), WHITE)
        appear(d, t, 3.8, (M, 1300), "Protein arttıkça kas kazanımı arttı.", F(SANS, 40, 500), WHITE)
        rich_line(d, t, 3.8, (M, 1370), [("Ama ", f_mid, WHITE), ("bir noktaya kadar.", f_mid_i, MINT)])
        appear(d, t, 9.8, (M, 1490), "Sonrasında ek fayda belirgin şekilde azaldı.", F(SANS, 38, 500), GRAY)
        appear(d, t, 1.0, (M, 1600), "Eğri temsilidir.", F(SANS, 30, 500), DIM)
        return im, lay

    def example(self, t, dur):
        im = shade(self.kb_scale.frame(t / dur), top=0.4, bottom=1.0, overall=0.12)
        lay = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(lay)
        appear(d, t, 0.2, (M, 1240), "ÖRNEK", f_lab_b, MINT)
        appear(d, t, 0.3, (M, 1290), "70 kg × 1,6 g", F(SANS, 96, 800), WHITE)
        return im, lay

    def example2(self, t, dur):
        im = shade(self.kb_palm.frame(t / dur), top=0.3, bottom=1.0, overall=0.12)
        lay = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(lay)
        appear(d, t, 0.0, (M, 1240), "70 kg × 1,6 g", F(SANS, 56, 600), GRAY, dur=0.01)
        appear(d, t, 0.15, (M, 1320), "≈ 112 g", F(SANS, 130, 800), MINT)
        appear(d, t, 0.6, (M, 1480), "protein / gün", f_mid, WHITE)
        return im, lay

    def upper(self, t, dur):
        im = self.bg.copy()
        lay = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(lay)
        appear(d, t, 0.2, (M, 420), "İşi garantiye", f_big, WHITE)
        appear(d, t, 0.5, (M, 525), "almak istersen:", f_big, WHITE)
        x0, x1, y = M, W - M, 860  # 0–3 g/kg ölçeği
        X = lambda g: x0 + (x1 - x0) * g / 3.0
        pa = ease((t - 1.0) / 0.8)
        d.line([(x0, y), (x0 + (x1 - x0) * pa, y)], fill=DIM + (255,), width=4)
        for g in (0, 1, 2, 3):
            appear(d, t, 1.2, (X(g) - 10, y + 30), str(g), F(SANS, 34, 600), GRAY)
        p = ease((t - 2.0) / 1.2)
        if p > 0:
            d.rounded_rectangle([X(1.6), y - 26, X(1.6) + (X(2.2) - X(1.6)) * p, y + 26], 26,
                                fill=MINT + (230,))
        appear(d, t, 2.4, (X(1.6) - 60, y - 120), "1,6", F(SANS, 56, 800), WHITE)
        appear(d, t, 3.4, (X(2.2) - 40, y - 120), "2,2", F(SANS, 56, 800), MINT)
        appear(d, t, 3.6, (M, y + 110), "g/kg/gün", F(SANS, 34, 500), GRAY)
        appear(d, t, 3.8, (M, 1150), "Araştırmacılar 2,2 g/kg'a kadar", F(SANS, 46, 500), WHITE)
        appear(d, t, 4.1, (M, 1220), "çıkmayı da makul buluyor.", F(SANS, 46, 500), WHITE)
        return im, lay

    def beyond(self, t, dur):
        im = shade(self.kb_yog.frame(t / dur), top=1.0, bottom=0.5, overall=0.12)
        lay = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(lay)
        appear(d, t, 0.2, (M, 420), "2,2'nin üstü?", f_big, WHITE)
        appear(d, t, 0.8, (M, 540), "Kas için ek bir avantaj", f_s46, WHITE)
        appear(d, t, 1.1, (M, 605), "görünmüyor.", f_s46b, MINT)
        return im, lay

    def train(self, t, dur):
        im = shade(self.kb_meal.frame(t / dur), top=1.0, bottom=0.4, overall=0.1)
        lay = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(lay)
        appear(d, t, 0.2, (M, 400), "UNUTMA", f_lab_b, MINT)
        appear(d, t, 1.2, (M, 450), "Protein tek başına", f_big, WHITE)
        appear(d, t, 1.5, (M, 555), "kas yapmaz.", f_big, WHITE)
        rich_line(d, t, 3.6, (M, 720), [("Sinyal: ", f_s46, GRAY), ("antrenman", f_s46b, WHITE)])
        rich_line(d, t, 5.7, (M, 790), [("Yapı taşı: ", f_s46, GRAY), ("protein", f_s46b, MINT)])
        return im, lay

    def warn(self, t, dur):
        im = self.bg.copy()
        lay = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(lay)
        appear(d, t, 0.4, (M, 760), "Böbrek rahatsızlığın varsa,", f_mid, WHITE)
        rich_line(d, t, 2.4, (M, 850), [("beslenmeni değiştirmeden önce ", f_mid, WHITE)])
        rich_line(d, t, 2.8, (M, 940), [("doktoruna danış.", f_mid_i, MINT)])
        appear(d, t, 1.0, (M, 1150), "Bu içerik tıbbi tavsiye değildir.", F(SANS, 34, 500), GRAY)
        return im, lay


def cues():
    S = Draft03.SCENES
    cuts = [a for _, a, _ in S[1:-1]]
    extra = [
        (10.96, "blip", -18), (12.88, "blip", -18),             # 49 / 1.863
        (19.0 - 1.5, "riser", -17), (19.0, "impact", -12),       # "Sonuç?"
        (24.76, "blip", -16),                                    # 1,6 noktası
        (32.81, "impact", -15),                                  # ≈ 112 g
        (38.81, "blip", -17),                                    # 2,2
    ]
    return sd.standard_cues(cuts, S[-1][1], extra)


def main():
    dr = Draft03()
    render(dr, RAW, VOICE)
    sd.mix(RAW, VOICE, dr.duration, cues(), OUT)
    SHARE.parent.mkdir(parents=True, exist_ok=True)
    sd.compact(OUT, SHARE)


if __name__ == "__main__":
    main()
