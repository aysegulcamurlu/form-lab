# FORM LABX — Bilimin ışığında geliş.
*THE SCIENCE OF PERFORMANCE*

Türkçe, yüz göstermeyen bilimsel fitness videoları (9:16) üretim projesi.

## Aşama 1 durumu
Kurulanlar: klasör yapısı, ElevenLabs seslendirme modülü, kredi tasarruf sistemi.
Video üretim hattı (altyazı, render) henüz geliştirilmedi.

## Kurulum
1. `.env.example` dosyasını `.env` adıyla kopyalayın.
2. `.env` içine `ELEVENLABS_API_KEY=...` ve `FORMLAB_USER=A` (veya B) yazın.
3. `src/voiceover/voice_settings.json` içindeki `voice_id` alanını doldurun.

## Komutlar (FORM-LAB klasöründen)
| Komut | Ne yapar | Ücret |
|---|---|---|
| `python3 -m src.voiceover status` | Ayarları ve aylık bütçeyi gösterir | Ücretsiz |
| `python3 -m src.voiceover estimate <metin.txt>` | Karakter sayısı + bütçe kontrolü | Ücretsiz |
| `python3 -m src.voiceover account` | ElevenLabs hesabının toplam kullanımı | Ücretsiz |
| `python3 -m src.voiceover generate <metin.txt> --user A` | Seslendirme üretir ("EVET" onayı ister) | **Ücretli** |
| `python3 -m unittest discover -s tests -t .` | Testler (API çağırmaz) | Ücretsiz |

## Kredi tasarruf kuralları
- Aylık FORM LABX hedefi: 25.000 karakter · %70'te (17.500) uyarı · %90'da (22.500) üretim durur.
  Bütçe `src/voiceover/voice_settings.json` dosyasından değiştirilebilir.
- Senaryoda "FORM LABX" yazılır; seslendirmede otomatik olarak "Form Lab Ekis" okunur
  (`voice_settings.json` > `pronunciations`).
- Aynı metin + aynı ses + aynı ayarlar ikinci kez üretilmez (SHA-256 hash).
- Her üretim `ANALYTICS/voiceover_usage.jsonl` dosyasına kaydedilir:
  yerel karakter sayımı ve API'nin bildirdiği sayı **ayrı** tutulur.
- Hata olursa otomatik tekrar denenmez.
- Bu bütçe, ElevenLabs hesabındaki gerçek krediden ayrıdır. Defter yalnızca bu
  araçla yapılan üretimleri görür; diğer kullanıcının ElevenLabs sitesinden
  yaptığı harcamaları göremez. Hesabın toplam kullanımı için `account` komutu.
