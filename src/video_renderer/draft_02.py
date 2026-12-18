"""#02 Hafif ağırlık — sinematik video taslağı (seslendirmesiz).

Kullanım (proje klasöründen):
    python3 -m src.video_renderer.draft_02
Çıktı: RENDER/drafts/formlabx_02_hafif_agirlik_taslak.mp4

Görseller: ASSETS/footage/ai/02/ (yapay zekâ, ElevenLabs Seedream 5 Lite)
Kas kesiti şeması ve grafik bu dosyada çizilir (yapay zekâ değil).
"""
from __future__ import annotations

import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
FONTS = ROOT / "ASSETS" / "fonts"
IMGS = ROOT / "ASSETS" / "footage" / "ai" / "02"
OUT = ROOT / "RENDER" / "drafts" / "formlabx_02_hafif_agirlik_taslak.mp4"
VOICE = ROOT / "ASSETS" / "voiceovers" / "dbd117a97703f472.mp3"  # Emin Efendi, 78,8 sn

W, H, FPS = 1080, 1920, 30
M = 90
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
f_hook = F(SERIF, 124)
f_hook_i = F(SERIF_I, 124)
f_big = F(SERIF, 92)
f_big_i = F(SERIF_I, 92)
f_mid = F(SERIF, 70)
f_mid_i = F(SERIF_I, 70)
f_body = F(SANS, 44, 500)
f_lab = F(MONO, 28, 500)
f_lab_b = F(MONO, 30, 700)
f_head = F(SANS, 28, 800)
f_num = F(SERIF, 132)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_io(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def spaced(d, xy, text, fnt, fill, sp):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=fnt, fill=fill)
        x += d.textlength(ch, font=fnt) + sp


def spaced_w(d, text, fnt, sp):
    return sum(d.textlength(c, font=fnt) for c in text) + sp * (len(text) - 1)


def appear(d, t, start, xy, text, fnt, fill, dur=0.7, rise=36, alpha=1.0):
    p = ease((t - start) / dur)
    if p <= 0:
        return
    x, y = xy
    d.text((x, y + (1 - p) * rise), text, font=fnt, fill=fill + (int(255 * p * alpha),))


def rich_line(d, t, start, xy, parts, alpha=1.0, dur=0.7):
    """parts: [(metin, font, renk), ...] tek satırda yan yana."""
    p = ease((t - start) / dur)
    if p <= 0:
        return
    x, y = xy
    for text, fnt, col in parts:
        d.text((x, y + (1 - p) * 36), text, font=fnt, fill=col + (int(255 * p * alpha),))
        x += d.textlength(text, font=fnt)


# ---------------------------------------------------------------- görseller
class KenBurns:
    """Yavaş zoom + kayma (sinematik kamera hareketi)."""

    def __init__(self, path, z0, z1, c0, c1):
        im = Image.open(path).convert("RGB")
        self.base = im.resize((int(W * 1.35), int(H * 1.35)), Image.LANCZOS)
        self.z0, self.z1, self.c0, self.c1 = z0, z1, c0, c1

    def frame(self, p):
        p = ease_io(p)
        z = self.z0 + (self.z1 - self.z0) * p
        cx = self.c0[0] + (self.c1[0] - self.c0[0]) * p
        cy = self.c0[1] + (self.c1[1] - self.c0[1]) * p
        bw, bh = self.base.size
        cw, ch = bw / z, bh / z  # z=1: tüm görsel, z büyüdükçe yakınlaşır
        x0 = clamp(cx * bw - cw / 2, 0, bw - cw)
        y0 = clamp(cy * bh - ch / 2, 0, bh - ch)
        return self.base.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))


def shade(img, top=0.0, bottom=0.0, overall=0.0):
    """Yazı okunabilirliği için üst/alt karartma gradyanı."""
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    a = np.clip(top * (1 - y / 0.55), 0, 1) + np.clip(bottom * ((y - 0.45) / 0.55), 0, 1)
    a = np.clip(a + overall, 0, 0.92)[..., None]
    arr = np.asarray(img, np.float32)
    arr = arr * (1 - a) + np.array(GRAPHITE, np.float32) * a
    return Image.fromarray(arr.astype(np.uint8))


