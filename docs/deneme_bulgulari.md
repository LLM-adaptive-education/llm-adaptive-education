# Deneme Bulguları

Tarih: 2026-11-25 · Amaç: Gerçek LLM ile yapılan denemelerde ve kod incelemelerinde görülen sorunları tek yerde tutmak; neyin açık, neyin çözülmüş olduğunu izlemek

Bu dosya bir kayıt defteridir: kararlar burada alınmaz. Bir bulgu kural ya da tasarım değişikliği gerektiriyorsa önce [pedagoji_kurallari.md](pedagoji_kurallari.md) ya da [sistem_tasarimi.md](sistem_tasarimi.md) güncellenir, sonra buradaki durum "çözüldü" yapılır. Bulguları sistematik olarak ölçme yöntemleri: [degerlendirme_metrikleri.md](degerlendirme_metrikleri.md).

## Yeni bulgu eklerken

- Her deneme kendi başlığını alır: tarih, ne denendiği, model, `runs/` altındaki kimlikler (konu `topic_…`, ders `lesson_…`). `runs/` git'e girmez; kimlikler yalnızca denemeyi yapan makinede açılır.
- Her bulgu bir satır: ne görüldü, hangi kurala dokunuyor (ör. P43), mümkünse sayı.
- Durum: **açık**, **çözüldü** (tarih ve PR ile) ya da **kabul** (bilinçli olarak bırakıldı, nedeniyle).
- Çözülen bulgu silinmez, durumu değiştirilir.

## Özet: açık bulgular

