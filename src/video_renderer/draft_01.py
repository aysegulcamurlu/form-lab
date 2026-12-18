"""#01 Kas ağrısı = gelişim mi? — sinematik video (seslendirmeli).

Kullanım (proje klasöründen):
    python3 -m src.video_renderer.draft_01
Çıktılar: RENDER/drafts/formlabx_01_kas_agrisi_sesli.mp4 (+ ~7 MB paylaşım kopyası)
Görseller: ASSETS/footage/ai/01/ (ElevenLabs Seedream 5 Lite). Grafikler bu dosyada çizilir.
"""
from __future__ import annotations

from PIL import Image, ImageDraw

from src.video_renderer import sound_design as sd
from src.video_renderer.draft_02 import (
    DIM, GRAY, H, M, MINT, ROOT, SANS, W, WHITE, Draft, F, KenBurns, appear, clamp, ease,
    f_big, f_big_i, f_body, f_hook, f_hook_i, f_lab, f_lab_b, f_mid, f_mid_i, render, rich_line,
    shade,
)

IMGS = ROOT / "ASSETS" / "footage" / "ai" / "01"
VOICE = ROOT / "ASSETS" / "voiceovers" / "971d38f9cc0e4eb6.mp3"  # Emin Efendi, 59,4 sn
RAW = ROOT / "RENDER" / "drafts" / "formlabx_01_kas_agrisi_taslak.mp4"
OUT = ROOT / "RENDER" / "drafts" / "formlabx_01_kas_agrisi_sesli.mp4"
SHARE = ROOT / "RENDER" / "final" / "formlabx_01_kas_agrisi.mp4"

f_sym = F(SANS, 70, 600)  # ≠ gibi semboller için (serif fontta yok)


