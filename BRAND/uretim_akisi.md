# FORM LABX — Üretim akışı

Her video aynı 8 adımdan geçer. ✋ işaretli adımlarda sizin onayınız olmadan ilerlenmez.

| # | Adım | Kim | Çıktı / Klasör |
|---|---|---|---|
| 1 | Konu takvimden seçilir | Claude | `CONTENT/ideas` |
| 2 | Kaynak okunur ve özetlenir, iddialar doğrulanır | Claude | `RESEARCH/sources`, `RESEARCH/fact-checks` |
| 3 | Senaryo yazılır (seslendirme kurallarına göre) | Claude | `CONTENT/scripts` |
| 4 | ✋ Senaryo onayı | Siz | `CONTENT/approved` |
| 5 | ✋ Seslendirme: karakter ve bütçe gösterilir, "EVET" ile üretilir | Claude + siz | `ASSETS/voiceovers` |
| 6 | Video hazırlanır: görsel, yazılar, ses, altyazı | Claude | `RENDER/drafts` |
| 7 | ✋ Video onayı; gerekirse düzeltme | Siz | `RENDER/final` |
| 8 | Platform metinleri hazırlanır, videoyu siz yayınlarsınız | Claude, siz | `CONTENT/published` |

Yayından 48 saat ve 7 gün sonra izlenme, izlenme süresi, kaydetme ve paylaşım sayıları
`ANALYTICS` klasörüne girilir. Bu verilere göre konular, kancalar ve paylaşım saatleri güncellenir.

## Haftalık ritim (öneri)
- **Hafta başında:** Haftanın 3 senaryosu topluca hazırlanır ve tek seferde onaya sunulur.
- **Onaydan sonra:** 3 seslendirme ve 3 video üretilir.
- **Yayın günleri:** Pazartesi, Çarşamba, Cuma; 19:00–21:00 arası.
- **Hafta sonu:** Kısa analitik değerlendirmesi.

## Kurallar
- Otomatik yayın yoktur.
- Kaynağı doğrulanmamış iddia yayınlanmaz.
- Ücretli her işlem (seslendirme vb.) ayrı onay ister.
