"""Ayarları ve gizli anahtarı yükler. Anahtar asla yazdırılmaz."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SETTINGS_FILE = Path(__file__).with_name("voice_settings.json")
VOICEOVER_DIR = PROJECT_ROOT / "ASSETS" / "voiceovers"
LEDGER_FILE = PROJECT_ROOT / "ANALYTICS" / "voiceover_usage.jsonl"
VALID_USERS = ("A", "B")


def _load_dotenv() -> None:
    try:
        from dotenv import load_dotenv
    except ImportError:  # python-dotenv yoksa yalnızca ortam değişkenleri kullanılır
        return
    load_dotenv(PROJECT_ROOT / ".env", override=False)


@dataclass
class Settings:
    model_id: str
    language_code: str
    voice_id: str
    voice_settings: dict
    output_format: str
    monthly_budget: int
    warn_pct: float
    stop_pct: float
    pronunciations: dict = field(default_factory=dict)
    api_key: str = field(default="", repr=False)  # repr=False: print'te görünmez
    user_label: str = "A"

    @property
    def has_api_key(self) -> bool:
        return bool(self.api_key.strip())

    @property
    def has_voice_id(self) -> bool:
        return bool(self.voice_id.strip())

    def masked_key(self) -> str:
        """Anahtarın yalnızca var olup olmadığını gösterir; içeriğini göstermez."""
        return "AYARLI (gizli)" if self.has_api_key else "EKSİK"


def load_settings(settings_file: Path = SETTINGS_FILE) -> Settings:
    _load_dotenv()
    data = json.loads(settings_file.read_text(encoding="utf-8"))
    budget = data.get("budget", {})
    user = os.environ.get("FORMLAB_USER", "A").strip().upper() or "A"
    return Settings(
        model_id=data["model_id"],
        language_code=data.get("language_code", "tr"),
        voice_id=os.environ.get("ELEVENLABS_VOICE_ID", data.get("voice_id", "")) or "",
        voice_settings=data["voice_settings"],
        output_format=data.get("output_format", "mp3_44100_128"),
        monthly_budget=int(budget.get("monthly_character_budget", 8000)),
        warn_pct=float(budget.get("warn_at_percent", 70)),
        stop_pct=float(budget.get("stop_at_percent", 90)),
        pronunciations=data.get("pronunciations", {}),
        api_key=os.environ.get("ELEVENLABS_API_KEY", ""),
        user_label=user,
    )