| Konu | Bulgu | İlgili kural | İlk görüldüğü |
| --- | --- | --- | --- |
| Testler | En uzun şık sık doğru cevap (21 sorunun 11'i) | P5 | 26 Kasım |
| Testler | Bazı ana kavramlar ön ya da son testte ölçülmüyor; soru haritada olmayan kavrama bağlanıyor | P2 | 26 Kasım |
| Kavram haritası | "Genel bakış / giriş" ana kavramı üretiliyor; yalnızca prompt'ta yasak | P43 | 25 Kasım |
| Kavram haritası | Ana kavram başına alt kavram sınırı (5) aşılıyor; dar konularda alt kavramlar bağımsız değil | P43 | 25 Kasım |
| Kavram haritası | Konu hazırlığı öğrenci seviyesini bilmiyor; web kaynakları kapsamı taşırabiliyor (Türev → Jacobi matrisi) | — | 26 Kasım |
| Ön test çıkarımı | Yanlış cevaplanan tek ileri soru birden fazla alt kavramı 0 yapıyor; ana kavram puanı kısmi kanıttan hesaplanıyor | P44 | 25 Kasım |
| Segment içeriği | Seslendirme hedef kelime sayısının altında kalıyor | P28 | 25 Kasım |
| Mod B | Uzun bir sayfa kaynak setinde baskın oluyor (sayfa başına parça sınırı yok) | — | 25 Kasım |
| Mod B | JavaScript ile yüklenen siteler (Khan Academy, Scribd) ve sertifika zinciri eksik siteler kullanılamıyor | — | 25–26 Kasım |
| Maliyet kaydı | Arama aracı ücreti `llm_calls.jsonl`'a girmiyor (düşünme token'ları 26 Kasım'da eklendi) | — | 25 Kasım |
| Arayüz | E2E ders ekranı görüntüsünde tahta boş (ilk ses geç yükleniyor olabilir) | — | 25 Kasım |
| Süre | Konu hazırlığı 56–134 sn; çoğu Agent 1'in cevap süresi | — | 26 Kasım |
| TTS | EVREN `voxcpm2` sesi sabitleyemiyor; adımlar farklı sesle okunabiliyor ([tts_arastirmasi.md](tts_arastirmasi.md)) | — | 26 Ekim |

---

## 25 Kasım — Kod incelemesi: hiyerarşik kavram haritası ve çıkarım (PR #2)

Küçük bir sahte haritayla `infer_scores` denendi.

- **Açık (P44):** Bir ileri soru iki alt kavramı birlikte ölçüyor ve yanlış cevaplanıyorsa ikisi de 0 oluyor. Oysa yanlış cevap yalnızca "en az biri bilinmiyor" demek. Bu 0'lar ön koşul üzerinden başka ana kavramlara yayılıyor; dersler gereğinden uzayabilir.
- **Açık (P44):** Ana kavram puanı yalnızca puanı olan alt kavramların ortalaması. Tek bir alt kavram çıkarımla 0 bulunduysa ana kavram 0 görünüyor. Bu puan `inferred` listesinden de çıkarılıyor; sonuç ekranı onu doğrudan ölçülmüş gibi gösteriyor.

## 25 Kasım — Uçtan uca akış, gerçek Gemini (Mod A)

Model `gemini-2.5-flash`, TTS EVREN. E2E betiğinin 3 cümlelik fotosentez kaynağı. Konu `topic_8a6fba1f47`, ders `lesson_3a458a3942`.

- **Çözüldü (26 Kasım, PR #4):** Doğru şık hiçbir soruda ilk sırada değildi (14/14). Kod şıkları karıştırmıyordu. E2E'nin "2. şık = yanlış cevap" varsayımı gerçek LLM'de geçersizdi. Artık şıklar kodla karıştırılıyor (P5).
- **Açık (P43):** Agent 1 "Fotosenteze Giriş" ana kavramı üretti. Kaynak çok kısaydı (3 cümle).
- **Açık (P28):** 3 segmentin 2'sinde seslendirme hedefin %23–25 altında kaldı.
- **Açık (P42):** Bir segmentte LaTeX `visual` bölgesine konmuş; kod `body`'ye taşıdı.
- **Açık:** E2E'nin `07_ders_oynuyor` ekran görüntüsünde tahta boş. Aynı ders `?lesson=` ile açılınca içerik 1,5. saniyede görünüyor; ilk ses dosyası geç yükleniyor olabilir.
- **Çözüldü (26 Kasım):** Gemini düşünme token'ları kayda girmiyordu (`gemini_client.py` yalnızca `candidates_token_count` alıyordu); maliyet olduğundan düşük görünüyordu. Artık `output_tokens` düşünmeyi de içeriyor, ayrıca `thinking_tokens` yazılıyor.
- Süreler: konu hazırlığı 58 sn; ders hazırlığı ~90 sn (senaryo 27 sn + 3 segment paralel ~61 sn).

## 25 Kasım — Mod B, gerçek Gemini, tek konu (API)

Konu `topic_5639d7ca60` ("Fotosentez"). Yalnızca araştırma ve konu hazırlığı.

- Arama 9 sn (9 sayfa bulundu, 5'i kullanıldı); Agent 1 68 sn. Kaynakların hepsi eğitim sitesi (TÜBİTAK, Vikipedi, Küre Ansiklopedi, biyoakademi, biyolojici.net PDF); dış bilgi işareti yok.
- **Açık:** Khan Academy sayfaları JavaScript ile yüklendiği için 288 karakter çıktı ve atlandı.
- **Açık (P43):** Yine "Fotosenteze Genel Bakış" ana kavramı; iki ana kavramda 6 alt kavram (sınır 5).
- **Açık:** Parçaların 19/43'ü Vikipedi'den; uzun bir sayfa kaynak setinde baskın.
- **Açık:** PDF kaynağında başlık çıkmıyor, alan adı kullanılıyor.
- **Açık:** Arama aracının istek başına ücreti bilinmiyor; maliyet kaydında yok.

## 26 Kasım — Mod B, gerçek Gemini, tarayıcıdan üç konu

Konu `topic_751d59e5bb` (Kurtuluş Savaşı'nın hazırlık dönemi), `topic_dbf7924e58` (Türev), `topic_60957c69a8` (Engelmann deneyi). Yalnızca konu hazırlığına kadar; ders üretilmedi.

| Konu | Ekranda bekleme | Arama | Agent 1 | Bulunan / kullanılan | Harita |
| --- | --- | --- | --- | --- | --- |
| Kurtuluş Savaşı'nın hazırlık dönemi | 134 sn | 14 sn | 118 sn | 13 / 5 | 5 ana, 18 alt |
| Türev | 95 sn | 13 sn | 81 sn | 9 / 5 | 6 ana, 27 alt |
| Engelmann deneyi | 56 sn | 12 sn | 42 sn | 7 / 5 | 3 ana, 10 alt |

- **Açık:** Scribd sayfaları da JavaScript yüzünden atlanıyor. İki sayfa SSL sertifika zinciri hatası verdi (`CERTIFICATE_VERIFY_FAILED`); yedek sayfalar yetti.
- **Çözüldü (26 Kasım, PR #4):** Doğru şık 21 ön test sorusunun yalnızca 1'inde ilk sıradaydı.
- **Açık (P5):** En uzun şık 21 sorunun 11'inde doğru cevap. Şık karıştırma bunu çözmüyor; prompt tarafında.
- **Açık:** Kapsam taşması: "Türev"de çok değişkenli türev ve Jacobi matrisi ana kavram oldu (Vikipedi). Konu hazırlığı öğrenciden bağımsız tasarlandığı için seviye bilgisi Agent 1'e gitmiyor.
- **Açık (P43):** Dar konuda alt kavramlar bir anlatımın bölümleri ("Deneyin Amacı / Kurulumu / Gözlemleri"); "bağımsız bilinebilir" tanımına uymuyor. Ön koşul döngüsü uyarısı çıktı.
- **Açık (P2):** Türev'de bir test sorusu haritada olmayan bir kavram anahtarına bağlandı (atıldı); ön ve son testte birer ana kavram ölçülmüyor.
- Hata yolu (mock): kaynak bulunamayınca ekranda "web'de bu konu için kullanılabilir kaynak bulunamadı" çıkıyor; `00_research.json` başarısız aramada da yazılıyor.