def graphite_bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * 0.42) / H) ** 2)
    g = np.clip(1 - r * 1.6, 0, 1) ** 2
    img = np.array(GRAPHITE, np.float32) + g[..., None] * np.array([18, 20, 21], np.float32)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


# ------------------------------------------------- kas demeti kesiti (şema)
class Fascicle:
    """Kas demeti enine kesiti: çokgen kas lifleri, endomisyum/perimisyum."""

    R = 380  # yarıçap
    S = 2 * R + 40

    def __init__(self, n=150, seed=3):
        rng = np.random.default_rng(seed)
        pts = []
        while len(pts) < n:
            p = rng.uniform(-1, 1, 2)
            if np.hypot(*p) < 0.93:
                pts.append(p)
        pts = np.array(pts) * self.R
        yy, xx = np.mgrid[0:self.S, 0:self.S].astype(np.float32) - self.S / 2
        for _ in range(4):  # Lloyd gevşetmesi -> daha düzenli lifler
            lab = self._label(xx, yy, pts)
            inside = np.hypot(xx, yy) < self.R
            for i in range(n):
                m = (lab == i) & inside
                if m.any():
                    pts[i] = [xx[m].mean(), yy[m].mean()]
        self.lab = self._label(xx, yy, pts)
        self.inside = np.hypot(xx, yy) < self.R
        self.ring = (np.hypot(xx, yy) >= self.R) & (np.hypot(xx, yy) < self.R + 14)
        lab = self.lab
        edge = np.zeros_like(lab, bool)
        edge[1:, :] |= lab[1:, :] != lab[:-1, :]
        edge[:, 1:] |= lab[:, 1:] != lab[:, :-1]
        edge = np.asarray(Image.fromarray(edge.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(5))) > 0
        self.edge = edge
        sizes = np.bincount(lab[self.inside].ravel(), minlength=n)
        # Boyut ilkesi: küçük motor birimler önce devreye girer
        self.rank = np.argsort(np.argsort(sizes)) / (n - 1)
        shade_rng = np.random.default_rng(seed + 1)
        self.tone = shade_rng.uniform(0.85, 1.1, n)

    @staticmethod
    def _label(xx, yy, pts):
        d = (xx[..., None] - pts[:, 0]) ** 2 + (yy[..., None] - pts[:, 1]) ** 2
        return np.argmin(d, axis=-1)

    def render(self, active_frac, alpha):
        n = len(self.rank)
        base = np.array([58, 62, 66], np.float32)
        cols = base[None, :] * self.tone[:, None]
        on = self.rank <= active_frac
        mint = np.array(MINT, np.float32)
        cols[on] = (0.62 * mint + 0.38 * base) * (0.8 + 0.2 * self.tone[on, None])
        img = cols[self.lab]
        img[self.edge] = [24, 26, 28]
        img[~self.inside] = 0
        img[self.ring] = [120, 126, 130]
        a = np.where(self.inside | self.ring, 255 * alpha, 0).astype(np.uint8)
        rgba = np.dstack([np.clip(img, 0, 255).astype(np.uint8), a])
        return Image.fromarray(rgba, "RGBA")


# ---------------------------------------------------------------- sahneler
# Sahne sınırları seslendirmedeki cümle başlangıçlarına göre (sessizlik analizi)
SCENES = [  # (ad, başlangıç, bitiş)
    # Emin Efendi sesine göre (src/video_renderer/retime.py ile hizalandı)
    ("hook", 0.0, 9.63),
    ("study", 9.63, 17.76),
    ("data", 17.76, 39.23),
    ("fiber", 39.23, 56.53),
    ("strength", 56.53, 65.4),
    ("apply", 65.4, 77.77),
    ("outro", 77.77, 81.77),
]
DURATION = SCENES[-1][2]
XF = 0.6  # geçiş süresi


