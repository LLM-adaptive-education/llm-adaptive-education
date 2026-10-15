# Pedagoji Kuralları

Tarih: 2026-10-15 · Güncelleme: üç agent'lı yapı · Durum: taslak

Bu dosya, üretilen derslerin uyması gereken öğretim kurallarının tek kaynağıdır. Prompt'lar (`backend/src/tutor/prompts/`) ve validator bu kurallara kimlikleriyle (ör. `P3`) referans verir. Bir kural değişirse önce bu dosya, sonra prompt'lar ve validator güncellenir.

**Zorlama** sütunu, kuralın nerede uygulandığını gösterir:
- **kod:** Validator ya da planlayıcı deterministik olarak uygular; ihlal edilirse çıktı reddedilir.
- **prompt:** LLM'e talimat olarak verilir; değerlendirme setinde rubrikle ölçülür.

## Teşhis (ön test ve son test)

| Kimlik | Kural | Zorlama |
| --- | --- | --- |
| P1 | Ön test en fazla 5 dakikada çözülebilir. Soru başına tahmini süre verilir, toplamı kodla kontrol edilir. | kod |
| P2 | Her soru bir ya da birkaç kavrama bağlıdır. Kavram haritasındaki her kavram ön testte en az bir soruyla ölçülür. | kod |
| P3 | Her sorunun tam bir doğru şıkkı vardır. Şıklar birbirini tekrar etmez. | kod |
| P4 | Yanlış şıklar rastgele değil, o kavramdaki gerçek yanılgıları temsil eder ve kısa bir yanılgı etiketi taşır (`misconception`). Etiket, `konu_bilgisi.md`'de o kavramın "sık yanılgılar" listesindeki etiketlerden biridir. | prompt (etiketin listede olması: kod) |
| P5 | Sorular tahminle ya da sorunun kendisinden çıkarılabilecek ipuçlarıyla doğru cevaplanamaz. En uzun ya da en ayrıntılı şık sistematik olarak doğru şık olmaz. | prompt |
| P6 | Son test ön testle aynı kavramları ölçer ama aynı soruları içermez (paralel form). | prompt (kavram kapsamı: kod) |
| P7 | Sorular kaynakla tutarlıdır; doğru şık kaynağa dayanır. | ucuz modelle kontrol |

## Konu bilgisi dosyası (Agent 1)

