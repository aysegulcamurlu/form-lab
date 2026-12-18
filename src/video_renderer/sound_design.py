"""FORM LABX ses tasarımı: ücretsiz, kodla üretilen ses efektleri + karışım.

Hiçbir API çağrısı yapmaz; tüm efektler numpy ile sentezlenir (sabit tohum,
her çalıştırmada aynı sonuç). Müzik dosyası varsa (ASSETS/music/formlabx_imza.*)
seslendirme konuşurken otomatik kısılarak karışıma eklenir.

Kullanım:
    python3 -m src.video_renderer.sound_design            # #02 için
"""
from __future__ import annotations

import subprocess
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SR = 44100
SFX_DIR = ROOT / "ASSETS" / "sound-effects"
MUSIC_DIR = ROOT / "ASSETS" / "music"
rng = np.random.default_rng(7)


# ---------- temel yardımcılar ----------
def t_axis(dur):
    return np.arange(int(dur * SR)) / SR


def lowpass(x, cutoff):
    """FFT tabanlı yumuşak alçak geçiren filtre (cutoff sabit ya da dizi değil)."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (f / cutoff) ** 4)
    return np.fft.irfft(X, len(x))


def bandpass(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= (1 / np.sqrt(1 + (f / hi) ** 4)) * (1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 4))
    return np.fft.irfft(X, len(x))


def sweep_filter(x, f0, f1, q=3.0, blocks=64):
    """Kesim frekansı zamanla f0→f1 kayan bant filtresi (blok blok, örtüşmeli)."""
    n = len(x)
    out = np.zeros(n)
    size = n // blocks * 2
    hop = size // 2
    win = np.hanning(size)
    for i, s in enumerate(range(0, n - size + 1, hop)):
        fc = f0 * (f1 / f0) ** (s / max(1, n - size))
        seg = x[s:s + size] * win
        out[s:s + size] += bandpass(seg, fc / q, fc * q)
    return out


def reverb(x, seconds=1.6, mix=0.25):
    ir_t = t_axis(seconds)
    ir = rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 5.0 / seconds)
    ir = lowpass(ir, 5000)
    n = len(x) + len(ir)
    wet = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n), n)[:len(x) + len(ir)]
    wet /= np.max(np.abs(wet)) + 1e-9
    dry = np.concatenate([x, np.zeros(len(ir))])
    dry /= np.max(np.abs(dry)) + 1e-9
    return (1 - mix) * dry + mix * wet


def norm(x, peak=0.9):
    return x / (np.max(np.abs(x)) + 1e-9) * peak


def fade(x, a=0.005, r=0.05):
    x = x.copy()
    na, nr = int(a * SR), int(r * SR)
    if na:
        x[:na] *= np.linspace(0, 1, na)
    if nr:
        x[-nr:] *= np.linspace(1, 0, nr)
    return x


# ---------- efektler ----------
def sfx_whoosh(dur=1.2):
    """Sahne geçişi: havalı, temiz süpürme (zirve ~%60'ta)."""
    t = t_axis(dur)
    n = rng.standard_normal(len(t))
    peak = 0.6 * dur
    env = np.where(t < peak, (t / peak) ** 2.2, np.exp(-(t - peak) * 7))
    x = sweep_filter(n, 300, 4500, q=1.8) * env
    return fade(norm(reverb(x, 0.8, 0.2)), r=0.1)


def sfx_riser(dur=1.5):
    """'Sonuç?' öncesi yükselen gerilim."""
    t = t_axis(dur)
    f = 180 * (2 ** (2.5 * t / dur))
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    noise = sweep_filter(rng.standard_normal(len(t)), 400, 7000, q=2.0)
    env = (t / dur) ** 2.5
    return fade(norm((0.5 * tone + 0.8 * norm(noise)) * env), r=0.01)


def sfx_impact(dur=2.5):
    """Derin, sinematik vuruş (sub düşüşü + kısa gövde)."""
    t = t_axis(dur)
    f = 38 + 70 * np.exp(-t * 18)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2)
    body = lowpass(rng.standard_normal(len(t)), 900) * np.exp(-t * 22)
    x = norm(sub) + 0.6 * norm(body)
    return fade(norm(reverb(x, 1.8, 0.22)), a=0.001, r=0.3)


