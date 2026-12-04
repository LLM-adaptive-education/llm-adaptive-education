# Pedagoji Kuralları

Tarih: 2026-10-15 · Güncelleme: şık sırası kodla karıştırılır, P5 (26 Kasım) · Durum: taslak

Bu dosya, üretilen derslerin uyması gereken öğretim kurallarının tek kaynağıdır. Prompt'lar (`backend/src/tutor/prompts/`) ve validator bu kurallara kimlikleriyle (ör. `P3`) referans verir. Bir kural değişirse önce bu dosya, sonra prompt'lar ve validator güncellenir.

**Zorlama** sütunu, kuralın nerede uygulandığını gösterir:
- **kod:** Validator ya da planlayıcı deterministik olarak denetler. İhlal edilirse çıktı **reddedilmez**; ihlal uyarı olarak `runs/llm_warnings/` altına kaydedilir ve LLM'e tekrar gidilmez (karar, 26 Ekim: test aşamasında API maliyeti). Kodun düzeltebildiği ihlalleri (uzun metin, bilinmeyen kaynak etiketi, eşleşmeyen segment) kod düzeltir.
- **prompt:** LLM'e talimat olarak verilir; değerlendirme setinde rubrikle ölçülür.

## Teşhis (ön test ve son test)

| Kimlik | Kural | Zorlama |
| --- | --- | --- |
| P1 | Ön test kısadır: yaklaşık 5 dakikada çözülebilir. Kavram başına soru sorulmaz; sorular haritada çıkarım yapılabilecek noktaları ölçer (birkaç alt kavramı birlikte gerektiren ileri sorular ve ön koşul durumundaki temel alt kavramlar). Süre hesaplanmaz ve denetlenmez. | prompt |
| P2 | Her soru bir ya da birkaç kavrama (genellikle alt kavramlara) bağlıdır. Her ana kavram ön testte en az bir soruyla, doğrudan ya da alt kavramları üzerinden ölçülür. | kod |
| P3 | Her sorunun tam bir doğru şıkkı vardır. Şıklar birbirini tekrar etmez. | kod |
| P4 | Yanlış şıklar rastgele ya da kolayca elenecek türden değildir; o kavramda yapılan yaygın hatalara dayanır. Şıklar etiketlenmez: öğrencinin hatası, yanlış cevapladığı soru olarak derse verilir (P13). | prompt |
| P5 | Sorular tahminle ya da sorunun kendisinden çıkarılabilecek ipuçlarıyla doğru cevaplanamaz. En uzun ya da en ayrıntılı şık sistematik olarak doğru şık olmaz. Doğru şıkkın yeri tahmin edilemez: şıkların sırasını kod karıştırır (26 Kasım; LLM doğru şıkkı neredeyse hiç ilk sıraya koymuyordu). | prompt (şık sırası: kod) |
| P6 | Son test ön testle aynı ana kavramları ölçer ama aynı soruları içermez (paralel form). | prompt (kavram kapsamı: kod) |
| P44 | **Çıkarım:** Doğrudan ölçülmeyen kavramın durumu harita üzerinden çıkarılır. Onu gerektiren bir kavram (ön koşulu olduğu kavram ya da ana kavramı) tamamen doğru cevaplandıysa biliniyor; gerektirdiği bir kavram (ön koşulu ya da alt kavramı) tamamen yanlış cevaplandıysa zayıf olabilir sayılır: puanı 0 değil 0,5'tir, yani `standard` anlatılır. Çıkarımla 0 verilmez; `detailed` yalnızca doğrudan yanlış cevaplanan kavrama verilir. Çakışmada "biliniyor" kazanır; kanıt yoksa ölçülmemiş kalır. Ana kavramın puanı alt kavramlarının ve varsa kendi doğrudan ölçümünün ortalamasıdır. **Değişti (karar, 4 Aralık):** eski kuralda çıkarımla "bilinmiyor" 0 idi; simülasyonda konuyu iyi bilen öğrencide bu 0'ların ~%80'i yanlış çıktı. Dört aday arasından önceden sabitlenen ölçütle B seçildi ([degerlendirme_plani.md](degerlendirme_plani.md), D4). | kod |

## Kavram haritası (Agent 1)

| Kimlik | Kural | Zorlama |
| --- | --- | --- |
| P43 | Harita iki düzeylidir: 3–8 ana kavram, her ana kavramın altında 2–5 alt kavram; konunun kendisi köktür, ayrıca "genel bakış" kavramı yazılmaz. Her ana kavram derste kendi segmenti olacak büyüklüktedir; alt kavram tek soruyla ölçülebilecek ve öğrencinin bilip bilmemesi kardeşlerinden bağımsız olabilecek büyüklüktedir. Ön koşullar döngü kurmamalıdır; kurarsa ilişkiler korunur, döngü yalnızca sıra hesaplanırken kırılır (listede önce gelen önce). Yan bağlantılar etiketlidir ve sıra belirlemez. | prompt (sayılar ve döngü: kod uyarısı; iki düzey: kod) |

