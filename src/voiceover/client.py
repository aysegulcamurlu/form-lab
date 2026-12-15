"""ElevenLabs HTTP istemcisi. Otomatik tekrar deneme YOKTUR (kredi harcamamak için)."""
from __future__ import annotations

from dataclasses import dataclass

import requests

API_BASE = "https://api.elevenlabs.io"


class ElevenLabsError(RuntimeError):
    pass


@dataclass
class TTSResult:
    audio: bytes
    chars_api: int | None   # API'nin x-character-count başlığı (varsa)
    request_id: str | None


class ElevenLabsClient:
    def __init__(self, api_key: str, session: requests.Session | None = None,
                 timeout: float = 60.0):
        if not api_key:
            raise ElevenLabsError("ELEVENLABS_API_KEY eksik (.env dosyasına ekleyin).")
        self._api_key = api_key
        self._session = session or requests.Session()
        self._timeout = timeout

    def _headers(self) -> dict:
        return {"xi-api-key": self._api_key}

    def get_subscription(self) -> dict:
        """ÜCRETSİZ: Hesabın toplam karakter kullanımı/limiti (iki kullanıcı dahil)."""
        r = self._session.get(f"{API_BASE}/v1/user/subscription",
                              headers=self._headers(), timeout=self._timeout)
        if r.status_code != 200:
            raise ElevenLabsError(f"Abonelik bilgisi alınamadı (HTTP {r.status_code}).")
        return r.json()

    def text_to_speech(self, text: str, voice_id: str, model_id: str,
                       voice_settings: dict, language_code: str,
                       output_format: str) -> TTSResult:
        """ÜCRETLİ: Kredi harcar. Yalnızca kullanıcı onayından sonra çağrılır."""
        if not voice_id:
            raise ElevenLabsError("Voice ID eksik (voice_settings.json).")
        r = self._session.post(
            f"{API_BASE}/v1/text-to-speech/{voice_id}",
            params={"output_format": output_format},
            headers={**self._headers(), "Accept": "audio/mpeg"},
            json={
                "text": text,
                "model_id": model_id,
                "language_code": language_code,
                "voice_settings": voice_settings,
            },
            timeout=self._timeout,
        )
        if r.status_code != 200:
            # Hata gövdesinde anahtar bulunmaz; yine de kısaltarak gösteriyoruz.
            raise ElevenLabsError(f"Seslendirme başarısız (HTTP {r.status_code}): {r.text[:300]}")
        raw = r.headers.get("x-character-count")
        return TTSResult(
            audio=r.content,
            chars_api=int(raw) if raw and raw.isdigit() else None,
            request_id=r.headers.get("request-id"),
        )
