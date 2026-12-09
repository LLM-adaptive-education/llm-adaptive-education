# Dokümanlar

Bu klasör projenin kararlarını, kurallarını, araştırmalarını ve deneme kayıtlarını tutar. Kod değişikliğinden önce ilgili doküman okunur; bir karar ya da kural değişecekse önce doküman güncellenir (bkz. [CLAUDE.md](../CLAUDE.md)).

## Önemli tarihler

| Tarih | Teslim |
| --- | --- |
| — | Ara rapor (midterm): teslim edildi |
| 21 Aralık 2026 | Final: final rapor, video, poster, git deposu, sunum |

İç kilometre taşları ve fazlar: [sistem_tasarimi.md](sistem_tasarimi.md), Roadmap.

## Hangi doküman ne için

| Doküman | İçerik | Tür |
| --- | --- | --- |
| [sistem_tasarimi.md](sistem_tasarimi.md) | **Tek doğruluk kaynağı.** Alınan kararlar, sistem akışı, modüller, mimari kararlar, veri şemaları, roadmap | Güncel; kararlar burada |
| [pedagoji_kurallari.md](pedagoji_kurallari.md) | Üretilen derslerin uyduğu kurallar (P1–P44); prompt'lar ve kod bu kimliklere atıf yapar | Güncel; kurallar burada |
| [deneme_bulgulari.md](deneme_bulgulari.md) | Gerçek LLM denemelerinde ve kod incelemelerinde görülen sorunlar; açık/çözüldü durumuyla | Güncel; kayıt defteri |
| [degerlendirme_metrikleri.md](degerlendirme_metrikleri.md) | Benzer projelerde kullanılan değerlendirme metrikleri (literatür) ve bizim için öncelik sırası | Araştırma; değerlendirme işinin dayanağı |
| [degerlendirme_plani.md](degerlendirme_plani.md) | Sistemin ve modellerin nasıl değerlendirileceği: katmanlar, model seçimi ve rolleri, deneyler, takvim | Plan; uygulandı (kapsam daraltmaları ve kararlar içinde) |
| [degerlendirme_sonuclari.md](degerlendirme_sonuclari.md) | Değerlendirmenin bütün sonuçları, yorumu ve sınırları; final raporu için tek kaynak (örnek çıktılar `eval/ornekler/`) | Sonuç; 9 Aralık |
| [hakem_rubrigi.md](hakem_rubrigi.md) | Hakem modelin ve elle etiketleyenlerin kullandığı ölçütler: sadakat (iki aşama), kontrol listeleri (segment, ders, senaryo), ikili karşılaştırma, ton tahmini, çözücü | Taslak, onay bekliyor; hakem prompt'ları buradan türetilir |
| [arayuz_tasarimi.md](arayuz_tasarimi.md) | Arayüzün görsel dili ve ekran davranışları; pedagojik araştırmaya dayalı "Sıcak çalışma masası" | Araştırma + karar (27 Ekim'de kabul edildi, uygulandı) |
| [tts_arastirmasi.md](tts_arastirmasi.md) | Türkçe TTS sağlayıcıları, forced alignment, avatar senkronu; EVREN `voxcpm2` kararı | Araştırma + karar; açık maddeleri hâlâ geçerli |
| [demo_incelemesi.md](demo_incelemesi.md) | Önceki demo projesinden ("özel ders ai") aktarılabilecek fikirler | Tarihsel (9 Ekim); kararları sistem_tasarimi.md'ye işlendi |

Doküman dışında:

- [../CLAUDE.md](../CLAUDE.md): komutlar, repo yapısı, çalışma kuralları ve **güncel durum** (bitenler ve sıradakiler). Durum yalnızca orada izlenir.
- [../eval/concept_maps/](../eval/concept_maps/README.md): kavram haritası değerlendirmesi (konular, referans haritalar ve [nasıl hazırlandıkları](../eval/concept_maps/reference_notes.md)).

## Yeni bilgi nereye yazılır

| Bilgi | Yeri |
| --- | --- |
| Alınan karar (ne yapılacak, neden) | `sistem_tasarimi.md`: Alınan kararlar ya da Mimari kararlar |
| Üretilen içeriğin uyması gereken kural | `pedagoji_kurallari.md`: yeni kimlikle (sıradaki P numarası) |
| Denemede görülen sorun | `deneme_bulgulari.md` |
| Neyin bittiği, sırada ne olduğu | `CLAUDE.md`: Durum |
| Bir konunun araştırması (seçenekler, kaynaklar, öneri) | Yeni dosya: `<konu>_arastirmasi.md` ya da konuyu anlatan bir ad; sonunda çıkan karar `sistem_tasarimi.md`'ye işlenir |

## Yazım kuralları

- Dosya adları Türkçe, küçük harf, Türkçe karakter ve boşluk yok, kelimeler alt çizgiyle (ör. `deneme_bulgulari.md`).
- Dokümanlar Türkçe yazılır. Teknik terimler gerektiğinde İngilizce parantez içinde verilir.
- Her doküman şu başlıkla başlar:

  ```markdown
  # Başlık

  Tarih: YYYY-AA-GG · Amaç: tek cümle   (karar kayıtlarında ek olarak: · Durum: …)
  ```

- Kararlar ve kurallar tarihleriyle yazılır (ör. "karar, 12 Kasım"); sonradan bakan biri neyin ne zaman değiştiğini görebilsin.
- Kaynak gösterilen araştırmalarda doğrulanmamış bilgi açıkça işaretlenir.
- Yeni doküman bu dosyadaki tabloya eklenir.
