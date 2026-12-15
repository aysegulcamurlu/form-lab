"""FORM LABX seslendirme komut satırı.

Kullanım (proje klasöründen):
  python -m src.voiceover status
  python -m src.voiceover estimate CONTENT/scripts/ornek.txt
  python -m src.voiceover generate CONTENT/scripts/ornek.txt [--user A|B]
  python -m src.voiceover account      # ücretsiz: hesap kullanımını gösterir
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

from .client import ElevenLabsClient, ElevenLabsError
from .config import LEDGER_FILE, PROJECT_ROOT, VALID_USERS, VOICEOVER_DIR, load_settings
from .ledger import (Ledger, apply_pronunciations, content_hash, count_characters,
                     current_month, normalize_text)

CONFIRM_WORD = "EVET"


def _budget(settings, ledger):
    return ledger.status(settings.monthly_budget, settings.warn_pct, settings.stop_pct)


def _print_budget(st) -> None:
    print(f"Ay: {st.month}")
    print(f"FORM LABX hedef bütçesi: {st.budget} karakter "
          f"(uyarı {st.warn_limit}, durdurma {st.stop_limit})")
    print(f"Bu araçla kullanılan: {st.used_total} karakter (%{st.used_pct:.1f})")
    for u in VALID_USERS:
        print(f"  - Kullanıcı {u}: {st.used_by_user.get(u, 0)} karakter")
    print("Not: Bu rakamlar yalnızca bu araçla yapılan üretimlerdir. Ortak hesabın "
          "diğer kullanıcısının ElevenLabs sitesinden yaptığı harcamalar burada görünmez.")


def cmd_status(args) -> int:
    s = load_settings()
    print("== FORM LABX seslendirme durumu ==")
    print(f"Model: {s.model_id} | Dil: {s.language_code} | Çıktı: {s.output_format}")
    print(f"Ses ayarları: {s.voice_settings}")
    print(f"API anahtarı: {s.masked_key()}")
    print(f"Voice ID: {s.voice_id if s.has_voice_id else 'EKSİK'}")
    print(f"Kullanıcı etiketi: {s.user_label}")
    _print_budget(_budget(s, Ledger(LEDGER_FILE)))
    ready = s.has_api_key and s.has_voice_id
    print("Hazır mı: " + ("EVET" if ready else "HAYIR — eksik ayarları tamamlayın"))
    return 0


def _read_text(path_str: str) -> str:
    p = Path(path_str)
    if not p.is_absolute():
        p = (Path.cwd() / p)
    return p.read_text(encoding="utf-8")


def cmd_estimate(args) -> int:
    s = load_settings()
    text = apply_pronunciations(normalize_text(_read_text(args.file)), s.pronunciations)
    n = count_characters(text)
    print(f"Seslendirilecek metin: {text}")
    st = _budget(s, Ledger(LEDGER_FILE))
    level, msg = st.check(n)
    print(f"Metin karakter sayısı: {n}")
    print(msg)
    return 0 if level != "stop" else 2


def cmd_generate(args, input_fn=input, client_factory=ElevenLabsClient) -> int:
    s = load_settings()
    user = (args.user or s.user_label).upper()
    if user not in VALID_USERS:
        print(f"Geçersiz kullanıcı etiketi: {user} (A veya B olmalı)")
        return 1
    missing = []
    if not s.has_api_key:
        missing.append("ELEVENLABS_API_KEY (.env)")
    if not s.has_voice_id:
        missing.append("voice_id (src/voiceover/voice_settings.json)")
    if missing:
        print("Üretim yapılamaz, eksik ayar: " + ", ".join(missing))
        return 1

    text = apply_pronunciations(normalize_text(_read_text(args.file)), s.pronunciations)
    if not text:
        print("Metin boş.")
        return 1
    n = count_characters(text)
    h = content_hash(text, s.voice_id, s.model_id, s.voice_settings,
                     s.language_code, s.output_format)
    out_path = VOICEOVER_DIR / f"{h[:16]}.mp3"
    ledger = Ledger(LEDGER_FILE)

    prev = ledger.find_success_by_hash(h)
    if prev and out_path.exists():
        print(f"Bu metin aynı ayarlarla zaten üretilmiş: {out_path.relative_to(PROJECT_ROOT)}")
        print("Kredi harcanmadı.")
        return 0

    st = _budget(s, ledger)
    level, msg = st.check(n)
    print(f"Karakter sayısı: {n}")
    print(msg)
    if level == "stop":
        return 2

    answer = input_fn(f"Kullanıcı {user} için {n} karakterlik ÜCRETLİ seslendirme "
                      f"üretilsin mi? Onay için '{CONFIRM_WORD}' yazın: ")
    if answer.strip().upper() != CONFIRM_WORD:
        print("İptal edildi. Kredi harcanmadı.")
        return 0

    entry = {
        "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "month": current_month(),
        "user": user,
        "hash": h,
        "source_file": args.file,
        "chars_local": n,
        "chars_api": None,
        "request_id": None,
        "model_id": s.model_id,
        "voice_id": s.voice_id,
        "output": None,
        "status": "pending",
    }
    try:
        result = client_factory(s.api_key).text_to_speech(
            text, s.voice_id, s.model_id, s.voice_settings,
            s.language_code, s.output_format)
    except (ElevenLabsError, Exception) as exc:  # tek deneme, tekrar yok
        entry["status"] = "failed"
        entry["error"] = str(exc)[:300]
        ledger.append(entry)
        print(f"Hata: {exc}\nOtomatik tekrar denenmedi.")
        return 1

    VOICEOVER_DIR.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(result.audio)
    entry.update(status="success", chars_api=result.chars_api,
                 request_id=result.request_id,
                 output=str(out_path.relative_to(PROJECT_ROOT)))
    ledger.append(entry)
    print(f"Kaydedildi: {entry['output']}")
    print(f"Yerel sayım: {n} karakter | API'nin bildirdiği: "
          f"{result.chars_api if result.chars_api is not None else 'bilgi yok'}")
    return 0


def cmd_account(args) -> int:
    s = load_settings()
    if not s.has_api_key:
        print("API anahtarı EKSİK; hesap bilgisi alınamaz.")
        return 1
    try:
        sub = ElevenLabsClient(s.api_key).get_subscription()
    except Exception as exc:
        print(f"Bağlantı kurulamadı: {exc}")
        return 1
    used, limit = sub.get("character_count"), sub.get("character_limit")
    print(f"ElevenLabs hesabı (iki kullanıcının TOPLAMI): {used}/{limit} kredi kullanıldı")
    print(f"Plan: {sub.get('tier')}")
    print("Bu, FORM LABX'in 8.000 karakterlik hedef bütçesinden ayrıdır.")
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="python -m src.voiceover")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    e = sub.add_parser("estimate"); e.add_argument("file")
    g = sub.add_parser("generate"); g.add_argument("file"); g.add_argument("--user")
    sub.add_parser("account")
    args = p.parse_args(argv)
    return {"status": cmd_status, "estimate": cmd_estimate,
            "generate": cmd_generate, "account": cmd_account}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