def sfx_tick(dur=0.09, freq=2600):
    """Tekrar sayacı: kısa, kuru 'tık'."""
    t = t_axis(dur)
    x = np.sin(2 * np.pi * freq * t) * np.exp(-t * 90)
    x += 0.5 * bandpass(rng.standard_normal(len(t)), 3000, 9000) * np.exp(-t * 160)
    return fade(norm(x), a=0.0005, r=0.01)


def sfx_blip(dur=0.35, freq=1320):
    """Veri/grafik bildirimi: yumuşak dijital 'bip' (iki ton)."""
    t = t_axis(dur)
    x = np.sin(2 * np.pi * freq * t) * np.exp(-t * 14)
    x += 0.5 * np.sin(2 * np.pi * freq * 1.5 * t) * np.exp(-t * 20) * (t > 0.06)
    return fade(norm(reverb(x, 0.6, 0.25)), a=0.002, r=0.05)


def sfx_logo(dur=4.0):
    """Logo kapanışı: alçak vuruş + parlayan akor (Re minör, açık)."""
    t = t_axis(dur)
    hit = sfx_impact(dur)[:len(t)] * 0.7
    chord = sum(a * np.sin(2 * np.pi * f * t) for f, a in
                ((146.83, 1.0), (220.0, 0.7), (293.66, 0.6), (440.0, 0.35), (587.33, 0.2)))
    shimmer = np.minimum(1, t / 0.08) * np.exp(-t * 1.1)
    x = 0.6 * norm(hit) + 0.5 * norm(chord * shimmer)
    return fade(norm(reverb(x, 2.5, 0.3)), a=0.002, r=0.8)


SFX = {
    "whoosh": sfx_whoosh,
    "riser": sfx_riser,
    "impact": sfx_impact,
    "tick": sfx_tick,
    "blip": sfx_blip,
    "logo": sfx_logo,
}


def write_wav(path: Path, x: np.ndarray):
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def build_library() -> dict[str, np.ndarray]:
    lib = {name: fn() for name, fn in SFX.items()}
    for name, x in lib.items():
        write_wav(SFX_DIR / f"formlabx_{name}.wav", x)
    return lib


# ---------- #02 zaman çizelgesi ----------
# (saniye, efekt, ses seviyesi dB). Whoosh'un zirvesi sahne sınırına denk gelir.
SCENE_CUTS = [9.63, 17.76, 39.23, 56.53, 65.4]  # Emin Efendi sesine göre


def cue_list_02():
    cues = [(0.0, "impact", -10)]
    cues += [(c - 0.6 * 1.2, "whoosh", -14) for c in SCENE_CUTS]
    cues += [(18.17, "blip", -18), (24.07, "blip", -18)]             # iki grubun rakamları
    cues += [(35.29 - 1.5, "riser", -16), (35.29, "impact", -11)]   # "Sonuç?"
    cues += [(35.85, "blip", -17)]                                    # çubuklar tamamlandı
    r0, r1 = 39.23 + 3.6, 39.23 + 16.0                                # tekrar sayacı 01→15
    cues += [(r0 + (r1 - r0) * k / 14, "tick", -22) for k in range(15)]
    cues += [(77.77 - 0.6 * 1.2, "whoosh", -14), (78.07, "logo", -9)]
    return cues


def render_sfx_track(lib, cues, duration):
    track = np.zeros(int(duration * SR) + SR * 5)
    for at, name, db in cues:
        x = lib[name] * 10 ** (db / 20)
        s = int(max(0, at) * SR)
        track[s:s + len(x)] += x[:len(track) - s]
    return track[:int(duration * SR)]