## Konu bilgisi dosyası (Agent 1)

| Kimlik | Kural | Zorlama |
| --- | --- | --- |
| P8 | `konu_bilgisi.md` tek bir serbest konu anlatımıdır; kavram haritasındaki her kavram metinde adıyla anlatılır. Metin Markdown'dır: her ana kavram `## Ana kavram adı`, her alt kavram `### Alt kavram adı` başlığıyla başlar, paragraflar boş satırla ayrılır. | prompt (metnin boş ya da tek satır olmaması: kod) |
| P9 | Anlatım, dersin gerektirdiği her olguyu (tanım, kural, formül, sayısal bilgi), kaynaktaki örnekleri ve kavramlar arasındaki ilişkileri içerir. Ders hazırlayan agent'lar ham kaynağı görmeyeceği için gereken her bilgi bu dosyada olmalıdır. | prompt |

## Ders planı (planlayıcı, kod)

| Kimlik | Kural | Zorlama |
| --- | --- | --- |
| P10 | Bilinmeyen bir kavramın ön koşulu da bilinmiyorsa, önce ön koşulu anlatılır. Segment (ana kavram) sırası ve segment içindeki alt kavram sırası ön koşul sırasına uyar. | kod |
| P11 | Derinlik alt kavram düzeyinde, puanlama ve çıkarımın sonucuna (P44) göre seçilir: bilinen → `recap` ya da plana hiç girmez; kısmen bilinen ya da ölçülmemiş → `standard`; bilinmeyen → `detailed`. Segmentin derinliği alt kavramlarının en derinidir. | kod |
| P13 | Ön testte yanlış cevaplanan ya da boş bırakılan sorular (soru metni, öğrencinin seçtiği şık, doğru şık), sorunun ölçtüğü kavramların ana kavramının segmentine (`missed_questions`) yazılır. | kod |

## Ders senaryosu (Agent 2)

| Kimlik | Kural | Zorlama |
| --- | --- | --- |
| P12 | İlgi alanı temaları bütün ders görülerek segmentlere dağıtılır; tema yalnızca kavrama gerçekten uyuyorsa kullanılır. Aynı tema art arda iki segmentte kullanılmaz. Derste hatırlatma olmayan bir segment varsa ilgi alanı en az bir segmentte kullanılır. | prompt (art arda kontrolü: kod) |
| P15 | Senaryo kısıtlara uyar: planlayıcının verdiği kavramlar, aynı sıra ve aynı segment sayısı. Segment yalnızca planın o segment için verdiği alt kavramları anlatır. | kod (segmentler), prompt (alt kavramlar) |
| P16 | Bir segmentteki slaytların tahmini süreleri toplamı, segmentin hedef süresinin ±%20'si içindedir. | kod |
| P17 | `detailed` derinlikteki her segmentin senaryosunda en az bir `worked_example` slaytı bulunur. | kod |
| P18 | Senaryo içerik yazmaz: slayt tarifleri kısa maddelerdir (amaç, ana noktalar, örnek ve görsel fikri). Seslendirme metni Agent 3'ündür. | prompt |
| P19 | Profildeki öğrenme tercihi slayt türlerini etkiler (ör. "görsellerle" tercihinde daha fazla görsel fikri, "adım adım" tercihinde daha fazla çözümlü örnek). | prompt |

## Segment içeriği (Agent 3, slayt yazıcı)

