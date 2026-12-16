"""FORM LABX haftalık içerik planı (PowerPoint).

Her videoyu, paylaşım metinleri ve hashtag'leriyle yan yana tek slaytta gösterir.
Kullanım:  python3 -m src.content_plan_pptx
Girdi:  CONTENT/hafta1/paylasim.json  +  RENDER/final/*.mp4
Çıktı:  RENDER/final/FORMLABX_hafta1_icerik_plani.pptx
Videolar sunumun boyutu küçük kalsın diye 540x960 önizleme kopyası olarak gömülür.
"""
import json
import subprocess
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "CONTENT/hafta1/paylasim.json"
FINAL = ROOT / "RENDER/final"
PREV = ROOT / "RENDER/drafts/ppt_onizleme"
OUT = FINAL / "FORMLABX_hafta1_icerik_plani.pptx"

BG = RGBColor(0x14, 0x17, 0x19)
CARD = RGBColor(0x1E, 0x23, 0x26)
WHITE = RGBColor(0xF2, 0xF4, 0xF5)
GRAY = RGBColor(0xA8, 0xAF, 0xB4)
DIM = RGBColor(0x64, 0x6B, 0x70)
MINT = RGBColor(0x5E, 0xE3, 0xB5)
HEAD, BODY = "Cambria", "Calibri"


def preview(video: Path):
    """540x960 küçük video + kapak karesi (gömmek için)."""
    PREV.mkdir(parents=True, exist_ok=True)
    small = PREV / video.name
    poster = PREV / (video.stem + ".jpg")
    if not small.exists():
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video),
                        "-vf", "scale=540:960", "-c:v", "libx264", "-b:v", "200k",
                        "-preset", "slow", "-c:a", "aac", "-b:a", "64k",
                        "-movflags", "+faststart", str(small)], check=True)
    if not poster.exists():
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1.8", "-i", str(video),
                        "-frames:v", "1", "-vf", "scale=540:960", "-q:v", "3", str(poster)], check=True)
    return small, poster


def bg(slide):
    f = slide.background.fill
    f.solid()
    f.fore_color.rgb = BG