| Kimlik | Kural | Zorlama |
| --- | --- | --- |
| P8 | `konu_bilgisi.md` kavram kavram bölümlenir; kavram haritasındaki her kavramın, kimliğiyle başlayan bir bölümü vardır (`## c_klorofil — Klorofil`). | kod (md'yi kod yazar) |
| P9 | Her kavram bölümü şunları içerir: tanım, açıklama, önemli noktalar, kaynaktaki örnekler, sık yanılgılar, kaynak etiketleri. Ders hazırlayan agent'lar ham kaynağı görmeyeceği için gereken her bilgi bu dosyada olmalıdır. | prompt (açıklama, önemli noktalar ve sık yanılgıların dolu olması: kod) |

## Ders planı (planlayıcı, kod)

| Kimlik | Kural | Zorlama |
| --- | --- | --- |
| P10 | Bilinmeyen bir kavramın ön koşulu da bilinmiyorsa, önce ön koşulu anlatılır. Segment sırası ön koşul sırasına uyar. | kod |
| P11 | Derinlik ön test sonucuna göre seçilir: bilinen kavram → `recap` ya da plana hiç girmez; kısmen bilinen → `standard`; bilinmeyen → `detailed`. | kod |
| P13 | Ön testte görülen yanılgılar, ilgili segmentin `target_misconceptions` alanına yazılır. | kod |

## Ders senaryosu (Agent 2)

| Kimlik | Kural | Zorlama |
| --- | --- | --- |
| P12 | İlgi alanı temaları bütün ders görülerek segmentlere dağıtılır; tema yalnızca kavrama gerçekten uyuyorsa kullanılır. Aynı tema art arda iki segmentte kullanılmaz. | prompt (art arda kontrolü: kod) |
| P15 | Senaryo kısıtlara uyar: planlayıcının verdiği kavramlar, aynı sıra ve aynı segment sayısı. | kod |
| P16 | Bir segmentteki slaytların tahmini süreleri toplamı, segmentin hedef süresinin ±%20'si içindedir. | kod |
| P17 | `detailed` derinlikteki her segmentin senaryosunda en az bir `worked_example` slaytı bulunur. | kod |
| P18 | Senaryo içerik yazmaz: slayt tarifleri kısa maddelerdir (amaç, ana noktalar, örnek ve görsel fikri). Seslendirme metni Agent 3'ündür. | prompt |
| P19 | Profildeki öğrenme tercihi slayt türlerini etkiler (ör. "görsellerle" tercihinde daha fazla görsel fikri, "adım adım" tercihinde daha fazla çözümlü örnek). | prompt |

## Segment içeriği (Agent 3, slayt yazıcı)

| Kimlik | Kural | Zorlama |
| --- | --- | --- |
| P20 | Segment, senaryodaki kendi slayt tariflerine uyar: aynı slayt sayısı ve türleri, aynı ana noktalar. Önceki segmentlerin konusunu yeniden anlatmaz, sonraki segmentin konusuna girmez. | prompt (slayt sayısı ve türleri: kod) |
| P21 | **Gereksiz tekrar yasağı:** Ekran yazısı, konuşulanı kelimesi kelimesine tekrar etmez. Ekranda kısa anahtar ifadeler, formüller ve maddeler; açıklama seslendirmede. Ekran yazısı nesne başına en fazla 200 karakterdir. | kod (uzunluk), prompt (tekrar) |
| P22 | **Çözümlü örnek:** `detailed` derinlikteki her segmentte en az bir adım adım çözülmüş örnek bulunur (`worked_example` sahnesi). | kod |
| P23 | **Önce sezgi, sonra tanım, sonra örnek.** Soyut tanımla başlanmaz; önce neden önemli olduğu ya da gündelik bir bağlam verilir. | prompt |
| P24 | **Sinyalleme:** Konuşmada önemli bir yere değinilirken ilgili nesne `highlight` ile vurgulanır. Sonuç ya da doğru cevap `correct`, yanılgı ya da sık hata `error` vurgusuyla gösterilir. | prompt |
| P25 | **Yanılgı hedefleme:** `target_misconceptions` doluysa segment bu yanılgıyı açıkça adlandırır, neden cazip göründüğünü söyler ve doğrusunu gösterir. Akılda kalması gereken uyarı `aside` bölgesine kısa not olarak yazılır. | prompt |
| P26 | **İlgi alanı örneği:** Senaryoda tema varsa ve kavramı gerçekten açıklıyorsa örnekte kullanılır ve `interest_theme_used` alanına yazılır. Tema kavrama zorla bağlanıyorsa kullanılmaz; alan boş bırakılır. Örnek, kavramdan dikkati uzaklaştıran bir ayrıntıya (seductive detail) dönüşmemelidir. | prompt |
| P27 | **Sohbet havası:** Öğrenciye rumuzuyla, profildeki tona (`tone`) uygun biçimde hitap edilir. Anlatım ikinci tekil şahısla ve kısa cümlelerle yapılır. | prompt |
| P28 | **Süre:** Seslendirmenin kelime sayısından hesaplanan süresi, segmentin hedef süresinin ±%20'si içindedir. | kod |
| P29 | **Görseller:** Bir görsel yalnızca anlatıma gerçekten katkı sağlıyorsa istenir. Segment başına en fazla bir görsel kullanılır. Görsel prompt'u kısa, betimleyici ve etiketsizdir; görselin içine yazı istenmez. | kod (sayı), prompt (gereklilik) |

## Doğruluk ve kaynak

| Kimlik | Kural | Zorlama |
| --- | --- | --- |
| P30 | Olgular (tanım, kural, formül, sayısal sonuç) kaynağa dayanır. Agent 1 bunları `konu_bilgisi.md`'de kaynak etiketiyle yazar; Agent 3 yalnızca md'deki bilgiyi kullanır ve dayandığı kaynakları `source_refs` ile işaretler. | prompt (alanın varlığı: kod) |
| P31 | `strict_sources` kapalıysa kaynakta olmayan bilgi kullanılabilir ama `external: true` olarak işaretlenir. Açıksa dış bilgi kullanılmaz. | prompt |
| P32 | Anlatım dili, analoji ve örnekler serbesttir ama yanlış olamaz. Yeni kavram uydurulmaz. | prompt, değerlendirme seti |

## Seslendirme ve gösterim

| Kimlik | Kural | Zorlama |
| --- | --- | --- |
| P40 | Seslendirme metni (`say.spoken`) LaTeX, formül sembolü ya da özel işaret içermez. Formül ekrana `latex` nesnesi olarak yazılır, konuşmada sözle söylenir ("x kare", "a bölü b"). | kod |
| P41 | Sayılar ve kısaltmalar seslendirmede okunacağı biçimde yazılır ("6CO₂" → "altı karbondioksit"). | prompt |
| P42 | Koordinat üretilmez; nesneler `region` ile yerleşir. Görseller `visual`, adım adım çözüm `work`, kalıcı kısa notlar `aside` bölgesindedir. | kod (şema) |

## Değerlendirme

Prompt ile zorlanan kurallar değerlendirme setinde (Faz 2) bir rubrikle ölçülür. Rubrik bu dosyadaki kimlikleri kullanır; örneğin "P20: segment kendi hedefi dışına çıktı mı? (0/1)".