def find_music():
    for ext in ("mp3", "wav"):
        p = MUSIC_DIR / f"formlabx_imza.{ext}"
        if p.exists():
            return p
    return None


def mix(video: Path, voice: Path, duration: float, cues, out: Path, voice_end=None):
    """Seslendirme + efekt izi + imza müziği (konuşmada hafif kısılır) -> out."""
    vtrim = (f"atrim=end={voice_end},afade=t=out:st={voice_end - 0.05}:d=0.05,"
             if voice_end else "")
    lib = build_library()
    sfx_path = ROOT / "RENDER" / "drafts" / f"{out.stem}_sfx.wav"
    write_wav(sfx_path, render_sfx_track(lib, cues, duration))

    music = find_music()
    inputs = ["-i", str(video), "-i", str(voice), "-i", str(sfx_path)]
    if music:
        inputs += ["-stream_loop", "-1", "-i", str(music)]
        fc = (
            f"[1:a]{vtrim}aresample=44100,apad,asplit=2[v][vsc];"
            # Müzik: -16 dB taban, konuşma sırasında hafifçe (~3 dB) kısılır, sonda yavaşça söner
            f"[3:a]aresample=44100,volume=-16dB,afade=t=out:st={duration - 4}:d=4[m];"
            "[m][vsc]sidechaincompress=threshold=0.06:ratio=2.5:attack=40:release=600[md];"
            "[v][2:a][md]amix=inputs=3:normalize=0:duration=first,"
            "loudnorm=I=-14:TP=-1.5:LRA=11[a]"
        )
    else:
        fc = (f"[1:a]{vtrim}aresample=44100,apad[v];"
              "[v][2:a]amix=inputs=2:normalize=0:duration=first,"
              "loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", fc,
           "-map", "0:v", "-map", "[a]", "-t", str(duration), "-c:v", "copy",
           "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    print(f"Müzik: {music.relative_to(ROOT) if music else 'YOK (yalnızca ses + efekt)'}")
    print(f"Hazır: {out.relative_to(ROOT)}")
    return out


def compact(src: Path, dst: Path, vbitrate="520k"):
    """Paylaşım/indirme için ~7 MB'lık 1080p kopya (iki geçişli H.264)."""
    log = ROOT / "RENDER" / "drafts" / f".{dst.stem}_pass"
    base = ["ffmpeg", "-v", "error", "-y", "-i", str(src), "-c:v", "libx264", "-preset", "slow",
            "-b:v", vbitrate, "-passlogfile", str(log)]
    subprocess.run(base + ["-pass", "1", "-an", "-f", "null", "-"], check=True)
    subprocess.run(base + ["-pass", "2", "-c:a", "aac", "-b:a", "128k",
                           "-movflags", "+faststart", str(dst)], check=True)
    for f in log.parent.glob(log.name + "*"):
        f.unlink()
    print(f"Paylaşım kopyası: {dst.relative_to(ROOT)}")
    return dst


def standard_cues(cuts, end_logo, extra=()):
    """Açılış vuruşu + her sahne geçişinde whoosh + logo kapanışı + özel efektler."""
    cues = [(0.0, "impact", -10)]
    cues += [(c - 0.6 * 1.2, "whoosh", -14) for c in cuts]
    cues += [(end_logo - 0.6 * 1.2, "whoosh", -14), (end_logo + 0.3, "logo", -9)]
    return cues + list(extra)


def mix_02():
    from src.video_renderer.draft_02 import DURATION, OUT, VOICE

    # Eski seslendirmenin sonundaki "Form Lab Ekis. Bilimin ışığında geliş." kısmı
    # kesilir (76,7 sn'den itibaren). Yeni seslendirmelerde metin zaten "FORM LABX." ile biter.
    mix(OUT, VOICE, DURATION, cue_list_02(), OUT.with_name(OUT.stem + "_sesli.mp4"))


if __name__ == "__main__":
    mix_02()