| Kimlik | Kural | Zorlama |
| --- | --- | --- |
| P20 | Segment, senaryodaki kendi slayt tariflerine uyar: aynı slayt sayısı ve türleri, aynı ana noktalar. Konu anlatımının tamamını görse de yalnızca kendi kavramını anlatır; önceki segmentlerin konusunu yeniden anlatmaz, sonraki segmentin konusuna girmez. | prompt (slayt sayısı ve türleri: kod) |
| P21 | **Gereksiz tekrar yasağı:** Ekran yazısı, konuşulanı kelimesi kelimesine tekrar etmez. Ekranda kısa anahtar ifadeler, formüller ve maddeler; açıklama seslendirmede. Ekran yazısı nesne başına en fazla 200 karakterdir. | kod (uzunluk), prompt (tekrar) |
| P22 | **Çözümlü örnek:** `detailed` derinlikteki her segmentte en az bir adım adım çözülmüş örnek bulunur (`worked_example` sahnesi). | kod |
| P23 | **Önce sezgi, sonra tanım, sonra örnek.** Soyut tanımla başlanmaz; önce neden önemli olduğu ya da gündelik bir bağlam verilir. | prompt |
| P24 | **Sinyalleme:** Konuşmada önemli bir yere değinilirken ilgili nesne `highlight` ile vurgulanır. Sonuç ya da doğru cevap `correct`, hata `error` vurgusuyla gösterilir. | prompt |
| P25 | **Yanlış cevaplara dönüş:** `missed_questions` doluysa segment, öğrencinin bu sorularda neden yanılmış olabileceğini ve doğrusunu ele alır. Nasıl ele alınacağına (hangi slaytta, örnekle mi, uyarıyla mı) LLM karar verir. Soruyu aynen tekrar sormak ya da öğrenciyi suçlayan bir dil kullanmak gerekmez. Akılda kalması gereken uyarı `aside` bölgesine kısa not olarak yazılabilir. | prompt |
| P26 | **İlgi alanı örneği:** Senaryoda tema varsa ve kavramı gerçekten açıklıyorsa örnekte kullanılır ve `interest_theme_used` alanına yazılır. Tema kavrama zorla bağlanıyorsa kullanılmaz; alan boş bırakılır. Örnek, kavramdan dikkati uzaklaştıran bir ayrıntıya (seductive detail) dönüşmemelidir. | prompt |
| P27 | **Sohbet havası:** Öğrenciye rumuzuyla, profildeki tona (`tone`) uygun biçimde hitap edilir. Selamlama yalnızca ilk segmentte olur; sonraki segmentler ders sürüyormuş gibi başlar. Anlatım ikinci tekil şahısla ve kısa cümlelerle yapılır. | prompt |
| P28 | **Süre:** Seslendirmenin kelime sayısından hesaplanan süresi, segmentin hedef süresinin ±%20'si içindedir. | kod |
| P29 | **Görseller:** Bir görsel yalnızca anlatıma gerçekten katkı sağlıyorsa istenir. Segment başına en fazla bir görsel kullanılır. Görsel prompt'u kısa, betimleyici ve etiketsizdir; görselin içine yazı istenmez. | kod (sayı), prompt (gereklilik) |

## Doğruluk ve kaynak

| Kimlik | Kural | Zorlama |
| --- | --- | --- |
| P30 | Olgular (tanım, kural, formül, sayısal sonuç) kaynağa dayanır. Agent 1 her kavramın dayandığı kaynak parçalarını kavram haritasında işaretler; Agent 3 yalnızca `konu_bilgisi.md`'deki bilgiyi kullanır. Segmentin kaynak bilgisini (`source_refs`) kod, kavramdan kopyalar. | prompt (Agent 1'in etiketlerinin geçerli olması: kod) |
| P31 | `strict_sources` kapalıysa kaynakta olmayan bilgi kullanılabilir ama kavram haritasında `external: true` olarak işaretlenir. Açıksa dış bilgi kullanılmaz. | prompt (Agent 1'de: kod) |
| P32 | Anlatım dili, analoji ve örnekler serbesttir ama yanlış olamaz. Yeni kavram uydurulmaz. | prompt, değerlendirme seti |

## Seslendirme ve gösterim

| Kimlik | Kural | Zorlama |
| --- | --- | --- |
| P40 | Seslendirme metni (`say.spoken`) LaTeX, formül sembolü ya da özel işaret içermez. Formül ekrana `latex` nesnesi olarak yazılır, konuşmada sözle söylenir ("x kare", "a bölü b"). | kod |
| P41 | Sayılar ve kısaltmalar seslendirmede okunacağı biçimde yazılır ("6CO₂" → "altı karbondioksit"). | prompt |
| P42 | Koordinat üretilmez; nesneler `region` ile yerleşir. Görseller `visual`, adım adım çözüm `work`, kalıcı kısa notlar `aside` bölgesindedir. | kod (şema) |

## Değerlendirme

Prompt ile zorlanan kurallar değerlendirme setinde bir rubrikle ölçülür. Rubrik bu dosyadaki kimlikleri kullanır; örneğin "P20: segment kendi hedefi dışına çıktı mı? (0/1)". Değerlendirme seti henüz kurulmadı; hangi metriklerin kullanılacağı [degerlendirme_metrikleri.md](degerlendirme_metrikleri.md)'de. Denemelerde görülen kural ihlalleri kural kimlikleriyle [deneme_bulgulari.md](deneme_bulgulari.md)'ye yazılır.