class Draft:
    SCENES = SCENES
    TAG = "HİPERTROFİ"
    SOURCES = "Morton ve ark. 2016 · Schoenfeld ve ark. 2017"

    def common_init(self):
        self.bg = graphite_bg()
        rng = np.random.default_rng(11)
        self.grains = [Image.fromarray(np.clip(rng.normal(128, 9, (H // 2, W // 2)), 0, 255)
                                       .astype(np.uint8)).resize((W, H)) for _ in range(6)]

    @property
    def duration(self):
        return self.SCENES[-1][2]

    def __init__(self):
        self.common_init()
        self.kb_hook = KenBurns(IMGS / "1_kanca_dambil.png", 1.0, 1.12, (0.55, 0.62), (0.48, 0.58))
        self.kb_study = KenBurns(IMGS / "2_calisma_squat.png", 1.05, 1.18, (0.5, 0.45), (0.5, 0.40))
        self.kb_str = KenBurns(IMGS / "2_calisma_squat.png", 1.45, 1.7, (0.5, 0.32), (0.44, 0.30))
        self.kb_apply = KenBurns(IMGS / "4_evde_antrenman.png", 1.08, 1.2, (0.6, 0.48), (0.66, 0.44))
        self.fas = Fascicle()

    # her sahne: (t_local, süre) -> RGB görüntü
    def hook(self, t, dur):
        im = shade(self.kb_hook.frame(t / dur), top=1.0, bottom=0.2, overall=0.08)
        lay = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(lay)
        d.rectangle([M, 420, M + 90 * ease((t - 0.3) / 0.8), 422], fill=MINT + (255,))
        appear(d, t, 0.4, (M, 455), "Hafif ağırlıkla", f_hook, WHITE)
        rich_line(d, t, 0.7, (M, 590), [("kas ", f_hook, WHITE), ("yapılmaz", f_hook_i, MINT),
                                         (" mı?", f_hook, WHITE)])
        appear(d, t, 2.3, (M, 770), "Spor salonunun en eski inançlarından biri.", f_body, GRAY)
        appear(d, t, 5.7, (M, 830), "Ama araştırmalar başka bir şey söylüyor.", f_body, WHITE)
        return im, lay

    def study(self, t, dur):
        im = shade(self.kb_study.frame(t / dur), top=0.9, bottom=0.55)
        lay = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(lay)
        appear(d, t, 0.2, (M, 330), "ÇALIŞMA · MORTON VE ARK., 2016", f_lab_b, MINT)
        appear(d, t, 1.6, (M, 390), "49 antrenmanlı erkek.", f_big, WHITE)
        appear(d, t, 4.0, (M, 495), "12 hafta.", f_big, WHITE)
        rich_line(d, t, 5.6, (M, 600), [("İki ", f_big, WHITE), ("grup.", f_big_i, MINT)])
        return im, lay

    def data(self, t, dur):
        im = self.bg.copy()
        lay = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(lay)
        appear(d, t, 0.2, (M, 300), "KAS BÜYÜMESİ (TEMSİLİ)", f_lab, GRAY)
        cols = [("HAFİF YÜK", "%30–50", 0.70, MINT), ("AĞIR YÜK", "%75–90", 0.72, (205, 210, 214))]
        x0, base_y, top = M, 1180, 760
        for i, (lab, num, v, col) in enumerate(cols):
            cx = x0 + i * 470
            ts = 0.4 if i == 0 else 6.2  # "Bir grup..." / "Diğer grup..."
            appear(d, t, ts, (cx, 400), lab, f_lab_b, col)
            appear(d, t, ts + 0.2, (cx, 450), num, f_num, WHITE)
            appear(d, t, ts + 0.5, (cx, 610), "en fazla kaldırılanın", F(SANS, 32, 500), GRAY)
            p = ease((t - 15.7 - i * 0.25) / 1.4)
            h = (base_y - top) * v * p
            d.rectangle([cx, base_y - h, cx + 300, base_y], fill=col + (235,))
            if p > 0.95:  # hata çubuğu
                ey = base_y - h
                for yy in (ey - 34, ey + 34):
                    d.line([(cx + 130, yy), (cx + 170, yy)], fill=WHITE + (230,), width=3)
                d.line([(cx + 150, ey - 34), (cx + 150, ey + 34)], fill=WHITE + (230,), width=3)
        d.line([(M - 10, base_y), (W - M, base_y)], fill=GRAY + (200,), width=2)
        if t < 15.4:  # "İki grup da her seti..."
            a = clamp((15.4 - t) / 0.4)
            appear(d, t, 10.4, (M, 1260), "Her set, bir tekrar daha", f_mid, WHITE, alpha=a)
            appear(d, t, 10.7, (M, 1345), "yapılamayacak noktaya kadar.", f_mid, WHITE, alpha=a)
        rich_line(d, t, 15.7, (M, 1260), [("Sonuç: ", f_big, WHITE)])
        rich_line(d, t, 17.1, (M, 1365), [("kas büyümesi ", f_big_i, MINT), ("benzer.", f_big_i, MINT)])
        return im, lay

    def fiber(self, t, dur):
        im = self.bg.copy()
        r0, r1 = 3.6, 16.0  # "Set ilerledikçe..." -> sahne sonu
        frac = ease_io((t - r0) / (r1 - r0))
        fas = self.fas.render(frac if t > r0 else -1, ease(t / 0.8))
        s = Fascicle.S
        im.paste(fas, ((W - s) // 2, 470), fas)
        lay = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(lay)
        appear(d, t, 0.2, (M, 260), "KAS DEMETİ KESİTİ · TEMSİLİ ŞEMA", f_lab, GRAY)
        appear(d, t, 0.3, (M, 320), "Peki bu nasıl oluyor?", f_mid, WHITE)
        reps = int(1 + 14 * clamp((t - r0) / (r1 - r0)))
        if t > r0 - 0.3:
            d.text((M, 1330), f"TEKRAR {reps:02d}/15", font=f_lab_b, fill=MINT + (255,))
            bw = W - 2 * M
            d.rectangle([M, 1380, M + bw, 1384], fill=DIM + (255,))
            d.rectangle([M, 1380, M + bw * clamp((t - r0) / (r1 - r0)), 1384], fill=MINT + (255,))
        a1 = clamp((10.0 - t) / 0.4)
        appear(d, t, 3.6, (M, 1430), "Set ilerledikçe kas yorulur", f_mid, WHITE, alpha=a1)
        rich_line(d, t, 5.5, (M, 1515), [("ve ", f_mid, WHITE), ("daha fazla lif", f_mid_i, MINT),
                                          (" devreye girer.", f_mid, WHITE)], alpha=a1)
        appear(d, t, 10.1, (M, 1430), "Hafif yükte de, tükenişe yakın", f_mid, WHITE)
        rich_line(d, t, 12.0, (M, 1515), [("set = ", f_mid, WHITE), ("güçlü bir sinyal.", f_mid_i, MINT)])
        appear(d, t, 2.1, (M, 1620), "Bu, olası açıklamalardan biri.", F(SANS, 34, 500), DIM)
        return im, lay

    def strength(self, t, dur):
        im = shade(self.kb_str.frame(t / dur), top=0.9, bottom=0.95, overall=0.12)
        lay = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(lay)
        appear(d, t, 0.3, (M, 360), "Ama bir fark var.", f_big, WHITE)
        rich_line(d, t, 2.2, (M, 480), [("Maksimum kuvvette", f_big_i, MINT)])
        appear(d, t, 3.2, (M, 585), "ağır yük hâlâ önde.", f_big, WHITE)
        appear(d, t, 4.0, (M, 730), "SCHOENFELD VE ARK., 2017 · META-ANALİZ", f_lab, GRAY)
        appear(d, t, 6.0, (M, 1480), "Hedefin daha ağır kaldırmaksa,", f_body, WHITE)
        appear(d, t, 7.4, (M, 1540), "ağır setleri bırakma.", F(SANS, 44, 700), WHITE)
        return im, lay

    def apply(self, t, dur):
        im = shade(self.kb_apply.frame(t / dur), top=0.2, bottom=1.0, overall=0.05)
        lay = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(lay)
        appear(d, t, 0.3, (M, 1030), "PEKİ SEN NE YAPMALISIN?", f_lab_b, MINT)
        appear(d, t, 2.3, (M, 1085), "Eklemlerin hassassa ya da evdeysen:", f_body, GRAY)
        appear(d, t, 4.6, (M, 1165), "Hafif ağırlık", f_big, WHITE)
        rich_line(d, t, 5.6, (M, 1270), [("bir mazeret değil, ", f_big, WHITE), ("bir araç.", f_big_i, MINT)])
        appear(d, t, 9.0, (M, 1440), "Tek şart:", f_body, GRAY)
        appear(d, t, 10.3, (M, 1500), "setleri tükenişe yakın bitir.", F(SANS, 52, 700), WHITE)
        return im, lay

    def outro(self, t, dur):
        im = self.bg.copy()
        lay = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(lay)
        p = ease(t / 1.0)
        logo, sp, fl = "FORM LABX", 10, F(SERIF, 160)
        lw = spaced_w(d, logo, fl, sp)
        spaced(d, ((W - lw) / 2, 760 + (1 - p) * 30), logo, fl, WHITE + (int(255 * p),), sp)
        lwid = 120 * ease((t - 0.5) / 0.8)
        d.rectangle([W / 2 - lwid / 2, 965, W / 2 + lwid / 2, 967], fill=MINT + (255,))
        src = self.SOURCES
        fsrc = F(SANS, 28, 500)
        d.text(((W - d.textlength(src, font=fsrc)) / 2, 1560), src, font=fsrc,
               fill=DIM + (int(255 * ease((t - 1.2) / 0.8)),))
        return im, lay

    # ------------------------------------------------------------ birleştir
    def scene_img(self, name, t_local, dur):
        im, lay = getattr(self, name)(t_local, dur)
        base = im.convert("RGBA")
        base.alpha_composite(lay)
        return base.convert("RGB")

    def frame(self, t):
        cur = None
        S = self.SCENES
        for i, (name, a, b) in enumerate(S):
            if a <= t < b or (i == len(S) - 1 and t >= a):
                cur = i
                break
        name, a, b = S[cur]
        img = self.scene_img(name, t - a, b - a)
        if cur > 0 and t - a < XF:  # önceki sahneden çapraz geçiş
            pn, pa, pb = S[cur - 1]
            prev = self.scene_img(pn, t - pa, pb - pa)
            img = Image.blend(prev, img, ease_io((t - a) / XF))
        # kalıcı üst bilgi + ilerleme çubuğu + film greni
        lay = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(lay)
        if t < S[-1][1]:
            spaced(d, (M, 170), "FORM LABX", f_head, WHITE + (235,), 7)
            tag = self.TAG
            ft = F(SANS, 26, 600)
            spaced(d, (W - M - spaced_w(d, tag, ft, 4), 172), tag, ft, GRAY + (235,), 4)
        d.rectangle([0, 0, W * clamp(t / self.duration), 5], fill=MINT + (210,))
        out = img.convert("RGBA")
        out.alpha_composite(lay)
        g = self.grains[int(t * FPS) % len(self.grains)]
        return Image.blend(out.convert("RGB"), Image.merge("RGB", (g, g, g)), 0.045)


def render(dr, out, voice):
    """Kareleri üretip seslendirmeyle birlikte MP4'e yazar."""
    out.parent.mkdir(parents=True, exist_ok=True)
    dur = dr.duration
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", str(voice), "-af", "apad,loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "44100",
           "-t", str(dur),
           "-c:v", "libx264", "-preset", "medium", "-crf", "19",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(dur * FPS)):
        proc.stdin.write(dr.frame(i / FPS).tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise SystemExit("FFmpeg hata verdi.")
    print(f"Hazır: {out.relative_to(ROOT)}")


def main():
    from src.video_renderer import sound_design as sd
    render(Draft(), OUT, VOICE)
    mixed = OUT.with_name("formlabx_02_hafif_agirlik_sesli.mp4")
    sd.mix(OUT, VOICE, DURATION, sd.cue_list_02(), mixed)
    share = ROOT / "RENDER" / "final" / "formlabx_02_hafif_agirlik.mp4"
    share.parent.mkdir(parents=True, exist_ok=True)
    sd.compact(mixed, share)


if __name__ == "__main__":
    main()
