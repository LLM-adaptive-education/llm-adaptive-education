# Referans haritalar: nasıl hazırlandı

Tarih: 12 Kasım 2026 · Hazırlayan: Claude (Opus 5.5), Berat'ın isteğiyle · Dosyalar: `topics/<konu>/reference.json`

## Yöntem ve sınırları

- Referans haritalar kaynak metinlerden hazırlandı; Gemini 2.5 Flash, GPT-5 mini ve Claude Sonnet'in ürettiği haritalar **aday havuzu** olarak okundu. Bir kavramın girip girmediğine, kaç modelin onu yazdığına değil kaynağa bakılarak karar verildi.
- **Kör değildir:** Model çıktıları görülerek hazırlandığı için referans, modellerin ortak yazdığı kavramlara doğru kayabilir. Ayrıca hazırlayan, değerlendirilen modellerden biriyle (Sonnet) aynı aileden bir modeldir. Puanları bu iki çekinceyle okuyun. Ekipten biri haritaları gözden geçirip düzeltirse bu çekinceler azalır.
- Yapı kuralları sistemin kendi kurallarıdır (P43): 3–8 ana kavram, her birinde 2–5 alt kavram, ön koşullar ve etiketli yan bağlantılar.
- **Sonnet çalıştırmaları kaldırıldı (12 Kasım):** Claude modeli olarak yerine Claude Haiku çalıştırıldı. Aşağıdaki notlarda geçen Sonnet çıktıları referans hazırlanırken görülmüştü; Haiku çıktıları ise referanstan sonra üretildi ve referansı etkilemedi.

## İlkeler

1. **Ana kavram** = kaynağın ayrı başlıkla işlediği ve derste kendi segmentini dolduracak öğrenme birimi. Tarihçe, "giriş", "günlük hayatta uygulamalar" kavram yapılmaz; içlerindeki örnekler ilgili kavramın tanımına girer.
2. **Alt kavram** = tek soruyla ölçülebilen ve kardeşlerinden bağımsız bilinebilen parça. Aynı bilgi iki alt kavrama bölünmez (tanım ile formül tek alt kavramdır).
3. **Ön koşul** yalnızca "A bilinmeden B anlaşılamaz" ise yazılır; kronoloji tek başına ön koşul değildir.
4. **"Karıştırılır" bağlantıları** önce kaynağın kendi uyardığı karışıklıklardan alınır.

## Newton'ın hareket yasaları (6 ana, 20 alt)

- **Alınmadı:** "Tarihsel süreç / giriş" (Gemini, GPT-5 mini) ve "Günlük hayat ve teknoloji" (önceki Gemini çalıştırması): ilke 1. Hava yastığı, balon, dron örnekleri ilgili yasaların tanımına girdi.
- **Birleştirildi:** "Kuvvet-ivme ilişkisi", "F=m·a formülü", "Birimler", "Kütle tanımı" (Gemini) tek alt kavram: *F_net = m·a bağıntısı ve birimler* (ilke 2).
- **Eklendi:** *Net kuvvet* (bileşke). Kaynak kavramı her yasada kullanıyor ve ilk örnek (37°'lik kuvvet) bileşke bulmayı gerektiriyor; hiçbir model ayrı yazmadı.
- **Ayrıldı:** *İvme ile hızın yönü* (kaynaktaki NOT kutusu; Gemini ve Sonnet ayırdı) ve *Etki ve tepkinin farklı cisimlere etki etmesi* (kaynağın tenis sorusunun III. yargısı; Sonnet ayırdı).
- **Yerleşim:** *Üst üste cisimler* sürtünmenin altında: kaynakta sürtünme bölümünün devamıdır ve hareketi sağlayan kuvvet sürtünmedir (Sonnet "ivmeli ortamlar" altına koymuştu). İvmeli araç ve asansör ayrı ana kavram (kaynakta iki ayrı başlık, ortak düşünce: ortamın ivmesi).

## Fotosentez (5 ana, 17 alt)

- **Engelmann deneyi** pigmentlerin altında alt kavram (*dalga boyu ve fotosentez hızı*). Kaynak ayrı sayfada işliyor ama tek bir bulguyu (hangi ışıkta fotosentez hızlı) anlatıyor; iki alt kavrama bölmek (düzenek / sonuç, Sonnet) ilke 2'ye aykırı. GPT-5 mini deneyi hiç almamıştı.
- **Ayrıldı:** *Yaprakların yeşil görünmesi* klorofilin soğurduğu ışıktan ayrı alt kavram: klasik yanılgı ("yeşil ışık soğurulur") ayrı ölçülebilsin diye; aralarına "karıştırılır" bağlantısı kondu.
- **Alınmadı / birleştirildi:** Gemini'nin 31 alt kavramından "Heterotrof canlılar" (ototrof–heterotrof alt kavramına girdi), "Kloroplastın konumu", "Çift zarlı yapı" ve "Stroma" (birleşti), "Atmosferin ışığa etkisi" (spektrum ve görünür ışık alt kavramına girdi).
- **Kloroplast** tek ana kavram (GPT-5 mini kloroplast ve tilakoiti iki ana kavrama ayırmıştı; kaynakta tek başlık).

## Kurtuluş Savaşı: hazırlık dönemi (7 ana, 22 alt)

- İskelet kaynağın kronolojisini izliyor; üç modelin iskeleti de buna yakındı.
- **İstanbul'un iki olayı ayrıldı:** donanmaların gelişi (13 Kasım 1918) Mondros altında, resmî işgal (16 Mart 1920) Misak-ı Millî'den sonra; kaynak bu ikisini "karıştırılmamalı" diye ayırıyor.
- **"Karıştırılır" bağlantılarının beşi kaynağın 17. bölümünden** (Havza–Amasya, Erzurum–Sivas, Temsil Heyeti–TBMM, donanma–resmî işgal, Misak-ı Millî–Sevr); altıncısı 2. bölümden (egemenlik–bağımsızlık).
- **Alınmadı:** "Sevr ile Lozan farkı" (GPT-5 mini): Lozan dönemin konusu değil, Sevr'in tanımında uyarı olarak geçiyor. İrade-i Milliye gazetesi ayrı kavram yapılmadı (Sivas Kongresi'nin sonucu olarak tek cümle).
- **Eklendi:** *Farklı amaçlı cemiyetler* (kaynak "bütün cemiyetleri tek amaçlı düşünmek hatalı olur" diye ayrıca vurguluyor).