class Draft01(Draft):
    # Sahne sınırları seslendirmedeki cümle başlangıçlarına göre (sessizlik analizi)
    SCENES = [
        # Emin Efendi sesine göre (src/video_renderer/retime.py ile hizalandı)
        ("hook", 0.0, 4.96),
        ("myth", 4.96, 10.23),
        ("doms", 10.23, 15.84),
        ("doms2", 15.84, 23.54),
        ("adapt", 23.54, 30.51),
        ("study", 30.51, 45.01),
        ("log", 45.01, 50.22),
        ("progress", 50.22, 54.03),
        ("close", 54.03, 58.28),
        ("outro", 58.28, 62.28),
    ]
    TAG = "FİTNESS MİTİ"
    SOURCES = "Schoenfeld & Contreras 2013 · Flann ve ark. 2011"

    def __init__(self):
        self.common_init()
        self.kb_hook = KenBurns(IMGS / "1_kanca_agri.png", 1.0, 1.12, (0.5, 0.6), (0.46, 0.64))
        self.kb_doms = KenBurns(IMGS / "2_eksantrik.png", 1.05, 1.2, (0.55, 0.5), (0.6, 0.46))
        self.kb_prog = KenBurns(IMGS / "3_plaka.png", 1.02, 1.15, (0.55, 0.35), (0.5, 0.32))
        self.kb_myth = KenBurns(IMGS / "4_merdiven.png", 1.0, 1.1, (0.5, 0.55), (0.52, 0.6))
        self.kb_rdl = KenBurns(IMGS / "5_rdl.png", 1.04, 1.16, (0.5, 0.5), (0.45, 0.52))
        self.kb_log = KenBurns(IMGS / "6_defter.png", 1.0, 1.12, (0.5, 0.45), (0.5, 0.5))

    def hook(self, t, dur):
        im = shade(self.kb_hook.frame(t / dur), top=1.0, bottom=0.35, overall=0.08)
        lay = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(lay)
        d.rectangle([M, 400, M + 90 * ease((t - 0.3) / 0.8), 402], fill=MINT + (255,))
        appear(d, t, 0.3, (M, 435), "Kasın ağrımıyorsa", f_hook, WHITE)
        rich_line(d, t, 0.9, (M, 570), [("antrenman ", f_hook, WHITE)])
        rich_line(d, t, 1.4, (M, 700), [("boşa", f_hook_i, MINT), (" mı gitti?", f_hook, WHITE)])
        return im, lay

    def myth(self, t, dur):
        im = shade(self.kb_myth.frame(t / dur), top=1.0, bottom=0.3, overall=0.1)
        lay = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(lay)
        appear(d, t, 0.2, (M, 420), "Çoğu insan", f_big, WHITE)
        appear(d, t, 0.5, (M, 525), "öyle düşünüyor.", f_big, WHITE)
        rich_line(d, t, 3.0, (M, 700), [("Ama ağrı, ", F(SANS, 48, 500), WHITE)])
        rich_line(d, t, 3.6, (M, 770), [("iyi bir gösterge değil.", F(SANS, 48, 800), MINT)])
        return im, lay

    def doms(self, t, dur):
        im = shade(self.kb_doms.frame(t / dur), top=0.5, bottom=1.0, overall=0.1)
        lay = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(lay)
        appear(d, t, 0.25, (M, 1080), "GECİKMİŞ KAS AĞRISI · DOMS", f_lab_b, MINT)
        appear(d, t, 1.6, (M, 1130), "Gecikmiş kas ağrısı", f_big, WHITE)
        appear(d, t, 3.6, (M, 1250), "Antrenmandan 1–2 gün sonra başlar.", f_body, GRAY)
        return im, lay

    def doms2(self, t, dur):
        im = shade(self.kb_rdl.frame(t / dur), top=0.4, bottom=1.0, overall=0.1)
        lay = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(lay)
        appear(d, t, 0.15, (M, 1250), "En çok:", f_big, WHITE)
        for i, (ts, txt) in enumerate([(0.9, "Alışık olmadığın hareketlerde"),
                                       (2.9, "Ağırlığı indirirken (eksantrik faz)")]):
            y = 1390 + i * 80
            p = ease((t - ts) / 0.6)
            if p > 0:
                d.rectangle([M, y + 22, M + 14, y + 36], fill=MINT + (int(255 * p),))
                appear(d, t, ts, (M + 40, y), txt, F(SANS, 46, 600), WHITE)
        return im, lay

    def adapt(self, t, dur):
        im = self.bg.copy()
        lay = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(lay)
        appear(d, t, 0.2, (M, 300), "AYNI ANTRENMAN, TEKRAR TEKRAR · TEMSİLİ", f_lab, GRAY)
        appear(d, t, 0.3, (M, 360), "İşin ilginç yanı:", f_mid, WHITE)
        x0, x1, y0, y1 = M + 20, W - M - 20, 620, 1220  # grafik alanı
        pa = ease((t - 0.6) / 0.8)
        d.line([(x0, y1), (x0 + (x1 - x0) * pa, y1)], fill=DIM + (255,), width=3)
        d.line([(x0, y1), (x0, y1 - (y1 - y0) * pa)], fill=DIM + (255,), width=3)
        appear(d, t, 1.0, (x0, y1 + 20), "1. antrenman", f_lab, DIM)
        appear(d, t, 1.0, (x1 - 200, y1 + 20), "8. antrenman", f_lab, DIM)

        def curve(fn, p, col, width):
            n = int(60 * clamp(p))
            if n < 2:
                return None
            pts = [(x0 + (x1 - x0) * k / 59, y1 - (y1 - y0) * fn(k / 59)) for k in range(n)]
            d.line(pts, fill=col + (255,), width=width, joint="curve")
            return pts[-1]

        e1 = curve(lambda u: 0.92 * (0.22 + 0.78 * (1 - u) ** 2.2), (t - 2.0) / 4.0, GRAY, 6)
        if e1 and t > 5.6:
            appear(d, t, 5.6, (e1[0] - 140, e1[1] - 70), "Ağrı", F(SANS, 40, 700), GRAY)
        e2 = curve(lambda u: 0.1 + 0.75 * u ** 0.85, (t - 6.4) / 1.8, MINT, 8)
        if e2 and t > 7.6:
            appear(d, t, 7.6, (e2[0] - 300, e2[1] - 80), "Kas gelişimi", F(SANS, 40, 700), MINT)
        appear(d, t, 1.9, (M, 1340), "Vücut alıştıkça ağrı azalır.", f_mid, WHITE)
        rich_line(d, t, 6.6, (M, 1430), [("Ama gelişim ", f_mid, WHITE), ("durmaz.", f_mid_i, MINT)])
        return im, lay

    def study(self, t, dur):
        im = self.bg.copy()
        lay = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(lay)
        appear(d, t, 0.25, (M, 300), "DERLEME · SCHOENFELD & CONTRERAS, 2013", f_lab_b, MINT)
        appear(d, t, 3.7, (M, 380), "Kas ağrısı", f_big, WHITE)
        rich_line(d, t, 4.3, (M, 490), [("≠ ", f_sym, MINT), ("kas büyümesi", f_big_i, MINT)])
        appear(d, t, 5.2, (M, 620), "Ağrı, kas büyümesinin güvenilir bir göstergesi değil.",
               F(SANS, 36, 500), GRAY)
        # Flann ve ark. 2011: iki grup, benzer kazanım (temsili çubuklar)
        a = ease((t - 7.85) / 0.6)
        if a > 0:
            appear(d, t, 7.85, (M, 790), "BİR ÇALIŞMADA · FLANN VE ARK., 2011", f_lab, GRAY)
            base_y, top = 1330, 960
            for i, (lab, col) in enumerate([("Daha az kas hasarı", MINT), ("Daha fazla kas hasarı", GRAY)]):
                cx = M + 40 + i * 470
                p = ease((t - 9.0 - i * 0.25) / 1.4)
                h = (base_y - top) * 0.8 * p
                d.rectangle([cx, base_y - h, cx + 330, base_y], fill=col + (int(225 * a),))
                appear(d, t, 8.2 + i * 0.3, (cx, base_y + 20), lab, F(SANS, 34, 600), WHITE)
            d.line([(M, base_y), (W - M, base_y)], fill=DIM + (int(255 * a),), width=2)
        appear(d, t, 11.45, (M, 1460), "Benzer kas ve kuvvet artışı.", f_mid, WHITE)
        appear(d, t, 11.9, (M, 1560), "Çubuklar temsilidir.", F(SANS, 30, 500), DIM)
        return im, lay

    def log(self, t, dur):
        im = shade(self.kb_log.frame(t / dur), top=1.0, bottom=1.0, overall=0.15)
        lay = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(lay)
        appear(d, t, 0.4, (M, 400), "Peki geliştiğini", f_big, WHITE)
        rich_line(d, t, 0.8, (M, 505), [("nasıl ", f_big, WHITE), ("anlarsın?", f_big_i, MINT)])
        appear(d, t, 2.6, (M, 1220), "ANTRENMAN GÜNLÜĞÜ · ÖRNEK", f_lab, GRAY)
        rows = [("1. hafta", "60 kg × 8"), ("4. hafta", "65 kg × 8"), ("8. hafta", "70 kg × 8")]
        for i, (wk, val) in enumerate(rows):
            ts = 2.8 + i * 0.8
            y = 1275 + i * 72
            appear(d, t, ts, (M, y), wk, F(SANS, 42, 500), GRAY)
            appear(d, t, ts, (M + 260, y), val, F(SANS, 42, 700), MINT if i == 2 else WHITE)
        return im, lay

    def progress(self, t, dur):
        im = shade(self.kb_prog.frame(t / dur), top=0.35, bottom=1.0, overall=0.1)
        lay = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(lay)
        appear(d, t, 0.2, (M, 1300), "Haftalar içinde:", f_big, WHITE)
        rich_line(d, t, 2.9, (M, 1430), [("Daha fazla ağırlık ya da tekrar = ", F(SANS, 40, 500), WHITE),
                                          ("doğru yol.", F(SANS, 40, 800), MINT)])
        return im, lay

    def close(self, t, dur):
        im = self.bg.copy()
        lay = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(lay)
        appear(d, t, 0.2, (M, 700), "Ağrı bir", f_hook, WHITE)
        appear(d, t, 0.5, (M, 835), "madalya değil.", f_hook, WHITE)
        appear(d, t, 2.4, (M, 1040), "Asıl ölçü:", f_big, GRAY)
        appear(d, t, 3.4, (M, 1150), "ilerleme.", f_hook_i, MINT)
        return im, lay


def cues():
    S = Draft01.SCENES
    cuts = [a for _, a, _ in S[1:-1]]
    extra = [
        (30.77, "blip", -18),                               # derleme etiketi
        (34.0 - 1.5, "riser", -17), (34.0, "impact", -12),   # "Kas ağrısı ≠ kas büyümesi"
        (47.74, "blip", -19), (48.5, "blip", -19), (49.26, "blip", -18),
        (57.75, "impact", -14),                              # "ilerleme."
    ]
    return sd.standard_cues(cuts, S[-1][1], extra)


def main():
    dr = Draft01()
    render(dr, RAW, VOICE)
    sd.mix(RAW, VOICE, dr.duration, cues(), OUT)
    SHARE.parent.mkdir(parents=True, exist_ok=True)
    sd.compact(OUT, SHARE)


if __name__ == "__main__":
    main()
