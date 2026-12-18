"""Seslendirme değişince kurguyu yeni sese uydurur (ücretsiz, API yok).

Yöntem: Metindeki her cümlenin başlangıcı, karakter oranıyla tahmin edilir ve sesteki
en yakın duraksamaya (sessizlik bitişine) yapıştırılır. Böylece eski ve yeni ses için
"karakter -> zaman" haritası çıkar; eski kurgudaki her zaman, aynı metin noktasına
denk gelen yeni zamana taşınır.
"""
import re
import subprocess
from functools import lru_cache
from pathlib import Path

import numpy as np

SR = 16000
HOP = 0.02  # 20 ms


def _clean(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()


@lru_cache(maxsize=None)
def _db(path: str):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR),
                          "-f", "s16le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    n = int(SR * HOP)
    fr = x[: len(x) // n * n].reshape(-1, n)
    return 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-6)


def char_time_map(audio: Path, script: str, method: str = "dp"):
    """(karakter_konumları, zamanlar) dizileri döndürür.

    method="seq": cümle cümle ilerler (duraksamalı, eski ses için doğrulandı).
    method="dp" : küresel eşleştirme (az duraksayan sesler için daha sağlam).
    """
    db = _db(str(audio))
    text = _clean(script)
    N = len(text)
    starts = [0] + [m.end() for m in re.finditer(r"(?<=[.?!:])\s+", text)]
    starts = [s for s in starts if s < N]
    loud = np.percentile(db, 90)
    thr = loud - 24                      # konuşma seviyesinin 24 dB altı = duraksama
    speech = np.where(db > thr)[0]
    t0, t1 = speech[0] * HOP, (speech[-1] + 1) * HOP
    sil = db < thr
    # sessizlik bölgeleri (en az 60 ms)
    runs, i = [], 0
    while i < len(sil):
        if sil[i]:
            j = i
            while j < len(sil) and sil[j]:
                j += 1
            if (j - i) * HOP >= 0.06:
                runs.append((i * HOP, j * HOP))
            i = j
        else:
            i += 1
    if method == "seq":
        rate = N / (t1 - t0)
        chars, times = [0], [t0]
        for c in starts[1:]:
            est1 = times[-1] + (c - chars[-1]) / rate
            cand = [(s_, e_) for s_, e_ in runs if abs(e_ - est1) <= 2.0 and e_ > times[-1] + 0.3]
            t = (min(cand, key=lambda r: abs(r[1] - est1) - 2.5 * min(r[1] - r[0], 0.6))[1]
                 if cand else est1)
            chars.append(c)
            times.append(t)
        chars.append(N)
        times.append(max(t1, times[-1] + 0.1))
        return np.array(chars, float), np.array(times, float)
    # Küresel eşleştirme (dinamik programlama): her cümle başı, metindeki konumuna göre
    # beklenen zamana en yakın ve tercihen uzun bir duraksamaya atanır; sıra korunur.
    est = [t0 + c / N * (t1 - t0) for c in starts]
    opts = []
    for i, e in enumerate(est):
        o = [(e, 2.0)]                                   # duraksama bulunamazsa tahmin
        if i == 0:
            o = [(t0, 0.0)]
        else:
            for s_, e_ in runs:
                if abs(e_ - e) <= 3.5:
                    o.append((e_, ((e_ - e) / 1.2) ** 2 - 2.0 * min(e_ - s_, 0.6)))
        opts.append(o)
    best = [[(c, None) for _, c in opts[0]]]
    for i in range(1, len(opts)):
        row = []
        for t, c in opts[i]:
            cands = [(best[i - 1][k][0] + c, k) for k, (tp, _) in enumerate(opts[i - 1])
                     if t > tp + 0.4 and best[i - 1][k][0] < 1e8]
            row.append(min(cands) if cands else (1e9, None))
        best.append(row)
    k = min(range(len(best[-1])), key=lambda k: best[-1][k][0])
    picked = []
    for i in range(len(opts) - 1, -1, -1):
        picked.append(opts[i][k][0])
        k = best[i][k][1]
    picked.reverse()
    chars, times = list(starts), picked
    chars.append(N)
    times.append(max(t1, times[-1] + 0.1))
    return np.array(chars, float), np.array(times, float)


def make_warp(old_audio: Path, new_audio: Path, script: str, old_script: str | None = None,
              old_times=None):
    """Eski kurgu zamanını yeni ses zamanına çeviren fonksiyon.
    old_times: eski ses için elle ölçülmüş cümle başlangıçları (varsa otomatik tahminin yerine)."""
    co, to = char_time_map(old_audio, old_script or script, "seq")
    if old_times is not None:
        assert len(old_times) == len(to) - 1, (len(old_times), len(to))
        to = np.array(list(old_times) + [to[-1]], float)
    cn, tn = char_time_map(new_audio, script, "dp")

    def warp(t: float) -> float:
        if t >= to[-1]:                  # konuşma bittikten sonrası: aynı farkla kay
            return tn[-1] + (t - to[-1])
        c = np.interp(t, to, co)
        return float(np.interp(c, cn, tn))

    return warp


def warp_scenes(scenes, warp, outro_len=4.0):
    """Sahne sınırlarını taşır; son sahne (kapanış) sabit uzunlukta kalır."""
    cuts = [round(warp(a), 2) for _, a, _ in scenes]
    cuts[0] = 0.0
    out = []
    for i, (name, _, _) in enumerate(scenes):
        a = cuts[i]
        b = cuts[i + 1] if i + 1 < len(scenes) else a + outro_len
        out.append((name, a, round(b, 2)))
    return out