## Yeni konular (26 Kasım): Türev, İpek Yolu, İSG korunma yöntemleri

Hazırlayan: Claude (Opus 5.5), taslak; ekip onayı bekliyor.

- **Kör hazırlandı:** Bu üç harita hiçbir model çıktısı görülmeden, yalnızca kaynak metinden (sistemin parçaladığı `ch_xxx` parçalarına bakılarak) hazırlandı. Önceki üç konudaki "model çıktıları görülerek hazırlandı" çekincesi bunlarda yok. Hazırlayanın Claude ailesinden olması çekincesi sürüyor (Claude üretici listesinde değil).
- Aynı ilkeler (yukarıda) ve P43 sınırları uygulandı.

**Türev (7 ana, 23 alt)**
- Kaynak lise düzeyine indirilmişti (bkz. `topics/turev/kaynak.md`); harita çok değişkenli türevi içermez.
- *Türevin anlamı* bir "genel bakış" değil: teğetin eğimi, anlık değişim oranı ve türev fonksiyonu ayrı ölçülebilen alt kavramlardır (ilke 1).
- *Süreklilik ve türevlenebilme* ayrı ana kavram: kaynak ayrı başlıkla ve iki karşı örnekle (|x|, ∛x) işliyor; iki örnek farklı türevsizlik nedenleri olduğu için ayrı alt kavram (ilke 2).
- Gösterimler (Leibniz, Lagrange, Newton, D) dört alt kavram; tarihçe ayrıntıları tanımlara girdi.
- *Fizikte hız ve ivme* yüksek mertebeden türevlerin altında: kaynak bu örneği ikinci türev için veriyor.
- Karıştırılır: "sürekli olan her fonksiyon türevlenebilir" (kaynağın karşı örnekleri) ve çarpımın türevi (kaynak bunu açıkça uyarmıyor; yaygın yanılgı olarak eklendi, çekinceli).

**İpek Yolu (7 ana, 29 alt)**
- Kaynak tarih sırasıyla değil konu konu ilerliyor; ana kavramlar: güzergâh, ticaret, kültür ve din, salgınlar, yükseliş dönemleri, gerileme, günümüz.
- *Hastalıkların yayılması* ayrı ana kavram: kaynak ayrı başlıkla işliyor ve veba örneği ticaretin kesilmesiyle bağlanıyor.
- UNESCO, Marco Polo gezileri ve kervansaraylar *günümüz* altında; 11 hanın adları ayrı kavram yapılmadı.
- Karıştırılır: "yalnızca ipek taşındı" (kaynak: "bu kavram ticaret gerçekliğinden uzaktır") ve "kervanlar bütün yolu gitti" (kaynak: çok az kişi 6000 km'yi dolaştı, mallar el değiştirdi).

**İSG korunma yöntemleri (8 ana, 31 alt)**
- Kaynak dokuz çalışma ortamını ayrı başlıkla işliyor; P43'ün 8 ana kavram sınırı için tehlike türüne göre gruplandı: kimyasal ve toz; patlama; yangın; gürültü ve titreşim; yüksekte çalışma, makine ve elektrik. Bu gruplama yoruma açıktır; bir model ortamları ayrı ayrı yazarsa ana kavram eşleştirmesinde dikkate alınmalı.
- Tablo maddeleri (ör. "Kapalı sistemler ve otomasyon") hem kimyasal hem toz bölümünde geçiyor; tek alt kavram yapıldı.
- Karıştırılır: "KKD ilk ve yeterli önlemdir" (kaynağın ana mesajı: önce toplu korunma) ve "makine koruyucusu makineyi korur" (kaynak bu yaygın inanışı açıkça düzeltiyor; `example_of` bağlantısının açıklamasında).
- Kaynağın son sayfası (ILO/AB künyesi, `ch_020`) kavram değildir.
