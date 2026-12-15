"""Kredi tasarruf sistemi: karakter sayımı, aylık bütçe, hash ile tekrar önleme.

ÖNEMLİ: Buradaki bütçe, FORM LABX için kendi koyduğumuz 8.000 karakterlik
HEDEFTİR. ElevenLabs hesabındaki gerçek kalan kredi DEĞİLDİR. Defter yalnızca
bu araçla yapılan üretimleri görür; ortak hesabın diğer kullanıcısının
ElevenLabs sitesinden veya başka araçlardan yaptığı harcamaları göremez.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


def normalize_text(text: str) -> str:
    # Satır sonlarını birleştir, baş/son boşlukları kırp. İç boşluklara dokunma
    # (seslendirmede duraklamaları etkileyebilir).
    return text.replace("\r\n", "\n").replace("\r", "\n").strip()


def apply_pronunciations(text: str, rules: dict) -> str:
    """Ekranda yazılan ifadeyi seslendirmede okunacak hâline çevirir.
    Örn. "FORM LABX" -> "Form Lab Ekis". Büyük/küçük harf duyarsız."""
    for written, spoken in (rules or {}).items():
        text = re.sub(re.escape(written), spoken, text, flags=re.IGNORECASE)
    return text


def count_characters(text: str) -> int:
    """ElevenLabs boşluklar ve noktalama dahil karakter sayar."""
    return len(normalize_text(text))


def content_hash(text: str, voice_id: str, model_id: str, voice_settings: dict,
                 language_code: str, output_format: str) -> str:
    """Aynı metin + aynı ses + aynı ayarlar => aynı hash => tekrar üretilmez."""
    payload = json.dumps(
        {
            "text": normalize_text(text),
            "voice_id": voice_id,
            "model_id": model_id,
            "voice_settings": voice_settings,
            "language_code": language_code,
            "output_format": output_format,
        },
        sort_keys=True,
        ensure_ascii=False,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def current_month() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m")


@dataclass
class BudgetStatus:
    month: str
    budget: int
    used_total: int
    used_by_user: dict
    warn_limit: int
    stop_limit: int

    @property
    def used_pct(self) -> float:
        return 100.0 * self.used_total / self.budget if self.budget else 0.0

    def check(self, new_chars: int) -> tuple[str, str]:
        """('ok' | 'warn' | 'stop', açıklama) döndürür."""
        after = self.used_total + new_chars
        if self.used_total >= self.stop_limit or after > self.stop_limit:
            return "stop", (
                f"DURDURULDU: Bu üretimle aylık kullanım {after}/{self.budget} "
                f"karakter olur ve %{100 * self.stop_limit // self.budget} sınırını "
                f"({self.stop_limit}) aşar."
            )
        if after >= self.warn_limit:
            return "warn", (
                f"UYARI: Bu üretimden sonra aylık kullanım {after}/{self.budget} "
                f"karakter (%{100 * after / self.budget:.1f}). %70 eşiği aşıldı."
            )
        return "ok", f"Bu üretimden sonra aylık kullanım {after}/{self.budget} karakter."


class Ledger:
    """JSON Lines biçiminde kullanım defteri (ANALYTICS/voiceover_usage.jsonl)."""

    def __init__(self, path: Path):
        self.path = path

    def entries(self) -> list[dict]:
        if not self.path.exists():
            return []
        out = []
        for line in self.path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line:
                out.append(json.loads(line))
        return out

    def append(self, entry: dict) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")

    def find_success_by_hash(self, h: str) -> dict | None:
        for e in self.entries():
            if e.get("hash") == h and e.get("status") == "success":
                return e
        return None

    def status(self, budget: int, warn_pct: float, stop_pct: float,
               month: str | None = None) -> BudgetStatus:
        month = month or current_month()
        by_user = {"A": 0, "B": 0}
        total = 0
        for e in self.entries():
            if e.get("month") != month or e.get("status") != "success":
                continue
            # API'nin bildirdiği gerçek sayı varsa onu, yoksa yerel sayımı kullan
            chars = e.get("chars_api") or e.get("chars_local") or 0
            total += chars
            by_user[e.get("user", "?")] = by_user.get(e.get("user", "?"), 0) + chars
        return BudgetStatus(
            month=month,
            budget=budget,
            used_total=total,
            used_by_user=by_user,
            warn_limit=int(budget * warn_pct / 100),
            stop_limit=int(budget * stop_pct / 100),
        )
