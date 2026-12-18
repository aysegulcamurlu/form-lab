# FORM LABX — İnsan gibi seslendirme için yazım kuralları

Amaç: Seslendirme (Emin Efendi, DsbR47WNEv8o9x37ib9X) robot gibi değil, konuyu bilen ve karşısındakine anlatan bir insan gibi okusun.

## 1. Kulak için yaz, göz için değil
- Kısa cümleler: 8–14 kelime. Uzun cümleyi ikiye böl.
- "Sen" diye hitap et: "Kasın ağrımıyorsa..." gibi.
- Yazı dili yerine konuşma dili: "gerçekleştirilmektedir" değil, "olur".
- Her videoda tek ana fikir.

## 2. Noktalama = nefes ve tonlama
| İşaret | Seslendirmedeki etkisi | Kullanım |
|---|---|---|
| Virgül `,` | Kısa nefes | Uzun cümlede doğal ara |
| Nokta `.` | Tam durak, ton düşer | Her fikrin sonunda |
| Soru işareti `?` | Ton yükselir | Kanca sorularında |
| Üç nokta `...` | Düşünme duraksaması | Videoda en fazla 1–2 kez |
| Duraklama etiketi `<break time="0.5s" />` | Kesin süreli sessizlik | Önemli bilgiden önce veya sonra; en fazla 1–2 kez |

> Duraklama etiketleri de karakter sayısına dahildir. Fazla kullanmak sesi kararsızlaştırabilir;
> ilk videolarda kısa bir testle doğrulanacak.

## 3. Sayılar, birimler, kısaltmalar yazıyla
- `1,6 g/kg` → "kilogram başına bir virgül altı gram"
- `%30` → "yüzde otuz"
- `3 dk` → "üç dakika"
- Kısaltmalar okunuşuyla: `DOMS` → "doms"; marka: `FORM LABX` → "Form Lab" (otomatik)
- Yabancı terimler ilk geçişte Türkçesiyle: "hipertrofi, yani kas büyümesi"

## 4. Yapı (35–45 saniye)
1. **Kanca (0–2 sn):** soru veya şaşırtıcı bir iddia
2. **Kısa cevap:** "Hayır." / "Kısmen."
3. **Bilim:** 2–3 kısa cümle; çalışmayı basitçe anlat
4. **Uygulama:** "Peki ne yapmalısın?" ve tek bir somut öneri
5. **Kapanış:** "FORM LABX." (okunuşu: "Form Lab"; slogan söylenmez)

## 5. Ses ayarları (deneme planı)
- Şu an: Stability 0.55 · Similarity 0.75 · Style 0 · Speed 1.0
- Daha doğal tonlama için denenecek: Stability 0.40–0.45 · Style 0.10–0.20 · Speed 0.95–1.0
- Metnin tamamı tek parça seslendirilir; cümle cümle üretilmez. Böylece ton akışı korunur.
- Her ayar denemesi ayrı onayla yapılır.