def text(slide, x, y, w, h, runs, anchor=MSO_ANCHOR.TOP, align=PP_ALIGN.LEFT):
    """runs: [(metin, boyut, renk, font, kalın, italik, paragraf_sonrası_boşluk)] — her öğe bir paragraf."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, m, 0)
    for i, (t, size, color, font, bold, ital, after) in enumerate(runs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(after)
        r = p.add_run()
        r.text = t
        r.font.size, r.font.name = Pt(size), font
        r.font.color.rgb = color
        r.font.bold, r.font.italic = bold, ital
    return tb


def card(slide, x, y, w, h):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.adjustments[0] = 0.04
    s.fill.solid()
    s.fill.fore_color.rgb = CARD
    s.line.fill.background()
    s.shadow.inherit = False
    return s


def R(t, size=11, color=GRAY, font=BODY, bold=False, ital=False, after=4):
    return (t, size, color, font, bold, ital, after)


def platform_block(label, parts):
    out = [R(label.upper(), 10.5, MINT, BODY, True, after=6)]
    return out + parts


def main():
    d = json.loads(DATA.read_text(encoding="utf-8"))
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    blank = prs.slide_layouts[6]
    vids = []
    for v in d["videolar"]:
        src = FINAL / v["dosya"]
        vids.append((v, *preview(src)))

    # 1) Kapak
    s = prs.slides.add_slide(blank)
    bg(s)
    text(s, 0.7, 0.6, 5, 0.3, [R("FORM LABX", 11, WHITE, BODY, True)])
    text(s, 0.7, 2.0, 5.6, 2.6, [
        R("İçerik planı", 44, WHITE, HEAD, after=0),
        R("1. hafta", 44, MINT, HEAD, ital=True, after=4),
        R(d["hafta"].split(" · ")[1], 22, WHITE, HEAD, after=18),
        R("3 video · TikTok, Instagram Reels ve YouTube Shorts", 15, GRAY),
        R(d["saat_notu"], 12, DIM),
    ])
    text(s, 0.7, 6.6, 5.6, 0.4, [R("Hiçbir video onayın olmadan otomatik yayımlanmaz.", 11, DIM)])
    for i, (v, small, poster) in enumerate(vids):
        x = 6.75 + i * 2.15
        s.shapes.add_picture(str(poster), Inches(x), Inches(0.9), Inches(1.9), Inches(1.9 * 16 / 9))
        text(s, x, 4.45, 1.9, 1.2, [
            R(v["tarih"].split(" · ")[0], 11, WHITE, BODY, True, after=2),
            R(v["konu"].split(" · ")[1], 11, GRAY, after=2),
            R(v["tarih"].split(" · ")[1], 10, MINT),
        ])

    # 2-4) Video + metinler
    for v, small, poster in vids:
        s = prs.slides.add_slide(blank)
        bg(s)
        vh = 6.5
        vw = vh * 9 / 16
        s.shapes.add_movie(str(small), Inches(0.6), Inches(0.5), Inches(vw), Inches(vh),
                           poster_frame_image=str(poster), mime_type="video/mp4")
        X = 0.6 + vw + 0.5
        RW = 13.333 - X - 0.6
        text(s, X, 0.5, RW, 1.45, [
            R(v["tarih"].upper() + "  ·  " + v["konu"], 10.5, MINT, BODY, True, after=6),
            R(v["kapak_yazisi"], 32, WHITE, HEAD, after=0),
        ])
        top, H = 2.15, 4.85
        cw1 = RW * 0.47
        cw2 = RW - cw1 - 0.3
        card(s, X, top, cw1, H)
        card(s, X + cw1 + 0.3, top, cw2, H)
        pad = 0.25
        text(s, X + pad, top + pad, cw1 - 2 * pad, H - 2 * pad,
             platform_block("TikTok", [R(v["tiktok"], 13, WHITE), R(v["hashtag_tiktok"], 12, MINT, after=20)])
             + platform_block("YouTube Shorts", [R(v["youtube_baslik"], 13, WHITE, BODY, True),
                                                 R(v["youtube_aciklama"], 12, GRAY),
                                                 R(v["hashtag_youtube"], 12, MINT)]))
        ig = [R(p, 12, WHITE if i == 0 else GRAY, after=6) for i, p in enumerate(v["instagram"].split("\n\n"))]
        text(s, X + cw1 + 0.3 + pad, top + pad, cw2 - 2 * pad, H - 2 * pad,
             platform_block("Instagram Reels", ig + [R(v["hashtag_instagram"], 12, MINT)]))
        s.notes_slide.notes_text_frame.text = (
            f"Video dosyası: {v['dosya']} (sunumdaki küçük önizleme; yüklemek için ayrı gönderilen 1080p dosyayı kullan).")

    # 5) Yayın öncesi kontrol
    s = prs.slides.add_slide(blank)
    bg(s)
    text(s, 0.7, 0.6, 12, 1.0, [R("Yayından önce", 36, WHITE, HEAD, after=0)])
    items = [
        ("Kaynakları kontrol et", "Videolardaki sayılar (49 çalışma, 1.863 katılımcı, 1,6–2,2 g/kg, 12 hafta, 49 kişi) makalelerin özetinden alındı; yayından önce tam metinle karşılaştır."),
        ("Doğru dosyayı yükle", "Sunumdaki videolar küçük önizlemedir. Platformlara 1080p dosyaları (formlabx_0X_….mp4) yükle."),
        ("Kapak karesi seç", "Her platformda kapak olarak videonun ilk karesini ya da kapak yazısını kullan."),
        ("Elle yayımla", "Paylaşım saati önerisi 19:30 TSİ. Yayın tamamen senin onayınla yapılır."),
    ]
    for i, (h, b) in enumerate(items):
        col, row = i % 2, i // 2
        x, y = 0.7 + col * 6.1, 2.1 + row * 2.3
        card(s, x, y, 5.8, 1.95)
        c = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x + 0.3), Inches(y + 0.35), Inches(0.5), Inches(0.5))
        c.fill.solid(); c.fill.fore_color.rgb = MINT; c.line.fill.background()
        text(s, x + 0.3, y + 0.35, 0.5, 0.5, [R(str(i + 1), 16, BG, BODY, True, after=0)],
             anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER)
        text(s, x + 1.05, y + 0.35, 4.45, 1.55, [R(h, 18, WHITE, HEAD, after=6), R(b, 14, GRAY)])

    FINAL.mkdir(parents=True, exist_ok=True)
    prs.save(OUT)
    print(OUT, round(OUT.stat().st_size / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
